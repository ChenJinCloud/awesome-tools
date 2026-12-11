---
name: ego-lite-history-export
description: Export the user's ego lite (Chromium-based browser) browsing history from all local profiles into CSV/JSONL/Markdown files, read-only. Use when the user asks to export, dump, back up, or review their ego lite / 浏览器历史记录, visited sites, or browsing timeline for a date range, or needs browser history as evidence for a review or cross-check.
---

# ego lite 浏览记录导出

把 ego lite 的访问历史导出为本地结构化文件。脚本只读：先复制每个配置的 `History` 数据库再查询，不会修改或锁住正在运行的浏览器。

## 数据位置

- 根目录：`~/Library/Application Support/Citro Labs/ego lite/`
- 配置：`Default`、`Profile 1`、`Profile 2`、`Profile 3`（每个含 `History` 文件）
- 时间：Chromium 时间（1601 年起的微秒），脚本自动转为本机时区

## 使用

```bash
# 全部历史
python3 ~/.agents/skills/ego-lite-history-export/scripts/export_ego_lite_history.py

# 指定日期范围（--until 为不含当天的结束日期）
python3 ~/.agents/skills/ego-lite-history-export/scripts/export_ego_lite_history.py --since 2026-11-27 --until 2026-12-12

# 只导出某个配置
python3 ~/.agents/skills/ego-lite-history-export/scripts/export_ego_lite_history.py --profile Default

# 去掉 ?查询参数 和 #片段（减少 token、会话参数等敏感信息）
python3 ~/.agents/skills/ego-lite-history-export/scripts/export_ego_lite_history.py --strip-query

# 自定义输出目录
python3 ~/.agents/skills/ego-lite-history-export/scripts/export_ego_lite_history.py --out ~/Documents/Exports/ego-lite-history
```

默认输出到 `~/Documents/Exports/ego-lite-history/<运行时间>/`，每次运行生成一个新目录，不覆盖旧结果。

## 输出文件

| 文件 | 内容 |
|---|---|
| `visits.jsonl` | 每次访问一行：配置、时间、网址、域名、标题、跳转类型、停留秒数、来源访问 |
| `visits.csv` | 同上的表格版本 |
| `urls.csv` | 按网址汇总：窗口内访问次数、首末访问时间 |
| `summary.md` | 摘要：各配置访问数、每日访问数、访问最多的域名 |
| `manifest.json` | 导出时间、时间范围、各配置的 `History` 文件 SHA-256、总数 |

## 工作流程

1. 运行脚本（默认全量；用户给了日期范围就加 `--since` / `--until`）。
2. 读取 `manifest.json` 确认每个配置都有 `visits_exported`，且时间范围符合要求。
3. 向用户汇报：总访问数、时间范围、各配置数量、输出目录路径。需要分析时再读 `summary.md` 或按需筛选 `visits.jsonl`，不要一次性把全部文件塞进上下文。
4. 如需与其他记录交叉验证，按日期或域名过滤 `visits.jsonl`。

## 注意事项

- 输出包含完整网址、标题与访问时间，属于高度敏感的个人数据：不要上传、不要公开、不要粘贴到外部服务。
- 脚本只读取 `History`，不读取 Cookies、Login Data 等凭据文件。
- 若 ego lite 之后新增配置目录，脚本会自动发现（只要目录里有 `History` 文件）。
- 若运行报错 `profile root not found`，说明 ego lite 未安装或数据目录已变更，用 `--base` 指定新路径。
- Chromium 的 `History` 只包含本机记录；已在浏览器里清除的历史不会出现。
