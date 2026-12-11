#!/usr/bin/env python3
"""Render an HTML file to a single-page A4 PDF via headless Chrome.

Auto-shrinks the root font size (a placeholder in the HTML's <style>) in
0.5px steps until the rendered PDF is verifiably exactly one page. Fails
loudly instead of guessing if it still doesn't fit at the minimum readable
size -- the content needs trimming, not smaller fonts.

Usage:
    render_one_page_pdf.py <input.html> <output.pdf>

The input HTML must contain this exact line inside its <style> block,
which the script rewrites on each attempt:

    html { font-size: 16px; } /* ROOT_FONT_SIZE */
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

FONT_SIZE_RE = re.compile(
    r"(html\s*\{\s*font-size:\s*)([\d.]+)(px;\s*\}\s*/\*\s*ROOT_FONT_SIZE\s*\*/)"
)

START_SIZE = 16.0
MIN_SIZE = 9.0
STEP = 0.5


def find_chrome():
    for candidate in CHROME_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError(
        "No Chrome/Chromium binary found. Install Google Chrome, "
        "or expose 'google-chrome'/'chromium' on PATH."
    )


def set_font_size(html_text, size):
    new_text, n = FONT_SIZE_RE.subn(rf"\g<1>{size}\g<3>", html_text)
    if n == 0:
        raise RuntimeError(
            "ROOT_FONT_SIZE marker not found. The template's <style> block "
            "must contain exactly: html { font-size: 16px; } /* ROOT_FONT_SIZE */"
        )
    return new_text


def render_pdf(chrome, html_path, pdf_path):
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            "--print-to-pdf-no-header",
            f"file://{html_path}",
        ],
        check=True,
        capture_output=True,
    )


def count_pages(pdf_path):
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        out = subprocess.run(
            [pdfinfo, str(pdf_path)], capture_output=True, text=True, check=True
        ).stdout
        m = re.search(r"Pages:\s*(\d+)", out)
        if m:
            return int(m.group(1))
    # Fallback: count page objects directly in the raw PDF bytes.
    data = Path(pdf_path).read_bytes()
    return len(re.findall(rb"/Type\s*/Page(?!s)", data))


def main():
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        sys.exit(1)

    html_path = Path(sys.argv[1]).resolve()
    pdf_path = Path(sys.argv[2]).resolve()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    chrome = find_chrome()
    original = html_path.read_text(encoding="utf-8")

    size = START_SIZE
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_html = Path(tmp_dir) / "render.html"
        while size >= MIN_SIZE:
            tmp_html.write_text(set_font_size(original, size), encoding="utf-8")
            render_pdf(chrome, tmp_html, pdf_path)
            pages = count_pages(pdf_path)
            if pages == 1:
                print(f"OK: 1 page at font-size {size}px -> {pdf_path}")
                return
            print(f"font-size {size}px -> {pages} pages, shrinking...")
            size = round(size - STEP, 2)

    print(
        f"FAILED: still more than one page at the minimum font size ({MIN_SIZE}px). "
        "Trim the HTML content (drop a section, shorten a table) instead of "
        "shrinking further, then re-run.",
        file=sys.stderr,
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
