#!/usr/bin/env python3
"""Collect a machine-wide, read-only timeline of local AI agent activity and file changes.

Covers:
  - Codex            ~/.codex/sessions/**/rollout-*.jsonl
  - Claude           ~/.claude/projects/**/*.jsonl
  - Cursor           ~/.cursor/projects/*/agent-transcripts/**/*.jsonl
  - Orbital          ~/Library/Application Support/Orbital/scratch/orbital/sessions/*.jsonl
  - DeepSeek Harness ~/.dsh/sessions/*/session-*/session.*.jsonl(.zstd)
  - Antigravity      ~/.gemini/antigravity-cli/conversation_summaries.db
  - Grok Bot         ~/.grok/agent-host-daemon/sessions & ~/Library/Application Support/Grok Bot/dune-reliability/sessions
  - Muse             ~/Library/Application Support/Muse & ~/.muse (probe)

Also scans local filesystem roots for files whose mtime falls in the window,
attributes them to recorded agent edits within a configurable time tolerance,
and highlights unattributed changes for cross-checking against Persome.

Read-only: never modifies logs, SQLite DBs, or scanned files.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import unquote

HOME = Path.home()
DEFAULT_OUT = HOME / "Documents/Exports/agent-activity"

CODEX_DIR = HOME / ".codex/sessions"
CLAUDE_DIR = HOME / ".claude/projects"
CURSOR_DIR = HOME / ".cursor/projects"
ORBITAL_DIR = HOME / "Library/Application Support/Orbital/scratch/orbital/sessions"
DSH_DIR = HOME / ".dsh/sessions"
ANTIGRAVITY_DB = HOME / ".gemini/antigravity-cli/conversation_summaries.db"
GROK_DIRS = [
    HOME / ".grok/agent-host-daemon/sessions",
    HOME / "Library/Application Support/Grok Bot/dune-reliability/sessions",
]
MUSE_DIRS = [
    HOME / "Library/Application Support/Muse",
    HOME / ".muse",
]

DEFAULT_ROOTS = [
    HOME / "Documents",
    HOME / "01-global-growth-system",
    HOME / "03-shared-source-library",
    HOME / "04-agent-context-core",
    HOME / "Library/Application Support/Orbital/scratch",
]

SKIP_DIR_NAMES = {
    "node_modules", ".git", ".next", ".turbo", "dist", "build", "__pycache__",
    ".venv", "venv", ".cache", "DerivedData", "Pods", ".obsidian", ".trash",
}
SKIP_PATH_PARTS = ("/Library/Mobile Documents/", "/Library/Caches/")
MAX_FS_ENTRIES = 250_000

PATCH_RE = re.compile(r"\*\*\* (Add|Update|Delete) File: ([^\\\n\"]+)")
CLAUDE_EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
CURSOR_EDIT_TOOLS = {"Write", "StrReplace", "Delete"}
TEXT_PREVIEW = 80


def parse_ts(value: str | None) -> datetime | None:
    if not value or not isinstance(value, str):
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else dt.astimezone()


def local_iso(dt: datetime | None) -> str:
    return dt.astimezone().isoformat(timespec="seconds") if dt else ""


def file_mtime(path: Path) -> datetime:
    return datetime.fromtimestamp(path.stat().st_mtime).astimezone()


def clean_cwd(value: str | None) -> str:
    if not value:
        return ""
    return unquote(value[7:]) if value.startswith("file://") else value


def resolve_path(raw: str, cwd: str) -> str:
    raw = raw.strip().strip('"').strip("'")
    if raw.startswith("~"):
        raw = os.path.expanduser(raw)
    if not os.path.isabs(raw) and cwd:
        raw = os.path.join(cwd, raw)
    return os.path.normpath(raw)


def text_of_content(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            item["text"] for item in content
            if isinstance(item, dict) and isinstance(item.get("text"), str)
        )
    return ""


def is_real_user_text(text: str) -> bool:
    s = text.strip()
    return bool(s) and not s.startswith(("<environment_context", "<user_instructions", "# AGENTS", "<INSTRUCTIONS"))


def preview(text: str) -> str:
    return " ".join(text.split())[:TEXT_PREVIEW]


def iter_jsonl(path: Path):
    try:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield line, json.loads(line)
                except json.JSONDecodeError:
                    continue
    except OSError as exc:
        print(f"[warn] cannot read {path}: {exc}", file=sys.stderr)


def in_window(dt: datetime | None, since: datetime, until: datetime) -> bool:
    return dt is not None and since <= dt < until


def collect_codex(since, until, mtime_floor, stats):
    sessions, edits = [], []
    if not CODEX_DIR.exists():
        return sessions, edits
    for path in CODEX_DIR.rglob("rollout-*.jsonl"):
        try:
            if file_mtime(path) < mtime_floor:
                continue
        except OSError:
            continue
        stats["codex_files"] += 1
        sid, cwd, title = path.stem, "", ""
        first_ts, last_ts, n = None, None, 0
        for line, obj in iter_jsonl(path):
            kind = obj.get("type")
            if kind == "session_meta":
                p = obj.get("payload", {})
                sid = p.get("id") or sid
                cwd = clean_cwd(p.get("cwd"))
                continue
            if kind != "response_item":
                continue
            p = obj.get("payload", {})
            ts = parse_ts(obj.get("timestamp"))
            if p.get("type") == "message" and p.get("role") == "user" and not title:
                t = text_of_content(p.get("content"))
                if is_real_user_text(t):
                    title = preview(t)
            if not in_window(ts, since, until):
                continue
            first_ts = first_ts or ts
            last_ts = ts
            n += 1
            if p.get("type") in ("custom_tool_call", "function_call") and "File: " in line:
                for action, raw in PATCH_RE.findall(line):
                    edits.append({"agent": "codex", "time": ts, "action": action.lower(),
                                  "raw_path": raw.strip(), "cwd": cwd, "session_id": sid,
                                  "ts_source": "event", "source_file": str(path)})
                    stats["codex_edits"] += 1
        if n:
            sessions.append({"agent": "codex", "session_id": sid, "cwd": cwd, "title": title,
                             "start": first_ts, "end": last_ts, "events": n, "source_file": str(path)})
    return sessions, edits


def collect_claude(since, until, mtime_floor, stats):
    sessions, edits = [], []
    if not CLAUDE_DIR.exists():
        return sessions, edits
    for path in CLAUDE_DIR.rglob("*.jsonl"):
        try:
            if file_mtime(path) < mtime_floor:
                continue
        except OSError:
            continue
        stats["claude_files"] += 1
        sid, cwd, title = path.stem, "", ""
        first_ts, last_ts, n = None, None, 0
        for _, obj in iter_jsonl(path):
            cwd = cwd or obj.get("cwd", "") or ""
            msg = obj.get("message") or {}
            if obj.get("type") == "user" and not title:
                t = text_of_content(msg.get("content"))
                if is_real_user_text(t):
                    title = preview(t)
            ts = parse_ts(obj.get("timestamp"))
            if not in_window(ts, since, until):
                continue
            first_ts = first_ts or ts
            last_ts = ts
            n += 1
            content = msg.get("content")
            if isinstance(content, list):
                for b in content:
                    if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") in CLAUDE_EDIT_TOOLS:
                        inp = b.get("input") or {}
                        target = inp.get("file_path") or inp.get("notebook_path")
                        if target:
                            edits.append({"agent": "claude", "time": ts, "action": b["name"].lower(),
                                          "raw_path": target, "cwd": cwd, "session_id": sid,
                                          "ts_source": "event", "source_file": str(path)})
                            stats["claude_edits"] += 1
        if n:
            sessions.append({"agent": "claude", "session_id": sid, "cwd": cwd, "title": title,
                             "start": first_ts, "end": last_ts, "events": n, "source_file": str(path)})
    return sessions, edits


def collect_cursor(since, until, mtime_floor, stats):
    sessions, edits = [], []
    if not CURSOR_DIR.exists():
        return sessions, edits
    for path in CURSOR_DIR.glob("*/agent-transcripts/**/*.jsonl"):
        try:
            mtime = file_mtime(path)
        except OSError:
            continue
        if mtime < mtime_floor:
            continue
        stats["cursor_files"] += 1
        project = path.relative_to(CURSOR_DIR).parts[0]
        sid, title, n_tool = path.stem, "", 0
        for _, obj in iter_jsonl(path):
            content = (obj.get("message") or {}).get("content")
            if obj.get("role") == "user" and not title:
                t = text_of_content(content)
                if is_real_user_text(t):
                    title = preview(re.sub(r"<[^>]+>", " ", t))
            if isinstance(content, list):
                for b in content:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        n_tool += 1
                        if b.get("name") in CURSOR_EDIT_TOOLS:
                            target = (b.get("input") or {}).get("path")
                            if target and in_window(mtime, since, until):
                                edits.append({"agent": "cursor", "time": mtime, "action": b["name"].lower(),
                                              "raw_path": target, "cwd": project, "session_id": sid,
                                              "ts_source": "approx_file_mtime", "source_file": str(path)})
                                stats["cursor_edits"] += 1
        if in_window(mtime, since, until):
            sessions.append({"agent": "cursor", "session_id": sid, "cwd": project, "title": title,
                             "start": mtime, "end": mtime, "events": n_tool, "source_file": str(path)})
    return sessions, edits


def collect_orbital(since, until, mtime_floor, stats):
    sessions = []
    if not ORBITAL_DIR.exists():
        return sessions
    for path in ORBITAL_DIR.glob("*.jsonl"):
        try:
            if file_mtime(path) < mtime_floor:
                continue
        except OSError:
            continue
        stats["orbital_files"] += 1
        name, target, first_ts, last_ts, n = "", "", None, None, 0
        for _, obj in iter_jsonl(path):
            if obj.get("event") == "session_start":
                name = obj.get("name", "") or name
                target = obj.get("pinned_target", "") or target
            if obj.get("role") == "meta" and obj.get("name"):
                name = obj["name"]
            ts = parse_ts(obj.get("timestamp"))
            if not in_window(ts, since, until):
                continue
            first_ts = first_ts or ts
            last_ts = ts
            n += 1
        if n:
            sessions.append({"agent": f"orbital->{target or 'unknown'}", "session_id": path.stem,
                             "cwd": "", "title": preview(name), "start": first_ts, "end": last_ts,
                             "events": n, "source_file": str(path)})
    return sessions


def collect_dsh(since, until, mtime_floor, stats):
    sessions = []
    if not DSH_DIR.exists():
        return sessions
    has_zstd = shutil.which("zstd") is not None
    for ws_dir in DSH_DIR.iterdir():
        if not ws_dir.is_dir():
            continue
        ws_name = ws_dir.name.strip("-").replace("-", "/")
        for sdir in ws_dir.glob("session-*"):
            if not sdir.is_dir():
                continue
            zfiles = sorted(sdir.glob("session*.jsonl*"))
            target = zfiles[-1] if zfiles else sdir
            try:
                mtime = file_mtime(target)
            except OSError:
                continue
            if not in_window(mtime, since, until):
                continue
            stats["dsh_sessions"] += 1
            title = ""
            if has_zstd and target.suffix == ".zstd":
                try:
                    proc = subprocess.run(["zstd", "-dc", str(target)], capture_output=True, text=True, timeout=3)
                    for line in proc.stdout.splitlines()[:40]:
                        if '"role":"user"' in line or '"title"' in line:
                            try:
                                obj = json.loads(line)
                                title = preview(str(obj.get("title") or obj.get("content") or ""))
                                if title:
                                    break
                            except Exception:
                                pass
                except Exception:
                    pass
            sessions.append({"agent": "deepseek-harness", "session_id": sdir.name, "cwd": "/" + ws_name,
                             "title": title, "start": mtime, "end": mtime, "events": 1,
                             "source_file": str(target)})
    return sessions


def collect_antigravity(since, until, stats):
    sessions = []
    if not ANTIGRAVITY_DB.exists():
        return sessions
    with tempfile.TemporaryDirectory(prefix="agy-db-") as tmp:
        dst = Path(tmp) / "conversation_summaries.db"
        shutil.copy2(ANTIGRAVITY_DB, dst)
        for ext in ("-wal", "-shm"):
            src_ext = Path(str(ANTIGRAVITY_DB) + ext)
            if src_ext.exists():
                shutil.copy2(src_ext, Path(str(dst) + ext))
        try:
            conn = sqlite3.connect(f"file:{dst}?mode=ro", uri=True)
            rows = conn.execute(
                "SELECT conversation_id, title, preview, step_count, last_modified_time, workspace_uris, agent_name "
                "FROM conversation_summaries"
            ).fetchall()
            conn.close()
        except Exception as exc:
            print(f"[warn] antigravity db read error: {exc}", file=sys.stderr)
            return sessions
    for cid, title, prev, steps, lmt, uris, aname in rows:
        ts = parse_ts(str(lmt))
        if not in_window(ts, since, until):
            continue
        stats["antigravity_sessions"] += 1
        sessions.append({
            "agent": f"antigravity({aname})" if aname else "antigravity",
            "session_id": cid, "cwd": clean_cwd(uris),
            "title": preview(title or prev or ""),
            "start": ts, "end": ts, "events": steps or 1,
            "source_file": str(ANTIGRAVITY_DB),
        })
    return sessions


def collect_dir_sessions(name, dirs, since, until, stats, stat_key):
    sessions = []
    for base in dirs:
        if not base.exists():
            continue
        for item in base.iterdir():
            try:
                mtime = file_mtime(item)
            except OSError:
                continue
            if not in_window(mtime, since, until):
                continue
            stats[stat_key] += 1
            sessions.append({
                "agent": name, "session_id": item.name, "cwd": str(base),
                "title": "", "start": mtime, "end": mtime, "events": 1,
                "source_file": str(item),
            })
    return sessions


def collect_fs(roots, since, until):
    rows, seen = [], 0
    for root in roots:
        if not root.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(root, onerror=lambda e: None):
            if any(part in dirpath for part in SKIP_PATH_PARTS):
                dirnames[:] = []
                continue
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES and not d.startswith(".")]
            for name in filenames:
                if name.startswith("."):
                    continue
                full = os.path.join(dirpath, name)
                seen += 1
                if seen > MAX_FS_ENTRIES:
                    print("[warn] filesystem scan capped; narrow --root or dates", file=sys.stderr)
                    return rows
                try:
                    st = os.stat(full)
                except OSError:
                    continue
                mtime = datetime.fromtimestamp(st.st_mtime).astimezone()
                if in_window(mtime, since, until):
                    rows.append({"path": full, "mtime": mtime, "size": st.st_size, "root": str(root)})
    return rows


def attribute(fs_rows, edits, tolerance: timedelta):
    by_path = defaultdict(list)
    for e in edits:
        resolved = resolve_path(e["raw_path"], "" if os.path.isabs(os.path.expanduser(e["raw_path"])) else e["cwd"])
        e["path"] = resolved
        by_path[resolved].append(e)
    for row in fs_rows:
        matches = [
            e for e in by_path.get(os.path.normpath(row["path"]), [])
            if abs(row["mtime"] - e["time"]) <= tolerance
        ]
        row["attribution"] = "attributed" if matches else "unattributed"
        row["agents"] = sorted({m["agent"] for m in matches})
        row["sessions"] = sorted({m["session_id"] for m in matches})
    return fs_rows


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (local_iso(v) if isinstance(v, datetime) else v) for k, v in r.items()})


def summarize(out: Path, sessions, edits, fs_rows, stats, args, since, until):
    agent_counts = Counter(s["agent"].split("->")[0].split("(")[0] for s in sessions)
    edit_by_agent = Counter(e["agent"] for e in edits)
    edit_dirs = Counter(os.path.dirname(e["path"]) for e in edits)
    fs_total = len(fs_rows)
    attributed = sum(1 for r in fs_rows if r["attribution"] == "attributed")
    unattr_dirs = Counter(os.path.dirname(r["path"]) for r in fs_rows if r["attribution"] == "unattributed")

    lines = [
        "# 全机本地 Agent 操作回顾",
        "",
        f"- 生成时间：{datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"- 时间范围：{since.astimezone().date()} ~ {until.astimezone().date()}（不含结束日）",
        f"- Agent 会话：{len(sessions)} 个；日志内文件编辑：{len(edits)} 条；磁盘文件变化：{fs_total} 个",
        f"- 磁盘变化归因：已匹配 agent 编辑 {attributed} 个（{(attributed / fs_total * 100 if fs_total else 0):.0f}%），未匹配 {fs_total - attributed} 个",
        "",
        "## 各 Agent 会话数",
        "",
        "| Agent | 会话数 |",
        "|---|---|",
    ]
    lines += [f"| {a} | {c} |" for a, c in agent_counts.most_common()]
    lines += ["", "## 日志内文件编辑次数", "", "| Agent | 编辑次数 |", "|---|---|"]
    lines += [f"| {a} | {c} |" for a, c in edit_by_agent.most_common()]
    lines += ["", "## Agent 编辑最多的目录（前 15）", "", "| 目录 | 次数 |", "|---|---|"]
    lines += [f"| `{d}` | {c} |" for d, c in edit_dirs.most_common(15)]
    lines += ["", "## 未归因磁盘变化最多的目录（前 15，优先与 Persome 交叉验证）", "", "| 目录 | 文件数 |", "|---|---|"]
    lines += [f"| `{d}` | {c} |" for d, c in unattr_dirs.most_common(15)]
    lines += ["", "## 覆盖与限制", ""]
    lines += [f"- {k}: {v}" for k, v in sorted(stats.items())]
    lines += [
        f"- 归因容差：±{args.tolerance_min} 分钟；扫描目录：{', '.join(str(r) for r in args.roots_used)}",
        "- Cursor/DSH/Grok/Muse 部分日志以文件修改时间作为会话时间近似值。",
        "- 磁盘扫描仅保留每个文件最后一次修改时间；Shell 重定向写入的文件会落入未归因列表。",
        "",
    ]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--since", help="local start date/datetime (default: 14 days ago)")
    parser.add_argument("--until", help="local end date/datetime, exclusive (default: now)")
    parser.add_argument("--root", action="append", help="extra filesystem root to scan (repeatable)")
    parser.add_argument("--tolerance-min", type=int, default=10, help="attribution time tolerance in minutes")
    parser.add_argument("--no-fs", action="store_true", help="skip filesystem scan")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help=f"output root (default: {DEFAULT_OUT})")
    args = parser.parse_args()

    now = datetime.now().astimezone()
    until = datetime.strptime(args.until, "%Y-%m-%d").astimezone() if args.until and len(args.until) == 10 else (parse_ts(args.until) if args.until else now)
    since = datetime.strptime(args.since, "%Y-%m-%d").astimezone() if args.since and len(args.since) == 10 else (parse_ts(args.since) if args.since else now - timedelta(days=14))
    mtime_floor = since - timedelta(days=1)

    roots = list(DEFAULT_ROOTS) + ([Path(r).expanduser() for r in args.root] if args.root else [])
    args.roots_used = roots

    stats: Counter = Counter()
    sessions, edits = [], []
    for collector in (collect_codex, collect_claude, collect_cursor):
        s, e = collector(since, until, mtime_floor, stats)
        sessions += s
        edits += e
    sessions += collect_orbital(since, until, mtime_floor, stats)
    sessions += collect_dsh(since, until, mtime_floor, stats)
    sessions += collect_antigravity(since, until, stats)
    sessions += collect_dir_sessions("grok-bot", GROK_DIRS, since, until, stats, "grok_sessions")
    sessions += collect_dir_sessions("muse", MUSE_DIRS, since, until, stats, "muse_sessions")
    stats["total_sessions"] = len(sessions)
    stats["total_edits"] = len(edits)

    fs_rows = [] if args.no_fs else collect_fs(roots, since, until)
    fs_rows = attribute(fs_rows, edits, timedelta(minutes=args.tolerance_min))
    stats["fs_changes"] = len(fs_rows)

    run_id = now.strftime("%Y%m%d-%H%M%S")
    out = Path(args.out).expanduser() / run_id
    out.mkdir(parents=True, exist_ok=False)

    sessions.sort(key=lambda s: s["start"] or now)
    edits.sort(key=lambda e: e["time"])
    fs_rows.sort(key=lambda r: r["mtime"])

    write_csv(out / "sessions.csv", sessions, ["agent", "session_id", "cwd", "title", "start", "end", "events", "source_file"])
    write_csv(out / "edits.csv", edits, ["agent", "time", "action", "path", "session_id", "ts_source", "source_file"])
    write_csv(out / "file_changes.csv", fs_rows, ["mtime", "path", "size", "attribution", "agents", "sessions", "root"])
    summarize(out, sessions, edits, fs_rows, stats, args, since, until)
    (out / "manifest.json").write_text(json.dumps({
        "run_id": run_id,
        "window": {"since": local_iso(since), "until": local_iso(until)},
        "tolerance_min": args.tolerance_min,
        "roots": [str(r) for r in roots] if not args.no_fs else [],
        "stats": dict(stats),
        "read_only": True,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"out_dir": str(out), **dict(stats)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
