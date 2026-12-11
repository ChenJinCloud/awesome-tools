#!/usr/bin/env python3
"""Generate editable SVG/HTML cards, then export PNG through Ego Lite."""
import argparse
import base64
from collections import defaultdict
from functools import lru_cache
import hashlib
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
import sys

try:
    from PIL import Image, ImageFont, ImageOps
except ImportError:
    sys.exit("需要 Pillow；请使用 load_workspace_dependencies 返回的 Python。")

W, H, M = 1200, 1600, 96
WIDTH, BOTTOM = W - 2 * M, H - 136
BG, INK, ACCENT = "#EFF8F4", "#223939", "#2F8E7D"
DEEP, PANEL, LINE = "#2F7E6F", "#E6F1EB", "#D0E1D8"
FONT_PATH = None


@lru_cache(maxsize=None)
def font(size):
    index = 2 if size >= 64 and Path(FONT_PATH).name == "Hiragino Sans GB.ttc" else 0
    return ImageFont.truetype(FONT_PATH, size, index=index)


def width(text, size):
    return font(size).getlength(text)


def wrap(text, size, available):
    """Prefer word boundaries; character fallback keeps long URLs intact."""
    result = []
    for paragraph in text.split("\n"):
        current = ""
        for token in re.findall(r"[A-Za-z0-9_]+|[^A-Za-z0-9_]", paragraph):
            if len(token) > 1 and current and width(current + token, size) > available:
                result.append(current)
                current = ""
            for char in token:
                if current and width(current + char, size) > available:
                    carry = char in "，。！？：；、）》」』】,.!?;:)" or current[-1] in "（《「『【("
                    if carry and len(current) > 1:
                        result.append(current[:-1])
                        current = current[-1:]
                    else:
                        result.append(current)
                        current = ""
                current += char
        result.append(current)
    return result


def svg_text(parts, text, x, y, size, color=INK, role="body", anchor="start"):
    family = escape(font(44).getname()[0], quote=True)
    weight = 700 if size >= 64 else 400
    parts.append(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{color}" dominant-baseline="text-before-edge" '
        f'text-anchor="{anchor}" xml:space="preserve" data-role="{role}">{escape(text)}</text>')


def svg_lines(parts, lines, x, y, size, color=INK, leading=None, role="body"):
    step = leading or round(size * 1.45)
    for line in lines:
        svg_text(parts, line, x, y, size, color, role)
        y += step
    return y


def required_text(obj, key):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} 必须是非空字符串")
    return value


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local_file(value, root):
    if not isinstance(value, str) or "://" in value:
        raise ValueError("素材必须是本地文件路径")
    path = Path(value).expanduser()
    path = (root / path).resolve() if not path.is_absolute() else path.resolve()
    if not path.is_file():
        raise ValueError(f"文件不存在：{path}")
    return path


def base(kicker, number, total):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="0 0 {W} {H}" role="img">',
             f'<rect width="{W}" height="{H}" fill="{BG}"/>',
             f'<rect x="{M}" y="72" width="52" height="8" fill="{ACCENT}"/>']
    svg_text(parts, kicker, M, 112, 30, DEEP, "kicker")
    parts.append(f'<path d="M {M} {H-96} H {W-M}" stroke="{LINE}" stroke-width="2"/>')
    svg_text(parts, "chenjin_io", M, H - 70, 30, DEEP, "signature")
    label = f"{number:02d} / {total:02d}"
    svg_text(parts, label, W - M, H - 70, 30, DEEP, "page-number", "end")
    return parts


def title_lines(title):
    lines = wrap(title, 64, WIDTH)
    if len(lines) > 2:
        raise ValueError(f"页标题超过两行，请另提取小标题：{title}")
    return lines


def body_top(title):
    return 180 + len(title_lines(title)) * 83 + 24


def prepare_pages(data):
    """Put the article title above page-one body; never create a cover."""
    article_title = required_text(data, "title")
    pages = json.loads(json.dumps(data.get("pages", [])))
    if not isinstance(pages, list) or not pages:
        raise ValueError("需要至少一个含正文 blocks 的页面；不生成独立封面")
    first = pages[0]
    if not isinstance(first, dict) or not isinstance(first.get("blocks"), list) or not first["blocks"]:
        raise ValueError("第一页需要至少一个正文 block")
    subtitle = data.get("subtitle", "")
    if not isinstance(subtitle, str):
        raise ValueError("subtitle 必须是字符串")
    prefix = []
    if subtitle.strip():
        prefix.append({"type": "p", "text": subtitle})
    section_title = first.get("title", article_title)
    if not isinstance(section_title, str) or not section_title.strip():
        raise ValueError("第一页 title 必须为非空字符串")
    if section_title != article_title:
        prefix.append({"type": "heading", "text": section_title})
    first["title"] = article_title
    first["blocks"] = prefix + first["blocks"]
    return {**data, "pages": pages}


def paginate(data, root):
    output, originals = [], {}
    for pindex, page in enumerate(data.get("pages", [])):
        title = required_text(page, "title")
        blocks = page.get("blocks")
        if not isinstance(blocks, list) or not blocks:
            raise ValueError("内容页需要至少一个 block")
        current = {"title": title, "blocks": []}
        y = body_top(title)

        def next_page():
            nonlocal current, y
            if current["blocks"]:
                output.append(current)
            current = {"title": title + " · 续", "blocks": []}
            y = body_top(current["title"])

        for bindex, block in enumerate(blocks):
            kind = block.get("type", "p")
            ident = f"{pindex}:{bindex}"
            if kind == "image":
                path = local_file(block.get("path"), root)
                height = block.get("height", 360)
                if not isinstance(height, int) or isinstance(height, bool) or not 180 <= height <= 480:
                    raise ValueError("图片 height 需为 180–480 的整数")
                fit = block.get("fit", "contain")
                focus = block.get("focus", [0.5, 0.5])
                if fit not in ("contain", "cover") or not isinstance(focus, list) or len(focus) != 2:
                    raise ValueError("图片 fit/focus 格式有误")
                if not all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in focus):
                    raise ValueError("focus 数值需在 0–1 之间")
                caption = block.get("caption", "")
                if not isinstance(caption, str):
                    raise ValueError("caption 必须是字符串")
                cap_lines = wrap(caption, 32, WIDTH) if caption else []
                if len(cap_lines) > 2:
                    raise ValueError("图注超过两行，请改为单独正文块")
                needed = height + len(cap_lines) * 46 + (18 if cap_lines else 0) + 28
                if y + needed > BOTTOM:
                    next_page()
                if y + needed > BOTTOM:
                    raise ValueError("图片与图注过高，请降低 height")
                current["blocks"].append({"type": kind, "y": y, "height": height,
                    "path": str(path), "fit": fit, "focus": focus, "caption": cap_lines})
                y += needed
                continue
            if kind not in ("p", "bullet", "heading", "quote"):
                raise ValueError(f"未知 block 类型：{kind}")
            text = required_text(block, "text")
            originals[ident] = text
            size = 48 if kind == "heading" else 44
            inset = 40 if kind in ("bullet", "quote") else 0
            lines = wrap(text, size, WIDTH - inset - (40 if kind == "quote" else 0))
            leading = round(size * 1.45)
            padding = 28 if kind == "quote" else 0
            first_fragment = True
            while lines:
                slots = int((BOTTOM - y - padding * 2 - 24) // leading)
                if slots < 1 or (kind == "heading" and slots < len(lines) + 1):
                    next_page()
                    slots = int((BOTTOM - y - padding * 2 - 24) // leading)
                if slots < 1:
                    raise ValueError("正文区域不足，请缩短页标题")
                take, lines = lines[:slots], lines[slots:]
                height = len(take) * leading + padding * 2
                current["blocks"].append({"type": kind, "id": ident, "lines": take,
                    "size": size, "leading": leading, "y": y, "height": height,
                    "continuation": not first_fragment})
                first_fragment = False
                y += height + 24
                if lines:
                    next_page()
        if current["blocks"]:
            output.append(current)
    return output, originals


def render_page(page, kicker, number, total, images):
    parts = base(kicker, number, total)
    svg_lines(parts, title_lines(page["title"]), M, 180, 64, leading=83, role="title")
    for block in page["blocks"]:
        y, kind = block["y"], block["type"]
        if y + block["height"] > BOTTOM:
            raise ValueError("检测到内容越界")
        if kind == "image":
            with Image.open(block["path"]) as opened:
                src = ImageOps.exif_transpose(opened).convert("RGBA")
                buf = BytesIO()
                src.save(buf, format="PNG")
            slot = (WIDTH, block["height"])
            scale_fn = max if block["fit"] == "cover" else min
            scale = scale_fn(slot[0] / src.width, slot[1] / src.height)
            iw, ih = src.width * scale, src.height * scale
            focus = block["focus"] if block["fit"] == "cover" else [0.5, 0.5]
            ix, iy = M + (slot[0] - iw) * focus[0], y + (slot[1] - ih) * focus[1]
            clip = f"image-{number}-{len(images)}"
            parts.append(f'<rect x="{M}" y="{y}" width="{slot[0]}" height="{slot[1]}" fill="{PANEL}"/>')
            parts.append(f'<defs><clipPath id="{clip}"><rect x="{M}" y="{y}" '
                         f'width="{slot[0]}" height="{slot[1]}"/></clipPath></defs>')
            payload = base64.b64encode(buf.getvalue()).decode("ascii")
            parts.append(f'<image x="{ix}" y="{iy}" width="{iw}" height="{ih}" '
                         f'clip-path="url(#{clip})" href="data:image/png;base64,{payload}"/>')
            svg_lines(parts, block["caption"], M, y + slot[1] + 18, 32, DEEP, 46, "caption")
            images.append({"page": number, "path": block["path"], "source_size": list(src.size),
                "slot_size": list(slot), "fit": block["fit"], "focus": block["focus"]})
            continue
        x, color = M, INK
        if kind == "quote":
            parts.append(f'<rect x="{M}" y="{y}" width="{WIDTH}" height="{block["height"]}" rx="16" fill="{PANEL}"/>')
            parts.append(f'<rect x="{M}" y="{y+16}" width="5" height="{block["height"]-32}" fill="{ACCENT}"/>')
            x, y, color = M + 40, y + 28, DEEP
        elif kind == "bullet":
            if not block["continuation"]:
                parts.append(f'<circle cx="{M+7.5}" cy="{y+26.5}" r="5.5" fill="{ACCENT}"/>')
            x = M + 40
        elif kind == "heading":
            color = DEEP
        svg_lines(parts, block["lines"], x, y, block["size"], color, block["leading"])
    parts.append('</svg>')
    return '\n'.join(parts) + '\n'


def main():
    global FONT_PATH
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--font", type=Path, help="中文字体文件（TTF/OTF/TTC）")
    parser.add_argument("--space", type=int, help="复用当前任务的 Ego Lite TaskSpace")
    parser.add_argument("--scale", type=int, choices=(1, 2), default=2, help="PNG 导出倍数，默认 2")
    parser.add_argument("--sources-only", action="store_true", help="只生成 SVG/HTML，稍后再导出 PNG")
    args = parser.parse_args()
    if args.font and not args.font.is_file():
        raise ValueError(f"指定字体不存在：{args.font}")
    candidates = [args.font, Path("/System/Library/Fonts/Hiragino Sans GB.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")]
    FONT_PATH = next((str(p) for p in candidates if p and p.is_file()), None)
    if not FONT_PATH:
        raise ValueError("找不到中文字体，请通过 --font 指定")
    plan = args.plan.resolve()
    data = json.loads(plan.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("pages", []), list):
        raise ValueError("需要 JSON 对象，pages 为数组")
    kicker = data.get("kicker", "图文笔记")
    if not isinstance(kicker, str) or "\n" in kicker or width(kicker, 30) > WIDTH:
        raise ValueError("kicker 必须为单行短文本")
    source = local_file(data["source_file"], plan.parent) if data.get("source_file") else None
    before = digest(source) if source else None
    pages, originals = paginate(prepare_pages(data), plan.parent)
    recovered = defaultdict(str)
    for page in pages:
        for block in page["blocks"]:
            if "id" in block:
                recovered[block["id"]] += "".join(block["lines"])
    normalize = lambda value: re.sub(r"\s+", "", value)
    if any(normalize(text) != normalize(recovered[key]) for key, text in originals.items()):
        raise ValueError("正文完整性核对失败")
    count = len(pages)
    cards, image_report = [], []
    for index, page in enumerate(pages, 1):
        cards.append(render_page(page, kicker, index, count, image_report))
    after = digest(source) if source else None
    if before != after:
        raise ValueError("原稿在执行期间改变")
    out = args.output.resolve()
    if out.exists() and any(out.iterdir()):
        raise ValueError("输出目录非空，请使用新目录，避免覆盖")
    out.mkdir(parents=True, exist_ok=True)
    for index, card in enumerate(cards, 1):
        (out / f"{index:02d}.svg").write_text(card, encoding="utf-8")
    delivered = json.loads(json.dumps(data))
    if source:
        delivered["source_file"] = str(source)
    for page in delivered.get("pages", []):
        for block in page["blocks"]:
            if block.get("type") == "image":
                block["path"] = str(local_file(block["path"], plan.parent))
    (out / "cards.json").write_text(json.dumps(delivered, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report = {"page_count": count, "width": W, "height": H, "aspect_ratio": "3:4",
        "signature": "chenjin_io", "layout": "title-content", "font": FONT_PATH,
        "font_family": font(44).getname()[0], "text_integrity": "passed", "status": "sources_generated",
        "source_file": str(source) if source else None, "source_sha256_before": before,
        "source_sha256_after": after, "images": image_report,
        "pages": [{"file": f"{i:02d}.png", "svg": f"{i:02d}.svg", "html": f"{i:02d}.html",
                   "title": p["title"], "body_blocks": len(p["blocks"])} for i, p in enumerate(pages, 1)]}
    (out / "render-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    from export_svg_png import export_folder, write_html
    write_html(out)
    if not args.sources_only:
        report = export_folder(out, args.scale, args.space)
    print(json.dumps({"output": str(out), "pages": count, "status": report["status"],
                     "space_id": report.get("space_id")}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"渲染失败：{exc}")
