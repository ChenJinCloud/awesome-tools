# Awesome Tools

[English](README.md) | [简体中文](README.zh-CN.md)

陈今的公开工具箱：我自己写的通用 Agent Skills 和随手小脚本，外加我实际在工作流里验证过、值得推荐的第三方 Skill 和工具。

- **自研工具（`skills/` 与 `scripts/`）**：源码直接放在本仓作为唯一公开权威源。
- **严选第三方（`curated/`）**：别人写的好用 Skill、工具与能力说明。只放链接、安装命令和实测边界，**绝不复制第三方源码**。
- **独立开源产品套装**：面向外部用户完整打包的多 Skill 系统单独维护（例如 [ai-product-content-distribution-skills](https://github.com/ChenJinCloud/ai-product-content-distribution-skills)）。

## 目录结构

```text
awesome-tools/
├── manifest.json          # 机器可读索引（标注 atomic / router 及依赖关系）
├── skills/                # 自研公开 Skill（扁平结构，兼容 npx skills add）
├── scripts/               # 自研随手小脚本
├── curated/
│   ├── skills.md          # 严选第三方 Skills（原仓链接 + 安装命令 + 实测用法）
│   ├── tools.md           # 严选第三方工具 / CLI
│   └── notes/             # 值得单写的能力说明与深度笔记
└── docs/                  # 仓库整合记录与历史设计文档
```

## 1. 端到端工作流（总路由 / Routers）

把多个原子能力或判断门禁串成一条可执行路径的总路由 Skill：

| 总路由 Skill | 解决什么问题 | 依赖原子 |
| --- | --- | --- |
| [universal-methodology](skills/universal-methodology/SKILL.zh-CN.md) | 把模糊、高风险或可复用的事项推进到可执行与收口（80 分通用方法论 v1.2） | — |
| [product-deep-research](skills/product-deep-research/SKILL.md) | 多模块产品与公司深度调研管线（最多 8 个模块汇总为单份完整报告） | — |

> 已产品化的多 Skill 分发套装独立维护在：[ai-product-content-distribution-skills](https://github.com/ChenJinCloud/ai-product-content-distribution-skills)。

## 2. 自研工具（Skills & Scripts）

所有 Skill 统一扁平放在 `skills/<skill-name>/SKILL.md`，可直接按名安装或软链进 `~/.agents/skills/`、`~/.codex/skills/`。

### 写作与发布
- [jike-painpoint-content](skills/jike-painpoint-content/SKILL.zh-CN.md)：将已解决的痛点整理成有证据边界、跨平台的方法论草稿。
- [wechat-public-account-format](skills/wechat-public-account-format/README.zh-CN.md)：将本地 Markdown 转为公众号内联样式 HTML。

### 视觉与个人品牌
- [chenjin-brand-xiaohongshu](skills/chenjin-brand-xiaohongshu/SKILL.zh-CN.md)：用 HTML/CSS 制作小红书 3:4 品牌竖图并导出 PNG（[说明](skills/chenjin-brand-xiaohongshu/README.zh-CN.md)）。
- [x-post-3x4-capture](skills/x-post-3x4-capture/SKILL.zh-CN.md)：将 X 原帖截成适合小红书的紧凑 3:4 竖版 PNG。
- [calm-mint-pencil-cover](skills/calm-mint-pencil-cover/SKILL.zh-CN.md)：生成稳定的薄荷绿色铅笔风文章封面。

### Agent 协作与个人系统
- [agent-os-global](skills/agent-os-global/SKILL.zh-CN.md)：将本地 Agent OS 治理规则应用到非简单任务。
- [agent-os-operation](skills/agent-os-operation/SKILL.zh-CN.md)：运行或审查 Agent OS 治理项目。
- [codex-closeout-archive](skills/codex-closeout-archive/SKILL.zh-CN.md)：把 Agent 对话收口成精简、可追溯的过程资产。
- [daily-log](skills/daily-log/SKILL.zh-CN.md)：创建或更新每日日志与基础维护记录。
- [open-methodology-md](skills/open-methodology-md/SKILL.zh-CN.md)：在本地阅读器中打开最新的方法论 Markdown 文档。

### 增长与商业
- [creator-pricing](skills/creator-pricing/SKILL.zh-CN.md)：评估 YouTube 创作者赞助报价与谈判方案。

### 随手小脚本
- [video-resize-1080p](scripts/video-resize-1080p/README.md)：一条命令将视频等比缩放到 1920×1080 以内（已从原独立仓合并至此）。
- 脚本规范见 [scripts/README.md](scripts/README.md)。

## 3. 严选第三方 Skills 与工具

- [严选第三方 Skills](curated/skills.md)：原仓库链接、安装命令与实测边界。
- [严选第三方工具](curated/tools.md)：日常高频使用的软件、CLI 与提效工具。
- 深度说明笔记（`curated/notes/`）：
  - [个人系统 Skills 总览](curated/notes/personal-system-skills.zh-CN.md)
  - [私有微信归档能力与导出后用例](curated/notes/macos-wechat-export-capability.zh-CN.md)（仅公开能力与边界，实现保持私有）

## 维护原则

- **公开边界**：绝不放入私有数据、凭证、账号 ID、原始导出或本机绝对路径。
- **默认单语**：新增 Skill、脚本和推荐条目直接写中文或英文即可，不再强制维护双语副本。
- **不拷第三方源码**：他人作品统一进 `curated/`，只保留链接、安装方式和实测笔记。
- **唯一权威源**：私有或项目总路由按名称单向引用本仓原子 Skill，不重复拷贝源码。

## 许可证

本仓自研内容采用 MIT 许可证，见 [LICENSE](LICENSE)（[中文参考](LICENSE.zh-CN.md)）。外链第三方项目保留其各自许可证。
