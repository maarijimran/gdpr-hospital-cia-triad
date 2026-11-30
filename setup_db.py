import argparse
import random
import sys
from datetime import datetime, timedelta

import audit
import db
import security
from config import BASE_DIR, DB_NAME, FERNET_KEY_FILE

DEMO_USERS = [
    ("admin", "admin123", "admin"),
    ("Dr. Bob", "doc123", "doctor"),
    ("Alice_recep", "rec123", "receptionist"),
]

DEMO_PATIENTS = [
    ("Ayesha Khan", "0300-555-4592", "Type 2 Diabetes", 3),
    ("Bilal Ahmed", "0321-555-1187", "Hypertension", 12),
    ("Sara Malik", "0333-555-9034", "Asthma", 30),
    ("Usman Tariq", "0345-555-2210", "Fractured left wrist", 45),
    ("Fatima Noor", "0301-555-7765", "Migraine", 90),
    ("Hamza Iqbal", "0312-555-3348", "Dengue fever", 200),
    ("Zainab Raza", "0302-555-6621", "Generalized anxiety disorder", 380),
    ("Omar Farooq", "0315-555-4409", "Chronic kidney disease", 420),
]


def run_schema(cur) -> None:
    sql = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
    statement = []
    for line in sql.splitlines():
        if line.strip().startswith("--") or not line.strip():
            continue
        statement.append(line)
        if line.rstrip().endswith(";"):
            cur.execute("\n".join(statement))
            statement = []


def main() -> int:
    parser = argparse.ArgumentParser(description="Set up the hospital MySQL database.")
    parser.add_argument("--reset", action="store_true", help="drop and recreate the database")
    parser.add_argument("--demo-activity", action="store_true",
                        help="insert simulated (clearly labelled) log events for the activity graphs")
    args = parser.parse_args()

    if security.create_key_if_missing():
        print(f"[+] Generated new Fernet key: {FERNET_KEY_FILE}")
    else:
        print(f"[=] Using existing Fernet key: {FERNET_KEY_FILE}")

    try:
        conn = db.server_connection()
    except db.DatabaseUnavailable as exc:
        print(f"[!] {exc}\n    Check DB_USER / DB_PASSWORD in your .env file.")
        return 1

    cur = conn.cursor()
    if args.reset:
        cur.execute(f"DROP DATABASE IF EXISTS `{DB_NAME}`")
        print(f"[-] Dropped database {DB_NAME}")
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cur.execute(f"USE `{DB_NAME}`")
    run_schema(cur)
    conn.commit()
    print(f"[+] Database `{DB_NAME}` with tables users, patients, logs and append-only triggers ready")

    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        for username, password, role in DEMO_USERS:
            cur.execute("INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
                        (username, security.hash_password(password), role))
        conn.commit()
        print("[+] Created demo users (passwords stored as salted PBKDF2 hashes)")

    cur.execute("SELECT COUNT(*) FROM patients")
    if cur.fetchone()[0] == 0:
        cur.execute("SELECT user_id FROM users WHERE role = 'receptionist' LIMIT 1")
        recep_id = cur.fetchone()[0]
        for name, contact, diagnosis, days_ago in DEMO_PATIENTS:
            added = (datetime.now() - timedelta(days=days_ago)).replace(microsecond=0)
            cur.execute(
                "INSERT INTO patients (name, contact, diagnosis, consent_given, consent_date, date_added, "
                "last_modified, created_by, modified_by) VALUES (%s, %s, %s, 1, %s, %s, %s, %s, %s)",
                (security.encrypt(name), security.encrypt(contact), security.encrypt(diagnosis),
                 added, added, added, recep_id, recep_id),
            )
        conn.commit()
        print(f"[+] Inserted {len(DEMO_PATIENTS)} demo patients (encrypted, pending anonymization)")
    cur.close()
    conn.close()

    audit.log_action(None, "system", "setup", "database initialised by setup_db.py")

    if args.demo_activity:
        seed_demo_activity()

    print("\nDone. Start the dashboard with:  streamlit run app.py")
    print("Demo logins:  admin / admin123   |   Dr. Bob / doc123   |   Alice_recep / rec123")
    return 0


def seed_demo_activity() -> None:
    users = db.query("SELECT user_id, role FROM users")
    actions = {"admin": ["login", "view_raw", "anonymization", "export", "verify_logs"],
               "doctor": ["login", "view", "export"],
               "receptionist": ["login", "add", "update", "view"]}
    rng = random.Random(42)
    events = []
    for day in range(7, 0, -1):
        for u in users:
            for _ in range(rng.randint(1, 5)):
                ts = (datetime.now() - timedelta(days=day, hours=rng.randint(0, 9))).replace(microsecond=0)
                events.append((ts, u["user_id"], u["role"], rng.choice(actions[u["role"]])))
    events.sort()
    with db.get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT entry_hash FROM logs ORDER BY log_id DESC LIMIT 1")
        row = cur.fetchone()
        prev = row[0] if row else audit.GENESIS_HASH
        for ts, uid, role, action in events:
            details = "SIMULATED demo activity"
            h = audit.compute_hash(prev, uid, role, action, ts.strftime(audit.TS_FORMAT), details)
            cur.execute("INSERT INTO logs (user_id, role, action, timestamp, details, prev_hash, entry_hash) "
                        "VALUES (%s, %s, %s, %s, %s, %s, %s)", (uid, role, action, ts, details, prev, h))
            prev = h
        cur.close()
    print(f"[+] Added {len(events)} SIMULATED log events for the activity graphs")


if __name__ == "__main__":
    sys.exit(main())
