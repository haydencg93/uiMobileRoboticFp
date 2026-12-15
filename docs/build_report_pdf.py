"""Build REPORT.pdf from REPORT.md.

Each level-two heading (##) starts a new page. Tables are drawn as real
tables. The page is printed by headless Chrome or Edge, so the PDF keeps
the CSS layout.

Usage:
    python docs/build_report_pdf.py
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "REPORT.md"
TARGET = ROOT / "REPORT.pdf"

BROWSERS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

CSS = """
@page { size: Letter; margin: 0.9in 0.95in 0.9in 0.95in; }
html { -webkit-print-color-adjust: exact; }
body {
  font-family: Cambria, Georgia, "Times New Roman", serif;
  font-size: 11pt; line-height: 1.4; color: #111; margin: 0;
}
.titlepage { text-align: center; margin-top: 3.2in; }
.titlepage h1 { font-size: 25pt; line-height: 1.25; margin: 0 auto 1.2em; max-width: 90%; }
.titlepage p { margin: 6pt 0; font-size: 12pt; }
.titlepage hr { display: none; }
h2 {
  break-before: page;
  font-size: 16pt; margin: 0 0 0.6em; padding-bottom: 4pt;
  border-bottom: 0.75pt solid #999;
  break-after: avoid;
}
h3 { font-size: 12.5pt; margin: 1.2em 0 0.4em; break-after: avoid; }
p, li { orphans: 3; widows: 3; }
ul, ol { margin: 0.4em 0 0.8em; padding-left: 1.4em; }
li { margin: 0.2em 0; }
table {
  border-collapse: collapse; width: 100%; margin: 0.6em 0 1em;
  font-size: 9.5pt; line-height: 1.3; break-inside: auto;
}
th, td { border: 0.75pt solid #777; padding: 4pt 6pt; vertical-align: top; text-align: left; }
th { background: #ececec; font-weight: bold; }
tr { break-inside: avoid; }
.tbl > p:first-child { break-after: avoid; }
.tbl.keep { break-inside: avoid; }
.tbl.split { break-inside: auto; }
pre {
  font-family: Consolas, "Courier New", monospace; font-size: 8.8pt;
  background: #f5f5f5; border: 0.5pt solid #ccc; padding: 8pt 10pt;
  white-space: pre-wrap; break-inside: avoid; margin: 0.6em 0 1em;
}
code { font-family: Consolas, "Courier New", monospace; font-size: 9.5pt; }
hr { border: 0; border-top: 0.5pt solid #bbb; margin: 1.2em 0; }
strong { font-weight: bold; }
img { display: block; margin: 0.4em auto 1em; max-width: 100%; max-height: 7.3in; }
.fig { break-inside: avoid; }
.fig > p:first-child { break-after: avoid; }
"""

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voice-Controlled TurtleBot3: The Complete System</title>
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>
"""


def find_browser() -> Path:
    for path in BROWSERS:
        if path.exists():
            return path
    raise SystemExit("No Chrome or Edge found. Install Chrome, or set the path in BROWSERS.")


def build_html() -> str:
    text = SOURCE.read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    # Keep the title block apart so it can be centered on its own page.
    split = body.find("<hr />")
    if split != -1:
        body = '<div class="titlepage">' + body[:split] + "</div>" + body[split + len("<hr />") :]
    body = keep_captions_with_tables(body)
    body = keep_captions_with_figures(body)
    return HTML.format(css=CSS, body=body)


def keep_captions_with_figures(body: str) -> str:
    """Wrap each figure caption and its image so they stay on one page."""

    pattern = re.compile(r"<p>(<strong>Figure \d+\.</strong>.*?)</p>\s*(<p><img[^>]*></p>)", re.S)

    def wrap(match: re.Match) -> str:
        caption, image = match.group(1), match.group(2)
        return f'<div class="fig"><p>{caption}</p>{image}</div>'

    return pattern.sub(wrap, body)


def copy_images(html: str, tmp: Path) -> str:
    """Copy local images next to the HTML file, so the browser can load them."""

    for src in set(re.findall(r'<img[^>]+src="([^"]+)"', html)):
        if re.match(r"^[a-z]+:", src):
            continue
        source = ROOT / src
        if not source.exists():
            raise SystemExit(f"Missing image {source}")
        (tmp / Path(src).name).write_bytes(source.read_bytes())
        html = html.replace(f'"{src}"', f'"{Path(src).name}"')
    return html


def keep_captions_with_tables(body: str) -> str:
    """Wrap each table caption and its table so they stay on one page."""

    pattern = re.compile(r"<p>(<strong>Table \d+\.</strong>.*?)</p>\s*(<table>.*?</table>)", re.S)

    def wrap(match: re.Match) -> str:
        caption, table = match.group(1), match.group(2)
        rows = table.count("<tr>")
        cls = "keep" if rows <= 9 else "split"
        return f'<div class="tbl {cls}"><p>{caption}</p>{table}</div>'

    return pattern.sub(wrap, body)


def main() -> int:
    if not SOURCE.exists():
        raise SystemExit(f"Missing {SOURCE}")
    html = build_html()
    with tempfile.TemporaryDirectory() as tmp:
        html_path = Path(tmp) / "report.html"
        html_path.write_text(copy_images(html, Path(tmp)), encoding="utf-8")
        cmd = [
            str(find_browser()),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--user-data-dir={Path(tmp) / 'profile'}",
            f"--print-to-pdf={TARGET}",
            html_path.as_uri(),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if result.returncode != 0:
            sys.stderr.write(result.stdout)
            sys.stderr.write(result.stderr)
            return result.returncode
    if not TARGET.exists() or TARGET.stat().st_size == 0:
        print("PDF was not written.", file=sys.stderr)
        return 1
    print(f"Wrote {TARGET} ({TARGET.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
