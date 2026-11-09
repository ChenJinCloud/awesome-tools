# Awesome Tools

[English](README.md) | [简体中文](README.zh-CN.md)

这是我的个人技能库：我自己实际在用的可复用 Agent Skills，外加少量值得知道的工具与能力目录。

**范围。** `skills/` 下的内容都是为我自己的 Agent 工作流服务的，不是给别人直接采用的产品。其中一条管线产品化之后、任何人都能配置使用的版本在 [ai-product-content-distribution-skills](https://github.com/ChenJinCloud/ai-product-content-distribution-skills)。

这个仓库的目标不是收集所有看起来有趣的链接。每个条目都应该说明工具或方案为什么有用、适合放在什么位置、需要注意哪些边界或风险，以及我是否实际使用或验证过它。

## 语言

所有面向用户的内容均提供英文和简体中文版本，包括 Markdown 文档、Skill 界面文案和 CLI 提示语。英文 Markdown 文件使用标准文件名，中文版本使用 `.zh-CN.md` 后缀。代码标识符、配置键和命令保持标准形式，以确保集成继续正常工作。

## 原则

- 优先收录经过实际检验的工作流，而不是泛泛推荐。
- 区分适合公开复用的内容、私有实现和个人记录。
- 不在此仓库中保存私有数据、凭证、账号标识、原始导出、日志或本机绝对路径。
- 提供足够的上下文，让未来的 Agent 或执行者能够安全理解相关用例。
- 明确标记脆弱、合规敏感或依赖特定版本的内容。

## 目录结构

```text
.github/
  workflows/
catalog/
  macos-wechat-export-capability.md
  personal-system-skills.md
chenjin.brand/
  skills/
    chenjin-brand-xiaohongshu/
docs/
  repository-consolidation/
  superpowers/
    plans/
    specs/
skills/
  agent-os-global/
  agent-os-operation/
  calm-mint-pencil-cover/
  codex-closeout-archive/
  creator-pricing/
  daily-log/
  open-methodology-md/
  jike-painpoint-content/
  universal-methodology/
  wechat-public-account-format/
  x-post-3x4-capture/
```

## 当前条目

| 条目 | 类型 | 状态 |
| --- | --- | --- |
| [个人系统 Skills](catalog/personal-system-skills.zh-CN.md)（[English](catalog/personal-system-skills.md)） | Agent Skill 合集 | 已加入经过脱敏、适合公开的 Skill 集合 |
| [chenjin.brand](chenjin.brand/README.zh-CN.md)（[English](chenjin.brand/README.md)） | 个人品牌设计 Skill 集合 | 首个小红书 3:4 竖图 Skill |
| [jike-painpoint-content](skills/jike-painpoint-content/SKILL.zh-CN.md)（[English](skills/jike-painpoint-content/SKILL.md)） | Agent Skill | 将已解决的痛点整理成有证据边界的方法论草稿 |
| [私有微信归档能力与导出后用例](catalog/macos-wechat-export-capability.zh-CN.md)（[English](catalog/macos-wechat-export-capability.md)） | 私有本地能力 | 只公开能力和实际导出后用例；实现保持私有 |

## Skills

`skills/` 和 `chenjin.brand/skills/` 是这些 Skill 包的公开权威源。除非某个 Skill 具有无法在本仓库中支持的独立发布生命周期，否则不应再维护第二个独立仓库。

- [agent-os-global](skills/agent-os-global/SKILL.zh-CN.md)：把本地 Agent OS 治理规则应用到非简单任务。
- [agent-os-operation](skills/agent-os-operation/SKILL.zh-CN.md)：运行或审查 Agent OS 治理项目。
- [calm-mint-pencil-cover](skills/calm-mint-pencil-cover/SKILL.zh-CN.md)：生成稳定的薄荷绿色铅笔风文章封面。
- [codex-closeout-archive](skills/codex-closeout-archive/SKILL.zh-CN.md)：把 Agent 对话保存成精简、可追溯的过程资产。
- [creator-pricing](skills/creator-pricing/SKILL.zh-CN.md)：评估创作者赞助报价和谈判方案。
- [daily-log](skills/daily-log/SKILL.zh-CN.md)：创建或更新每日日志及基础维护记录。
- [open-methodology-md](skills/open-methodology-md/SKILL.zh-CN.md)：在本地阅读器中打开最新的方法论 Markdown 文档。
- [jike-painpoint-content](skills/jike-painpoint-content/SKILL.zh-CN.md)：将已解决的痛点整理成有证据边界、适用于多个平台的方法论草稿。
- [universal-methodology](skills/universal-methodology/SKILL.zh-CN.md)：在执行前厘清模糊、高风险或具有复用价值的事项。
- [wechat-public-account-format](skills/wechat-public-account-format/README.zh-CN.md)：将 Markdown 转为适合公众号编辑器的内联样式 HTML。
- [x-post-3x4-capture](skills/x-post-3x4-capture/SKILL.zh-CN.md)：将 X 原帖截成适合小红书的紧凑 3:4 竖版 PNG。
- [chenjin-brand-xiaohongshu](chenjin.brand/skills/chenjin-brand-xiaohongshu/SKILL.zh-CN.md)：用代码设计原创小红书品牌竖图，保留可编辑 HTML/CSS 并导出 PNG。

## 条目模板

新增工具、工作流或能力说明时使用以下结构：

```markdown
# 名称

## 它是什么
## 为什么有用
## 最适合的使用场景
## 来源与项目链接
## 边界与风险
## 我的使用状态
## 使用前需要重新检查的事项
```

## 公开边界

本仓库只保存适合公开复用的内容。私有实现、个人源数据、凭证、本机路径、原始导出和私有验证证据应保留在各自的私有系统中。

## 许可证

MIT。参见具有法律效力的[英文许可证](LICENSE)和[非官方中文译本](LICENSE.zh-CN.md)。
