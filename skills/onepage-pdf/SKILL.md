---
name: onepage-pdf
description: >
  Converts a Markdown/text document into a print-ready, single-page A4 PDF
  by rendering styled HTML through headless Chrome, then automatically
  shrinking the font size until the output verifiably fits on exactly one
  page. Use when the user asks to export or print a document as "一页
  PDF"、"单页 PDF"、"一页A4"、"打印版 PDF"、"one-page PDF", or "single-page
  PDF", or otherwise wants a Markdown/text file compressed onto one A4
  printout.
---

# One-Page A4 PDF

Turn a source document into a single-page, print-ready A4 PDF. The hard
part is never the styling -- it's guaranteeing the content actually fits on
one page. This skill's script handles that guarantee; do not hand-tune font
sizes yourself.

## Workflow

1. Read the source document and condense it into semantic HTML: `<h1>` for
   the title, `<h2>`/`<h3>` for sections, `<ol>`/`<ul>` for steps, `<pre>`
   for verbatim templates/code blocks, `<table>` for tabular data, a
   `<div class="callout">` for notes/quotes, and `<div class="block"><span
   class="tag">label</span>text</div>` for tagged step lines. Trim to what
   actually needs to be on the printout -- don't paste the whole source
   file if it has explanatory asides that don't belong on a wall-printed
   sheet.
2. Copy `assets/template.html` and replace `{{TITLE}}` and `{{BODY}}` with
   the title and the HTML body from step 1. Leave the `<style>` block as-is
   -- it already uses `rem`/`em` units and a `ROOT_FONT_SIZE` placeholder so
   the render script can shrink everything proportionally.
3. Run:
   ```
   python3 scripts/render_one_page_pdf.py <filled-html-path> <output-pdf-path>
   ```
   It renders through headless Chrome, checks the page count, and retries
   at 0.5px smaller root font size until the PDF is exactly one A4 page
   (floor: 9px). It prints which font size it settled on.
4. If the script exits with a "FAILED" error at the floor size, the content
   doesn't fit even at minimum readable size -- go back to step 1 and cut
   content (drop a section, shorten a table, move detail to a separate
   doc). Don't loosen `MIN_SIZE` in the script instead.
5. Report the final PDF path to the user.

## Notes

- Chrome must be at `/Applications/Google Chrome.app` (macOS) or available
  as `google-chrome`/`chromium` on PATH.
- Page count is verified with `pdfinfo` when available, otherwise by
  counting `/Type /Page` objects in the raw PDF bytes.
- `@page` margins in `assets/template.html` (16mm/18mm) are fixed
  print-paper margins, not content sizing -- never shrink those; only
  font-size/line-height should shrink to fit content.
