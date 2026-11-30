# GDPR-Compliant Mini Hospital Management System (CIA Triad)

Information Security (CS-3002) — Assignment 4 · Muhammad Maarij (23K-0527)
Streamlit + Python + MySQL 8.

A privacy-centric patient records dashboard with:
- **Confidentiality:** salted password hashes, role-based access, Fernet encryption at rest and masking.
- **Integrity:** input validation, database constraints and a hash-chained, append-only audit log.
- **Availability:** connection pooling and retries, graceful error handling, and backup/restore.

The full write-up is in [report/Assignment4_Report.pdf](report/Assignment4_Report.pdf), and screen captures are in [screenshots/](screenshots/).

![Admin anonymization screen](screenshots/08_admin_anonymization_result.png)

## Setup (Windows)

```powershell
# 1. Virtual environment + dependencies
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure MySQL access: copy .env.example to .env (already done) and set DB_PASSWORD

# 3. Create database, tables, triggers, encryption key, demo users & patients
python setup_db.py                    # add --reset to start over, --demo-activity for graph data

# 4. Run the dashboard
streamlit run app.py
```

| Username | Password | Role |
|---|---|---|
| admin | admin123 | Full access: raw + anonymized data, anonymization, audit log, GDPR tools, backups |
| Dr. Bob | doc123 | Anonymized patient data only (read + export) |
| Alice_recep | rec123 | Add / edit records; cannot view contact or diagnosis |

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit dashboard (login, role-based tabs, footer with uptime / last sync) |
| `services.py` | Business logic — every action checks RBAC and writes an audit entry |
| `security.py` | PBKDF2 password hashing, Fernet encryption, masking, input validation |
| `rbac.py` | Role → permission matrix and `require()` guard |
| `audit.py` | SHA-256 hash-chained audit log + chain verification |
| `db.py` | MySQL connection pool, retries, transactions, health check |
| `schema.sql` | Tables, CHECK/FK constraints, append-only triggers on `logs` |
| `setup_db.py` | Creates DB, key file, demo users and patients |
| `backup_db.py` | `mysqldump` backup → `backups/` and `database/hospital_db.sql` |
| `Assignment4.ipynb` | Step-by-step walkthrough of every feature |
| `report/Assignment4_Report.pdf` | Final report (built from `Assignment4_Report.md`) |
| `screenshots/` | 14 full-size screenshots of every screen |
| `report/take_screenshots.py` | Re-captures `screenshots/` (needs the app running and Microsoft Edge) |
| `report/make_figures.py` | Crops screenshots into `report/figures/` for the report |
| `report/make_diagram.py` | Draws `report/cia_architecture.png` |
| `report/build_report.py` | Renders the Markdown report to PDF |

## Regenerating screenshots and the report

```powershell
python setup_db.py --reset --demo-activity
streamlit run app.py --server.headless true --server.port 8599 --theme.base light   # separate terminal
python report/take_screenshots.py http://localhost:8599
python report/make_figures.py
python report/build_report.py
```

## Workflow to demo

1. **Alice_recep** adds a patient (consent required) → stored encrypted, *pending anonymization*.
2. **admin** → *Anonymize* tab → **Anonymize Data** → before/after table.
3. **Dr. Bob** sees only `ANON_10xx`, `XXX-XXX-1234`, and a diagnosis category.
4. **admin** → *Integrity Audit Log* → **Verify hash chain**, filter, export (plain or Fernet-encrypted).
5. **admin** → *Activity*, *GDPR* (retention timer, purge, access/erasure), *Backup* (export/restore).

## Notes

- **Encryption key:** `secret.key` (the Fernet key) is deliberately **not** in this repository.
- **SQL dump:** `database/hospital_db.sql` is a sample dump whose patient fields were encrypted with that key, so they can't be decrypted from a clone.
- **Fresh setup:** run `python setup_db.py --reset` instead. It generates a new key and new fictional demo data.
- **Not committed:** `.env` (database password), `.venv/` and `backups/` are git-ignored.
- **Demo data:** all patient data is fictional, and the logins are the demo accounts from the assignment brief.
