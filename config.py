import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
}
DB_NAME = os.getenv("DB_NAME", "hospital_db")

FERNET_KEY_FILE = BASE_DIR / os.getenv("FERNET_KEY_FILE", "secret.key")

SESSION_TIMEOUT_MIN = int(os.getenv("SESSION_TIMEOUT_MIN", "15"))
MAX_FAILED_LOGINS = int(os.getenv("MAX_FAILED_LOGINS", "5"))
LOCKOUT_MIN = int(os.getenv("LOCKOUT_MIN", "15"))

RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "365"))

BACKUP_DIR = BASE_DIR / "backups"
FALLBACK_LOG_FILE = BASE_DIR / "logs" / "audit_fallback.log"
MYSQLDUMP_PATH = os.getenv(
    "MYSQLDUMP_PATH", r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe"
)
