<div class="titleblock">
<div class="course">Information Security (CS-3002) — Assignment 4</div>
<h1>GDPR-Compliant Mini Hospital Management System Implementing the CIA Triad</h1>
<table class="meta">
<tr><td><b>Name:</b> Muhammad Maarij</td><td><b>Roll No:</b> 23K-0527</td><td><b>Date:</b> 28 November 2026</td></tr>
</table>
</div>

## 1. Introduction

The RSA Conference 2024 talk *Privacy Past and Present* traces privacy from Warren and Brandeis's
"right to be let alone" (1890) to modern laws such as the GDPR and CCPA. It ends with a modern
definition built on **trust, transparency and control** over personal data. The talk's closing
recommendations serve as the design brief for this project:

- a *lean data* approach;
- the strictest law (GDPR) as the baseline;
- automated compliance;
- continuous monitoring.

The scenario is a community hospital moving from paper to digital records. Health data is
*special-category* data under GDPR Art. 9, and patients must trust the hospital as its custodian.
The system is a Streamlit dashboard backed by MySQL 8. It enforces the CIA triad and records
**who** accessed **what** data and **why**.

**Technology:** Python 3.13, Streamlit 1.67, MySQL 8.0 (`mysql-connector-python`),
`cryptography` (Fernet), `hashlib` (PBKDF2, SHA-256), pandas.

## 2. System Overview

<figure class="diagram"><img src="cia_architecture.png" alt="System overview diagram showing CIA layers">
<figcaption>Figure 1 — System overview. Users reach the Streamlit UI. Every request goes through the service
layer, which applies the confidentiality, integrity and availability controls before touching MySQL.</figcaption></figure>

All security rules live in one service layer:

| Layer | Files | Responsibility |
|---|---|---|
| Presentation | `app.py` | Login, consent banner, role-specific tabs, uptime footer |
| Service | `services.py` | Every function: RBAC check → operation → audit entry |
| Security | `security.py`, `rbac.py`, `audit.py` | Hashing, encryption, masking, validation, permissions, hash chain |
| Data | `db.py`, `schema.sql` | Pooled connections, transactions, constraints, triggers |

**Schema** (extends the suggested one):

- `users(user_id, username, password_hash, role ENUM, is_active, created_at)`
- `patients(patient_id, name*, contact*, diagnosis*, anonymized_name, anonymized_contact,
  anonymized_diagnosis, consent_given, consent_date, date_added, last_modified, created_by, modified_by)`.
  The columns marked * hold Fernet ciphertext.
- `logs(log_id, user_id, role, action, timestamp, details, prev_hash, entry_hash)`

**Workflow:**

1. The receptionist adds a patient and records the patient's consent.
2. The record is encrypted at rest and marked *pending anonymization*.
3. The admin runs **Anonymize Data**.
4. The doctor sees only the pseudonymized record.
5. Every step is appended to the hash-chained audit log, which the admin can verify and export.

## 3. Screenshots

<div class="grid">
<figure><img src="figures/fig_login.png"><figcaption>Figure 2 — Login page with GDPR privacy notice (consent banner).</figcaption></figure>
<figure><img src="figures/fig_recep_add.png"><figcaption>Figure 3 — Receptionist adds a patient: consent required, write-only edit form.</figcaption></figure>
<figure><img src="figures/fig_anonymization.png"><figcaption>Figure 4 — Admin "Anonymize Data": raw → masked values, and the Fernet ciphertext MySQL actually stores.</figcaption></figure>
<figure><img src="figures/fig_doctor.png"><figcaption>Figure 5 — Doctor view: pseudonyms, masked contacts, generalized diagnoses only.</figcaption></figure>
<figure><img src="figures/fig_audit.png"><figcaption>Figure 6 — Integrity Audit Log (admin only) with successful hash-chain verification.</figcaption></figure>
<figure><img src="figures/fig_gdpr.png"><figcaption>Figure 7 — GDPR retention timer: two records exceed the 365-day policy and are due for purge.</figcaption></figure>
<figure class="wide"><img src="figures/fig_activity.png"><figcaption>Figure 8 — Activity graphs. Events before today are simulated demo data, labelled "SIMULATED" in the log; today's events are real.</figcaption></figure>
</div>
<figure class="footerfig"><img src="figures/fig_footer.png"><figcaption>Figure 9 — Dashboard footer: system uptime and last database synchronization.</figcaption></figure>

## 4. CIA Implementation

### 4.1 Confidentiality

| Requirement | Implementation |
|---|---|
| Replace / encrypt personal data | Name, contact and diagnosis are encrypted with **Fernet** (AES-128-CBC + HMAC-SHA256) before insertion. MySQL stores only ciphertext (`gAAAAA…`, Fig. 4). The encryption can be reversed only with the key, and only the admin can view decrypted data (bonus). |
| Data masking | Name → `ANON_<1000+id>` (patient 21 → `ANON_1021`). Contact → `XXX-XXX-4592`. Diagnosis → a broad category ("Type 2 Diabetes" → "Endocrine / metabolic condition"), so doctors keep clinical context without seeing the exact condition. |
| Role-based access | `rbac.py` maps each role to a set of permissions. `require(user, perm)` runs **inside every service function**, so getting around the UI does not get around the rule. Denials are logged as `access_denied`. |
| Admin / Doctor / Receptionist | **Admin:** raw (decrypted) and anonymized views. **Doctor:** anonymized records only (Fig. 5). **Receptionist:** adds and edits records through a **write-only** form, so existing values are never shown. Their register omits contact and diagnosis entirely. |
| Login page | Passwords are stored as **PBKDF2-HMAC-SHA256** hashes (random 16-byte salt, 200,000 iterations) and compared in constant time. Unknown usernames get the same generic error and response time as wrong passwords, so usernames can't be discovered. Accounts lock for 15 minutes after 5 failed attempts. Sessions expire after 15 minutes idle. |

### 4.2 Integrity

| Requirement | Implementation |
|---|---|
| Activity logs | Logged events: login, failed login, view, raw view, add, update, anonymization, export, purge, erasure and access denial. Each entry records user, role, timestamp and details. Log details hold **IDs only, never personal data**. |
| Preventing unauthorized changes | **(1) Permission checks:** RBAC in the service layer. **(2) Input validation:** regex checks on every field, which also block CSV formula injection (`=HYPERLINK(…)`). **(3) Database constraints:** roles limited to the three values, unique usernames, foreign keys, and `CHECK (consent_given = 1)`. `CHECK (name LIKE 'gAAAAA%')` makes **MySQL reject plaintext personal data**, and the anonymized columns have format checks. **(4) Transactions:** multi-row operations run in one transaction that rolls back if any step fails. |
| Tamper-evident log | Each entry stores `entry_hash = SHA-256(prev_hash ‖ user ‖ role ‖ action ‖ timestamp ‖ details)`, which links it to the previous entry in a hash chain. MySQL **triggers block UPDATE and DELETE** on `logs`, so entries can only be added. **Verify hash chain** recomputes every hash and points to the first altered or missing entry (Fig. 6). |
| Audit log screen (admin only) | Filter by role, action or text. Export as CSV, shown with its SHA-256 checksum, or as a Fernet-encrypted file. Streamlit's built-in table download button is disabled, so every export goes through a logged button. |

### 4.3 Availability

| Requirement | Implementation |
|---|---|
| Responsive dashboard and database | A MySQL **connection pool** of 5 connections is reused across requests. The audit-log columns that queries search on are indexed. |
| Error handling | Failed connections retry with exponential back-off (0.5 s, 1 s, 2 s). Every UI action runs inside a `ui_guard` that turns database outages, permission errors and validation errors into clear messages instead of a crash. If MySQL is down, audit events are written to a **local fallback file**, so none are lost. |
| Backup and export | A **secure CSV backup** keeps personal data encrypted, and the same file can be **restored** (existing IDs are skipped). The admin can also export anonymized or raw data and the audit log as CSV. A `mysqldump` script creates a full SQL backup. |
| Uptime and last sync | The footer shows system uptime, the last successful database round-trip, database status and the time left before session timeout (Fig. 9). The sidebar has a live health indicator and a retry button. |

## 5. GDPR Alignment

| GDPR principle / article | How the system meets it |
|---|---|
| Art. 5(1)(a) Lawfulness, fairness and transparency; Art. 6, 7, 9 | Privacy notice and consent banner at login (Fig. 2). Each patient's explicit consent is recorded with its date and enforced by a database constraint. |
| Art. 5(1)(b) Purpose limitation | The privacy notice and the subject-access export state the purposes: treatment and hospital administration. |
| Art. 5(1)(c) Data minimisation | Each role sees only what it needs. Logs hold IDs, not personal data. Doctors get generalized diagnoses. |
| Art. 5(1)(e) Storage limitation | A configurable retention period (365 days) with a per-record **retention timer**. The admin purges expired records (Fig. 7). |
| Art. 5(1)(f) Integrity and confidentiality; Art. 32 Security of processing | Encryption, pseudonymisation, hashing, RBAC, database constraints and backups. Art. 32 names encryption and pseudonymisation explicitly. |
| Art. 5(2) Accountability; Art. 30 Records of processing | A tamper-evident audit trail of who accessed what data, when, and why. |
| Art. 15 Right of access / Art. 17 Right to erasure | The admin can export everything held on one patient as JSON, and can erase a patient on request. Both actions are logged. |
| Art. 25 Data protection by design and by default | Data is encrypted *before* it reaches the database, and the service layer never returns raw values to non-admin roles. |

**Link to the lecture:**

- Katz's "reasonable expectation of privacy" matches the expectations patients have of a hospital.
- *Carpenter* showed that combined data can reveal too much even when each piece seems harmless. That is why diagnoses are generalized, not just names hidden.
- The talk's "lean data", "stringent laws as baseline" and "automated monitoring" strategies appear here as data minimisation, GDPR-first design, and the audit log with its activity dashboard.

## 6. Limitations and Future Work

- **Pseudonymised, not anonymised:** the admin holds the Fernet key, so the data is still personal data under GDPR Recital 26. True anonymisation would permanently remove the link to the patient.
- **Key management:** the key is a local file (`secret.key`). Production needs a key vault or HSM, plus key rotation (e.g. `MultiFernet`).
- **Transport security:** Streamlit runs over HTTP locally. A deployment needs HTTPS, and TLS on the MySQL connection.
- **Database privileges:** the app connects as `root`. It should use a dedicated MySQL account with only the permissions it needs.
- **Demo passwords:** `admin123` and the others come from the assignment brief. Real users would need a password policy and MFA.

## 7. Conclusion

The system applies the CIA triad end to end:

- **Confidentiality:** hashing, encryption, masking and RBAC.
- **Integrity:** input validation, database constraints and a hash-chained, append-only audit log.
- **Availability:** connection pooling, retries, graceful error handling and backups.

The GDPR features (consent, retention, access and erasure) turn the lecture's principles of
*trust, transparency and choice* into working controls.
