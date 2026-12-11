---
name: weread-book-notes
description: "为微信读书指定书籍生成基础读书笔记：书籍信息、阅读目标、完整目录和按章节整理的书内视觉特殊内容。"
---

# 微信读书整本书基础笔记

用于用户要求“整本书读书笔记基础内容”“按章节提取微信读书视觉内容”或类似任务。输出重点是结构化 Markdown，不负责替用户臆造个人划线、阅读感受或行动计划。

## 依赖与边界

开始前加载并遵循：

- `weread-skills`：通过官方微信读书 Agent Gateway 获取书籍信息、`bookId` 和完整目录。
- `ego-browser`：使用 ego lite 登录态打开微信读书阅读器，进行整章连续滚动和视觉核验。

不要为这项工作调用 `web-access` 或普通 Google 搜索；官方微信读书接口和 ego lite 已覆盖所需能力。不要读取或写入用户 API key 到笔记、日志或脚本；API key 只从 `WEREAD_API_KEY` 环境变量读取。若未设置，停止并提示用户配置它。

## 输入与成功标准

输入至少包括书名；如果用户同时提供了阅读目标和目标 Markdown 路径，原样采用。若没有阅读目标，不要替用户编造，写成“待补充”。若没有目标路径：

- 在 `00-life-system` 中，先按该仓库的 `README.md`、`project.md` 和文件命名规则确定领域与落位；
- 默认使用 `references/<领域>-<书名>-读书笔记.md`，但不得绕过仓库已有文件契约；
- 已存在同名笔记时，先读取并保留已有内容，只补齐缺失的基础章节。

成功标准：

1. 书籍信息来自官方微信读书接口。
2. 完整目录保留接口返回的顺序和层级；目录中的“部分”或分隔节点保留，但只对实际章节做视觉提取。
3. 每个实际章节都经过 ego lite 的完整连续滚动扫描；章节正文是虚拟加载的，不能只看当前视口。
4. 视觉特殊内容在每章内先按视觉类型归类，再按阅读顺序整理；不记录划线日期和位置，不单独创建 Action 栏。
5. 不把未扫描、未加载或无法辨认的内容写成已确认事实；在章节末注明“未完成扫描”或“未能确认”及原因。

## 质量分层与模型分工

把结果分成三层，避免把模型摘要误当成原始事实：

- **事实层**：书籍信息、`bookId`、深链和目录，只接受官方接口回包。
- **证据层**：章节标题、滚动高度、最终滚动位置、文本行、样式、视觉标记和截图，只接受 ego lite 当前页面的实际结果。
- **整理层**：视觉内容的分类、去重和忠实概括由模型完成；必须以事实层和证据层为依据，不能补写未看到的内容。

模型质量主要影响整理层。因此，先让浏览器完成逐章提取并保存中间结果，再让模型基于中间结果写 Markdown；不要边滚动边凭记忆直接写最终笔记。遇到疑似视觉内容、图示节点或文本重建不确定时，放入“待确认”而不是猜测。

## 可借鉴的开源实现

目前没有发现一个开源项目直接覆盖“微信读书整本书视觉特殊内容提取并生成结构化笔记”的完整闭环，但以下项目提供了可复用的工程模式：

- [`weread-omni`](https://github.com/teng-lin/weread-omni)：提供微信读书的 CLI、SDK 和 Agent Skill，命令支持 JSON 输出，并包含书籍信息、目录和划线读取。它是非官方项目；本 Skill 仍以官方 `weread-skills` 为事实来源，只有在本机已经安装且用户明确允许时，才可把其只读 JSON 作为加速或交叉核对，不自动安装、不调用写入命令。
- [`obsidian-wechatreading-highlights-sync`](https://github.com/EZDevEr/obsidian-wechatreading-highlights-sync)：提供本地增量同步、模板校验、同步日志和保留用户手写区域的做法。本 Skill 借鉴“增量补齐、保留原文、失败不覆盖”的原则，但不采用其 Obsidian 专用模板。
- [`textbook-to-note`](https://github.com/drpwchen/textbook-to-note)：将机械解析、图表质量门禁、章节引用检查与模型综合分开，并强调 token 节约和每条结论可回溯。本 Skill 将其转化为“逐章原始证据 → 视觉标记清单 → 最终摘要 → 完整性校验”的四阶段流程。
- [`weread-insight-skill`](https://github.com/Eleven1111/weread-insight-skill)：把单条划线当作证据并区分用户问题、来源文本和模型推断，适合后续解释单条划线；它不是整本书导出工具，不作为本 Skill 的主流程依赖。

不把旧版基于 Cookie/内嵌浏览器的微信读书工具或普通 EPUB 阅读器当作本任务的直接解决方案：它们能提供阅读、目录或划线能力，但不能证明当前微信读书页面的视觉特殊内容已完整提取。

## 工作流

### 1. 获取书籍信息与目录

使用 `weread-skills` 的能力文档和官方接口，不凭经验猜接口字段：

1. 书名先调用 `/store/search`，让用户在多个同名结果中选择，或使用上下文中已经确认的 `bookId`。
2. 读取书籍详情和 `/book/chapterinfo`，获取书名、作者、译者、出版社、出版时间、ISBN、评分、深链及完整目录。
3. 每次请求都带当前 `weread-skills` 要求的 `skill_version`，并遵守其 `upgrade_info` 中断规则。
4. 时间戳转成 `YYYY-MM-DD`，时长转成人类可读格式；不要把接口原始字段名直接当作中文解释。

### 2. 创建笔记骨架

先写入或更新以下固定顺序：

```markdown
# <领域> · 《<书名>》读书笔记

## 一、书籍信息
<官方接口信息表>

## 二、阅读目标
- <用户提供的目标；没有则写“待补充”>

## 三、完整目录
<按官方接口返回顺序和层级>

## 四、第一章笔记（视觉特殊内容优先）
<每章使用同一格式，章节编号动态递增>
```

如果文件已有用户写入的内容，先保留，再在正确章节位置补写；不要用新模板覆盖个人笔记。书籍信息、目录和视觉提取日期要注明来源和边界。

同时创建一个任务专用临时目录保存中间证据，例如 `/tmp/weread-book-notes-<bookId>/`，不要把原始 DOM 数据、截图或 API key 写入最终笔记。至少维护一个扫描清单：

| 章节 | 页面标题已确认 | 已到达底部 | 原始行数 | 视觉标记数 | 状态 |
|---|---|---|---:|---:|---|
| 第 N 章 | 是／否 | 是／否 |  |  | 完成／需重扫／未完成 |

只有状态为“完成”的章节，才可以进入最终摘要阶段。

扫描清单同时保存为 JSON，使用本 Skill 的 `scripts/validate_manifest.py` 做确定性校验。最小结构如下：

```json
{
  "expected_chapters": [{"number": 1, "title": "第一章 示例"}],
  "scanned_chapters": [{
    "number": 1, "title": "第一章 示例",
    "title_confirmed": true,
    "reached_bottom": true,
    "row_count": 120,
    "marker_count": 4,
    "parse_errors": 0,
    "status": "complete"
  }]
}
```

运行：`python <skill-directory>/scripts/validate_manifest.py <temp-directory>/manifest.json`。校验失败时不得声称已完成整本书；先重扫对应章节，或在最终笔记中明确列为未完成。

### 3. 用 ego lite 扫描每一章

浏览器任务必须使用一个 TaskSpace 和一个阅读 Page，整本书复用它们；不要为每章创建新 TaskSpace 或新标签页。使用官方深链/阅读器 URL，按目录顺序进入实际章节；遇到部分分隔页时跳过该节点，继续到下一实际章节。

对每一章执行：

1. 先观察页面标题，确认确实进入目标章节。
2. 从章节开头滚动到结尾，覆盖整个 `scrollHeight`；采用有重叠的短步长并等待虚拟内容加载。
3. 优先用 `page.evaluate()` 批量读取渲染后的文本和样式。微信读书网页版常把每个字符放在 `span[data-wr-role="text"]` 中，并使用绝对定位；不要直接相信 `body.innerText` 的顺序。
4. 以 `data-wr-id` 去重；解析每个 span 的 `transform: translate(xpx, ypx)`，按 `y` 分行、按 `x` 排序后重建阅读顺序。记录文本、颜色、class 和所属章节。若没有 `data-wr-id` 或坐标解析失败，用 `y + x + text` 作为临时键并计入异常数，不要静默丢弃。
5. 结合重建文本、截图和页面标题核验视觉样式。截图只用于解决 DOM 无法判断的情况，不以截图 OCR 猜测不可见内容。
6. 扫描完成后记录证据：目标章节标题、当前 URL、`scrollHeight`、最终 `scrollY + innerHeight`、去重后的行数、最小/最大文本 y、异常数和视觉标记数。
7. 扫描完成后再进入下一章；不要并行滚动多个页面。

底部判定必须是可验证条件：`scrollY + innerHeight >= scrollHeight - 8`，并且底部附近至少有一批已加载文本。若页面高度变化、原始行数为 0、标题不匹配、异常数过高或底部条件不成立，将该章标为“需重扫”。重扫最多调整为更小步长并等待更久；仍失败则保留失败状态并向用户说明。

推荐的 ego lite 提取核心（在 `ego-browser nodejs` 中执行，按实际页面调整步长）：

```js
const byId = new Map();
let parseErrors = 0;
const max = await page.evaluate(() =>
  Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)
);
for (let y = 0; y <= max; y += 200) {
  await page.evaluate(y => window.scrollTo(0, y), y);
  await page.waitForTimeout(120);
  const batch = await page.evaluate(() =>
    [...document.querySelectorAll('span[data-wr-role="text"]')].map(s => {
      const m = s.style.transform.match(/translate\(([^,]+)px, ([^)]+)px/);
      return {
        id: s.getAttribute('data-wr-id'), text: s.textContent,
        x: Number(m?.[1]), y: Number(m?.[2]), parseable: Boolean(m),
        className: s.className, color: getComputedStyle(s).color
      };
    })
  );
  for (const item of batch) {
    if (!item.parseable) { parseErrors++; continue; }
    const key = item.id || `${item.y}|${item.x}|${item.text}`;
    byId.set(key, item);
  }
}
const evidence = await page.evaluate(() => ({
  scrollY, innerHeight,
  scrollHeight: Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)
}));
console.log({ rows: byId.size, parseErrors, evidence });
```

若某章滚动后仍无法确认顶部或底部已加载，重新在同一个 TaskSpace 内用更小步长扫描；仍不完整时标记为未完成，不要声称全书已完成。

扫描阶段只产出中间证据，不直接生成长篇最终笔记。每章至少保存：

```text
chapter-<number>.json
├── page: {title, url}
├── evidence: {scrollHeight, finalScrollY, innerHeight, rowCount, minY, maxY, parseErrors}
├── rows: [{y, text, x-order, className, color}]
└── markers: [{type, rowIndexes, screenshotVerified, confidence}]
```

其中 `rows` 是重建后的原始行，`markers` 是模型或规则在证据之上的候选标记；两者都不能直接替代最终笔记。先完成所有章节的中间证据，再运行 `validate_manifest.py`，最后才做跨章节 Markdown 整理。这样即使模型在摘要阶段中断，也不会丢失已完成的浏览结果。

### 4. 识别与整理视觉特殊内容

视觉特殊内容的判断不能只靠蓝色字体。使用“明确视觉标记 + 颜色/class + 版式标题 + 截图核验”四类证据交叉判断。至少检查这些模式：

- `💡注意！` 或 `注意！` 提示框；
- 纸飞机图标、`小心！哈哈镜效应`；
- 蓝色定义句、类型卡片或带有成组误解/观点的特殊框；
- `请自测一下`、`自我反省`；
- `练习`、`练习清单`、补充表单、想象练习；
- 图示、流程图、表格或其他明显区别于普通正文的版式；
- 仅在截图或 DOM 样式确认其为视觉强调时，补录其他蓝色标题或强调句。

在每章中按下面顺序组织，不区分书内原本的细层级：

1. `💡注意！`
2. `纸飞机｜小心！哈哈镜效应`
3. 其他蓝色/视觉强调内容（如类型卡片、图示、练习／清单、表格）
4. `⌛ 自我反省`
5. 章节个人划线（只有用户明确要求且已获取时才处理；排除上面已收录的重复内容）

对视觉框以“标题 + 忠实概括”为主，保留短的关键定义句即可；不要把整章正文复制进笔记。自测和自我反省要保留问题的完整意图，可合并连续的同类问题，但不能改变问题范围。练习／清单要说明其目的、填写字段和关键操作。图示要记录图名，并依据图中可确认的节点说明关系；无法读清的节点标记为未确认。

建立视觉标记清单后再写摘要。清单至少包含：标记类型、出现次数、章节内顺序、对应原始行范围、是否截图核验、摘要状态。先按标题和短文本去重，再做语义去重；语义相似但作用不同的框不能合并。每条摘要都要能回指到一个或多个证据行。

视觉识别采用两级门禁：

1. **机械候选门禁**：用关键词、颜色、class、字体大小、背景/边框和版式关系找候选区域；关键词命中不等于特殊内容成立。
2. **语义确认门禁**：模型确认候选是否是一个独立视觉框、标题属于哪种类型、内容边界在哪里，并给出置信度；低置信度、跨框混合或截图与 DOM 冲突的候选进入“待确认”。

只让通过门禁的候选进入最终笔记。不要让模型重新阅读整章来“凭印象找重点”，而要让它只读取该章的候选标记及其前后证据窗口；必要时再回到原始行核对。

不要单独创建名为“Action”“行动指引”或“我的 Action”的章节。书中练习本身属于视觉特殊内容的一类，按原书意图记录即可。

### 5. 写入、去重与校验

每章使用如下结构，编号随章节动态递增：

```markdown
## <序号>、<第 N 章标题>（视觉特殊内容优先）

> 来源：<部分>·<章节>。视觉特殊内容由 <日期> 通过 ego lite 在微信读书网页版连续滚动核验；不记录划线日期和位置。
>
> 扫描状态：已完成；页面已到达底部，原始文本和视觉标记已保存为本次任务的中间证据。

### <序号>.1 书内视觉特殊内容

#### <序号>.1.1 <视觉类型>
1. <忠实概括>

#### <序号>.1.2 <视觉类型>
1. <忠实概括>
```

同类内容集中放置，保持章节内阅读顺序。已存在的章节先比较标题和内容再补写，避免重复；不要删除用户原有的个人划线。最后检查：

- 目录中每个实际章节都有对应笔记段落，且顺序一致；
- 每章都有扫描状态、来源边界和对应的扫描证据；
- 扫描清单中的完成章节数等于目录中的实际章节数；
- 章节标题、章节顺序和笔记标题经过独立比较，没有依赖模型记忆；
- 视觉特殊内容与普通正文/个人划线没有重复收录；
- 没有划线日期、位置字段和独立 Action 栏；
- 没有把推断、未加载内容或模型常识写成书中原文；
- Markdown 标题层级、链接和文件路径均有效。

若要提高稳定性，最终写入采用“草稿 → 校验 → 替换/补丁”方式：先在临时文件生成整本草稿，完成目录/扫描清单/视觉标记三方校验后，再用 `apply_patch` 补入目标笔记；校验失败时只保留中间证据和失败状态，不覆盖已有用户内容。

完成后关闭 ego lite TaskSpace：`await task.finish({ keep: [] })`，且只调用一次。若用户在浏览器中接管页面，立即停止并等待用户确认后再继续同一个 TaskSpace。
