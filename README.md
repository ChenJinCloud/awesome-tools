# Awesome Tools

[English](README.md) | [简体中文](README.zh-CN.md)

Jin Chen's public toolbox: my own reusable Agent Skills and utility scripts, plus curated third-party Skills and tools I actually use in production workflows.

- **My tools (`skills/` & `scripts/`)** — source code lives here as the canonical public source (27 Skills + 1 CLI script).
- **Curated picks (`curated/`)** — field-tested third-party Skills, tools, and capability notes. Links, install commands, and boundaries only — never copied third-party source code.
- **Standalone productized harness** — composable multi-skill systems and workspace templates packaged for external adoption live in their own repositories (e.g., [content-growth-harness](https://github.com/ChenJinCloud/content-growth-harness)).

## Structure

```text
awesome-tools/
├── manifest.json          # Machine-readable index (atomic vs router, dependencies)
├── skills/                # Self-authored public Skills (flat layout, npx skills add compatible)
├── scripts/               # Self-authored standalone small scripts
├── curated/
│   ├── skills.md          # Curated third-party Agent Skills (links + install commands)
│   ├── tools.md           # Curated third-party tools & CLIs
│   └── notes/             # Deep capability notes (e.g. private capability boundaries)
└── docs/                  # Repository consolidation records & design history
```

## 1. End-to-End Workflows (Routers)

Router Skills orchestrate multi-stage decisions, pipelines, or quality gates:

| Router Skill | What It Orchestrates |
| --- | --- |
| [universal-methodology](skills/universal-methodology/SKILL.md) | Moves vague or high-stakes tasks through scoping, planning, QA, and closeout (v1.2) |
| [product-deep-research](skills/product-deep-research/SKILL.md) | Multi-module product & company research pipeline (up to 8 fact-checked modules into one deliverable) |
| [launch-impact-research](skills/launch-impact-research/SKILL.md) | Cross-platform launch impact, user demand, and stage KPI research with coverage baselines |
| [vibe-product-craft](skills/vibe-product-craft/SKILL.md) | Vibe Coding product & UI craft workflow (HTML prototype, anti-AI-slop polish, keyboard UX, local-first) |
| [skill-evolution](skills/skill-evolution/SKILL.md) | Evidence-driven self-iteration loop for hardening Agent Skills into deterministic rules/scripts/tests |

> Composable content trust & acquisition harness maintained as a standalone GitHub Template repo: [content-growth-harness](https://github.com/ChenJinCloud/content-growth-harness).

## 2. My Tools (Self-Authored Skills & Scripts)

All Skills use a flat `skills/<skill-name>/SKILL.md` layout so you can install any single Skill directly or link it into `~/.agents/skills/` / `~/.codex/skills/`.

### Writing, Titles & Publishing
- [cn-article-title](skills/cn-article-title/SKILL.md) — generate and filter concise single-sentence Chinese titles for long-form articles without clickbait.
- [jike-painpoint-content](skills/jike-painpoint-content/SKILL.md) — turn solved pain points into evidence-bounded, platform-neutral methodology drafts.
- [product-pr-story](skills/product-pr-story/SKILL.md) — turn real pain points and hands-on product tests into grounded narrative PR stories.
- [plain-language-business-communication](skills/plain-language-business-communication/SKILL.md) — clear, rigorous, high-density business communication, executive updates, and decision memos.
- [wechat-public-account-format](skills/wechat-public-account-format/README.md) — convert local Markdown to inline-CSS HTML for the WeChat Official Account editor.
- [onepage-pdf](skills/onepage-pdf/SKILL.md) — render Markdown/text into a verifiably single-page A4 PDF via headless Chrome.
- [space-document-format-check](skills/space-document-format-check/SKILL.md) — audit and fix ChatGPT Space text document formatting issues.

### Visual & Brand
- [personal-ip-cover](skills/personal-ip-cover/SKILL.md) — generate consistent high-res covers (2.35:1 / 1:1 / 3:4 / 16:9) with saved brand presets and auto color-sampled scrims.
- [chenjin-brand-xiaohongshu](skills/chenjin-brand-xiaohongshu/SKILL.md) — design original 3:4 portrait Xiaohongshu brand cards (HTML/CSS & SVG modes) with PNG export ([README](skills/chenjin-brand-xiaohongshu/README.md)).
- [x-post-3x4-capture](skills/x-post-3x4-capture/SKILL.md) — capture native X posts as compact 3:4 portrait PNGs for Xiaohongshu.
- [calm-mint-pencil-cover](skills/calm-mint-pencil-cover/SKILL.md) — generate a consistent calm mint-green colored-pencil article cover style.

### Research, Reading & Growth
- [weread-book-notes](skills/weread-book-notes/SKILL.md) — build structured base book notes from WeRead (metadata, full TOC, chapter visual callouts).
- [creator-pricing](skills/creator-pricing/SKILL.md) — evaluate YouTube creator sponsorship pricing and negotiation posture.

### Agent Ops & Developer Utilities
- [local-agent-activity-review](skills/local-agent-activity-review/SKILL.md) — collect a machine-wide read-only timeline of local AI agent sessions and file edits.
- [ego-lite-history-export](skills/ego-lite-history-export/SKILL.md) — read-only export of ego lite browsing history across all local profiles into CSV/JSONL/Markdown.
- [github-notification-check](skills/github-notification-check/SKILL.md) — audit unread GitHub notifications and pending repository/org invitations.
- [mac-reminders-task-planner](skills/mac-reminders-task-planner/SKILL.md) — turn natural-language requests into bounded task plans in macOS Apple Reminders.
- [agent-os-global](skills/agent-os-global/SKILL.md) — apply local Agent OS governance protocol to non-trivial agent work.
- [agent-os-operation](skills/agent-os-operation/SKILL.md) — operate or audit an Agent OS governance project.
- [codex-closeout-archive](skills/codex-closeout-archive/SKILL.md) — close and archive a Codex conversation as a traceable process asset.
- [daily-log](skills/daily-log/SKILL.md) — create or update daily logs and basic maintenance records.
- [open-methodology-md](skills/open-methodology-md/SKILL.md) — open the latest methodology Markdown document in a local reader.

### Small Scripts
- [video-resize-1080p](scripts/video-resize-1080p/README.md) — resize any video to fit within 1920×1080 with one FFmpeg command.
- See [scripts/README.md](scripts/README.md) for conventions.

## 3. Curated Third-Party Skills & Tools

- [Curated Third-Party Skills](curated/skills.md) — upstream links, install commands, and field notes.
- [Curated Third-Party Tools](curated/tools.md) — apps, CLIs, and workflow utilities I rely on.
- Capability & collection notes in `curated/notes/`:
  - [Personal System Skills Overview](curated/notes/personal-system-skills.md)
  - [Private WeChat Archive Capability and Post-Export Uses](curated/notes/macos-wechat-export-capability.md) *(capability boundary & uses only; implementation stays private)*

## Principles & Maintenance

- **Public boundary:** No private data, credentials, account IDs, raw exports, or local absolute paths.
- **Single-language default:** New Skills, scripts, and curated entries may be written in English or Chinese directly; bilingual companions (`.zh-CN.md`) are optional.
- **No copied third-party code:** Third-party Skills and tools belong in `curated/` with links and install commands only.
- **Single source of truth:** Private or project-specific routers reference atomic Skills here by name instead of copying them.

## License

MIT for self-authored content in this repository. See [LICENSE](LICENSE) ([中文参考](LICENSE.zh-CN.md)). Linked third-party projects retain their own licenses.
