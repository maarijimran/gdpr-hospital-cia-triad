import audit

PERMISSIONS: dict[str, set[str]] = {
    "admin": {
        "view_raw", "view_anonymized", "view_basic",
        "add_patient", "edit_patient", "anonymize",
        "view_logs", "verify_logs", "export_logs", "view_activity",
        "export_raw", "export_anonymized", "backup", "restore",
        "purge", "erase_patient", "subject_access",
    },
    "doctor": {"view_anonymized", "export_anonymized"},
    "receptionist": {"view_basic", "add_patient", "edit_patient"},
}

PERMISSION_LABELS = {
    "view_raw": "View raw (decrypted) patient data",
    "view_anonymized": "View anonymized patient data",
    "view_basic": "View non-sensitive patient list",
    "add_patient": "Add patient records",
    "edit_patient": "Edit patient records",
    "anonymize": "Run data anonymization",
    "view_logs": "View integrity audit log",
    "verify_logs": "Verify audit-log hash chain",
    "export_logs": "Export audit log",
    "view_activity": "View activity graphs",
    "export_raw": "Export raw data",
    "export_anonymized": "Export anonymized data",
    "backup": "Create secure backups",
    "restore": "Restore from backup",
    "purge": "Purge expired records (retention)",
    "erase_patient": "Erase patient (right to be forgotten)",
    "subject_access": "Subject access request export",
}


class PermissionDenied(Exception):
    pass


def has_perm(role: str, perm: str) -> bool:
    return perm in PERMISSIONS.get(role, set())


def require(user: dict, perm: str) -> None:
    if not user or not has_perm(user.get("role"), perm):
        audit.log_action(user.get("user_id") if user else None,
                         user.get("role") if user else None,
                         "access_denied", f"permission={perm}")
        raise PermissionDenied(f"Your role is not allowed to: {PERMISSION_LABELS.get(perm, perm)}.")
