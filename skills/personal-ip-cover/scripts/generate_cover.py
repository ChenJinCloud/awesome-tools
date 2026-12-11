#!/usr/bin/env python3
"""Generalized Personal-IP Daily Cover Generator (zero external Python dependencies).

Designed for daily/recurring personal-IP creators who want zero-friction, visually
consistent covers across any background photo: configure a brand preset once, then
swap only the photo (and optional issue/subtitle) for every new post.

Uses macOS built-in `sips` (color extraction) + headless Google Chrome (2x rendering).

Examples:
  # 1) Save a reusable brand preset once (stored locally in ~/.config/personal-ip-cover/presets/)
  PYTHONDONTWRITEBYTECODE=1 python3 generate_cover.py \
    --save-preset my-column --title "陈今的观察笔记" --font modern-sans \
    --layout center-scrim --accent-color amber --aspect wechat

  # 2) Daily cover generation using saved preset (just swap photo + issue/sub)
  PYTHONDONTWRITEBYTECODE=1 python3 generate_cover.py \
    --preset my-column --bg /path/photo.jpg --sub "Vol.042" --out /path/cover-042.png

  # 3) Direct one-off generation without preset
  PYTHONDONTWRITEBYTECODE=1 python3 generate_cover.py \
    --bg /path/photo.jpg --title "独立开发周刊" --sub "#018" \
    --layout center-scrim --font tall-song --accent-color "#38BDF8" --out /path/cover.png
"""

from __future__ import annotations

import argparse
import colorsys
import html
import json
import math
import re
import struct
import subprocess
import tempfile
from pathlib import Path

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]

PRESET_DIR = Path.home() / ".config" / "personal-ip-cover" / "presets"

ASPECT_MAP: dict[str, tuple[int, int, int]] = {
    # name: (css_width, css_height, scale) -> final pixel dimensions
    "wechat": (1080, 459, 2),   # 2160 x 918  (2.35:1 WeChat Official Account main cover)
    "square": (540, 540, 2),    # 1080 x 1080 (1:1 Moments / Podcast / Avatar)
    "xhs": (540, 720, 2),       # 1080 x 1440 (3:4 Xiaohongshu)
    "16x9": (960, 540, 2),      # 1920 x 1080 (16:9 YouTube / Bilibili / Newsletter)
}

FONT_PRESETS: dict[str, dict[str, object]] = {
    "tall-song": {
        "family": '"Songti SC", "Songti TC", "STSong", serif',
        "weight": 900,
        "scale_x": 0.77,
        "tracking": 0.08,
    },
    "classic-serif": {
        "family": '"Songti TC", "Hiragino Mincho ProN", "STSong", serif',
        "weight": 700,
        "scale_x": 1.0,
        "tracking": 0.14,
    },
    "modern-sans": {
        "family": '"PingFang TC", "PingFang SC", "Hiragino Sans GB", sans-serif',
        "weight": 600,
        "scale_x": 1.0,
        "tracking": 0.12,
    },
    "weibei": {
        "family": '"Weibei TC", "Weibei SC", "Songti TC", serif',
        "weight": 700,
        "scale_x": 0.92,
        "tracking": 0.08,
    },
}

NAMED_ACCENTS: dict[str, tuple[str, str]] = {
    # name: (on_dark_hex, on_light_hex)
    "red": ("#FF382E", "#C83228"),
    "coral": ("#FF6B57", "#D94836"),
    "amber": ("#F5B041", "#B9770E"),
    "blue": ("#56B4FF", "#1D6FA5"),
    "jade": ("#4ADE80", "#1E8449"),
    "ivory": ("#F3EFE6", "#5E584F"),
    "graphite": ("#D4D4D8", "#52525B"),
}

TINT_PRESETS = {
    "soft": (0.87, 0.20, 0.28),
    "balanced": (0.82, 0.22, 0.34),
    "rich": (0.76, 0.24, 0.38),
}

SCRIM_STRENGTHS = {
    "soft": (0.52, 0.42, 0.24, 0.09, 0.02),
    "normal": (0.64, 0.54, 0.34, 0.14, 0.03),
    "strong": (0.76, 0.66, 0.44, 0.18, 0.04),
}

PRESET_FIELDS = (
    "title",
    "font",
    "layout",
    "accent_color",
    "sub_pos",
    "aspect",
    "scrim_strength",
    "tint",
    "frame",
    "font_size",
    "position",
)


def find_chrome() -> str:
    for candidate in CHROME_CANDIDATES:
        if Path(candidate).is_file():
            return candidate
    raise RuntimeError("Google Chrome not found at /Applications/Google Chrome.app.")


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[float, float, float]) -> float:
    r, g, b = rgb
    return 0.2126 * srgb_to_linear(r) + 0.7152 * srgb_to_linear(g) + 0.0722 * srgb_to_linear(b)


def rgb_to_hex(rgb: tuple[float, float, float]) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        max(0, min(255, round(rgb[0] * 255))),
        max(0, min(255, round(rgb[1] * 255))),
        max(0, min(255, round(rgb[2] * 255))),
    )


def hls_for_luminance(h: float, s: float, target_y: float) -> tuple[float, float, float]:
    lo, hi = 0.0, 1.0
    for _ in range(28):
        mid = (lo + hi) * 0.5
        rgb = colorsys.hls_to_rgb(h % 1.0, mid, s)
        if relative_luminance(rgb) < target_y:
            lo = mid
        else:
            hi = mid
    return colorsys.hls_to_rgb(h % 1.0, (lo + hi) * 0.5, s)


def sample_image_rgb(img_path: Path) -> list[tuple[int, int, int]]:
    with tempfile.TemporaryDirectory() as tmpdir:
        bmp_path = Path(tmpdir) / "sample.bmp"
        subprocess.run(
            ["sips", "-Z", "96", "-s", "format", "bmp", str(img_path), "--out", str(bmp_path)],
            check=True,
            capture_output=True,
        )
        data = bmp_path.read_bytes()

    offset = struct.unpack_from("<I", data, 10)[0]
    w, h_signed = struct.unpack_from("<ii", data, 18)
    bpp = struct.unpack_from("<H", data, 28)[0]
    if bpp not in (24, 32):
        raise RuntimeError(f"Unexpected BMP bit depth: {bpp}")

    h = abs(h_signed)
    bytes_per_px = bpp // 8
    stride = ((w * bytes_per_px + 3) // 4) * 4
    pixels: list[tuple[int, int, int]] = []
    for y in range(h):
        row_start = offset + y * stride
        for x in range(w):
            p = row_start + x * bytes_per_px
            b, g, r = data[p], data[p + 1], data[p + 2]
            pixels.append((r, g, b))
    return pixels


def extract_adaptive_palette(img_path: Path, tint: str = "balanced") -> dict[str, str]:
    pixels = sample_image_rgb(img_path)
    target_y, min_sat, max_sat = TINT_PRESETS[tint]

    bins = 24
    bin_weights = [0.0] * bins
    px_hls: list[tuple[float, float, float, float]] = []
    total_chroma = 0.0

    for r_i, g_i, b_i in pixels:
        r, g, b = r_i / 255.0, g_i / 255.0, b_i / 255.0
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        chroma = max(r, g, b) - min(r, g, b)
        if l < 0.05 or l > 0.96:
            continue
        l_weight = max(0.15, 1.0 - abs(l - 0.48) * 1.15)
        w = (chroma ** 0.85) * l_weight
        total_chroma += chroma
        if w > 1e-4:
            idx = int(h * bins) % bins
            bin_weights[idx] += w
            px_hls.append((h, l, s, w))

    avg_chroma = total_chroma / max(1, len(pixels))
    if avg_chroma < 0.035 or not px_hls:
        mat_rgb = hls_for_luminance(0.10, 0.05, target_y)
        ink_rgb = hls_for_luminance(0.10, 0.06, 0.014)
        return {
            "mat_bg": rgb_to_hex(mat_rgb),
            "ink_primary": rgb_to_hex(ink_rgb),
            "ink_rgb_csv": f"{round(ink_rgb[0]*255)}, {round(ink_rgb[1]*255)}, {round(ink_rgb[2]*255)}",
            "auto_accent_dark": "#F3EFE6",
            "auto_accent_light": "#5E584F",
            "hue_deg": "neutral",
        }

    smoothed = [
        0.2 * bin_weights[(i - 1) % bins]
        + 0.6 * bin_weights[i]
        + 0.2 * bin_weights[(i + 1) % bins]
        for i in range(bins)
    ]
    best_bin = max(range(bins), key=lambda i: smoothed[i])
    best_center = (best_bin + 0.5) / bins

    sin_sum = cos_sum = sat_sum = w_sum = 0.0
    for h, l, s, w in px_hls:
        dist = abs((h - best_center + 0.5) % 1.0 - 0.5)
        if dist <= 1.5 / bins:
            angle = h * 2.0 * math.pi
            sin_sum += math.sin(angle) * w
            cos_sum += math.cos(angle) * w
            sat_sum += s * w
            w_sum += w

    dom_h = (math.atan2(sin_sum, cos_sum) / (2.0 * math.pi)) % 1.0 if w_sum > 0 else best_center
    dom_s = (sat_sum / w_sum) if w_sum > 0 else 0.25

    # Distinct secondary hue for auto-accent when present
    accent_h = dom_h
    best_sec = 0.0
    for i, sc in enumerate(smoothed):
        center = (i + 0.5) / bins
        dist = abs((center - dom_h + 0.5) % 1.0 - 0.5)
        if dist >= 0.12 and sc > best_sec:
            best_sec = sc
            accent_h = center
    if best_sec < smoothed[best_bin] * 0.22:
        accent_h = dom_h

    mat_s = max(min_sat, min(max_sat, 0.16 + dom_s * 0.32))
    mat_rgb = hls_for_luminance(dom_h, mat_s, target_y)
    ink_rgb = hls_for_luminance(dom_h, min(0.24, mat_s * 0.80), 0.014)
    accent_dark_rgb = hls_for_luminance(accent_h, 0.72, 0.42)
    accent_light_rgb = hls_for_luminance(accent_h, 0.56, 0.14)

    return {
        "mat_bg": rgb_to_hex(mat_rgb),
        "ink_primary": rgb_to_hex(ink_rgb),
        "ink_rgb_csv": f"{round(ink_rgb[0]*255)}, {round(ink_rgb[1]*255)}, {round(ink_rgb[2]*255)}",
        "auto_accent_dark": rgb_to_hex(accent_dark_rgb),
        "auto_accent_light": rgb_to_hex(accent_light_rgb),
        "hue_deg": f"{dom_h * 360:.1f}deg",
    }


def resolve_accent_color(accent_spec: str, palette: dict[str, str], on_dark: bool) -> str:
    spec = (accent_spec or "auto").strip().lower()
    if spec == "auto":
        return palette["auto_accent_dark"] if on_dark else palette["auto_accent_light"]
    if spec in NAMED_ACCENTS:
        return NAMED_ACCENTS[spec][0] if on_dark else NAMED_ACCENTS[spec][1]
    if re.fullmatch(r"#?[0-9a-f]{6}", spec):
        return f"#{spec.lstrip('#').upper()}"
    raise SystemExit(
        f"Unsupported --accent-color '{accent_spec}'. Use auto, one of {list(NAMED_ACCENTS)}, or #RRGGBB."
    )


def weighted_char_len(text: str) -> float:
    total = 0.0
    for ch in text:
        if ord(ch) < 128:
            total += 0.56
        else:
            total += 1.0
    return max(1.0, total)


def compute_title_size(
    title: str,
    font_cfg: dict[str, object],
    canvas_w: int,
    canvas_h: int,
    layout: str,
    override_size: int | None,
) -> int:
    if override_size is not None:
        return override_size

    wlen = weighted_char_len(title)
    scale_x = float(font_cfg["scale_x"])
    tracking = float(font_cfg["tracking"])

    if layout == "adaptive-mat":
        # Fits cleanly inside the bottom gallery strip
        max_w = canvas_w * 0.58
        max_h = canvas_h * 0.115
    elif layout in ("ivory-card", "frosted-film"):
        safe_w = min(canvas_w * 0.78, canvas_h * 0.86) if canvas_w > canvas_h * 1.8 else canvas_w * 0.72
        max_w = safe_w * 0.82
        max_h = canvas_h * 0.12
    else:
        # center-scrim: preserve center 1:1 safe zone on wide 2.35:1 banners
        safe_w = canvas_h * 0.92 if canvas_w > canvas_h * 1.8 else canvas_w * 0.84
        max_w = safe_w
        max_h = min(canvas_h * 0.195, 92.0)

    # Effective width per 1px font-size
    unit_w = (wlen + max(0.0, wlen - 1.0) * tracking) * scale_x
    fitted = min(max_h, max_w / max(1.0, unit_w))
    return max(26, min(92, round(fitted)))


def base_reset_css(w: int, h: int) -> str:
    return f"""
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: {w}px;
  height: {h}px;
  overflow: hidden;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-rendering: geometricPrecision;
}}
"""


def build_html(
    bg_uri: str,
    title: str,
    sub: str,
    layout: str,
    font_name: str,
    accent_spec: str,
    sub_pos: str,
    aspect: str,
    palette: dict[str, str],
    position: str,
    scrim_strength: str,
    frame: str,
    font_size_override: int | None,
) -> str:
    w, h, _ = ASPECT_MAP[aspect]
    font_cfg = FONT_PRESETS[font_name]
    title_px = compute_title_size(title, font_cfg, w, h, layout, font_size_override)
    sub_px = max(16, min(28, round(title_px * 0.31)))
    safe_title = html.escape(title)
    safe_sub = html.escape(sub.strip())
    scale_x = float(font_cfg["scale_x"])
    tracking = float(font_cfg["tracking"])
    font_family = str(font_cfg["family"])
    font_weight = int(font_cfg["weight"])

    reset = base_reset_css(w, h)

    # ---------------- Layout 1: center-scrim (Default, best for WeChat cover) ----------------
    if layout == "center-scrim":
        s0, s1, s2, s3, s4 = SCRIM_STRENGTHS[scrim_strength]
        accent = resolve_accent_color(accent_spec, palette, on_dark=True)
        rx_pct = 38 if w > h * 1.8 else 56
        ry_pct = 46 if w > h * 1.8 else 36
        inner_frame_css = (
            ".inner-frame { position: absolute; inset: 20px; border: 1px solid rgba(251,249,245,0.26); pointer-events: none; }"
            if frame == "hairline"
            else ""
        )
        inner_frame_div = '<div class="inner-frame"></div>' if frame == "hairline" else ""

        if safe_sub and sub_pos == "inline":
            content_html = f"""
        <div class="inline-row">
          <span class="title">{safe_title}</span>
          <span class="sub-inline">{safe_sub}</span>
        </div>"""
            pad_top = "0px"
        elif safe_sub:
            content_html = f"""
        <div class="title">{safe_title}</div>
        <div class="sub-row">
          <span class="hairline"></span>
          <span class="sub">{safe_sub}</span>
          <span class="hairline"></span>
        </div>"""
            pad_top = "8px"
        else:
            content_html = f'<div class="title">{safe_title}</div>'
            pad_top = "0px"

        return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<style>
{reset}
.canvas {{ width: {w}px; height: {h}px; background: #141210; }}
.stage {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
.bg {{
  position: absolute; inset: 0; width: 100%; height: 100%;
  object-fit: cover; object-position: {position}; transform: scale(1.01);
}}
.mask-radial {{
  position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(
    ellipse {rx_pct}% {ry_pct}% at 50% 51%,
    rgba({palette["ink_rgb_csv"]}, {s0}) 0%,
    rgba({palette["ink_rgb_csv"]}, {s1}) 32%,
    rgba({palette["ink_rgb_csv"]}, {s2}) 56%,
    rgba({palette["ink_rgb_csv"]}, {s3}) 76%,
    rgba({palette["ink_rgb_csv"]}, {s4}) 90%,
    rgba({palette["ink_rgb_csv"]}, 0.00) 100%
  );
}}
{inner_frame_css}
.content {{
  position: absolute; inset: 0;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  text-align: center; padding-top: {pad_top};
}}
.title {{
  font-family: {font_family};
  font-weight: {font_weight};
  font-size: {title_px}px;
  line-height: 1.08;
  letter-spacing: {tracking}em;
  padding-left: {tracking}em;
  color: #FBF9F5;
  white-space: nowrap;
  display: inline-block;
  transform: scaleX({scale_x});
  transform-origin: center center;
  text-shadow: 0 3px 26px rgba(0,0,0,0.48), 0 1px 4px rgba(0,0,0,0.34);
}}
.sub-row {{
  display: flex; align-items: center; justify-content: center;
  gap: 16px; margin-top: 16px;
}}
.hairline {{ width: 28px; height: 1px; background: rgba(251,249,245,0.52); }}
.sub, .sub-inline {{
  font-family: "Baskerville", "Georgia", "PingFang SC", serif;
  font-style: italic;
  font-weight: 700;
  font-variant-numeric: lining-nums;
  font-size: {sub_px}px;
  line-height: 1;
  letter-spacing: 0.12em;
  padding-left: 0.12em;
  color: {accent};
  text-shadow: 0 1px 12px rgba(0,0,0,0.65);
}}
.inline-row {{
  display: inline-flex; align-items: baseline; justify-content: center; gap: 10px;
}}
</style>
</head>
<body>
  <div class="canvas">
    <div class="stage">
      <img class="bg" src="{bg_uri}" alt="">
      <div class="mask-radial"></div>
      {inner_frame_div}
      <div class="content">{content_html}
      </div>
    </div>
  </div>
</body>
</html>
"""

    # ---------------- Layout 2: adaptive-mat (Photo-adaptive gallery mat, best for lead image) ----------------
    if layout == "adaptive-mat":
        accent = resolve_accent_color(accent_spec, palette, on_dark=False)
        strip_h = max(84, round(h * 0.23))
        pad_side = max(14, round(min(w, h) * 0.038))
        photo_h = h - pad_side - strip_h
        mat_sub_px = max(20, min(38, round(title_px * 0.72)))
        sub_span = f'<span class="sub">{safe_sub}</span>' if safe_sub else ""
        return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<style>
{reset}
.canvas {{
  width: {w}px; height: {h}px;
  background: {palette["mat_bg"]};
  padding: {pad_side}px {pad_side}px 0 {pad_side}px;
  display: flex; flex-direction: column;
}}
.photo-box {{
  width: 100%; height: {photo_h}px; overflow: hidden; background: #1A1A1A;
  box-shadow: inset 0 0 0 1px rgba({palette["ink_rgb_csv"]}, 0.12);
}}
.bg {{ width: 100%; height: 100%; object-fit: cover; object-position: {position}; }}
.strip {{
  flex: 1; display: flex; align-items: center; justify-content: flex-end;
  padding: 0 2px 2px 2px;
}}
.lockup {{ display: inline-flex; align-items: baseline; gap: 12px; white-space: nowrap; }}
.title {{
  font-family: {font_family};
  font-weight: {font_weight};
  font-size: {title_px}px;
  line-height: 1.08;
  letter-spacing: {min(tracking, 0.08)}em;
  color: {palette["ink_primary"]};
  display: inline-block;
  transform: scaleX({scale_x});
  transform-origin: right center;
}}
.sub {{
  font-family: "Baskerville", "Georgia", "PingFang SC", serif;
  font-style: italic;
  font-weight: 700;
  font-variant-numeric: lining-nums;
  font-size: {mat_sub_px}px;
  line-height: 1.08;
  letter-spacing: 0.02em;
  color: {accent};
}}
</style>
</head>
<body>
  <div class="canvas">
    <div class="photo-box"><img class="bg" src="{bg_uri}" alt=""></div>
    <div class="strip">
      <div class="lockup">
        <span class="title">{safe_title}</span>
        {sub_span}
      </div>
    </div>
  </div>
</body>
</html>
"""

    # ---------------- Layout 3 & 4: ivory-card / frosted-film ----------------
    is_dark_card = layout == "frosted-film"
    accent = resolve_accent_color(accent_spec, palette, on_dark=is_dark_card)
    card_bg = f"rgba({palette['ink_rgb_csv']}, 0.82)" if is_dark_card else "#FAF8F4"
    card_fg = "#FAF8F4" if is_dark_card else palette["ink_primary"]
    card_border = "rgba(255,255,255,0.24)" if is_dark_card else "rgba(26,24,22,0.14)"
    outer_pad = 14 if is_dark_card else 0
    outer_bg = palette["mat_bg"] if is_dark_card else "#141210"
    card_sub_px = max(14, min(22, round(title_px * 0.42)))
    sub_block = (
        f'<div class="sub">{safe_sub}</div>'
        if safe_sub
        else ""
    )

    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<style>
{reset}
.canvas {{ width: {w}px; height: {h}px; background: {outer_bg}; padding: {outer_pad}px; }}
.stage {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #141210; }}
.bg {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: {position}; }}
.wrap {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; }}
.card {{
  position: relative;
  background: {card_bg};
  {"-webkit-backdrop-filter: blur(20px); backdrop-filter: blur(20px);" if is_dark_card else ""}
  padding: 26px 46px;
  text-align: center;
  border: 1px solid {card_border};
  box-shadow: 0 22px 52px rgba(0,0,0,0.30);
}}
.card::before {{
  content: ""; position: absolute; inset: 7px;
  border: 1px solid {card_border}; pointer-events: none;
}}
.title {{
  font-family: {font_family};
  font-weight: {font_weight};
  font-size: {title_px}px;
  line-height: 1.15;
  letter-spacing: {tracking}em;
  padding-left: {tracking}em;
  color: {card_fg};
  white-space: nowrap;
  display: inline-block;
  transform: scaleX({scale_x});
  transform-origin: center center;
}}
.sub {{
  margin-top: 10px;
  font-family: "Baskerville", "Georgia", "PingFang SC", serif;
  font-style: italic;
  font-weight: 700;
  font-size: {card_sub_px}px;
  letter-spacing: 0.14em;
  padding-left: 0.14em;
  color: {accent};
}}
</style>
</head>
<body>
  <div class="canvas">
    <div class="stage">
      <img class="bg" src="{bg_uri}" alt="">
      <div class="wrap">
        <div class="card">
          <div class="title">{safe_title}</div>
          {sub_block}
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def render_html(chrome: str, html_path: Path, png_path: Path, aspect: str) -> None:
    w, h, scale = ASPECT_MAP[aspect]
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--window-size={w},{h}",
        f"--force-device-scale-factor={scale}",
        f"--screenshot={png_path}",
        html_path.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not png_path.exists():
        raise RuntimeError(f"Chrome screenshot failed: {res.stderr}")


def load_preset(spec: str) -> dict[str, object]:
    p = Path(spec).expanduser()
    if not p.is_file():
        p = PRESET_DIR / f"{spec}.json"
    if not p.is_file():
        raise SystemExit(f"Preset not found: {spec} (checked {PRESET_DIR})")
    return json.loads(p.read_text(encoding="utf-8"))


def save_preset(name: str, cfg: dict[str, object]) -> Path:
    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "-", name).strip("-")
    if not safe_name:
        raise SystemExit("Invalid preset name.")
    PRESET_DIR.mkdir(parents=True, exist_ok=True)
    out = PRESET_DIR / f"{safe_name}.json"
    out.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate consistent covers for personal-IP daily publishing.")
    parser.add_argument("--list-presets", action="store_true", help="List saved local brand presets and exit")
    parser.add_argument("--preset", default=None, help="Saved preset name or JSON file path")
    parser.add_argument("--save-preset", default=None, help="Save resolved visual settings as a named local preset")

    parser.add_argument("--bg", type=Path, default=None, help="Background photo path (jpg/png/heic/webp)")
    parser.add_argument("--title", default=None, help="Brand / column / article title")
    sub_group = parser.add_mutually_exclusive_group()
    sub_group.add_argument("--sub", default=None, help="User-confirmed issue number, date, or short subtitle (e.g. v.120)")
    sub_group.add_argument("--no-sub", action="store_true", help="Explicitly omit the subtitle / issue line")

    parser.add_argument("--layout", choices=["center-scrim", "adaptive-mat", "ivory-card", "frosted-film"], default=None)
    parser.add_argument("--font", choices=list(FONT_PRESETS.keys()), default=None)
    parser.add_argument("--accent-color", default=None, help="auto, named (red/coral/amber/blue/jade/ivory/graphite), or #RRGGBB")
    parser.add_argument("--sub-pos", choices=["below", "inline"], default=None)
    parser.add_argument("--aspect", choices=list(ASPECT_MAP.keys()), default=None)
    parser.add_argument("--scrim-strength", choices=list(SCRIM_STRENGTHS.keys()), default=None)
    parser.add_argument("--tint", choices=list(TINT_PRESETS.keys()), default=None)
    parser.add_argument("--frame", choices=["none", "hairline"], default=None)
    parser.add_argument("--font-size", type=int, default=None, help="Optional manual title font size in CSS px")
    parser.add_argument("--position", default=None, help='CSS object-position for photo crop (e.g. "center 35%%")')
    parser.add_argument("--out", type=Path, default=None, help="Output PNG path")
    parser.add_argument("--keep-html", action="store_true", help="Keep rendered HTML beside output PNG")
    args = parser.parse_args()

    if args.list_presets:
        if not PRESET_DIR.is_dir():
            print("No presets saved yet.")
            return
        files = sorted(PRESET_DIR.glob("*.json"))
        if not files:
            print("No presets saved yet.")
            return
        for f in files:
            d = json.loads(f.read_text(encoding="utf-8"))
            print(f"- {f.stem}: title={d.get('title')} layout={d.get('layout')} font={d.get('font')} accent={d.get('accent_color')} aspect={d.get('aspect')}")
        return

    defaults: dict[str, object] = {
        "title": None,
        "font": "tall-song",
        "layout": "center-scrim",
        "accent_color": "auto",
        "sub_pos": "below",
        "aspect": "wechat",
        "scrim_strength": "normal",
        "tint": "balanced",
        "frame": "none",
        "font_size": None,
        "position": "center 50%",
    }

    cfg = dict(defaults)
    if args.preset:
        cfg.update({k: v for k, v in load_preset(args.preset).items() if k in PRESET_FIELDS})

    for field in PRESET_FIELDS:
        val = getattr(args, field)
        if val is not None:
            cfg[field] = val

    if args.save_preset:
        if not cfg["title"]:
            raise SystemExit("Provide --title when saving a brand preset.")
        saved = save_preset(args.save_preset, cfg)
        print(f"Saved preset: {saved}")
        if args.bg is None:
            return

    if args.bg is None:
        raise SystemExit("--bg is required to render a cover (or use --save-preset / --list-presets).")
    if not cfg["title"]:
        raise SystemExit("--title is required (either via CLI or inside --preset).")
    if not args.no_sub and args.sub is None:
        raise SystemExit("Explicitly specify --sub <issue/subtitle> or --no-sub (never guess or default an issue number).")

    bg_path = args.bg.expanduser().resolve()
    if not bg_path.is_file():
        raise SystemExit(f"Background image not found: {bg_path}")

    sub_text = "" if args.no_sub else (args.sub or "").strip()
    if not args.no_sub and not sub_text:
        raise SystemExit("Provide a non-empty --sub or pass --no-sub.")

    slug = re.sub(r"[^a-zA-Z0-9_-]+", "", sub_text.replace(".", "")) or str(cfg["layout"])
    out_path = (args.out.expanduser().resolve() if args.out else bg_path.parent / f"cover-{slug}.png")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    chrome = find_chrome()
    palette = extract_adaptive_palette(bg_path, tint=str(cfg["tint"]))
    html_str = build_html(
        bg_uri=bg_path.as_uri(),
        title=str(cfg["title"]),
        sub=sub_text,
        layout=str(cfg["layout"]),
        font_name=str(cfg["font"]),
        accent_spec=str(cfg["accent_color"]),
        sub_pos=str(cfg["sub_pos"]),
        aspect=str(cfg["aspect"]),
        palette=palette,
        position=str(cfg["position"]),
        scrim_strength=str(cfg["scrim_strength"]),
        frame=str(cfg["frame"]),
        font_size_override=cfg["font_size"],  # type: ignore[arg-type]
    )

    if args.keep_html:
        html_path = out_path.with_suffix(".html")
        html_path.write_text(html_str, encoding="utf-8")
        render_html(chrome, html_path, out_path, str(cfg["aspect"]))
    else:
        with tempfile.TemporaryDirectory() as tmpdir:
            html_path = Path(tmpdir) / "cover.html"
            html_path.write_text(html_str, encoding="utf-8")
            render_html(chrome, html_path, out_path, str(cfg["aspect"]))

    w, h, sc = ASPECT_MAP[str(cfg["aspect"])]
    print(
        f"OK: {out_path} ({w * sc}x{h * sc}, layout={cfg['layout']}, font={cfg['font']}, "
        f"accent={cfg['accent_color']}, hue={palette['hue_deg']}, mat={palette['mat_bg']})"
    )


if __name__ == "__main__":
    main()
