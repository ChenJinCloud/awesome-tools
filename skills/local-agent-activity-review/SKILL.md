---
name: local-agent-activity-review
description: Collect a machine-wide, read-only timeline of local AI agent sessions and file changes across Codex, Orbital, DeepSeek Harness, Cursor, Antigravity, Claude, Grok Bot, and Muse, then attribute filesystem changes to agent edits for cross-checking against Persome. Use when the user asks to review what local agents did, which files changed on this Mac, or to cross-check agent activity with Persome.
---

# 全机本地 Agent 操作回顾

汇总本机多个 AI Agent 的会话记录、文件编辑日志和磁盘文件变化，并尝试把磁盘变化归因到具体 Agent，方便与 **Persome** 桌面/屏幕记录做交叉验证。脚本全程只读，不会修改任何日志、数据库或业务文件。

## 覆盖范围

| Agent | 本地数据源 |
|---|---|
| Codex | `~/.codex/sessions/**/rollout-*.jsonl`（含 `apply_patch` 文件编辑） |
| Claude | `~/.claude/projects/**/*.jsonl`（含 `Write`/`Edit`/`MultiEdit`/`NotebookEdit`） |
| Cursor | `~/.cursor/projects/*/agent-transcripts/**/*.jsonl`（含 `Write`/`StrReplace`/`Delete`） |
| Orbital | `~/Library/Application Support/Orbital/scratch/orbital/sessions/*.jsonl` |
| DeepSeek Harness | `~/.dsh/sessions/*/session-*/session.*.jsonl.zstd` |
| Antigravity | `~/.gemini/antigravity-cli/conversation_summaries.db`（复制后只读查询） |
| Grok Bot | `~/.grok/agent-host-daemon/sessions` 与 `~/Library/Application Support/Grok Bot/dune-reliability/sessions` |
| Muse | `~/Library/Application Support/Muse` 与 `~/.muse`（探针，有数据自动采集） |

磁盘扫描默认覆盖：`~/Documents`、`~/01-global-growth-system`、`~/03-shared-source-library`、`~/04-agent-context-core`、`~/Library/Application Support/Orbital/scratch`（可用 `--root` 追加目录）。

## 使用方法

```bash
# 默认回顾近 14 天
python3 ~/.agents/skills/local-agent-activity-review/scripts/collect_agent_activity.py

# 指定日期范围（--until 为不含当天的结束日）
python3 ~/.agents/skills/local-agent-activity-review/scripts/collect_agent_activity.py --since 2026-11-27 --until 2026-12-12

# 追加扫描目录或调整归因时间容差（默认 ±10 分钟）
python3 ~/.agents/skills/local-agent-activity-review/scripts/collect_agent_activity.py --root ~/Projects --tolerance-min 15

# 只看 Agent 日志，跳过磁盘扫描
python3 ~/.agents/skills/local-agent-activity-review/scripts/collect_agent_activity.py --no-fs
```

默认输出到 `~/Documents/Exports/agent-activity/<运行时间>/`：
- `sessions.csv`：各 Agent 会话清单（时间、工作目录、标题/首条指令、事件数）
- `edits.csv`：从 Agent 日志抽取的文件编辑明细
- `file_changes.csv`：磁盘文件变化及归因结果（`attributed` / `unattributed`）
- `summary.md`：按 Agent、目录汇总的可读报告
- `manifest.json`：运行参数与统计

## 与 Persome 交叉验证流程

1. 运行脚本生成指定时间窗口的报告，先读 `summary.md`。
2. 针对同一时间范围调用 Persome MCP（`get_today_brief` / `recent_activity` / `search`）获取桌面活动与会话记录。
3. 对比三类差异：
   - **日志有、Persome 无**：后台跑的 CLI/子 Agent 任务或 Persome 未覆盖的时间段。
   - **Persome 有、日志无**：网页端 AI（ChatGPT/Claude Web/YouMind 等）或未落盘的桌面客户端操作。
   - **磁盘有变化但 `unattributed`**：用户手动编辑、Shell 脚本直接写入，或上述日志未覆盖的工具改动，优先核对 `summary.md` 里的未归因目录。
