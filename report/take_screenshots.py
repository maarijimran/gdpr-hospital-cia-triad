import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
OUT = Path(__file__).resolve().parent.parent / "screenshots"
W, H = 1440, 900


def wait_for_server(timeout=60):
    end = time.time() + timeout
    while time.time() < end:
        try:
            urllib.request.urlopen(URL + "/_stcore/health", timeout=2)
            return
        except Exception:
            time.sleep(1)
    raise SystemExit(f"Streamlit is not reachable at {URL}")


def settle(page, ms=1500):
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(ms)


def shot(page, name, full=True):
    page.mouse.move(W - 5, H - 5)
    settle(page)
    if full:
        height = page.evaluate(
            "() => { const m = document.querySelector('[data-testid=\"stMain\"]');"
            " return m ? m.scrollHeight : document.body.scrollHeight; }")
        page.set_viewport_size({"width": W, "height": max(H, min(int(height) + 10, 4200))})
        page.wait_for_timeout(1200)
    page.screenshot(path=str(OUT / f"{name}.png"))
    page.set_viewport_size({"width": W, "height": H})
    print("saved", name)


def open_login(page):
    page.goto(URL)
    page.get_by_text("I have read the privacy notice").wait_for(timeout=30000)
    settle(page)


def login(page, username, password):
    open_login(page)
    page.get_by_text("I have read the privacy notice").click()
    page.get_by_label("Username", exact=True).fill(username)
    page.get_by_label("Password", exact=True).fill(password)
    page.get_by_role("button", name="Log in").click()
    page.get_by_text("Signed in as").wait_for(timeout=30000)
    settle(page)


def logout(page):
    page.get_by_role("button", name="Log out").click()
    page.get_by_text("I have read the privacy notice").wait_for(timeout=30000)


def tab(page, name):
    page.get_by_role("tab", name=name, exact=True).click()
    settle(page, 1200)


def main():
    OUT.mkdir(exist_ok=True)
    wait_for_server()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1.25)

        open_login(page)
        page.get_by_text("I have read the privacy notice").click()
        shot(page, "01_login_consent_banner")

        page.get_by_label("Username", exact=True).fill("admin")
        page.get_by_label("Password", exact=True).fill("wrong-password")
        page.get_by_role("button", name="Log in").click()
        page.get_by_text("Invalid username or password").wait_for(timeout=30000)
        shot(page, "02_failed_login")

        login(page, "Alice_recep", "rec123")
        shot(page, "03_receptionist_register")
        tab(page, "Add / Edit")
        page.get_by_label("Full name", exact=True).fill("Hira Saeed")
        page.get_by_label("Contact number", exact=True).fill("0333-555-8812")
        page.get_by_label("Diagnosis", exact=True).fill("Bronchial asthma")
        page.get_by_text("Patient has given explicit consent").click()
        page.get_by_role("button", name="Save record").click()
        page.get_by_text("saved. Data encrypted at rest").wait_for(timeout=30000)
        shot(page, "04_receptionist_add_patient")
        logout(page)

        login(page, "Dr. Bob", "doc123")
        shot(page, "05_doctor_before_anonymization")
        logout(page)

        login(page, "admin", "admin123")
        page.get_by_text("Raw view (decrypted)").click()
        page.get_by_text("You are viewing decrypted personal data").wait_for(timeout=30000)
        shot(page, "06_admin_raw_decrypted_view")

        tab(page, "Anonymize")
        shot(page, "07_admin_before_anonymization")
        page.get_by_role("button", name="Anonymize Data").click()
        page.get_by_text("record(s) anonymized in the last run").wait_for(timeout=30000)
        tab(page, "Anonymize")
        shot(page, "08_admin_anonymization_result")

        tab(page, "Integrity Audit Log")
        page.get_by_role("button", name="Verify hash chain").click()
        page.get_by_text("Audit log intact").wait_for(timeout=30000)
        shot(page, "09_integrity_audit_log")

        tab(page, "Activity")
        page.wait_for_timeout(2500)
        shot(page, "10_activity_graphs")

        tab(page, "GDPR")
        shot(page, "11_gdpr_retention_timer")

        tab(page, "Backup")
        shot(page, "12_backup_export_restore")

        settle(page)
        page.get_by_text("System uptime").first.screenshot(path=str(OUT / "13_footer_uptime_sync.png"))
        print("saved 13_footer_uptime_sync")
        logout(page)

        login(page, "Dr. Bob", "doc123")
        shot(page, "14_doctor_anonymized_view")
        logout(page)

        browser.close()


if __name__ == "__main__":
    main()
