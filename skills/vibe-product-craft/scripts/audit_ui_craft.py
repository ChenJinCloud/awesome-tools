#!/usr/bin/env python3
"""
Deterministic UI/UX & Anti-AI-Smell Static Auditor for vibe-product-craft.
Scans HTML, CSS, JSX, TSX, Vue, or Svelte files for common visual, geometric,
typographic, and UX-writing defects before presenting UI to the user.

Usage:
  PYTHONDONTWRITEBYTECODE=1 python3 audit_ui_craft.py <file-or-directory> [--json]
"""

from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

UI_EXTENSIONS = {".html", ".htm", ".css", ".scss", ".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".local-state", ".local-backups", "coverage", "__pycache__"}

TAILWIND_PURPLE_RE = re.compile(r"#(?:6366f1|8b5cf6|7c3aed|a855f7|6c57cb|9f84ff)\b", re.I)
MUDDY_SEPIA_RE = re.compile(r"#(?:fbf9f5|f5efe4|f4f1ea|faf6ee)\b", re.I)
FONT_SIZE_PX_RE = re.compile(r"font-size\s*:\s*(\d+(?:\.\d+)?)px\b", re.I)
CSS_BLOCK_RE = re.compile(r"([^{}]+)\{([^{}]*)\}", re.S)

FAKE_TELEMETRY_PATTERNS = [
    (re.compile(r"(?:●|•|\bstatus-dot\b).{0,24}(?:本地已同步|已连接|已就绪|SYSTEM\s+READY|LIVE\b|ACTIVE\b|Synced\b)", re.I),
     "Fake telemetry status indicator (only display errors, disconnections, or active jobs)"),
]

COPY_SMELL_PATTERNS = [
    (re.compile(r">\s*(?:收起|折叠|展开全部|Collapse|Fold)\s*<", re.I),
     "Literal '收起/折叠/Collapse' text button (replace with behavior-driven retreat or subtle icon)"),
    (re.compile(r"(?:只标问题不代写|仅标问题类型|音轨已备好|All files processed locally|processed locally in your browser)", re.I),
     "Prompt/architecture context leakage exposed in user-facing copy"),
    (re.compile(r"(?:\b(?:Supercharge|Unleash|Elevate your|command center)\b|全方位赋能|智能赋能|释放无限潜能|重塑工作流|丝滑体验)", re.I),
     "Hollow hype filler copy in a tool interface (replace with direct verb-object task copy or factual metrics)"),
    (re.compile(r"(?:悬停日期查看|点击此处以|点击下方按钮以|Hover over any date to)", re.I),
     "Instructional / button-echoing microcopy (show latest real data record or direct button verb instead)"),
    (re.compile(r"<button\b[^>]*>[^<]{0,24}[\U0001F300-\U0001FAFF\u2728\u26A1]", re.I),
     "Emoji glyph inside `<button>` control (use single-weight monochrome SVG icon or plain text)"),
]


def iter_ui_files(target: Path):
    if target.is_file():
        yield target
        return
    for path in sorted(target.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in UI_EXTENSIONS:
            yield path


def line_of_offset(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def scan_css_geometry(rel: str, text: str, findings: list[dict], font_sizes: set[str]):
    for m in FONT_SIZE_PX_RE.finditer(text):
        font_sizes.add(m.group(1))

    for m in TAILWIND_PURPLE_RE.finditer(text):
        findings.append({
            "severity": "WARN",
            "gate": "Gate1-ColorPurity",
            "file": rel,
            "line": line_of_offset(text, m.start()),
            "detail": f"Default AI/Tailwind purple hue `{m.group(0)}` detected; confirm intentional brand accent.",
        })

    for m in MUDDY_SEPIA_RE.finditer(text):
        findings.append({
            "severity": "WARN",
            "gate": "Gate1-ColorPurity",
            "file": rel,
            "line": line_of_offset(text, m.start()),
            "detail": f"Warm cream/sepia background `{m.group(0)}` detected; prefer pure neutral gray ramp unless requested.",
        })

    for block in CSS_BLOCK_RE.finditer(text):
        selector = " ".join(block.group(1).strip().split())
        body = block.group(2)
        if not selector or selector.startswith("@") or "from" == selector or "to" == selector:
            continue
        line_no = line_of_offset(text, block.start())

        # 1. Rounded-corner + single-side border-left / inset horizontal shadow hook defect
        has_radius = bool(re.search(r"border-radius\s*:\s*(?!0\b)[^;]+", body))
        if has_radius:
            radius_val = re.search(r"border-radius\s*:\s*([^;]+)", body)
            square_left = radius_val and re.match(r"^\s*0(?:px)?\s+\d", radius_val.group(1))
            has_single_border = bool(re.search(r"border-(?:left|right)\s*:\s*(?!0\b|none\b)[^;]+", body))
            has_inset_x = bool(re.search(r"box-shadow\s*:[^;]*inset\s+[1-9]\d*(?:\.\d+)?px\s+0", body))
            if (has_single_border or has_inset_x) and not square_left:
                findings.append({
                    "severity": "ERROR",
                    "gate": "Gate3-PixelGeometry",
                    "file": rel,
                    "line": line_no,
                    "detail": f"`{selector}` combines `border-radius` with single-side border/inset shadow (creates curved bracket hooks). Use a straight `::before` pill or `border-radius: 0 6px 6px 0`.",
                })

        # 2. Hover scale() clipping warning
        if ":hover" in selector and re.search(r"transform\s*:[^;]*scale\(", body):
            findings.append({
                "severity": "WARN",
                "gate": "Gate3-PixelGeometry",
                "file": rel,
                "line": line_no,
                "detail": f"`{selector}` uses `scale()` on hover; verify parent does not clip edge cells or overlap neighbors.",
            })

        # 3. Primary `.btn` missing nowrap
        if re.fullmatch(r"\.btn", selector) and "white-space" not in body:
            findings.append({
                "severity": "ERROR",
                "gate": "Gate3-PixelGeometry",
                "file": rel,
                "line": line_no,
                "detail": "`.btn` is missing `white-space: nowrap; flex-shrink: 0` (risk of vertical label wrap in flex/grid rows).",
            })


def scan_markup_and_copy(rel: str, text: str, findings: list[dict], has_custom_select_css: bool, has_clean_details_css: bool):
    for regex, msg in FAKE_TELEMETRY_PATTERNS + COPY_SMELL_PATTERNS:
        for m in regex.finditer(text):
            findings.append({
                "severity": "WARN",
                "gate": "Gate1-DeSmellCopy",
                "file": rel,
                "line": line_of_offset(text, m.start()),
                "detail": f"{msg}: `{m.group(0).strip()[:60]}`",
            })

    if not has_custom_select_css:
        for m in re.finditer(r"<select\b[^>]*>", text, re.I):
            findings.append({
                "severity": "WARN",
                "gate": "Gate3-NativeControls",
                "file": rel,
                "line": line_of_offset(text, m.start()),
                "detail": "Native `<select>` found without `appearance: none` custom SVG chevron styling in target scope.",
            })
            break

    if not has_clean_details_css:
        for m in re.finditer(r"<details\b[^>]*>", text, re.I):
            findings.append({
                "severity": "WARN",
                "gate": "Gate3-NativeControls",
                "file": rel,
                "line": line_of_offset(text, m.start()),
                "detail": "Native `<details>` found without `::-webkit-details-marker { display: none }` custom SVG chevron styling.",
            })
            break


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="UI file or directory to audit")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args()

    target = args.target.expanduser().resolve()
    if not target.exists():
        print(f"Target not found: {target}", file=sys.stderr)
        return 2

    files = list(iter_ui_files(target))
    combined_css_check = ""
    cached_texts: list[tuple[str, Path, str]] = []
    for f in files:
        txt = f.read_text(errors="ignore")
        rel = str(f.relative_to(target)) if target.is_dir() else f.name
        cached_texts.append((rel, f, txt))
        if f.suffix.lower() in {".css", ".scss", ".html", ".htm", ".vue", ".svelte"}:
            combined_css_check += "\n" + txt

    has_custom_select_css = "appearance: none" in combined_css_check or "appearance:none" in combined_css_check
    has_clean_details_css = "webkit-details-marker" in combined_css_check

    findings: list[dict] = []
    font_sizes: set[str] = set()

    for rel, path, txt in cached_texts:
        ext = path.suffix.lower()
        if ext in {".css", ".scss"}:
            scan_css_geometry(rel, txt, findings, font_sizes)
        elif ext in {".html", ".htm", ".vue", ".svelte"}:
            for sm in re.finditer(r"<style\b[^>]*>(.*?)</style>", txt, re.I | re.S):
                prefix_newlines = "\n" * txt.count("\n", 0, sm.start(1))
                scan_css_geometry(rel, prefix_newlines + sm.group(1), findings, font_sizes)
        if ext in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}:
            scan_markup_and_copy(rel, txt, findings, has_custom_select_css, has_clean_details_css)

    if len(font_sizes) > 9:
        sorted_sizes = sorted(font_sizes, key=lambda x: float(x))
        findings.append({
            "severity": "WARN",
            "gate": "Gate2-TypographyScale",
            "file": str(target.name),
            "line": 1,
            "detail": f"Typography fragmentation: {len(font_sizes)} distinct pixel font-sizes found ({', '.join(sorted_sizes)}px). Consolidate to <=6 UI steps + 1 adjustable body variable.",
        })

    errors = [x for x in findings if x["severity"] == "ERROR"]
    warns = [x for x in findings if x["severity"] == "WARN"]

    if args.json:
        print(json.dumps({
            "target": str(target),
            "files_scanned": len(files),
            "distinct_font_sizes_px": sorted(font_sizes, key=lambda x: float(x)),
            "error_count": len(errors),
            "warn_count": len(warns),
            "findings": findings,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"=== Vibe Product Craft Audit: {target} ({len(files)} files) ===")
        print(f"Distinct px font-sizes ({len(font_sizes)}): {', '.join(sorted(font_sizes, key=lambda x: float(x))) or 'none'}")
        print(f"Result: {len(errors)} ERROR(s), {len(warns)} WARN(s)")
        for item in findings:
            print(f"  [{item['severity']}] {item['gate']} | {item['file']}:{item['line']} — {item['detail']}")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
