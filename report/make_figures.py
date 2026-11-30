from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "screenshots"
OUT = Path(__file__).resolve().parent / "figures"

CROPS = {
    "fig_login": ("01_login_consent_banner.png", (90, 280, 945, 1040)),
    "fig_recep_add": ("04_receptionist_add_patient.png", (465, 370, 1710, 1050)),
    "fig_anonymization": ("08_admin_anonymization_result.png", (465, 790, 1705, 1730)),
    "fig_doctor": ("14_doctor_anonymized_view.png", (465, 380, 1710, 1010)),
    "fig_audit": ("09_integrity_audit_log.png", (465, 442, 1710, 1340)),
    "fig_activity": ("10_activity_graphs.png", (465, 440, 1710, 1560)),
    "fig_gdpr": ("11_gdpr_retention_timer.png", (465, 430, 1710, 1190)),
    "fig_footer": ("13_footer_uptime_sync.png", None),
}


def main():
    OUT.mkdir(exist_ok=True)
    for name, (src, box) in CROPS.items():
        img = Image.open(SRC / src)
        if box:
            img = img.crop(box)
        img.save(OUT / f"{name}.png")
        print("saved", name, img.size)


if __name__ == "__main__":
    main()
