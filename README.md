# Awesome Tools

[English](README.md) | [简体中文](README.zh-CN.md)

Jin Chen's public toolbox: my own reusable Agent Skills and utility scripts, plus curated third-party Skills and tools I actually use in production workflows.

- **My tools (`skills/` & `scripts/`)** — source code lives here as the canonical public source.
- **Curated picks (`curated/`)** — field-tested third-party Skills, tools, and capability notes. Links, install commands, and boundaries only — never copied third-party source code.
- **Standalone productized pipelines** — multi-skill systems packaged for external adoption live in their own repositories (e.g., [ai-product-content-distribution-skills](https://github.com/ChenJinCloud/ai-product-content-distribution-skills)).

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

Router Skills orchestrate multiple atomic capabilities or decision gates into a repeatable end-to-end path:

| Router Skill | What It Orchestrates | Depends On |
| --- | --- | --- |
| [universal-methodology](skills/universal-methodology/SKILL.md) | Moves vague or high-stakes tasks through scoping, planning, QA, and closeout (v1.2) | — |
| [product-deep-research](skills/product-deep-research/SKILL.md) | Multi-module product & company research pipeline (up to 8 modules compiled into one report) | — |

> Productized multi-skill workflow maintained in its own repo: [ai-product-content-distribution-skills](https://github.com/ChenJinCloud/ai-product-content-distribution-skills).

## 2. My Tools (Self-Authored Skills & Scripts)

All Skills use a flat `skills/<skill-name>/SKILL.md` layout so you can install any single Skill directly or link it into `~/.agents/skills/` / `~/.codex/skills/`.

### Writing & Publishing
- [jike-painpoint-content](skills/jike-painpoint-content/SKILL.md) — turn solved pain points into evidence-bounded, platform-neutral methodology drafts.
- [wechat-public-account-format](skills/wechat-public-account-format/README.md) — convert local Markdown to inline-CSS HTML for the WeChat Official Account editor.

### Visual & Brand
- [chenjin-brand-xiaohongshu](skills/chenjin-brand-xiaohongshu/SKILL.md) — design original 3:4 portrait Xiaohongshu brand cards with editable HTML/CSS and PNG export ([README](skills/chenjin-brand-xiaohongshu/README.md)).
- [x-post-3x4-capture](skills/x-post-3x4-capture/SKILL.md) — capture native X posts as compact 3:4 portrait PNGs for Xiaohongshu.
- [calm-mint-pencil-cover](skills/calm-mint-pencil-cover/SKILL.md) — generate a consistent calm mint-green colored-pencil article cover style.

### Agent Ops & Personal System
- [agent-os-global](skills/agent-os-global/SKILL.md) — apply local Agent OS governance protocol to non-trivial agent work.
- [agent-os-operation](skills/agent-os-operation/SKILL.md) — operate or audit an Agent OS governance project.
- [codex-closeout-archive](skills/codex-closeout-archive/SKILL.md) — close and archive a Codex conversation as a traceable process asset.
- [daily-log](skills/daily-log/SKILL.md) — create or update daily logs and basic maintenance records.
- [open-methodology-md](skills/open-methodology-md/SKILL.md) — open the latest methodology Markdown document in a local reader.

### Growth & Business
- [creator-pricing](skills/creator-pricing/SKILL.md) — evaluate YouTube creator sponsorship pricing and negotiation posture.

### Small Scripts
- [video-resize-1080p](scripts/video-resize-1080p/README.md) — resize any video to fit within 1920×1080 with one command (consolidated from standalone repo).
- See [scripts/README.md](scripts/README.md) for conventions.

## 3. Curated Third-Party Skills & Tools

- [Curated Third-Party Skills](curated/skills.md) — upstream links, install commands, and field notes.
- [Curated Third-Party Tools](curated/tools.md) — apps, CLIs, and workflow utilities I rely on.
- Capability & collection notes in `curated/notes/`:
  - [Personal System Skills Overview](curated/notes/personal-system-skills.md)
  - [Private WeChat Archive Capability and Post-Export Uses](curated/notes/macos-wechat-export-capability.md) *(capability boundary & uses only; implementation stays private)*

## Principles & Maintenance

- **Public boundary:** No private data, credentials, account IDs, raw exports, or local absolute paths.
- **Single-language default:** New Skills, scripts, and curated entries may be written in English or Chinese directly; bilingual companions (`.zh-CN.md`) are optional, not mandatory.
- **No copied third-party code:** Third-party Skills and tools belong in `curated/` with links and install commands only.
- **Single source of truth:** Private or project-specific routers reference atomic Skills here by name instead of copying them.

## License

MIT for self-authored content in this repository. See [LICENSE](LICENSE) ([中文参考](LICENSE.zh-CN.md)). Linked third-party projects retain their own licenses.
