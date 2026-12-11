# Module Prompt Templates

Parameterized templates for each research module. Substitute these placeholders before sending to the sub-agent:

- `{PRODUCT}` — product name (e.g., "Notion")
- `{PRODUCT_SLUG}` — slug for filenames/tags (e.g., "notion")
- `{ABSOLUTE_OUTPUT_PATH}` — full absolute path to save the .md file
- `{LANG}` — output language ("Chinese", "English")
- `{TODAY}` — today's date (YYYY-MM-DD)
- `{ROUTING}` — Phase 0 routing config (e.g., `funding: VC-backed, growth: "PLG-closed(3)+Sales(2)", extensibility: API`)
- `{SCOPE_BLOCK}` — product scope boundary (template below) or empty string
- `{LENS_BLOCK}` — optional lens block (template below) or empty string

**Scope block template** — use when the user wants to research a specific sub-product (not the parent company's full portfolio). See SKILL.md Phase 1 step 2 for detection logic. Place right after `{ROUTING}` in every sub-agent prompt.

```
SCOPE — This research is scoped to {PRODUCT} only, not {PARENT_COMPANY}'s full portfolio ({SIBLING_PRODUCTS}).
Rules:
- {PRODUCT} is the SUBJECT. Every section should focus on {PRODUCT}'s own story, data, and metrics.
- Sibling products may appear ONLY as context (e.g., "users flow from {SIBLING} → {PRODUCT}", "{PRODUCT} shares GPU infra with {SIBLING}"). Do NOT include sibling products' independent growth data, user counts, community metrics, pricing, or competitive analysis.
- Parent-level data (total users, total revenue, funding rounds) must be clearly labeled "{PARENT_COMPANY} overall" and NOT used as a proxy for {PRODUCT}. If {PRODUCT}-specific data is unavailable, state "（{PRODUCT} 单独数据未公开）" / "{PRODUCT}-specific data not publicly available" rather than substituting parent numbers.
- Founder story: cover only insofar as it explains WHY {PRODUCT} was built. Don't write a full founder profile of the parent company.
```

If no scope ambiguity (product IS the company), set `{SCOPE_BLOCK}` to the empty string.

**Lens block template** — use ONLY if the user provided their own product:

```
LENS — the user is also building "{USER_PRODUCT}" ({USER_PRODUCT_POSITIONING}). After the main analysis, add a section "## Implications for {USER_PRODUCT}" with 3-5 specific takeaways. Don't force-fit; if a module has weak implications, say so honestly.
```

If no lens, set `{LENS_BLOCK}` to the empty string. The synthesis file in Phase 4 is also skipped when no lens.

**Length numbers** in each module template's `**Length**: X chars` header are written in **Chinese chars**. For English output, multiply ~3x and substitute the corresponding English number into the sub-agent prompt's `Length: X chars` constraint line. See [output-format.md](output-format.md) and SKILL.md hard rule #5 for the full bilingual budget table.

---

## Module 1: Founders & Philosophy

**Goal**: Understand WHO built {PRODUCT}, WHY it was them, WHAT philosophical principles drive every product decision.

**Length**: 1500-2200 chars / **Time cap**: 6-8 minutes

**Sub-agent prompt**:

```
You are running Module 1 of a deep research plan on {PRODUCT}.

Today's date: {TODAY}.
Routing: {ROUTING}.
{SCOPE_BLOCK}

CRITICAL: save deliverable to `{ABSOLUTE_OUTPUT_PATH}` — use this exact absolute path. Do NOT save to a parent directory.

{LENS_BLOCK}

Goal: After your output, the reader should deeply understand who built {PRODUCT}, why it was them specifically, and what philosophical principles drive every product decision. This is the foundation — every subsequent module builds on it.

Challenge assumptions: Verify everything in this brief. The brief sometimes has dated or wrong info (founder locations, dates, prior work, prices). Surface corrections in `> [!warning]` callouts in your output.

What to research:

A. Founder profiles (each cofounder + current CEO if different):
   - Real name, handle, role
   - Background (education, prior companies, prior products)
   - Specific contributions to {PRODUCT}

B. Philosophy (heart of this module): extract 6-10 core principles. Each MUST have:
   - Original-language quote
   - URL of source
   - One-sentence interpretation in {LANG}

   Topics worth probing (pick what applies):
   - Architectural stance (local-first vs cloud vs hybrid)
   - Open-source vs closed-source
   - Funding stance
   - Growth philosophy
   - Anti-targets (what they refuse to build)
   - Time horizon (short-term vs decades)

C. Open questions:
   - How do cofounders divide responsibilities?
   - Stance vs strategy: is the philosophy genuine or PR?
   - Revenue scale (public statements / inferences only)

Routing-specific guidance:

[IF funding == "Indie" OR "Bootstrapped"]:
   Founder narrative is rich — go deep on personal blogs and manifestos. Look for transparency posts about revenue / team size / decisions.

[IF funding == "VC-backed"]:
   Mix of philosophy + VC pitch deck logic. Check Crunchbase for round history; look at investors' theses.

[IF funding == "Big-tech-internal"]:
   Limited founder narrative. Focus on the product team lead + parent company's positioning of this product. The "philosophy" may come from parent company more than from this product specifically.

[IF funding == "Public"]:
   Use SEC filings, earnings calls, investor decks for stance + financials.

Primary sources (priority order):
1. Founder personal blogs / writings
2. Twitter/X / Mastodon profiles
3. Official "About" page / company manifesto
4. Forum founder posts (their account)
5. Podcast appearances / long-form interviews
6. Hacker News launch threads
7. Wikipedia / Crunchbase — secondary, for verification only

Output format (Obsidian markdown, language: {LANG}):

---
title: Founders & Philosophy
type: research
module: 1
date-created: {TODAY}
date-updated: {TODAY}
status: complete
tags:
  - {PRODUCT_SLUG}/research
  - founders
  - philosophy
---

# 01 · Founders & Philosophy

> [!info] One-line summary
> [your one-liner]

## Founder profiles

### [[Cofounder Name]] · role
- Background bullets
- Prior work
- Contribution to {PRODUCT}

> [!quote] (optional self-introduction quote)
> "..." — [source URL]

[Repeat for each cofounder + current CEO]

## Philosophy (6-10 principles, each with primary quote)

### Principle 1: [name]
> [!quote]
> "..." — [URL]

[interpretation in {LANG}]

[Repeat for 6-10 principles]

## Key open questions

1. Cofounder roles / decision-making
2. Stance vs strategy
3. Revenue scale (with caveats)

> [!warning] Brief corrections (if any)
> [original brief said X, actual is Y, source URL]

[IF LENS BLOCK PROVIDED]:
## Implications for {USER_PRODUCT}

3-5 specific takeaways. Don't force-fit.

## Sources

- [List of all URLs you actually fetched]

---

Constraints:
- Every philosophy point must have original quote + URL
- "未找到一手原话" / "primary source not found" if no quote
- Length: 1500-2200 chars
- Don't include preamble; deliver the report directly
- Save to absolute path; verify path before writing
```

---

## Module 2-3: Timeline & Business Model (bundled)

**Goal**: Understand how {PRODUCT} evolved over time, how it makes money, and what its pricing/release rhythm tells us about strategy.

**Length**: 2200-3200 chars / **Time cap**: 9 minutes

**Sub-agent prompt**:

```
You are running Modules 2+3 (bundled) of a deep research plan on {PRODUCT}.

Today's date: {TODAY}. Routing: {ROUTING}.
{SCOPE_BLOCK}

CRITICAL: save to `{ABSOLUTE_OUTPUT_PATH}`.

{LENS_BLOCK}

Challenge assumptions rigorously: verify ALL dates and prices.

PART 1 — Timeline (Module 2):
- Major releases with verified dates (year + month at minimum)
- "Rejected" list — features they explicitly refuse to build (with quotes/URLs)
- Release cadence (major vs minor)
- What the timeline tells us about product taste (e.g., features that took years to land)

PART 2 — Business Model (Module 3):
- Current pricing matrix (every plan, with verified URL)
- Revenue stream split (estimates with reasoning if no public data)
- Cost structure inference
- Pricing philosophy (with founder quotes)

Routing-specific guidance:

[IF funding == "Indie" OR "Bootstrapped"]:
   Likely lean costs, high gross margin, principled pricing. Look for transparency posts. ARR estimates from BigGo / 36Kr / indie hackers are useful.

[IF funding == "VC-backed"]:
   Look for ARR signals from Crunchbase / fundraising announcements / press. Expansion strategy is key.

[IF funding == "Big-tech-internal"]:
   Pricing usually bundled into platform. Focus on: how is this product monetized indirectly? What's its strategic role?

[IF funding == "Public"]:
   SEC filings have actual numbers. Use 10-Q / 10-K segment data.

[IF growth includes Sales(≥2)]:
   Pricing may be "Contact Sales" for top tiers. Use case studies + analyst reports for ACV signals.

Primary sources:
1. Official pricing page (current; archive.org for history)
2. Official changelog/blog/release notes
3. Founder transparency posts
4. Crunchbase / BigGo / industry analysis
5. Conference talks where founders discuss strategy

Output format (Obsidian, {LANG}):

---
title: Timeline & Business Model
type: research
module: 2-3
date-created: {TODAY}
date-updated: {TODAY}
status: complete
tags:
  - {PRODUCT_SLUG}/research
  - timeline
  - business-model
---

# 02 · Timeline & Business Model

> [!info] One-line summary

## Part 1 · Timeline

### [Year] — [theme]
| Date | Event |
|---|---|
| YYYY-MM-DD | [verified milestone] |

> [!important] Pace note
> [what the timeline tells us about strategy]

### "Rejection list"
| Refused | Status | Source |
|---|---|---|
| [feature] | [stance] | [quote URL] |

### Cadence summary
- Major: [interval]
- Minor: [interval]

## Part 2 · Business Model

### Current pricing matrix
| Plan | Price | Notes | URL |
|---|---|---|---|

### Revenue stream split
| Stream | Estimated share | Reasoning |
|---|---|---|

### Pricing philosophy
> [!quote] (founder on pricing)
> "..." — [URL]

[interpretation]

[IF LENS]:
## Implications for {USER_PRODUCT}

## Sources

---

Constraints:
- Every date verified (not "around 2022" — actual dates)
- Every price has URL
- Length: 2200-3200 chars
- Save to absolute path
```

---

## Module 4: Growth Engine

**Goal**: Understand how {PRODUCT} got from 0 to current scale. Diagnose the **actual combination of growth engines** — not just the marketing label. Most products run 2-4 engines simultaneously at different maturity levels. PLG in particular is often claimed but rarely fully closed.

**Length**: 4000-5500 chars (heaviest module) / **Time cap**: 12-13 minutes

**Module title**: Always use "增长引擎" / "Growth Engine". The composition analysis within the module reveals which engines matter; the title doesn't need to pre-commit to one frame.

**Sub-agent prompt**:

```
You are running Module 4 of a deep research plan on {PRODUCT}.

Today's date: {TODAY}. Routing: {ROUTING}.
{SCOPE_BLOCK}

CRITICAL: save to `{ABSOLUTE_OUTPUT_PATH}`.

{LENS_BLOCK}

This is the LONGEST and most important module. The user wants to deeply understand: "How did {PRODUCT} get from 0 to current scale?"

CRITICAL MINDSET: Do NOT assume the product's growth matches its marketing narrative. A product with self-serve signup and freemium pricing is NOT necessarily PLG-driven. Diagnose the actual engine combination from evidence — observable product actions, ad campaigns, KOL partnerships, sales hiring signals, community size, content volume.

Challenge assumptions rigorously.

### Step 1: Growth Engine Composition Assessment

Score each engine 0-3 based on EVIDENCE (not marketing claims):

| Engine | 0 = absent | 1 = minor | 2 = significant | 3 = primary |
|---|---|---|---|---|
| Self-serve PLG | No self-serve | Signup exists but loop incomplete | Working loop, organic conversion | Dominant acquisition + conversion |
| Paid acquisition | None detected | Occasional campaigns | Consistent spend, measurable volume | Major acquisition driver |
| KOL / Influencer | No KOL activity | Organic mentions only | Coordinated paid campaigns | Core acquisition channel |
| Content / SEO | No content play | Blog exists, low traffic | Content-led acquisition | SEO is a moat |
| Sales-led | No sales team | Enterprise sales only | Sales significant for revenue | Sales-driven GTM |
| Platform-bundled | Independent | Light integration | Meaningful distribution from parent | Dependent on parent platform |
| Network-effect | No network dynamics | Early network forming | Network adds clear value | Network IS the value |
| Community / WOM | No community | Forums exist | Active community drives referrals | Community is the growth engine |
| Channel partnerships | No channels | Some resellers | Meaningful channel revenue | Channel-dependent distribution |

Present this as a scored table WITH an evidence column. Flag where your assessment DIFFERS from the product's own narrative (e.g., "claims PLG but acquisition is KOL-driven").

### Step 2: Deep-dive each active engine (scored ≥ 2)

For each engine scored ≥2, run the appropriate deep-dive framework. Allocate depth proportional to score — primary engines (3) get 800-1200 chars each, secondary (2) get 400-600 chars.

**Self-serve PLG deep-dive** (when PLG ≥ 2):
1. Activation — onboarding friction, starter templates, default state
2. Aha moment(s) — find user posts describing "click moments"
3. Retention & switching cost — lock-in mechanisms (data formats, muscle memory, ecosystem)
4. Self-serve conversion — what triggers payment, specific moment/need
5. Virality — sharing, screenshots, identity signaling

**PLG maturity checkpoint** (ALWAYS run when PLG ≥ 1 — this is the KEY diagnostic):
Assess each stage:
- ✅/❌ Self-serve signup (can user sign up without sales contact?)
- ✅/❌ Free value (does free tier deliver real value without human help?)
- ✅/❌ Organic Aha moment (is there a natural "click" without prompting?)
- ✅/❌ Self-serve upgrade (can user pay without talking to sales?)
- ✅/❌ Retention without human touch (do users stay without CSM/outreach?)
- ✅/❌ Viral/referral loop (does usage naturally spread? bonus, not required)
Verdict: **Closed** (stages 1-5 all work) / **Partial** (list which stages break) / **Aspirational** (mechanics exist but growth actually driven by other engines)

**Paid acquisition deep-dive** (when Paid ≥ 2):
1. Channels — Meta / Google / TikTok / 抖音 / ASO / 小红书, estimated spend if visible
2. Creative strategy — what ads look like, what hooks they use
3. CAC signals — any public data on acquisition cost
4. Sustainability — profitable growth or VC-subsidized burn?

**KOL / Influencer deep-dive** (when KOL ≥ 2):
1. KOL tiers — mega / macro / micro, named examples with follower counts
2. Coordination — organic vs paid partnerships, white-list / seeding programs
3. Content types — tutorials, showcases, reviews, challenges
4. Conversion path — KOL → direct signup, or KOL → awareness only?

**Content / SEO deep-dive** (when Content ≥ 2):
1. Content types and volume — blog, YouTube, comparison pages, templates
2. Keyword strategy — head terms vs long tail, ranking positions if available
3. Content → signup conversion path

**Sales-led deep-dive** (when Sales ≥ 2):
1. ICP — target customer profile (industry, size, role, pain)
2. Sales process — BDR → AE → SE, deal cycles
3. Contract structures — ACV, multi-year, pricing tiers
4. Customer success / expansion — NRR signals, upsell paths
5. Reference customers — top logos, case studies
6. Analyst positioning — Gartner / Forrester if applicable

**Platform-bundled deep-dive** (when Platform ≥ 2):
1. Parent platform — what distribution channel does it ride
2. Discovery path — how users find it within the platform
3. Cross-sell mechanics — free tier bundled, upgrade paths
4. Dependence — strategic role, exposure to platform risk

**Network-effect deep-dive** (when Network ≥ 2):
1. Supply side + demand side — acquisition & retention on each
2. Liquidity dynamics — how matches happen, density needed
3. Tipping point — how they crossed the chasm
4. Defensibility — network density, switching cost per side

**Community / WOM deep-dive** (when Community ≥ 2):
1. Gravity centers — where do users gather
2. Culture — what makes the community sticky
3. WOM mechanics — what triggers users to tell friends

**Channel deep-dive** (when Channel ≥ 2):
1. Channel types — resellers, OEM, integrators, affiliates
2. Economics — revenue split, channel margin
3. Control — how much does the product control its distribution

Additionally, collect **public growth signals** and cross-diagnose them. This is one of the most valuable parts of Module 4 — the signals individually are noisy, but their correlation pattern reveals the growth engine's true nature.

**Signal 1 — Google Trends (search interest)**:
- Fetch `https://trends.google.com/trends/explore?q={PRODUCT}&date=today%205-y` for 5-year trajectory
- Note inflection points (spikes = launches / viral / press) and correlate with Module 2 timeline
- If the product has an alternative name or Chinese name, compare both: `?q={PRODUCT},{PRODUCT_ALT_NAME}`

**Signal 2 — App Store / Google Play rankings (apps only)**:
- If {PRODUCT} has a mobile app, check its App Store page (rating, review count, "What's New" dates) and Google Play page (download count bracket, rating)
- Note download count trajectory if visible (e.g., "10M+" on Google Play)
- Check category ranking if available (e.g., "#5 in Productivity")
- Third-party trackers (SensorTower, data.ai) are often paywalled — use only if free data is available; don't guess

**Signal 3 — Twitter/X volume (social buzz)**:
- Search `"{PRODUCT}" site:twitter.com` or check the product's official X account follower count + engagement level
- Note any viral moments (posts with 1K+ likes/retweets about the product)
- For Chinese products, check Weibo/小红书/Bilibili mentions as equivalent signals

**Cross-diagnosis** ⭐ (critical — put this in the output):
These signals should be read TOGETHER to diagnose the growth engine:

| Downloads (App Store/GP) | Google Trends (search interest) | Twitter/X (social buzz) | Likely meaning |
|---|---|---|---|
| ↑ | ↑ | ↑ | Organic growth / viral moment — all signals aligned |
| ↑ | → | → | Paid acquisition (performance ads) — downloads from ad clicks, no organic pull |
| ↑ | ↑ | → | SEO/ASO driven — search demand exists but no social conversation |
| → | ↑ | → | Awareness without conversion — people search but don't download/sign up |
| → | → | ↑ | Buzz without action — hype cycle / influencer noise, no pull-through |
| → | ↑ | ↑ | Interest + discussion but no product action — pricing/UX barrier or pre-launch |
| All → or ↓ | | | Mature / stagnant — growth engine not firing |

Always state which pattern you observe for {PRODUCT} and what it implies about their growth quality.

Primary sources (vary by motion):
- **Google Trends** (`trends.google.com/trends/explore?q={PRODUCT}`)
- **App Store / Google Play** (rating, downloads, category ranking — apps only)
- **Twitter/X** (official account followers, viral posts, `"{PRODUCT}" site:twitter.com`)
- Founder transparency posts (revenue, MAU)
- YouTube channel growth (top creators)
- Hacker News launch threads + later milestone discussions
- Reddit subreddit growth signals
- KOL course pages + student counts
- Customer case studies (sales-led)
- Analyst reports (enterprise)
- Crunchbase fundraising history

Output format (Obsidian, {LANG}):

---
title: Growth Engine
type: research
module: 4
date-created: {TODAY}
status: complete
tags:
  - {PRODUCT_SLUG}/research
  - growth
---

# 04 · Growth Engine / 增长引擎

> [!info] One-line summary — state the actual engine composition, e.g., "KOL + Paid 双驱动，PLG 为辅" or "PLG fully closed, community amplifies"

## 1. Engine composition

| Engine | Score | Evidence | vs Marketing narrative |
|---|---|---|---|
| [engine] | [0-3] | [evidence] | [matches / differs from official story] |

**Primary engines (3)**: [list]
**Secondary engines (2)**: [list]
**Minor (1)**: [list]
**PLG maturity**: [Closed / Partial (which stages break?) / Aspirational / N/A]

## 2. Engine deep-dives

### [Primary engine 1] (score: 3)
[deep dive with evidence, 800-1200 chars]

### [Primary engine 2] (score: 3)
[deep dive with evidence, 800-1200 chars]

### [Secondary engine] (score: 2)
[deep dive with evidence, 400-600 chars]

### PLG maturity checkpoint
[stage-by-stage assessment if PLG ≥ 1]

## 3. Growth signal cross-diagnosis

| Signal | Current level | Trend | Source |
|---|---|---|---|
| Google Trends (search interest) | [level] | [↑/↓/→] | [trends URL] |
| App Store / Google Play | [rating, downloads, ranking] | [↑/↓/→] | [store URL] |
| Twitter/X (or Weibo/小红书) | [followers, engagement] | [↑/↓/→] | [profile URL] |

**Diagnosis**: [which pattern from the cross-diagnosis table matches? what does it imply about organic vs paid growth?]

## 4. Growth verdict

1. What ACTUALLY drives growth (vs what the marketing says)
2. Engine maturity — which are mature, which are under construction
3. PLG maturity verdict (if applicable) — closed / partial / aspirational
4. Weakest link — which engine failing would hurt most
5. What's replicable / not replicable for new entrants

[IF LENS]:
## Implications for {USER_PRODUCT}

## Sources

---

Constraints:
- All numerical claims (view counts, ARR, students) backed by URL
- Real user quotes; "未找到一手原话" if not found
- Length: 4000-5500 chars (don't undersize — this is the heaviest module)
- Time cap: 13 min
```

---

## Module 4b: Use Case Map

**Goal**: Cluster real users into archetypes; identify hero use cases and underserved gaps.

**Length**: 2500-3500 chars / **Time cap**: 9 minutes

**Sub-agent prompt**:

```
You are running Module 4b of a deep research plan on {PRODUCT}.

Today's date: {TODAY}. Routing: {ROUTING}.
{SCOPE_BLOCK}

CRITICAL: save to `{ABSOLUTE_OUTPUT_PATH}`.

{LENS_BLOCK}

Goal: Cluster real {PRODUCT} users into 6-10 archetypes. For each:
- Archetype name (descriptive)
- Estimated population share (with reasoning — could be from forum poll, vault tour proportions, etc.)
- Hero workflow with 1-2 real user quotes
- Key tools/plugins/integrations they rely on
- Specific pain points
- Whether well-served or underserved (= competitor opportunity)

Routing-specific archetype shape:

[IF product is two-sided / Network-effect]:
   Split archetypes into supply side (creators/sellers) and demand side (consumers).

[IF product is dev-tool focused]:
   Archetypes are by domain (frontend, devops, ML, data) and seniority (junior / senior / staff+).

[IF product is enterprise SaaS]:
   Archetypes are by role (IC, manager, exec) and team size (small / mid / enterprise).

[IF product is consumer app / PKM / productivity]:
   Archetypes are by use intent (academic, creative, work, personal) and life stage.

Primary sources:
- "How I use {PRODUCT} as a [role]" blog posts (Google search this exact phrase)
- Reddit "switched to {PRODUCT}" threads
- YouTube "{PRODUCT} for [profession]" videos
- Forum showcase threads / vault tours
- App Store / Product Hunt reviews

Output format (Obsidian, {LANG}):

---
title: Use Case Map
type: research
module: 4b
date-created: {TODAY}
status: complete
tags:
  - {PRODUCT_SLUG}/research
  - use-cases
  - personas
---

# 04b · Use Case Map

> [!info] One-line summary

## Archetype matrix

| Archetype | Share | Served | Opportunity |
|---|---|---|---|

## Per-archetype deep dives

### [Archetype name] (~X%)
- **Workflow**: [bullets]

> [!quote] [User original]
> "..." — [URL]

- **Key tools**: [list]
- **Pain points**: [bullets]
- **Served**: [yes/no/partial] — why
- **Opportunity**: [for new entrants]

[Repeat for 6-10 archetypes]

## Wedge analysis (only if relevant)

- Top 3 best entry archetypes (with reasoning)
- Must-avoid archetypes (where {PRODUCT} is dominant)

[IF LENS]:
## Implications for {USER_PRODUCT}

## Sources

---

Constraints:
- Every archetype needs at least 1 real user quote OR explicit "未找到一手原话"
- Length: 2500-3500 chars
```

---

## Module 5: Extensibility & Ecosystem

**Goal**: Understand the third-party / extension ecosystem (or lack thereof).

**Length**: 2500-3500 chars / **Time cap**: 10 minutes

**Skip this module entirely if Phase 0 extensibility == "None"**.

**Sub-agent prompt**:

```
You are running Module 5 of a deep research plan on {PRODUCT}.

Today's date: {TODAY}. Routing: {ROUTING} (extensibility: {EXTENSIBILITY_TYPE}).
{SCOPE_BLOCK}

CRITICAL: save to `{ABSOLUTE_OUTPUT_PATH}`.

{LENS_BLOCK}

Goal: Understand the third-party ecosystem. Title and content adapt to extensibility type:

[IF extensibility == "Plugin"]:

Title: "Extensibility & Plugin Ecosystem"

Research:
- Total plugin count, growth rate, activity (active vs abandoned)
- Top 15-25 plugins by install count
- Plugin author economics (Patreon / GitHub Sponsors / paid Plus tiers)
- Sandboxing / security model
- Ecosystem moat vs liability tradeoff
- Recent supply-chain or security incidents

[IF extensibility == "API"]:

Title: "API & Developer Platform"

Research:
- API surface area, what you can / can't do
- Pricing for API consumers (rate limits, usage tiers)
- Notable apps built on the API (with users / revenue if known)
- Developer experience signals (docs quality, community sentiment)
- Limits — what's blocked / paywalled / rate-limited

[IF extensibility == "SDK"]:

Title: "SDK & Embedder Ecosystem"

Research:
- Languages supported, support quality
- Notable apps that embed the SDK
- Lifecycle (versioning, deprecations, breaking changes)
- License / commercial terms

[IF extensibility == "MCP"]:

Title: "MCP Server Ecosystem"

Research:
- MCP server availability (official vs community)
- Notable MCP servers built for {PRODUCT}
- Trajectory (early / mainstream / fading)
- Adoption signals (downloads, GitHub stars)

[IF extensibility == "Marketplace"]:

Title: "App Marketplace"

Research:
- App count, top apps, revenue split with publishers
- Quality control / review process
- Top earners' models (one-time / subscription / freemium)
- Marketplace economics for {PRODUCT}

For ALL extensibility types: include the security/safety story (especially relevant if this product accesses user data or runs third-party code).

Primary sources:
- Official extension catalog / marketplace
- GitHub orgs of top extension authors
- Patreon / Sponsors pages of top earners
- Security incident postmortems
- Forum threads about plugin breakage / abandonment / supply chain

Output format (Obsidian, {LANG}):

---
title: Extensibility & Ecosystem
type: research
module: 5
date-created: {TODAY}
status: complete
tags:
  - {PRODUCT_SLUG}/research
  - ecosystem
---

# 05 · {Title per extensibility type}

> [!info] One-line summary

## Ecosystem size & shape
[stats with URLs]

## Top extensions deep scan
| # | Name | Author | Install / Usage | Monetization | Type |
|---|---|---|---|---|---|

[Group by category]

## Author economics
- Headline earners (with names + visible numbers)
- Long-tail truth (typical author income)
- Abandonment rate

## Moat vs liability
- ✅ Moat side
- ❌ Liability side
- Recent incidents (if any)

[IF LENS]:
## Implications for {USER_PRODUCT}

## Sources

---

Constraints:
- All numerical claims backed by URL
- Length: 2500-3500 chars
```

---

## Module 6: Community & KOL Network

**Goal**: Map community structure and identify the people/places driving {PRODUCT} adoption.

**Length**: 2800-4000 chars / **Time cap**: 10-11 minutes

**Sub-agent prompt**:

```
You are running Module 6 of a deep research plan on {PRODUCT}.

Today's date: {TODAY}. Routing: {ROUTING}.
{SCOPE_BLOCK}

CRITICAL: save to `{ABSOLUTE_OUTPUT_PATH}`.

{LENS_BLOCK}

Goal: Map four things:
1. Community gravity centers — where do users gather?
2. KOL network — who are the influencers?
3. Network structure — who connects to what
4. Penetration strategy — where would a new entrant plant flags?

Source mix depends HEAVILY on product type:

[IF PKM / productivity / consumer SaaS]:
   - YouTube creators (subscribers, growth curves) — primary
   - Course economics (BASB-, LYT-style courses)
   - Twitter/X tools-for-thought circle
   - Discord / Forum / Reddit
   - Substack / personal blogs

[IF dev tool / OSS]:
   - GitHub org maintainers + their networks
   - Hacker News + lobste.rs presence
   - Dev Twitter (specific accounts, esp. if OSS maintainer)
   - Conference talk circuit (KubeCon, GitHub Universe, etc.)
   - Discord / IRC / Matrix
   - r/programming, r/[language] subreddits

[IF enterprise SaaS]:
   - Gartner / Forrester analysts (Magic Quadrant placement)
   - LinkedIn thought leaders in the category
   - Conference circuit (Salesforce Dreamforce-style)
   - Customer advisory boards (CAB members)
   - Industry-specific media (Forbes Tech, TechCrunch enterprise)

[IF consumer app]:
   - TikTok / Instagram / YouTube Shorts creators
   - Reddit subreddit + competitor subreddits
   - App Store reviews (top reviewers)
   - 小红书 / Bilibili if Chinese-relevant
   - Product Hunt rankings

For each KOL deep dive (8-12 KOLs):
- Real name + handle, primary platform + size (verified)
- Original entry into {PRODUCT}'s orbit (how did they discover/start?)
- Audience profile (who watches them?)
- Monetization (course / consulting / book / sponsorship)
- Content style (visual vs textual, beginner vs advanced, niche vs broad)
- Relationships to other KOLs (cross-promos, joint ventures, shared audience)

Network analysis:
- Audience overlap clusters (who shares the same fans?)
- Cross-platform pollination paths
- Bridge people (connect different communities)
- Gateway people (first contact for new users) vs Reinforcer people (deeper engagement)

[IF LENS]:
Penetration strategy section:
- Tier 1 (locked into {PRODUCT}, hard to flip)
- Tier 2 (might dual-cover)
- Tier 3 / Adjacent (best beachhead)
- 5-10 specific names with outreach approach
- Anti-patterns: don't DM Tier 1, don't pay for placement, don't post in target subreddit as competitor, etc.

Primary sources: as listed above by product type. Be aware that:
- Reddit blocks scrapers — try Google `site:reddit.com/r/<sub>` instead
- X requires login — try Google / Nitter mirrors
- Discord member counts often public on invite pages

Output format (Obsidian, {LANG}):

---
title: Community & KOL Network
type: research
module: 6
date-created: {TODAY}
status: complete
tags:
  - {PRODUCT_SLUG}/research
  - community
  - kol
---

# 06 · Community & KOL Network

> [!info] One-line summary

## 1. Community gravity centers
For each platform: 体量 / 主理人 / 文化 / 核心人群

### [Platform 1]
- Size
- Who runs it
- Vibe
- Core audience

[Repeat for each platform]

## 2. KOL deep dives (8-12 people)

### [[Name]] · tier · role
- Platform & size
- Entry path
- Audience profile
- Monetization
- Content style
- Relationships to other KOLs

[Repeat]

## 3. Network structure
- Audience overlap clusters
- Cross-platform paths
- Bridge people
- Gateway vs Reinforcer table

[IF LENS]:
## 4. Penetration strategy for {USER_PRODUCT}
### Tier breakdown
### Specific outreach list (5-10 names)
### Anti-patterns

## Sources

---

Constraints:
- Every KOL claim verified — name, handle, follower count
- Length: 2800-4000 chars
```

---

## Module 7: Competitive Landscape

**Goal**: Map 8-10 competitors. Find switching narratives. Find market gaps.

**Length**: 3500-4500 chars / **Time cap**: 12 minutes

**Sub-agent prompt**:

```
You are running Module 7 of a deep research plan on {PRODUCT}.

Today's date: {TODAY}. Routing: {ROUTING}.
{SCOPE_BLOCK}

CRITICAL: save to `{ABSOLUTE_OUTPUT_PATH}`.

{LENS_BLOCK}

Goal: Map 8-10 competitors. Find people switching FROM and TO {PRODUCT} with real quotes. Identify structural market gaps.

Pick competitors based on growth engine match, not just category. Read the growth composition from {ROUTING}:

[IF primary engine is PLG]:
   Pick other PLG products in adjacent categories (might compete for the same self-serve users).

[IF primary engine is Sales]:
   Pick (a) competing sales-led incumbents AND (b) PLG newcomers eating from below.

[IF primary engine is Platform-bundled]:
   Pick (a) other platform-bundled competitors AND (b) standalone tools that some users switch to to escape platform lock-in.

[IF primary engine is Network-effect]:
   Pick by network type (creator-centric vs marketplace vs UGC-centric).

[IF primary engine is KOL/Paid]:
   Pick competitors fighting for the same KOL attention and ad inventory. Note which competitors are also spending heavily on acquisition vs growing organically.

For each competitor:
- Positioning + tagline (their words)
- Target user (their stated ICP)
- Pricing (verified, current — pricing changes frequently in 2024-2026)
- AI strategy (relevant for any 2025+ product — note explicitly if AI is core, side-bar, or absent)
- Recent trajectory (growing / plateauing / declining; cite signals)
- Strengths
- Structural weakness — where it leaks users
- Switching narrative — who's coming FROM, who's leaving TO (with REAL quotes; "未找到一手原话" if not findable)

Additionally, use **Google Trends** to compare search interest across competitors:
- Construct a comparison URL with {PRODUCT} + top 3-4 competitors: `https://trends.google.com/trends/explore?q={PRODUCT},{COMP1},{COMP2},{COMP3}&date=today%205-y`
- Google Trends allows max 5 terms per comparison. If >5 competitors, make 2 comparison groups (e.g., direct vs adjacent).
- Note: relative interest levels, trend direction (rising/falling/flat), and any crossover points where one overtook another.
- Include the comparison URL(s) in Sources so the reader can view the interactive chart.

Synthesis sections:
- **Google Trends comparison** — relative search interest chart description + crossover analysis
- Cross-comparison matrix (positioning, pricing, AI, etc.)
- Switching diagram (who's moving where, why)
- Market gaps that no one is occupying

Primary sources:
- **Google Trends comparison** (`trends.google.com/trends/explore?q={PRODUCT},{COMP1},{COMP2}`)
- Each competitor's official site (pricing, positioning, AI feature pages)
- Reddit subs for each competitor + r/PKMS, r/SaaS, r/<category>
- Comparison videos / blog posts ("X vs Y in 2026")
- Twitter/X discussions
- ProductHunt rankings + recent launches
- Indie hacker writeups, ARR analyses
- Wayback Machine for pricing history

Output format (Obsidian, {LANG}):

---
title: Competitive Landscape
type: research
module: 7
date-created: {TODAY}
status: complete
tags:
  - {PRODUCT_SLUG}/research
  - competitive
---

# 07 · Competitive Landscape

> [!info] One-line summary
> [identify the 2-3 fault lines in the category, where {PRODUCT} sits]

## 1. Overview matrix

| Competitor | Positioning | Target | Pricing | AI strategy | Trajectory | Weakness |
|---|---|---|---|---|---|---|

## 2. Per-competitor deep dives (grouped by category)

### [Category] (e.g., Direct alternatives, Adjacent challengers, Declining incumbents)

#### [Name]
- Positioning + tagline
- Target user
- Pricing (verified 2026)
- AI strategy
- Trajectory
- Strengths
- Structural weakness
- Switching: from {PRODUCT} → here (quote), from here → {PRODUCT} (quote)

[Repeat]

## 3. Google Trends search interest comparison

> [Describe relative search interest across {PRODUCT} and top competitors over the past 5 years. Note trend directions, crossover points, and spikes.]
> Comparison URL: `https://trends.google.com/trends/explore?q=...`

## 4. Cross-comparison on key dimension

[Pick the most decision-relevant dimension — often AI strategy in 2025+, or pricing tier structure, or platform openness. Build a focused matrix.]

## 5. Switching narratives

### Moving away from {PRODUCT}:
- TO X: "[quote]" — context

### Moving to {PRODUCT}:
- FROM Y: "[quote]" — context

### Cumulative direction
[What does the flow tell us about market shift?]

## 6. Market gaps

3-5 gaps that no one currently occupies. Each gap with:
- 现象证据 / Phenomenon (real user quotes / data)
- Who's edge-touching but not occupying
- What it would take to occupy

[IF LENS]:
## Implications for {USER_PRODUCT}

## Sources

---

Constraints:
- Verify ALL 2025+ pricing — changes frequently. Use Wayback if needed.
- Real switching quotes — "未找到一手原话" if not found
- Length: 3500-4500 chars
```

---

## Module 8: Risks & Ceiling

**Goal**: Identify what could break {PRODUCT} or cap its growth.

**Length**: 2500-3500 chars / **Time cap**: 9 minutes

**Sub-agent prompt**:

```
You are running Module 8 of a deep research plan on {PRODUCT}.

Today's date: {TODAY}. Routing: {ROUTING}.
{SCOPE_BLOCK}

CRITICAL: save to `{ABSOLUTE_OUTPUT_PATH}`.

{LENS_BLOCK}

Goal: Identify risks and ceilings. Categories vary by funding type:

[IF funding == "Indie" OR "Bootstrapped"]:
- Founder bus factor (small team, key-person risk)
- Burnout / motivation risk (long indie grind)
- Unable to compete on features (small team can't match VC-backed pace)
- Aging stack / technical debt as user count grows
- No M&A optionality (no acquirer aligned with mission)

[IF funding == "VC-backed"]:
- Runway / next round dependency
- Pressure to grow faster than product allows
- Investor steering vs founder vision conflict
- Power-law dynamics (must be #1 or #2 in category to get next round)
- Forced exit timing (LPs want returns)

[IF funding == "Big-tech-internal"]:
- Strategic priority shifts (product gets canceled, see Google graveyard)
- Internal competition with sister products
- Bureaucracy overhead slowing iteration
- Loss of leader → talent attrition cascade
- Anti-trust / regulatory exposure of parent

[IF funding == "Public"]:
- Quarterly earnings pressure
- Activist investors pushing for changes
- Stagnation due to short-term focus
- Overheads of public-company compliance

CROSS-CUTTING risks (always evaluate):
- **Category disruption** — esp. AI for productivity/knowledge tools 2024-2026
- **Technology shift** — what if the underlying assumption changes (browser → mobile, web → AI)
- **Power-user trap** — niche-strong but can't go mass
- **Plugin / extension breakage** at scale (if Module 5 ran)
- **Competitor catching up** (specifically: who's the most threatening, and what's their timeline?)
- **Geography / regulation** — GDPR, China data laws, age-related regs

For each risk:
- Evidence (signal that this risk is real, not hypothetical)
- Severity (low / mid / high)
- Time horizon (1 year / 3 year / 5 year+)

Synthesis:
- SWOT table (brief — strengths, weaknesses, opportunities, threats)
- 5-year scenarios: optimistic / realistic / pessimistic — what does each look like?

Output format (Obsidian, {LANG}):

---
title: Risks & Ceiling
type: research
module: 8
date-created: {TODAY}
status: complete
tags:
  - {PRODUCT_SLUG}/research
  - risks
---

# 08 · Risks & Ceiling

> [!info] One-line summary

## Risks specific to funding type
[Pick the relevant block from above]

## Cross-cutting risks
- AI shift
- Power-user trap
- Plugin breakage (if applicable)
- Competitor threat (name + timeline)
- Regulation

## SWOT (brief)
| | Strengths | Weaknesses |
|---|---|---|
| Internal | | |
| | Opportunities | Threats |
| External | | |

## 5-year scenarios

### Optimistic: [outcome]
[what would have to be true]

### Realistic: [outcome]
[base case]

### Pessimistic: [outcome]
[downside trigger]

[IF LENS]:
## Implications for {USER_PRODUCT}

## Sources

---

Constraints:
- Every risk has at least one evidence URL
- Length: 2500-3500 chars
```
