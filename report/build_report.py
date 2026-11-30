from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
SRC = HERE / "Assignment4_Report.md"
PDF = HERE / "Assignment4_Report.pdf"
TMP = HERE / "_report_build.html"

CSS = """
@page { size: A4; margin: 13mm 14mm 15mm 14mm; }
body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 9.6pt; line-height: 1.38; color: #1f2933; }
.titleblock { border-bottom: 2.5px solid #3949ab; padding-bottom: 6px; margin-bottom: 8px; }
.course { color: #3949ab; font-weight: 600; font-size: 9.5pt; letter-spacing: .2px; }
h1 { font-size: 17pt; margin: 3px 0 5px; line-height: 1.2; }
table.meta { border: none; margin: 0; width: 100%; }
table.meta td, table.meta td:first-child { border: none; padding: 0; font-size: 10pt; background: none; width: auto; font-weight: normal; }
h2 { font-size: 12.5pt; color: #3949ab; margin: 12px 0 4px; border-bottom: 1px solid #d9dee8; padding-bottom: 2px; }
h3 { font-size: 10.5pt; margin: 8px 0 3px; }
p { margin: 3px 0 5px; }
ul { margin: 2px 0 5px; padding-left: 18px; }
li { margin: 1px 0; }
code { font-family: Consolas, monospace; font-size: 8.6pt; background: #f1f3f7; padding: 0 2px; border-radius: 2px; }
table { border-collapse: collapse; width: 100%; margin: 4px 0 7px; font-size: 8.6pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { background: #e8ebf5; text-align: left; padding: 3px 5px; border: 1px solid #c9cfdd; }
td { padding: 3px 5px; border: 1px solid #d9dee8; vertical-align: top; }
td:first-child { font-weight: 600; width: 24%; }
figure { margin: 0; page-break-inside: avoid; }
figure img { width: 100%; border: 1px solid #c9cfdd; border-radius: 3px; display: block; }
figcaption { font-size: 8pt; color: #52606d; margin: 2px 0 6px; }
figure.diagram img { width: 80%; margin: 2px auto 0; border: none; }
figure.diagram figcaption { text-align: center; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 10px; align-items: start; }
.grid figure.wide { grid-column: 1 / span 2; width: 72%; justify-self: center; }
figure.footerfig img { border: none; }
"""

FOOTER = ("<div style='font-size:7.5pt;color:#7b8794;width:100%;padding:0 14mm;display:flex;"
          "justify-content:space-between;font-family:Segoe UI,Arial'>"
          "<span>Muhammad Maarij · 23K-0527 · CS-3002 Assignment 4</span>"
          "<span>Page <span class='pageNumber'></span> of <span class='totalPages'></span></span></div>")


def main():
    body = markdown.markdown(SRC.read_text(encoding="utf-8"), extensions=["tables", "fenced_code"])
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
    TMP.write_text(html, encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="msedge")
            page = browser.new_page()
            page.goto(TMP.as_uri(), wait_until="load")
            page.pdf(path=str(PDF), format="A4", print_background=True, display_header_footer=True,
                     header_template="<span></span>", footer_template=FOOTER,
                     margin={"top": "13mm", "bottom": "15mm", "left": "14mm", "right": "14mm"})
            browser.close()
    finally:
        TMP.unlink(missing_ok=True)
    print(f"Saved {PDF} ({len(PdfReader(PDF).pages)} pages)")


if __name__ == "__main__":
    main()
