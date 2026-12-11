# Output Format Conventions

All research files use Obsidian-style markdown. This makes them work as a real Obsidian vault: graph view, backlinks, search, properties, all functional. Files also degrade gracefully in standard markdown viewers (callouts render as blockquotes; wikilinks become plain text but stay readable).

## YAML Frontmatter

Required on every file:

```yaml
---
title: [Human-readable title]
type: [research | moc | synthesis | daily-pulse]
module: [1, 2-3, 4, 4b, 5, 6, 7, 8]   # for research files; omit for moc/synthesis/daily
date-created: YYYY-MM-DD
date-updated: YYYY-MM-DD
status: [in-progress | complete | living-doc]
tags:
  - <product-slug>/research
  - <topic-tag>
---
```

Optional fields:
- `aliases` — alternate file names for search
- `cssclasses` — Obsidian CSS hooks

## Wikilinks

Cross-reference other files with `[[filename]]`:

- File reference: `[[03-growth-motion]]`
- Heading anchor: `[[03-growth-motion#Sub-mechanisms]]`
- Display alias: `[[Steph Ango|kepano]]` (renders as "kepano", links to Steph Ango)
- People notes (often unfilled): `[[Person Name]]` — these become "red links" the user can click later to create atomic notes

Filename in `[[...]]` must match the actual file's name (without `.md`). Obsidian resolves by name across the whole vault, so subdirectory doesn't matter for resolution.

## Callouts

Six types, each for a specific purpose:

```markdown
> [!info] One-liner / summary
> Use at the top of every research file as TL;DR (always include after H1).

> [!quote] Original quote with attribution
> "..." — [Person Name](URL)

> [!important] Key takeaway
> Use for the central insight of a section. Sparingly — overuse loses signal.

> [!warning] Fact correction or assumption challenged
> Use when surfacing an error in the original brief or PRD. Critical: don't hide corrections silently — readers need to see what was wrong.

> [!danger] Strategic threat or anti-pattern
> Use for "do NOT do X" or "if you ignore this, you lose". Highest weight; use rarely.

> [!tip] Practical advice
> Use for actionable recommendations.
```

Standard blockquote (`>`) is fine for ordinary citations or commentary. Reserve callouts for emphasis.

## File naming

Use numbered prefixes for ordering. Filenames may be in either English or the output language.

**English** (more portable for sharing):
```
00-MOC.md
01-founders-philosophy.md
02-timeline-business-model.md
03-growth-engine.md
04-use-case-map.md
05-extensibility-ecosystem.md  (skip if extensibility == "None")
06-community-kol-network.md
07-competitive-landscape.md
08-risks-ceiling.md
<your-product>-decisions.md   (only if user provided lens)
```

**Chinese** (matches Chinese output):
```
00-MOC.md
01-创始人与哲学.md
02-时间线与商业模式.md
03-增长引擎.md
04-用例图谱.md
05-生态扩展性.md
06-社区与KOL网络.md
07-竞争格局.md
08-风险与天花板.md
<your-product>-决策清单.md
```

Pick one convention per vault and stick with it.

## Tables

Use for structured comparisons. Keep columns ≤ 6, rows ≤ 25 for readability. Common uses:

- Pricing matrix (Module 2-3)
- Top plugins/apps (Module 5)
- Archetype matrix (Module 4b)
- Competitor overview (Module 7)
- KOL tier list (Module 6)

Use markdown alignment (`|---|`, `|:---|`, `|---:|`, `|:---:|`) when scanning would benefit.

## Sources section

Every file ends with `## Sources`:

```markdown
## Sources

### Verified (primary)
- [Founder blog post](https://...)
- [Pricing page](https://...)
- [HN launch thread](https://...)

### Secondary (cited but third-party)
- [BigGo Finance ARR estimate](https://...)
- [Wikipedia article](https://...)

### Failed / unreachable
- Reddit r/<sub> direct fetch refused
- X/Twitter requires login
- HN Algolia returned empty
```

Be honest about gaps. Never list a source you didn't actually fetch.

## MOC structure

The MOC at `00-MOC.md` is the entry point. Structure:

```markdown
---
title: <Product> Research · MOC
type: moc
date-created: <date>
date-updated: <date>
status: ongoing | complete
tags: [<product-slug>/research, moc]
---

# <Product> Research · Map of Content

> [!info] About this research
> [why this research exists, what's in scope, what's out]

## Product classification (Phase 0)

- **Funding**: [Indie / VC-backed / etc.]
- **Growth motion**: [PLG / Sales-led / etc.]
- **Extensibility**: [Plugin / API / None / etc.]

## File structure

```
<product>/
├── research/        # cold-start one-off modules
└── daily/           # hot-start ongoing pulse (separate)
```

## Progress

| Module | Status | File |
|---|---|---|
| 1 · Founders & Philosophy | ✅ | [[01-founders-philosophy]] |
| ...

## Recommended reading order

**Express (15 min)**
1. [[<key module>]]
2. [[<your-product>-decisions]] (if exists)

**Build intuition (60 min)**
[ordered list]

**Deep read (half day)**
[ordered list]

## Key people

- [[Person 1]] - role
- [[Person 2]] - role

## Key numbers (verified vs inferred)

| Number | Source type |
|---|---|

## Already-corrected facts

> [!warning]
> List of every assumption challenged during research.

## Tags

#research #<topic> ...
```

## Synthesis structure (only with lens)

If the user provided a lens product, generate `<your-product>-decisions.md`:

```markdown
---
title: <Your-product> Decision List
type: synthesis
date-created: <date>
status: living-doc
tags: [<your-product>/decisions, synthesis]
---

# <Your-product> Decision List

> [!info] How to use this doc
> [explanation]

## ❌ Anti-targets

| # | Decision | Source |
|---|---|---|

## ✅ Core decisions

### Growth
| # | Decision | Source |
|---|---|---|

### Product architecture
| # | Decision | Source |
|---|---|---|

### Business
| # | Decision | Source |
|---|---|---|

## 💎 Differentiation points

### 1. [Point]
> [!info] Solves
> [problem]
[explanation]

## 🎯 Wedge selection

### Top 3 archetypes
1. [archetype + reasoning]
...

### Cross-cutting wedge (if any)
[orthogonal axis like geography, language, tech stack]

### Avoid
- [archetype to avoid + reasoning]

## 🚦 Pace / urgency

> [!tip] [pacing principle]

> [!danger] [urgency principle if any]

## Open questions

- [ ] [unresolved item with link to module]

## Related

- Index → [[00-MOC]]
- [other modules]
```

## Daily reports (separate from research)

If running ongoing community pulse reports, save to `<product>/daily/<YYYY-MM-DD>.md`:

```markdown
---
title: Community Pulse · YYYY-MM-DD
type: daily-pulse
date: YYYY-MM-DD
status: complete
tags:
  - <product-slug>/research
  - daily
---

# Community Pulse · YYYY-MM-DD

> [!info] About this report
> Daily roundup of new threads, KOL posts, and signals from the {PRODUCT} community.

## 🔥 Top posts

## 💢 Pain points / new signals

## 🔌 Ecosystem moves

## 👀 KOL voices

## 🎯 Implications [if lens]

## ⚠️ Source status
[what was reachable / what wasn't]
```

Daily reports are intentionally separate from `research/` — research is cold-start once-off, daily is hot-start ongoing. Different frequency, different shape.

## Length budgets recap

| File | Target chars (Chinese) | Target chars (English) |
|---|---|---|
| Module 1 | 1500-2200 | 4500-6500 |
| Module 2-3 | 2200-3200 | 6500-9500 |
| Module 4 (growth engine) | 4000-5500 | 12000-16500 |
| Module 4b (use cases) | 2500-3500 | 7500-10500 |
| Module 5 (ecosystem) | 2500-3500 | 7500-10500 |
| Module 6 (community) | 2800-4000 | 8500-12000 |
| Module 7 (competitors) | 3500-4500 | 10500-13500 |
| Module 8 (risks) | 2500-3500 | 7500-10500 |
| MOC | 800-1500 | 2500-4500 |
| Synthesis (with lens) | 1500-3000 | 4500-9000 |

Rule of thumb: English ~3x Chinese chars for similar information density.
