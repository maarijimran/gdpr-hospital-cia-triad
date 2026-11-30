import hashlib
import hmac
import re
import secrets
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

from config import FERNET_KEY_FILE

PBKDF2_ITERATIONS = 200_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, iterations, salt_hex, hash_hex = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations)
        )
        return hmac.compare_digest(digest.hex(), hash_hex)
    except (ValueError, AttributeError):
        return False


DUMMY_HASH = hash_password(secrets.token_hex(8))


_fernet: Fernet | None = None


def create_key_if_missing(path: Path = FERNET_KEY_FILE) -> bool:
    if path.exists():
        return False
    path.write_bytes(Fernet.generate_key())
    return True


def get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        if not FERNET_KEY_FILE.exists():
            raise RuntimeError(
                f"Encryption key not found at {FERNET_KEY_FILE}. Run `python setup_db.py` first."
            )
        _fernet = Fernet(FERNET_KEY_FILE.read_bytes().strip())
    return _fernet


def encrypt(plaintext: str) -> str:
    return get_fernet().encrypt(plaintext.encode()).decode()


def decrypt(token: str) -> str:
    try:
        return get_fernet().decrypt(token.encode()).decode()
    except (InvalidToken, AttributeError, ValueError):
        return "[DECRYPTION FAILED]"


def encrypt_bytes(data: bytes) -> bytes:
    return get_fernet().encrypt(data)


def anonymize_name(patient_id: int) -> str:
    return f"ANON_{1000 + int(patient_id)}"


def mask_contact(contact: str) -> str:
    digits = re.sub(r"\D", "", contact or "")
    return f"XXX-XXX-{digits[-4:]}" if len(digits) >= 4 else "XXX-XXX-XXXX"


DIAGNOSIS_CATEGORIES: dict[str, list[str]] = {
    "Oncology": ["cancer", "tumor", "tumour", "carcinoma", "leukemia", "lymphoma"],
    "Cardiovascular condition": ["hypertension", "heart", "cardiac", "arrhythmia", "angina", "stroke"],
    "Endocrine / metabolic condition": ["diabetes", "thyroid", "obesity", "cholesterol"],
    "Respiratory condition": ["asthma", "pneumonia", "bronch", "copd", "tuberculosis", "covid", "influenza", "flu"],
    "Infectious disease": ["dengue", "malaria", "typhoid", "hepatitis", "infection"],
    "Musculoskeletal condition": ["fracture", "arthritis", "sprain", "back pain", "osteo"],
    "Gastrointestinal condition": ["gastr", "ulcer", "appendic", "ibs", "liver"],
    "Neurological condition": ["migraine", "epilep", "seizure", "parkinson", "alzheimer"],
    "Mental health condition": ["depress", "anxiety", "bipolar", "schizo", "ptsd"],
    "Renal / urinary condition": ["kidney", "renal", "uti", "urinary"],
}


def generalize_diagnosis(diagnosis: str) -> str:
    text = (diagnosis or "").lower()
    for category, keywords in DIAGNOSIS_CATEGORIES.items():
        if any(k in text for k in keywords):
            return category
    return "General medical condition"


NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,99}$")
CONTACT_RE = re.compile(r"^\+?[0-9][0-9 -]{6,19}$")
DIAGNOSIS_RE = re.compile(r"^[A-Za-z0-9(][A-Za-z0-9 ,.()/'-]{1,199}$")


class ValidationError(ValueError):
    pass


def validate_patient_fields(name=None, contact=None, diagnosis=None, require_all=True) -> None:
    errors = []
    if name is not None or require_all:
        if not name or not NAME_RE.match(name.strip()):
            errors.append("Name must be 2-100 letters (spaces, . ' - allowed).")
    if contact is not None or require_all:
        digits = re.sub(r"\D", "", contact or "")
        if not contact or not CONTACT_RE.match(contact.strip()) or len(digits) < 7:
            errors.append("Contact must be a phone number with at least 7 digits (e.g. 0300-123-4592).")
    if diagnosis is not None or require_all:
        if not diagnosis or not DIAGNOSIS_RE.match(diagnosis.strip()):
            errors.append("Diagnosis must be 2-200 characters (letters, numbers, basic punctuation).")
    if errors:
        raise ValidationError(" ".join(errors))
