#!/usr/bin/env python3
"""Resize a video so its frame fits within 1920x1080, preserving aspect ratio."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

MAX_W = 1920
MAX_H = 1080


def find_tool(name: str) -> str:
    env = os.environ.get(name.upper())
    if env and Path(env).exists():
        return env
    found = shutil.which(name) or shutil.which(name + ".exe")
    if found:
        return found
    # Fallback: common winget gyan.dev install path
    guess = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    for p in guess.glob(f"Gyan.FFmpeg*/ffmpeg-*/bin/{name}.exe"):
        return str(p)
    sys.exit(f"error: {name} not found on PATH. Install FFmpeg or set {name.upper()} env var.")


def probe(ffprobe: str, src: Path) -> tuple[int, int]:
    out = subprocess.check_output(
        [ffprobe, "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height",
         "-of", "json", str(src)],
        stderr=subprocess.STDOUT,
    )
    data = json.loads(out)
    s = data["streams"][0]
    return int(s["width"]), int(s["height"])


def default_output(src: Path) -> Path:
    return src.with_name(f"{src.stem}_1080p{src.suffix or '.mp4'}")


def run(cmd: list[str]) -> int:
    print("+", " ".join(f'"{a}"' if " " in a else a for a in cmd), flush=True)
    return subprocess.call(cmd)


def main() -> int:
    ap = argparse.ArgumentParser(description="Scale video to fit within 1920x1080.")
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path, nargs="?")
    ap.add_argument("--crf", type=int, default=23, help="x264 CRF (default 23)")
    ap.add_argument("--preset", default="medium", help="x264 preset (default medium)")
    ap.add_argument("-y", "--overwrite", action="store_true")
    args = ap.parse_args()

    src: Path = args.input
    if not src.exists():
        sys.exit(f"error: input not found: {src}")

    dst: Path = args.output or default_output(src)
    if dst.exists() and not args.overwrite:
        sys.exit(f"error: output exists (use -y to overwrite): {dst}")

    ffmpeg = find_tool("ffmpeg")
    ffprobe = find_tool("ffprobe")

    w, h = probe(ffprobe, src)
    print(f"source: {w}x{h}")

    if w <= MAX_W and h <= MAX_H:
        print("already within 1920x1080 — stream-copying without re-encode.")
        cmd = [ffmpeg, "-hide_banner", "-y" if args.overwrite else "-n",
               "-i", str(src), "-c", "copy", str(dst)]
        return run(cmd)

    vf = (f"scale='min({MAX_W},iw)':'min({MAX_H},ih)':"
          "force_original_aspect_ratio=decrease,"
          "scale=trunc(iw/2)*2:trunc(ih/2)*2")
    cmd = [
        ffmpeg, "-hide_banner", "-y" if args.overwrite else "-n",
        "-i", str(src),
        "-vf", vf,
        "-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf),
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(dst),
    ]
    return run(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
