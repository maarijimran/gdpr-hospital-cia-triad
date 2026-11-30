CREATE TABLE IF NOT EXISTS users (
    user_id        INT AUTO_INCREMENT PRIMARY KEY,
    username       VARCHAR(50)  NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    role           ENUM('admin', 'doctor', 'receptionist') NOT NULL,
    is_active      TINYINT(1)   NOT NULL DEFAULT 1,
    created_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_username_len CHECK (CHAR_LENGTH(username) >= 3),
    CONSTRAINT chk_password_is_hashed CHECK (password_hash LIKE 'pbkdf2_sha256$%')
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS patients (
    patient_id            INT AUTO_INCREMENT PRIMARY KEY,
    name                  TEXT        NOT NULL,
    contact               TEXT        NOT NULL,
    diagnosis             TEXT        NOT NULL,
    anonymized_name       VARCHAR(20) NULL,
    anonymized_contact    VARCHAR(20) NULL,
    anonymized_diagnosis  VARCHAR(60) NULL,
    consent_given         TINYINT(1)  NOT NULL,
    consent_date          DATETIME    NOT NULL,
    date_added            DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_modified         DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by            INT NULL,
    modified_by           INT NULL,
    CONSTRAINT fk_patient_created_by  FOREIGN KEY (created_by)  REFERENCES users(user_id) ON DELETE SET NULL,
    CONSTRAINT fk_patient_modified_by FOREIGN KEY (modified_by) REFERENCES users(user_id) ON DELETE SET NULL,
    CONSTRAINT chk_consent_given      CHECK (consent_given = 1),
    CONSTRAINT chk_name_encrypted      CHECK (name      LIKE 'gAAAAA%'),
    CONSTRAINT chk_contact_encrypted   CHECK (contact   LIKE 'gAAAAA%'),
    CONSTRAINT chk_diagnosis_encrypted CHECK (diagnosis LIKE 'gAAAAA%'),
    CONSTRAINT chk_anon_name_format    CHECK (anonymized_name IS NULL OR anonymized_name REGEXP '^ANON_[0-9]+$'),
    CONSTRAINT chk_anon_contact_format CHECK (anonymized_contact IS NULL OR anonymized_contact REGEXP '^XXX-XXX-[0-9X]{4}$')
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS logs (
    log_id      BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT          NULL,
    role        VARCHAR(20)  NULL,
    action      VARCHAR(40)  NOT NULL,
    timestamp   DATETIME     NOT NULL,
    details     VARCHAR(500) NULL,
    prev_hash   CHAR(64)     NOT NULL,
    entry_hash  CHAR(64)     NOT NULL UNIQUE,
    CONSTRAINT fk_log_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE RESTRICT,
    INDEX idx_logs_timestamp (timestamp),
    INDEX idx_logs_user_action (user_id, action, timestamp)
) ENGINE=InnoDB;

DROP TRIGGER IF EXISTS trg_logs_no_update;
CREATE TRIGGER trg_logs_no_update BEFORE UPDATE ON logs FOR EACH ROW SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Audit log is append-only: UPDATE is not allowed';
DROP TRIGGER IF EXISTS trg_logs_no_delete;
CREATE TRIGGER trg_logs_no_delete BEFORE DELETE ON logs FOR EACH ROW SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Audit log is append-only: DELETE is not allowed';
