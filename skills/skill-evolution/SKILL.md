---
name: skill-evolution
description: "为任意 Codex Skill 建立证据驱动的自迭代机制：记录真实运行中的失败和人工修复，把重复的模型判断固化为规则、脚本、校验器、状态机或测试，并在质量不下降的前提下逐步降低对模型智能的依赖。适用于优化单个或全部 Skill、设计 Skill 质量闭环、复盘失败、减少重复推理、建立回归测试和自动化边界。"
---

# Skill 自迭代治理

## 目标

这个 Skill 是所有业务 Skill 的迭代层，不负责替代业务 Skill 的核心功能。

每次迭代同时优化两个目标：

1. 任务结果质量不下降，最好提升。
2. 在不损害结果的前提下，减少需要模型临场判断、隐式记忆和自由发挥的步骤。

不要把“模型写得更长”当作迭代。真正的迭代优先把可重复的判断迁移到可验证的执行单元：

```text
开放式模型判断 D3
        ↓ 约束候选、证据和输出格式
模型辅助判断 D2
        ↓ 抽取规则、阈值、分类器、固定模板
规则约束 D1
        ↓ 脚本、API、schema、校验器、状态机
确定性执行 D0
```

其中 D3/D2 并不是错误：开放问题、价值权衡和用户偏好仍然需要模型或人。目标是只固化已经被真实证据证明“重复、稳定、可验证”的部分。

## 什么时候触发迭代

不要每次调用都修改 Skill。先累计运行证据；出现下列任一条件时，创建一个候选改进：

- 同一失败类型或同一人工修复重复出现至少 2 次。
- 同一个模型决策点在不同输入上都遵循相同规则。
- 用户反复补充同一条约束、格式或边界。
- 同一个 fallback 被反复使用，说明主流程缺少稳定处理。
- 输出可以由 schema、正则、解析器、阈值、API 或状态机可靠判断。
- 运行记录显示人工修复率高，但修复内容高度一致。

单次偶发错误只记录，不要为了一个样本制造脆弱规则。

## 标准运行闭环

按以下顺序工作，不能跳过证据和回放：

```text
Observe → Record → Classify → Extract → Implement → Replay → Gate → Keep/Revert → Harvest
```

### 1. Observe：观察真实运行

记录以下最小信息，不保存不必要的私人原文：

- skill 名称和版本/commit。
- 用户目标的脱敏摘要。
- 输入类型、输出类型和成功标准。
- 模型作出判断的位置及其依赖的证据。
- 工具调用、失败码、fallback 和人工修复。
- 可复现的输入指纹或 fixture 路径。

### 2. Record：写入演化事件

默认将记录放在 Skill 目录之外的演化注册表中，避免每次运行污染业务 Skill：

```text
<skills-root>/.skill-evolution/registry/<skill-name>/events.jsonl
<skills-root>/.skill-evolution/registry/<skill-name>/cases.jsonl
<skills-root>/.skill-evolution/registry/<skill-name>/results.tsv
```

如果当前环境已有项目级实验目录，优先使用项目级目录，但必须在结果中写明路径。事件应可追加、可审计、可重放；不要覆盖旧记录。

禁止写入 API key、密码、cookie、完整私密聊天、未授权的书籍全文等敏感内容。用哈希、字段摘要、脱敏片段和本地 fixture 引用替代。

### 3. Classify：区分失败性质

每条事件至少归入一个类别：

| 类别 | 含义 | 首选改进 |
|---|---|---|
| `missing_input` | 必要输入或权限不存在 | 前置检查、明确报错 |
| `tool_failure` | CLI/API/浏览器/脚本失败 | 重试边界、状态机、fallback |
| `parse_failure` | 输出或页面结构无法解析 | parser、schema、fixture |
| `decision_drift` | 同类输入得到不一致判断 | 候选集、规则、证据门槛 |
| `format_drift` | 结果结构不稳定 | 模板、schema、validator |
| `coverage_gap` | 漏掉用户要求的内容 | 分页/章节账本、计数、回放 |
| `human_preference` | 结果涉及个人偏好或价值取舍 | 保留人工确认，不强行固化 |

### 4. Extract：从修复中提取不变量

写出“什么输入必然对应什么结果”的最小规则。优先顺序：

1. schema、枚举、计数、哈希和字段完整性。
2. API/CLI 调用和分页、重试、幂等、状态机。
3. parser、正则、阈值、候选抽取和确定性分类。
4. 模板、示例、错误码和 fallback 表。
5. 只有无法验证或本质开放的部分，才保留模型判断。

如果只能写成“模型应该更聪明地理解”，就还没有提取出可迭代的不变量。

### 5. Implement：一次只改变一个变更族

一轮只选择一个变更族：

- `contract`：输入/输出 schema 和成功标准。
- `detector`：关键词、候选抽取、规则或分类边界。
- `executor`：脚本、CLI/API、分页、重试、状态机。
- `validator`：完整性、顺序、引用、数量和回归检查。
- `prompt`：仅当确定性方案无法覆盖时，才改提示词或模型流程。

当新增脚本或 fixture 能替代已证实的重复模型工作时，允许新增最小依赖；它必须同时带有测试入口和失败输出。不得为了“看起来更完整”新增工具。

### 6. Replay：用固定用例回放

每个候选改进至少需要：

- 1 个曾经失败的回归用例。
- 1 个正常 happy path 用例。
- 1 个边界或未知输入用例；无法提供时，明确记录原因。

同时检查：

- 结果是否满足原成功标准。
- 旧用例是否回归。
- 新增确定性单元是否可独立重复运行。
- 未知情况是否仍能安全交给模型或人工，而不是误分类。

### 7. Gate：质量与依赖双守门

保留/回滚不能只看 LLM 评分。使用 Darwin 的同一 judge 配对比较和奇数多数决，并叠加确定性检查。

一个候选改进只有在以下条件同时满足时才能 `keep`：

1. 关键回归用例全部通过。
2. 没有证据显示任务质量下降。
3. 模型依赖等级不变或下降；若上升，必须停在检查点交给用户决定。
4. 确定性覆盖率、回放成功率或人工修复率至少有一项改善，或者新增了明确的安全/可观测性收益。

质量下降时 `revert`，不要用“以后模型会理解”解释失败。配对结果为 tie 时，保守保留旧版，除非新增的是安全性或数据完整性守门。

### 8. Harvest：沉淀为 Skill 契约

被保留的改进必须留下：

- 新增或更新的不变量。
- 失败码和 fallback。
- 回归用例及其预期。
- 改动前后的模型依赖等级。
- 不能固化的边界，以及原因。

业务 Skill 的入口应能引用这些契约，但不应把运行日志全文塞进 `SKILL.md`。

## 依赖度量

不要用“用了多少 token”冒充模型依赖。每次迭代至少记录下面四项：

| 指标 | 记录方式 |
|---|---|
| `model_level` | D0–D3，记录本轮核心决策的最高依赖等级 |
| `model_decision_points` | 需要模型做选择/判断的步骤数 |
| `deterministic_coverage` | 已由脚本、规则、API、schema 或 validator 覆盖的步骤比例 |
| `human_repair_rate` | 需要用户/人工纠正的运行比例 |

辅助记录 `replay_pass_rate`、`evidence_traceability`、延迟和成本。不要把“模型调用次数减少”作为唯一目标：一次可靠的模型调用可能优于多次脆弱规则。

## 新模型接入测试

当接触一个新模型，或想判断某个 Skill 是否真的带来增益时，读取 [references/model-evaluation-protocol.md](references/model-evaluation-protocol.md)。用固定任务 fixture 做多臂对照，不凭单次印象判断。

最小实验矩阵：

| 臂 | 要求方式 | 用途 |
|---|---|---|
| `I` | 只给用户目标意图 | 测模型原始任务能力 |
| `S` | 目标意图 + 验收标准，不加载 Skill | 测结构化要求本身的收益 |
| `K` | 目标意图 + Skill | 测 Skill 的独立增益 |
| `K+` | 目标意图 + Skill + 验收标准 | 测组合效果和上限 |

对照时固定任务、输入、权限、工具和上下文隔离，只改变一个因素；同一模型至少跑 `I/K`，不同模型至少跑同一臂；推荐奇数次重复并随机化运行顺序。结果用确定性门槛 + 盲评质量分 + 依赖指标报告，不能只报告“哪个模型感觉更好”。

用 `scripts/validate_experiment_plan.py` 校验实验计划，先阻止缺臂、漏任务、模型/Skill 混淆和重复次数不合格，再开始调用模型。

## 标准演化记录

可以用以下 JSON 作为 `manifest.json` 或一次实验的结果记录。字段不足时补充，但不要删除 before/after 对照：

```json
{
  "skill": "example-skill",
  "iteration": "2026-09-17-r01",
  "change_family": "validator",
  "quality": {"regression": false, "paired_vote": "3-0 better"},
  "dependency": {
    "model_level_before": "D2",
    "model_level_after": "D1",
    "model_decision_points_before": 4,
    "model_decision_points_after": 2,
    "deterministic_coverage_before": 0.4,
    "deterministic_coverage_after": 0.75
  },
  "replay": {"cases": 3, "passed": 3},
  "decision": "keep",
  "evidence": ["case-001", "case-004"]
}
```

用 `scripts/validate_evolution_manifest.py` 做机器校验。校验器通过不代表结果正确，只代表记录完整且没有违反基本守门条件。

## 与 Darwin 的关系

Darwin 负责实验编排、9 维 Skill 评估、同 judge 配对比较、奇数多数决、git 保留/回滚和人工检查点。本 Skill 为 Darwin 增加一个不能被普通文字评分替代的目标函数：

```text
keep = quality_not_lower
       AND replay_pass
       AND dependency_after <= dependency_before
       AND no_new_unbounded_risk
```

“降低模型依赖”不是要求每轮都下降；如果当前瓶颈没有稳定规则，允许保持不变，但不能为了下降而引入误判。连续两轮没有证据收益时停止，进入人工检查点。

## 批量作用于所有 Skill

当用户说“让所有 Skill 自迭代”时：

1. 只读扫描 Skill 清单、入口、已有脚本、测试和历史失败记录。
2. 按风险和重复失败频率排序，不按目录顺序盲改。
3. 先为每个 Skill 建立依赖基线，不直接重写全部 `SKILL.md`。
4. 选择有证据的前 1–3 个 Skill 做试点，完成回放和人工检查点。
5. 用户确认治理规则有效后，再分批迁移其他 Skill。
6. 每个 Skill 保持自己的核心功能、权限边界和数据处理规则。

批量模式不得把同一套固定流程注入所有 Skill；文件操作、浏览器操作、研究、健康和私密数据 Skill 的可固化边界不同。

## 禁止事项

- 不以一次模型评分决定 keep/revert。
- 不把用户偏好、价值判断和开放性创作强行改成正则。
- 不因一个失败样本增加大量说明文字。
- 不自动记录秘密、私密原文或第三方受限内容。
- 不无测试地新增脚本、依赖或后台任务。
- 不在同一轮同时改 workflow、工具、输出格式和权限边界。
- 不为了降低模型调用而牺牲证据完整性、用户控制或安全检查。
- 不把实验日志、旧草稿和未验证推断当成当前事实。

## 输出格式

每次完成一轮，简短返回：

```text
目标 Skill：...
证据：重复失败/人工修复/稳定模式...
改动族：contract | detector | executor | validator | prompt
质量门：通过/未通过；配对结果...
依赖变化：D? → D?；模型判断点...；确定性覆盖率...
决定：keep | revert | checkpoint
下一步：...
```
