import hashlib
import io
from contextlib import contextmanager
from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

import db
import security
import services
from config import RETENTION_DAYS, SESSION_TIMEOUT_MIN
from rbac import PERMISSION_LABELS, PERMISSIONS, PermissionDenied, has_perm
from security import ValidationError

st.set_page_config(page_title="Hospital Privacy Dashboard", page_icon="🏥", layout="wide")
st.markdown("<style>[data-testid='stElementToolbar']{display:none !important;}</style>", unsafe_allow_html=True)

ROLE_BADGE = {"admin": "🛡️ Admin", "doctor": "🩺 Doctor", "receptionist": "🗂️ Receptionist"}


@st.cache_resource
def app_started_at() -> datetime:
    return datetime.now()


@contextmanager
def ui_guard(what: str = "operation"):
    try:
        yield
    except PermissionDenied as exc:
        st.error(f"⛔ Access denied: {exc}")
    except ValidationError as exc:
        st.warning(f"⚠️ {exc}")
    except db.DatabaseUnavailable:
        st.error("🔌 The database is temporarily unavailable. Your data is safe; please retry in a moment.")
    except Exception as exc:
        st.error(f"Unexpected error during {what}: {type(exc).__name__}. The event has been recorded.")
        user = st.session_state.get("user")
        if user:
            services.log_event(user, "error", f"{what}: {type(exc).__name__}")


def log_view_once(key: str, action: str, details: str) -> None:
    seen = st.session_state.setdefault("logged_views", set())
    if key not in seen:
        services.log_event(st.session_state.user, action, details)
        seen.add(key)


def csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def download_csv(label: str, df: pd.DataFrame, filename: str, what: str, key: str) -> None:
    st.download_button(
        label, data=csv_bytes(df), file_name=filename, mime="text/csv", key=key,
        on_click=services.record_export, args=(st.session_state.user, what, len(df)),
    )


def init_session() -> None:
    st.session_state.setdefault("user", None)
    st.session_state.setdefault("last_activity", datetime.now())


def do_logout(reason: str = "user logout") -> None:
    user = st.session_state.get("user")
    if user:
        services.logout(user, reason)
    for k in list(st.session_state.keys()):
        del st.session_state[k]
    init_session()


def check_session_timeout() -> None:
    user = st.session_state.get("user")
    if not user:
        return
    idle = datetime.now() - st.session_state.last_activity
    if idle > timedelta(minutes=SESSION_TIMEOUT_MIN):
        do_logout(f"session timeout after {SESSION_TIMEOUT_MIN} min idle")
        st.session_state.timeout_msg = True
        st.rerun()
    st.session_state.last_activity = datetime.now()


def login_page() -> None:
    st.title("🏥 Community Hospital — Privacy-Centric Records System")
    st.caption("GDPR-compliant patient management • Confidentiality • Integrity • Availability")

    if st.session_state.pop("timeout_msg", False):
        st.warning(f"You were logged out after {SESSION_TIMEOUT_MIN} minutes of inactivity.")

    col, _ = st.columns([1.1, 1])
    with col:
        st.info(
            "**🔒 Privacy notice (GDPR)**\n\n"
            "This system processes special-category health data under GDPR Art. 9(2)(h) "
            "for the purpose of medical treatment and hospital administration only.\n\n"
            "- Patient data is **encrypted at rest** and shown to clinical staff only in **pseudonymized** form.\n"
            "- **Every action you take is logged** (who, what, when) in a tamper-evident audit trail.\n"
            f"- Records are kept for **{RETENTION_DAYS} days** and then purged (storage limitation).\n"
            "- Patients may request access to or erasure of their data via the Data Protection Officer."
        )
        consent = st.checkbox("I have read the privacy notice and understand my access will be logged.")

        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary", width="stretch")

        if submitted:
            if not consent:
                st.warning("Please acknowledge the privacy notice before logging in.")
                return
            user, message = None, ""
            with ui_guard("login"):
                user, message = services.authenticate(username, password)
            if user:
                st.session_state.user = user
                st.session_state.last_activity = datetime.now()
                st.rerun()
            elif message:
                st.error(message)

        with st.expander("Demo accounts"):
            st.markdown("| Username | Password | Role |\n|---|---|---|\n"
                        "| admin | admin123 | admin |\n| Dr. Bob | doc123 | doctor |\n"
                        "| Alice_recep | rec123 | receptionist |")


def sidebar(user: dict) -> None:
    with st.sidebar:
        st.markdown(f"### 👤 {user['username']}")
        st.markdown(f"**Role:** {ROLE_BADGE[user['role']]}")
        with st.expander("My permissions (RBAC)", expanded=False):
            for perm in sorted(PERMISSIONS[user["role"]]):
                st.markdown(f"- {PERMISSION_LABELS[perm]}")
        st.divider()
        ok = db.ping()
        st.markdown(f"**Database:** {'🟢 Connected' if ok else '🔴 Unavailable'}")
        if st.button("🔄 Retry / refresh", width="stretch"):
            st.rerun()
        st.divider()
        if st.button("🚪 Log out", width="stretch"):
            do_logout()
            st.rerun()


def footer() -> None:
    uptime = datetime.now() - app_started_at()
    hours, rem = divmod(int(uptime.total_seconds()), 3600)
    sync = db.last_sync()
    remaining = SESSION_TIMEOUT_MIN - int((datetime.now() - st.session_state.last_activity).total_seconds() // 60)
    st.divider()
    st.caption(
        f"⏱️ System uptime: {hours}h {rem // 60}m {rem % 60}s  •  "
        f"🔄 Last DB synchronization: {sync.strftime('%Y-%m-%d %H:%M:%S') if sync else 'never'}  •  "
        f"🗄️ Database: {'online' if db.ping() else 'OFFLINE'}  •  "
        f"🔐 Session timeout: {remaining} min idle"
    )


def tab_patients_admin(user: dict) -> None:
    st.subheader("Patient records")
    mode = st.radio("View", ["Anonymized view", "Raw view (decrypted)"], horizontal=True,
                    help="Raw view decrypts personal data and is recorded in the audit log.")
    with ui_guard("loading patients"):
        if mode.startswith("Raw"):
            st.warning("🔓 You are viewing decrypted personal data. This access has been logged.")
            if not st.session_state.get("raw_view_logged"):
                services.log_event(user, "view_raw", "admin viewed decrypted patient data")
                st.session_state.raw_view_logged = True
            df = services.list_patients_raw(user)
        else:
            st.session_state.raw_view_logged = False
            log_view_once("admin_anon", "view", "admin viewed anonymized patient list")
            df = services.list_patients_anonymized(user)
        st.dataframe(df, width="stretch", hide_index=True)
        stats = services.patient_stats()
        c1, c2, c3 = st.columns(3)
        c1.metric("Total records", stats["total"])
        c2.metric("Anonymized", stats["anonymized"])
        c3.metric("Pending anonymization", stats["pending"])


def tab_patients_doctor(user: dict) -> None:
    st.subheader("Patients (anonymized)")
    st.caption("Identities are pseudonymized and diagnoses generalized. You cannot access raw data.")
    with ui_guard("loading patients"):
        log_view_once("doctor_anon", "view", "doctor viewed anonymized patient list")
        df = services.list_patients_anonymized(user)
        pending = services.count_pending()
        if pending:
            st.info(f"{pending} new record(s) are awaiting anonymization by the Admin and are hidden.")
        st.dataframe(df, width="stretch", hide_index=True)
        download_csv("⬇️ Export anonymized data (CSV)", df, "anonymized_patients.csv",
                     "anonymized patient list", "dl_doc")


def tab_patients_receptionist(user: dict) -> None:
    st.subheader("Patient register")
    st.caption("Contact details and diagnoses are hidden for your role.")
    with ui_guard("loading patients"):
        log_view_once("recep_basic", "view", "receptionist viewed patient register")
        st.dataframe(services.list_patients_basic(user), width="stretch", hide_index=True)


def tab_add_edit(user: dict) -> None:
    left, right = st.columns(2)
    with left:
        st.subheader("➕ Add patient")
        with st.form("add_form", clear_on_submit=True):
            name = st.text_input("Full name")
            contact = st.text_input("Contact number", placeholder="0300-123-4592")
            diagnosis = st.text_input("Diagnosis")
            consent = st.checkbox("Patient has given explicit consent to the processing of their "
                                  "health data (GDPR Art. 9(2)(a)).")
            if st.form_submit_button("Save record", type="primary"):
                with ui_guard("adding patient"):
                    new_id = services.add_patient(user, name, contact, diagnosis, consent)
                    st.success(f"Patient #{new_id} saved. Data encrypted at rest; awaiting anonymization.")

    with right:
        st.subheader("✏️ Edit patient")
        st.caption("Write-only: current values are never displayed. Leave a field blank to keep it.")
        with ui_guard("loading patients"):
            choices = services.patient_choices(user)
            if not choices:
                st.info("No patients yet.")
                return
            labels = {pid: label for pid, label in choices}
            with st.form("edit_form", clear_on_submit=True):
                pid = st.selectbox("Patient", list(labels), format_func=labels.get)
                new_name = st.text_input("New name (optional)")
                new_contact = st.text_input("New contact (optional)")
                new_dx = st.text_input("New diagnosis (optional)")
                if st.form_submit_button("Update record"):
                    with ui_guard("updating patient"):
                        changed = services.update_patient(user, pid, new_name, new_contact, new_dx)
                        st.success(f"Patient #{pid} updated ({', '.join(changed)}). Re-anonymization required.")


def tab_anonymize(user: dict) -> None:
    st.subheader("🎭 Data anonymization")
    with ui_guard("anonymization"):
        stats = services.patient_stats()
        c1, c2, c3 = st.columns(3)
        c1.metric("Total records", stats["total"])
        c2.metric("Anonymized", stats["anonymized"])
        c3.metric("Pending", stats["pending"])

        st.markdown(
            "- **Name** → `ANON_<1000+id>` (pseudonym)\n"
            "- **Contact** → `XXX-XXX-<last 4 digits>` (masking)\n"
            "- **Diagnosis** → broad clinical category (generalization)\n"
            "- Original values stay **Fernet-encrypted** in MySQL and are reversible only with the key (Admin)."
        )
        if st.button("🎭 Anonymize Data", type="primary", disabled=stats["pending"] == 0):
            preview = services.anonymize_pending(user)
            st.session_state.last_anonymization = preview
            st.rerun()

        preview = st.session_state.get("last_anonymization")
        if preview is not None:
            st.success(f"{len(preview)} record(s) anonymized in the last run.")
            if preview:
                st.markdown("**Before → after**")
                st.dataframe(pd.DataFrame(preview), width="stretch", hide_index=True)

        st.markdown("#### 🔐 Encryption at rest (what MySQL actually stores)")
        st.dataframe(services.storage_preview(user), width="stretch", hide_index=True)


def tab_audit(user: dict) -> None:
    st.subheader("📜 Integrity Audit Log")
    with ui_guard("loading audit log"):
        log_view_once("audit", "view_logs", "admin opened integrity audit log")
        df = services.get_logs(user)

        c1, c2 = st.columns([1, 3])
        with c1:
            if st.button("🔍 Verify hash chain", type="primary"):
                st.session_state.chain_result = services.verify_logs(user)
        result = st.session_state.get("chain_result")
        with c2:
            if result:
                if result["ok"]:
                    st.success(f"✅ Audit log intact — {result['checked']} entries verified, no tampering detected.")
                else:
                    st.error(f"❌ Tampering detected at log_id {result['bad_log_id']}: {result['reason']}")

        f1, f2, f3 = st.columns(3)
        roles = f1.multiselect("Role", sorted(df["role"].dropna().unique()))
        actions = f2.multiselect("Action", sorted(df["action"].dropna().unique()))
        text = f3.text_input("Search details / username")
        view = df
        if roles:
            view = view[view["role"].isin(roles)]
        if actions:
            view = view[view["action"].isin(actions)]
        if text:
            mask = view["details"].fillna("").str.contains(text, case=False, regex=False) | \
                   view["username"].fillna("").str.contains(text, case=False, regex=False)
            view = view[mask]
        show_hashes = st.toggle("Show hash columns", value=False)
        cols = view.columns if show_hashes else [c for c in view.columns if not c.endswith("hash")]
        st.dataframe(view[cols], width="stretch", hide_index=True, height=380)

        st.markdown("**Secure export**")
        data = csv_bytes(view)
        st.caption(f"SHA-256 of export: `{hashlib.sha256(data).hexdigest()}` — record this to prove the file was not altered.")
        e1, e2 = st.columns(2)
        e1.download_button("⬇️ Export audit log (CSV)", data, "audit_log.csv", "text/csv", key="dl_logs",
                           on_click=services.record_export, args=(user, "audit log", len(view)))
        e2.download_button("🔐 Export encrypted audit log (Fernet)", security.encrypt_bytes(data),
                           "audit_log.csv.enc", "application/octet-stream", key="dl_logs_enc",
                           on_click=services.record_export, args=(user, "audit log (encrypted)", len(view)))


def tab_activity(user: dict) -> None:
    st.subheader("📊 Activity monitoring")
    with ui_guard("loading activity"):
        df = services.activity_data(user)
        if df.empty:
            st.info("No activity yet.")
            return
        today = datetime.now().date()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Events today", int((df["date"] == today).sum()))
        c2.metric("Logins today", int(((df["date"] == today) & (df["action"] == "login")).sum()))
        c3.metric("Failed logins today", int(((df["date"] == today) & (df["action"] == "login_failed")).sum()))
        c4.metric("Access denials (all time)", int((df["action"] == "access_denied").sum()))

        st.markdown("**User actions per day (by role)**")
        st.bar_chart(df.pivot_table(index="date", columns="role", values="action", aggfunc="count", fill_value=0))
        a, b = st.columns(2)
        with a:
            st.markdown("**Actions by type**")
            st.bar_chart(df["action"].value_counts(), horizontal=True)
        with b:
            st.markdown("**Activity in the last 24 hours (per hour)**")
            hours = pd.date_range(end=pd.Timestamp.now().floor("h"), periods=24, freq="h")
            recent = df[pd.to_datetime(df["hour"]) >= hours[0]]
            per_hour = recent.groupby(pd.to_datetime(recent["hour"])).size().reindex(hours, fill_value=0)
            st.area_chart(per_hour.rename("events"))
        if st.button("🔄 Refresh graphs"):
            st.rerun()


def tab_gdpr(user: dict) -> None:
    st.subheader("⚖️ GDPR tools")
    with ui_guard("GDPR tools"):
        st.markdown(f"#### ⏳ Data retention timer (policy: {RETENTION_DAYS} days)")
        ret = services.retention_status(user)
        if ret.empty:
            st.info("No records.")
        else:
            active = ret[ret["days_left"] >= 0]
            expired = ret[ret["days_left"] < 0]
            c1, c2, c3 = st.columns(3)
            c1.metric("Active records", len(active))
            c2.metric("Expired (purge due)", len(expired))
            if not active.empty:
                nxt = active["expires_on"].min() - datetime.now()
                c3.metric("Next expiry in", f"{nxt.days}d {nxt.seconds // 3600}h {(nxt.seconds % 3600) // 60}m")
            st.dataframe(
                ret, width="stretch", hide_index=True,
                column_config={"days_left": st.column_config.ProgressColumn(
                    "days left", min_value=0, max_value=RETENTION_DAYS, format="%d")},
            )
            confirm = st.checkbox(f"I confirm permanent deletion of {len(expired)} expired record(s).",
                                  disabled=expired.empty)
            if st.button("🗑️ Purge expired records", disabled=expired.empty or not confirm):
                n = services.purge_expired(user)
                st.success(f"Purged {n} expired record(s).")
                st.rerun()

        st.divider()
        left, right = st.columns(2)
        with left:
            st.markdown("#### 📄 Right of access (Art. 15)")
            pid = st.number_input("Patient ID", min_value=1, step=1, key="sar_pid")
            if st.button("Prepare subject access export"):
                st.session_state.sar = (int(pid), services.subject_access_export(user, int(pid)))
            if st.session_state.get("sar"):
                sar_id, payload = st.session_state.sar
                st.code(payload, language="json")
                st.download_button("⬇️ Download JSON", payload, f"subject_access_{sar_id}.json", "application/json")
        with right:
            st.markdown("#### 🧹 Right to erasure (Art. 17)")
            erase_id = st.number_input("Patient ID to erase", min_value=1, step=1, key="erase_pid")
            sure = st.checkbox("The data subject has requested erasure and no legal hold applies.")
            if st.button("Erase patient", type="primary", disabled=not sure):
                services.erase_patient(user, int(erase_id))
                st.success(f"Patient #{int(erase_id)} erased. The erasure is recorded in the audit log.")


def tab_backup(user: dict) -> None:
    st.subheader("💾 Backup, export & recovery")
    with ui_guard("backup"):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Secure backup** — full table as stored; names, contacts and diagnoses remain encrypted.")
            backup = services.secure_backup(user)
            download_csv("⬇️ Download secure backup (CSV)", backup,
                         f"patients_backup_{datetime.now():%Y%m%d_%H%M%S}.csv", "secure backup", "dl_backup")
            st.markdown("**Anonymized export** — safe to share for research/statistics.")
            download_csv("⬇️ Download anonymized data (CSV)", services.list_patients_anonymized(user),
                         "anonymized_patients.csv", "anonymized patient list", "dl_anon")
            st.markdown("**Raw export** — decrypted personal data. Handle with care.")
            download_csv("⬇️ Download raw data (CSV)", services.list_patients_raw(user),
                         "raw_patients.csv", "RAW decrypted patient data", "dl_raw")
        with c2:
            st.markdown("**Restore from secure backup**")
            st.caption("Rows whose patient_id already exists are skipped. Encrypted columns are validated by DB constraints.")
            up = st.file_uploader("Backup CSV", type="csv")
            if up is not None and st.button("♻️ Restore", type="primary"):
                n = services.restore_backup(user, pd.read_csv(io.BytesIO(up.getvalue())))
                st.success(f"Restored {n} record(s).")


def dashboard() -> None:
    user = st.session_state.user
    sidebar(user)
    st.title("🏥 Hospital Privacy Dashboard")
    st.caption(f"Signed in as **{user['username']}** · {ROLE_BADGE[user['role']]}")

    role = user["role"]
    if role == "admin":
        tabs = st.tabs(["Patients", "Add / Edit", "Anonymize", "Integrity Audit Log",
                        "Activity", "GDPR", "Backup"])
        renderers = [tab_patients_admin, tab_add_edit, tab_anonymize, tab_audit,
                     tab_activity, tab_gdpr, tab_backup]
    elif role == "doctor":
        tabs = st.tabs(["Patients"])
        renderers = [tab_patients_doctor]
    else:
        tabs = st.tabs(["Patient register", "Add / Edit"])
        renderers = [tab_patients_receptionist, tab_add_edit]

    for tab, render in zip(tabs, renderers):
        with tab:
            render(user)
    footer()


def main() -> None:
    init_session()
    app_started_at()
    try:
        security.get_fernet()
    except RuntimeError as exc:
        st.error(f"Configuration error: {exc}")
        st.stop()
    check_session_timeout()
    if st.session_state.user is None:
        login_page()
    else:
        dashboard()


main()
