import json
from datetime import datetime, timedelta

import pandas as pd

import audit
import db
import security
from config import LOCKOUT_MIN, MAX_FAILED_LOGINS, RETENTION_DAYS
from rbac import require
from security import ValidationError

GENERIC_LOGIN_ERROR = "Invalid username or password."


def _is_locked_out(user_id: int) -> bool:
    window_start = datetime.now() - timedelta(minutes=LOCKOUT_MIN)
    last_ok = db.query(
        "SELECT MAX(timestamp) AS t FROM logs WHERE user_id = %s AND action = 'login'", (user_id,)
    )[0]["t"]
    since = max(window_start, last_ok) if last_ok else window_start
    failures = db.query(
        "SELECT COUNT(*) AS n FROM logs WHERE user_id = %s AND action = 'login_failed' AND timestamp > %s",
        (user_id, since),
    )[0]["n"]
    return failures >= MAX_FAILED_LOGINS


def authenticate(username: str, password: str) -> tuple[dict | None, str]:
    username = (username or "").strip()
    if not username or not password:
        return None, "Please enter both username and password."

    rows = db.query(
        "SELECT user_id, username, password_hash, role, is_active FROM users WHERE username = %s",
        (username,),
    )
    if not rows:
        security.verify_password(password, security.DUMMY_HASH)
        audit.log_action(None, None, "login_failed", "unknown username")
        return None, GENERIC_LOGIN_ERROR

    u = rows[0]
    if not u["is_active"]:
        audit.log_action(u["user_id"], u["role"], "login_failed", "account disabled")
        return None, GENERIC_LOGIN_ERROR
    if _is_locked_out(u["user_id"]):
        audit.log_action(u["user_id"], u["role"], "login_blocked", "account temporarily locked")
        return None, f"Too many failed attempts. Account locked for {LOCKOUT_MIN} minutes."
    if not security.verify_password(password, u["password_hash"]):
        audit.log_action(u["user_id"], u["role"], "login_failed", "wrong password")
        return None, GENERIC_LOGIN_ERROR

    audit.log_action(u["user_id"], u["role"], "login", "successful login")
    return {"user_id": u["user_id"], "username": u["username"], "role": u["role"]}, "ok"


def logout(user: dict, reason: str = "user logout") -> None:
    action = "session_timeout" if "timeout" in reason else "logout"
    audit.log_action(user["user_id"], user["role"], action, reason)


def log_event(user: dict, action: str, details: str = "") -> None:
    audit.log_action(user["user_id"], user["role"], action, details)


def _days_left(date_added: datetime) -> int:
    return (date_added + timedelta(days=RETENTION_DAYS) - datetime.now()).days


def list_patients_raw(user: dict) -> pd.DataFrame:
    require(user, "view_raw")
    rows = db.query("SELECT * FROM patients ORDER BY patient_id")
    data = [{
        "patient_id": r["patient_id"],
        "name": security.decrypt(r["name"]),
        "contact": security.decrypt(r["contact"]),
        "diagnosis": security.decrypt(r["diagnosis"]),
        "anonymized_name": r["anonymized_name"] or "PENDING",
        "anonymized_contact": r["anonymized_contact"] or "PENDING",
        "anonymized_diagnosis": r["anonymized_diagnosis"] or "PENDING",
        "consent_given": bool(r["consent_given"]),
        "date_added": r["date_added"],
        "retention_days_left": _days_left(r["date_added"]),
    } for r in rows]
    return pd.DataFrame(data)


def list_patients_anonymized(user: dict) -> pd.DataFrame:
    require(user, "view_anonymized")
    rows = db.query(
        "SELECT anonymized_name, anonymized_contact, anonymized_diagnosis, date_added, last_modified "
        "FROM patients WHERE anonymized_name IS NOT NULL ORDER BY patient_id"
    )
    return pd.DataFrame(rows, columns=["anonymized_name", "anonymized_contact",
                                       "anonymized_diagnosis", "date_added", "last_modified"])


def list_patients_basic(user: dict) -> pd.DataFrame:
    require(user, "view_basic")
    rows = db.query(
        "SELECT patient_id, COALESCE(anonymized_name, 'PENDING') AS anonymized_name, "
        "consent_given, date_added, last_modified FROM patients ORDER BY patient_id"
    )
    df = pd.DataFrame(rows, columns=["patient_id", "anonymized_name", "consent_given",
                                     "date_added", "last_modified"])
    df["consent_given"] = df["consent_given"].astype(bool)
    return df


def count_pending() -> int:
    return db.query("SELECT COUNT(*) AS n FROM patients WHERE anonymized_name IS NULL")[0]["n"]


def patient_stats() -> dict:
    r = db.query(
        "SELECT COUNT(*) AS total, SUM(anonymized_name IS NOT NULL) AS anonymized, "
        "SUM(anonymized_name IS NULL) AS pending FROM patients"
    )[0]
    return {k: int(v or 0) for k, v in r.items()}


def patient_choices(user: dict) -> list[tuple[int, str]]:
    require(user, "edit_patient")
    rows = db.query("SELECT patient_id, anonymized_name FROM patients ORDER BY patient_id")
    return [(r["patient_id"], f"#{r['patient_id']} - {r['anonymized_name'] or 'pending anonymization'}")
            for r in rows]


def add_patient(user: dict, name: str, contact: str, diagnosis: str, consent: bool) -> int:
    require(user, "add_patient")
    if not consent:
        raise ValidationError("Patient consent is required before personal data can be stored (GDPR Art. 6/9).")
    security.validate_patient_fields(name, contact, diagnosis)
    now = datetime.now()
    new_id, _ = db.execute(
        "INSERT INTO patients (name, contact, diagnosis, consent_given, consent_date, date_added, created_by, modified_by) "
        "VALUES (%s, %s, %s, 1, %s, %s, %s, %s)",
        (security.encrypt(name.strip()), security.encrypt(contact.strip()),
         security.encrypt(diagnosis.strip()), now, now, user["user_id"], user["user_id"]),
    )
    log_event(user, "add", f"patient_id={new_id} (encrypted at rest, pending anonymization)")
    return new_id


def update_patient(user: dict, patient_id: int, name: str = "", contact: str = "", diagnosis: str = "") -> list[str]:
    require(user, "edit_patient")
    changes = {k: v.strip() for k, v in {"name": name, "contact": contact, "diagnosis": diagnosis}.items() if v and v.strip()}
    if not changes:
        raise ValidationError("Enter at least one field to update.")
    security.validate_patient_fields(require_all=False, **changes)
    if not db.query("SELECT 1 AS ok FROM patients WHERE patient_id = %s", (patient_id,)):
        raise ValidationError(f"Patient #{patient_id} does not exist.")

    sets = [f"{col} = %s" for col in changes]
    params = [security.encrypt(v) for v in changes.values()]
    sets += ["anonymized_name = NULL", "anonymized_contact = NULL", "anonymized_diagnosis = NULL", "modified_by = %s"]
    params += [user["user_id"], patient_id]
    db.execute(f"UPDATE patients SET {', '.join(sets)} WHERE patient_id = %s", tuple(params))
    log_event(user, "update", f"patient_id={patient_id} fields={','.join(changes)} (re-anonymization required)")
    return list(changes)


def anonymize_pending(user: dict) -> list[dict]:
    require(user, "anonymize")
    rows = db.query("SELECT patient_id, name, contact, diagnosis FROM patients WHERE anonymized_name IS NULL")
    preview = []
    with db.get_connection() as conn:
        cur = conn.cursor()
        for r in rows:
            raw_name, raw_contact, raw_dx = (security.decrypt(r[c]) for c in ("name", "contact", "diagnosis"))
            anon = (security.anonymize_name(r["patient_id"]), security.mask_contact(raw_contact),
                    security.generalize_diagnosis(raw_dx))
            cur.execute(
                "UPDATE patients SET anonymized_name = %s, anonymized_contact = %s, anonymized_diagnosis = %s, "
                "modified_by = %s WHERE patient_id = %s",
                (*anon, user["user_id"], r["patient_id"]),
            )
            preview.append({"patient_id": r["patient_id"], "name": raw_name, "anonymized_name": anon[0],
                            "contact": raw_contact, "anonymized_contact": anon[1],
                            "diagnosis": raw_dx, "anonymized_diagnosis": anon[2]})
        cur.close()
    ids = ",".join(str(p["patient_id"]) for p in preview) or "none"
    log_event(user, "anonymization", f"{len(preview)} record(s) anonymized: ids={ids}")
    return preview


def storage_preview(user: dict, limit: int = 5) -> pd.DataFrame:
    require(user, "view_raw")
    rows = db.query("SELECT patient_id, name, contact FROM patients ORDER BY patient_id LIMIT %s", (limit,))
    return pd.DataFrame([{
        "patient_id": r["patient_id"],
        "name (stored ciphertext)": r["name"][:44] + "...",
        "name (decrypted, admin only)": security.decrypt(r["name"]),
        "contact (stored ciphertext)": r["contact"][:44] + "...",
    } for r in rows])


def retention_status(user: dict) -> pd.DataFrame:
    require(user, "purge")
    rows = db.query("SELECT patient_id, anonymized_name, date_added FROM patients ORDER BY date_added")
    out = []
    for r in rows:
        expires = r["date_added"] + timedelta(days=RETENTION_DAYS)
        remaining = expires - datetime.now()
        out.append({
            "patient_id": r["patient_id"],
            "anonymized_name": r["anonymized_name"] or "PENDING",
            "date_added": r["date_added"],
            "expires_on": expires,
            "days_left": remaining.days,
            "status": "EXPIRED - purge due" if remaining.total_seconds() <= 0 else "Active",
        })
    return pd.DataFrame(out)


def purge_expired(user: dict) -> int:
    require(user, "purge")
    cutoff = datetime.now() - timedelta(days=RETENTION_DAYS)
    ids = [r["patient_id"] for r in db.query("SELECT patient_id FROM patients WHERE date_added < %s", (cutoff,))]
    if ids:
        db.execute("DELETE FROM patients WHERE date_added < %s", (cutoff,))
    log_event(user, "purge", f"retention={RETENTION_DAYS}d purged {len(ids)} record(s): ids={ids or 'none'}")
    return len(ids)


def erase_patient(user: dict, patient_id: int) -> None:
    require(user, "erase_patient")
    _, count = db.execute("DELETE FROM patients WHERE patient_id = %s", (patient_id,))
    if count == 0:
        raise ValidationError(f"Patient #{patient_id} does not exist.")
    log_event(user, "erase", f"patient_id={patient_id} erased on data-subject request (Art. 17)")


def subject_access_export(user: dict, patient_id: int) -> str:
    require(user, "subject_access")
    rows = db.query("SELECT * FROM patients WHERE patient_id = %s", (patient_id,))
    if not rows:
        raise ValidationError(f"Patient #{patient_id} does not exist.")
    r = rows[0]
    record = {
        "patient_id": r["patient_id"],
        "name": security.decrypt(r["name"]),
        "contact": security.decrypt(r["contact"]),
        "diagnosis": security.decrypt(r["diagnosis"]),
        "pseudonym": r["anonymized_name"],
        "consent_given": bool(r["consent_given"]),
        "consent_date": str(r["consent_date"]),
        "date_added": str(r["date_added"]),
        "retention_expires": str(r["date_added"] + timedelta(days=RETENTION_DAYS)),
        "purposes": ["medical treatment", "hospital administration"],
        "recipients": ["treating doctors (pseudonymized view only)"],
    }
    log_event(user, "subject_access", f"patient_id={patient_id} data exported to data subject")
    return json.dumps(record, indent=2)


def get_logs(user: dict) -> pd.DataFrame:
    require(user, "view_logs")
    return pd.DataFrame(audit.fetch_logs(), columns=["log_id", "user_id", "username", "role", "action",
                                                    "timestamp", "details", "prev_hash", "entry_hash"])


def verify_logs(user: dict) -> dict:
    require(user, "verify_logs")
    result = audit.verify_chain()
    log_event(user, "verify_logs", f"chain_ok={result['ok']} checked={result['checked']}")
    return result


def activity_data(user: dict) -> pd.DataFrame:
    require(user, "view_activity")
    rows = db.query("SELECT role, action, timestamp FROM logs")
    df = pd.DataFrame(rows, columns=["role", "action", "timestamp"])
    if not df.empty:
        df["date"] = pd.to_datetime(df["timestamp"]).dt.date
        df["hour"] = pd.to_datetime(df["timestamp"]).dt.floor("h")
        df["role"] = df["role"].fillna("unauthenticated")
    return df


def secure_backup(user: dict) -> pd.DataFrame:
    require(user, "backup")
    rows = db.query("SELECT * FROM patients ORDER BY patient_id")
    return pd.DataFrame(rows)


def restore_backup(user: dict, df: pd.DataFrame) -> int:
    require(user, "restore")
    needed = ["patient_id", "name", "contact", "diagnosis", "consent_given", "consent_date", "date_added"]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise ValidationError(f"Backup file is missing columns: {', '.join(missing)}")
    optional = ["anonymized_name", "anonymized_contact", "anonymized_diagnosis"]
    df = df.astype(object).where(pd.notna(df), None)
    restored = 0
    with db.get_connection() as conn:
        cur = conn.cursor()
        for _, r in df.iterrows():
            cur.execute(
                "INSERT IGNORE INTO patients (patient_id, name, contact, diagnosis, anonymized_name, "
                "anonymized_contact, anonymized_diagnosis, consent_given, consent_date, date_added, modified_by) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (int(r["patient_id"]), r["name"], r["contact"], r["diagnosis"],
                 *(r.get(c) for c in optional), int(r["consent_given"]), r["consent_date"],
                 r["date_added"], user["user_id"]),
            )
            restored += cur.rowcount
        cur.close()
    log_event(user, "restore", f"{restored} record(s) restored from backup ({len(df)} in file)")
    return restored


def record_export(user: dict, what: str, n_rows: int) -> None:
    log_event(user, "export", f"{what}: {n_rows} row(s) downloaded as CSV")
