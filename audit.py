import hashlib
from datetime import datetime

import db
from config import FALLBACK_LOG_FILE

GENESIS_HASH = "0" * 64
TS_FORMAT = "%Y-%m-%d %H:%M:%S"


def compute_hash(prev_hash, user_id, role, action, ts_str, details) -> str:
    payload = "|".join(
        [prev_hash, str(user_id or ""), role or "", action, ts_str, details or ""]
    )
    return hashlib.sha256(payload.encode()).hexdigest()


def _write_fallback(user_id, role, action, ts_str, details, error) -> None:
    FALLBACK_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with FALLBACK_LOG_FILE.open("a", encoding="utf-8") as fh:
        fh.write(f"{ts_str}\tuser={user_id}\trole={role}\taction={action}\t{details}\t(DB error: {error})\n")


def log_action(user_id, role, action: str, details: str = "") -> None:
    ts = datetime.now().replace(microsecond=0)
    ts_str = ts.strftime(TS_FORMAT)
    details = (details or "")[:500]
    try:
        with db.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT GET_LOCK('audit_chain', 5)")
            cur.fetchone()
            try:
                cur.execute("SELECT entry_hash FROM logs ORDER BY log_id DESC LIMIT 1")
                row = cur.fetchone()
                prev_hash = row[0] if row else GENESIS_HASH
                entry_hash = compute_hash(prev_hash, user_id, role, action, ts_str, details)
                cur.execute(
                    "INSERT INTO logs (user_id, role, action, timestamp, details, prev_hash, entry_hash) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (user_id, role, action, ts, details, prev_hash, entry_hash),
                )
                conn.commit()
            finally:
                cur.execute("SELECT RELEASE_LOCK('audit_chain')")
                cur.fetchone()
                cur.close()
    except Exception as exc:
        _write_fallback(user_id, role, action, ts_str, details, exc)


def fetch_logs(limit: int = 5000) -> list[dict]:
    return db.query(
        "SELECT l.log_id, l.user_id, u.username, l.role, l.action, l.timestamp, l.details, "
        "l.prev_hash, l.entry_hash FROM logs l LEFT JOIN users u ON u.user_id = l.user_id "
        "ORDER BY l.log_id DESC LIMIT %s",
        (limit,),
    )


def verify_chain() -> dict:
    rows = db.query(
        "SELECT log_id, user_id, role, action, timestamp, details, prev_hash, entry_hash "
        "FROM logs ORDER BY log_id ASC"
    )
    expected_prev = GENESIS_HASH
    for r in rows:
        if r["prev_hash"] != expected_prev:
            return {"ok": False, "checked": len(rows), "bad_log_id": r["log_id"],
                    "reason": "prev_hash does not match previous entry (row deleted or inserted)"}
        recomputed = compute_hash(r["prev_hash"], r["user_id"], r["role"], r["action"],
                                  r["timestamp"].strftime(TS_FORMAT), r["details"])
        if recomputed != r["entry_hash"]:
            return {"ok": False, "checked": len(rows), "bad_log_id": r["log_id"],
                    "reason": "entry_hash mismatch (row content was modified)"}
        expected_prev = r["entry_hash"]
    return {"ok": True, "checked": len(rows), "bad_log_id": None, "reason": ""}
