from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent / "cia_architecture.png"

fig, ax = plt.subplots(figsize=(12, 9), dpi=200)
ax.set_xlim(0, 120)
ax.set_ylim(0, 90)
ax.axis("off")

INK = "#1f2933"


def box(x, y, w, h, fc, ec, title, lines, title_size=11.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                fc=fc, ec=ec, lw=1.6))
    ax.text(x + 1.5, y + h - 2.2, title, fontsize=title_size, fontweight="bold", color=ec, va="top")
    for i, line in enumerate(lines):
        ax.text(x + 1.5, y + h - 6.2 - i * 3.3, line, fontsize=9, color=INK, va="top")


def arrow(x1, y1, x2, y2, label=""):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color="#52606d"))
    if label:
        ax.text((x1 + x2) / 2 + 0.8, (y1 + y2) / 2, label, fontsize=8, color="#52606d", va="center")


ax.text(60, 88.5, "GDPR-Compliant Mini Hospital Management System — CIA Layers",
        ha="center", fontsize=14, fontweight="bold", color=INK)

for i, (name, perm) in enumerate([("Admin", "raw + anonymized, audit, GDPR tools"),
                                  ("Doctor", "anonymized data only (read)"),
                                  ("Receptionist", "add / edit, no sensitive view")]):
    box(4 + i * 38, 74, 34, 10, "#f5f7fa", "#3e4c59", name, [perm])

arrow(60, 74, 60, 69.5, "HTTPS (prod) / login + consent banner")

box(4, 59, 110, 10, "#eef2ff", "#3949ab", "Streamlit Dashboard (app.py)",
    ["Login page • role-specific tabs • session timeout • ui_guard error handling • uptime / last-sync footer"])

arrow(60, 59, 60, 55.5, "service calls (services.py) — every call checks RBAC and writes the audit log")

box(4, 19, 35, 36, "#e8f5e9", "#2e7d32", "C — Confidentiality",
    ["• PBKDF2-SHA256 salted passwords", "• RBAC (rbac.py) enforced in", "   service layer, denials logged",
     "• Fernet encryption at rest", "   (name, contact, diagnosis)", "• Masking: ANON_1021, XXX-XXX-4592",
     "• Diagnosis generalization", "• Lockout after 5 failed logins"])
box(41.5, 19, 35, 36, "#fff8e1", "#b26a00", "I — Integrity",
    ["• Input validation (regex)", "• DB constraints: CHECK, ENUM,", "   UNIQUE, FK, NOT NULL",
     "• CHECK rejects plaintext PII", "• SHA-256 hash-chained audit log", "• Triggers: logs append-only",
     "• Verify-chain tamper detection", "• Atomic transactions / rollback"])
box(79, 19, 35, 36, "#e3f2fd", "#1565c0", "A — Availability",
    ["• Connection pool (5) + retry", "   with exponential back-off", "• try/except on every operation",
     "• Fallback audit file if DB down", "• CSV secure backup + restore", "• mysqldump SQL backup",
     "• DB health indicator", "• Uptime & last-sync footer"])

for x in (21.5, 59, 96.5):
    arrow(x, 19, x, 15.5)

box(4, 2, 110, 13, "#fce4ec", "#ad1457", "MySQL 8 — hospital_db",
    ["users: hashed passwords, ENUM role   •   patients: Fernet ciphertext + anonymized_* + consent + retention",
     "logs: prev_hash / entry_hash chain; UPDATE and DELETE blocked by triggers"])

fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print(f"Saved {OUT}")
