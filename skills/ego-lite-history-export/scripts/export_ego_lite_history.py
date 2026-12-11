#!/usr/bin/env python3
"""Export ego lite (Chromium-based) browsing history from every local profile.

Read-only: each profile's `History` SQLite file is copied to a temporary
directory (together with its journal) before it is queried, so the running
browser is never touched.

Usage:
  python3 export_ego_lite_history.py                       # full history
  python3 export_ego_lite_history.py --since 2026-11-27     # from a local date
  python3 export_ego_lite_history.py --since 2026-12-01 --until 2026-12-08
  python3 export_ego_lite_history.py --profile "Default" --out ~/Documents/x
  python3 export_ego_lite_history.py --strip-query          # drop ?query and #fragment

Output (inside <out>/<run-id>/):
  visits.jsonl    one JSON object per visit, chronological
  visits.csv      same rows as CSV (spreadsheet friendly)
  urls.csv        one row per URL with aggregated visit counts
  summary.md      human-readable overview (per day, per domain)
  manifest.json   run metadata: time range, counts, source DB hashes
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

EGO_BASE = Path.home() / "Library/Application Support/Citro Labs/ego lite"
DEFAULT_OUT = Path.home() / "Documents/Exports/ego-lite-history"

# Chromium stores times as microseconds since 1601-01-01 UTC.
CHROME_EPOCH = datetime(1601, 1, 1, tzinfo=timezone.utc)

# Core transition types (low byte of `transition`).
TRANSITION_NAMES = {
    0: "link",
    1: "typed",
    2: "auto_bookmark",
    3: "auto_subframe",
    4: "manual_subframe",
    5: "generated",
    6: "auto_toplevel",
    7: "form_submit",
    8: "reload",
    9: "keyword",
    10: "keyword_generated",
}


def chrome_to_local(us: int) -> datetime:
    """Convert a Chromium timestamp (us since 1601) to a local-timezone datetime."""
    utc = CHROME_EPOCH + timedelta(microseconds=us)
    return utc.astimezone()


def local_date_to_chrome(text: str, end_of_day: bool = False) -> int:
    """Convert a local YYYY-MM-DD (or ISO datetime) into a Chromium timestamp."""
    if len(text) == 10:
        local = datetime.strptime(text, "%Y-%m-%d").astimezone()
        if end_of_day:
            local = local + timedelta(days=1)
    else:
        local = datetime.fromisoformat(text)
        if local.tzinfo is None:
            local = local.astimezone()
    utc = local.astimezone(timezone.utc)
    return int((utc - CHROME_EPOCH).total_seconds() * 1_000_000)


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def discover_profiles(base: Path, wanted: list[str] | None) -> list[tuple[str, Path]]:
    """Return (profile_name, History path) for every profile that has a History DB."""
    if not base.exists():
        raise SystemExit(f"ego lite profile root not found: {base}")
    profiles: list[tuple[str, Path]] = []
    for child in sorted(base.iterdir()):
        history = child / "History"
        if not child.is_dir() or not history.is_file():
            continue
        name = display_name(child) or child.name
        if wanted and child.name not in wanted and name not in wanted:
            continue
        profiles.append((child.name, history))
    if not profiles:
        raise SystemExit("no matching ego lite profile with a History database was found")
    return profiles


def display_name(profile_dir: Path) -> str | None:
    """Best-effort friendly profile name from the Preferences file."""
    prefs = profile_dir / "Preferences"
    try:
        data = json.loads(prefs.read_text(encoding="utf-8"))
        return data.get("profile", {}).get("name") or None
    except Exception:
        return None


def copy_history(history: Path, tmp_dir: Path) -> Path:
    """Copy History (and its rollback journal, if any) so the live DB is never opened."""
    dst = tmp_dir / history.parent.name.replace(" ", "_") / "History"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(history, dst)
    journal = history.with_name("History-journal")
    if journal.exists():
        shutil.copy2(journal, dst.with_name("History-journal"))
    return dst


def clean_url(url: str, strip_query: bool) -> str:
    if not strip_query:
        return url
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def query_profile(db_path: Path, profile: str, start_us: int, end_us: int, strip_query: bool):
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            """
            SELECT v.id, v.visit_time, v.transition, v.visit_duration,
                   u.url, u.title, u.visit_count, u.typed_count, v.from_visit
            FROM visits v JOIN urls u ON v.url = u.id
            WHERE v.visit_time >= ? AND v.visit_time < ?
            ORDER BY v.visit_time
            """,
            (start_us, end_us),
        ).fetchall()
    finally:
        conn.close()

    records = []
    for (visit_id, vt, transition, duration, url, title, vcount, tcount, from_visit) in rows:
        local = chrome_to_local(vt)
        core = (transition or 0) & 0xFF
        records.append(
            {
                "profile": profile,
                "visit_id": visit_id,
                "visit_time": local.isoformat(timespec="seconds"),
                "url": clean_url(url, strip_query),
                "domain": urlsplit(url).netloc,
                "title": title or "",
                "transition": TRANSITION_NAMES.get(core, str(core)),
                "visit_duration_s": round((duration or 0) / 1_000_000, 1),
                "url_total_visits": vcount,
                "url_typed_count": tcount,
                "from_visit_id": from_visit or 0,
            }
        )
    return records


def write_outputs(out_dir: Path, visits: list[dict], manifest: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    with (out_dir / "visits.jsonl").open("w", encoding="utf-8") as fh:
        for row in visits:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    fields = list(visits[0].keys()) if visits else ["profile", "visit_time", "url", "title"]
    with (out_dir / "visits.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(visits)

    # One row per (profile, url) with aggregated counts from this export window.
    per_url: dict[tuple[str, str], dict] = {}
    for row in visits:
        key = (row["profile"], row["url"])
        entry = per_url.setdefault(
            key,
            {
                "profile": row["profile"],
                "url": row["url"],
                "title": row["title"],
                "domain": row["domain"],
                "visits_in_window": 0,
                "first_visit": row["visit_time"],
                "last_visit": row["visit_time"],
                "url_total_visits": row["url_total_visits"],
            },
        )
        entry["visits_in_window"] += 1
        entry["last_visit"] = row["visit_time"]
        if row["title"]:
            entry["title"] = row["title"]
    with (out_dir / "urls.csv").open("w", encoding="utf-8", newline="") as fh:
        url_fields = [
            "profile", "url", "title", "domain", "visits_in_window",
            "first_visit", "last_visit", "url_total_visits",
        ]
        writer = csv.DictWriter(fh, fieldnames=url_fields)
        writer.writeheader()
        writer.writerows(sorted(per_url.values(), key=lambda r: r["last_visit"], reverse=True))

    write_summary(out_dir / "summary.md", visits, manifest)
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def write_summary(path: Path, visits: list[dict], manifest: dict) -> None:
    per_day = Counter(v["visit_time"][:10] for v in visits)
    per_domain = Counter(v["domain"] for v in visits)
    per_profile = Counter(v["profile"] for v in visits)

    lines = [
        "# ego lite 浏览记录导出摘要",
        "",
        f"- 导出时间：{manifest['exported_at']}",
        f"- 时间范围：{manifest['window']['since'] or '最早'} ~ {manifest['window']['until'] or '现在'}",
        f"- 访问记录总数：{len(visits)}",
        f"- 不同网址数：{len({v['url'] for v in visits})}",
        f"- 去除查询参数：{'是' if manifest['strip_query'] else '否'}",
        "",
        "## 各配置文件",
        "",
        "| 配置 | 访问数 |",
        "|---|---|",
    ]
    lines += [f"| {p} | {c} |" for p, c in per_profile.most_common()]
    lines += ["", "## 每日访问数", "", "| 日期 | 访问数 |", "|---|---|"]
    lines += [f"| {d} | {c} |" for d, c in sorted(per_day.items())]
    lines += ["", "## 访问最多的域名（前 30）", "", "| 域名 | 访问数 |", "|---|---|"]
    lines += [f"| {d} | {c} |" for d, c in per_domain.most_common(30)]
    lines += [
        "",
        "> 注意：本文件与 visits.jsonl 含完整网址，可能包含登录态相关参数或个人信息，请勿直接公开。",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--since", help="local start date/datetime, e.g. 2026-11-27")
    parser.add_argument("--until", help="local end date (exclusive day), e.g. 2026-12-12")
    parser.add_argument("--profile", action="append", help="profile dir name or display name (repeatable)")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help=f"output root (default: {DEFAULT_OUT})")
    parser.add_argument("--base", default=str(EGO_BASE), help="ego lite user-data root")
    parser.add_argument("--strip-query", action="store_true", help="remove ?query and #fragment from URLs")
    args = parser.parse_args()

    start_us = local_date_to_chrome(args.since) if args.since else 0
    end_us = local_date_to_chrome(args.until, end_of_day=False) if args.until else 2**62

    profiles = discover_profiles(Path(args.base).expanduser(), args.profile)
    now = datetime.now().astimezone()
    run_id = now.strftime("%Y%m%d-%H%M%S")
    out_dir = Path(args.out).expanduser() / run_id

    visits: list[dict] = []
    sources = []
    with tempfile.TemporaryDirectory(prefix="ego-history-") as tmp:
        tmp_dir = Path(tmp)
        for name, history in profiles:
            copied = copy_history(history, tmp_dir)
            rows = query_profile(copied, name, start_us, end_us, args.strip_query)
            visits.extend(rows)
            sources.append(
                {
                    "profile_dir": name,
                    "profile_name": display_name(history.parent),
                    "history_sha256": sha256_of(history),
                    "visits_exported": len(rows),
                }
            )
            print(f"[ok] {name}: {len(rows)} visits", file=sys.stderr)

    visits.sort(key=lambda r: r["visit_time"])
    manifest = {
        "exported_at": now.isoformat(timespec="seconds"),
        "run_id": run_id,
        "window": {"since": args.since, "until": args.until},
        "strip_query": args.strip_query,
        "total_visits": len(visits),
        "unique_urls": len({v["url"] for v in visits}),
        "first_visit": visits[0]["visit_time"] if visits else None,
        "last_visit": visits[-1]["visit_time"] if visits else None,
        "sources": sources,
        "read_only": True,
    }
    write_outputs(out_dir, visits, manifest)
    print(json.dumps({"out_dir": str(out_dir), "total_visits": len(visits)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
