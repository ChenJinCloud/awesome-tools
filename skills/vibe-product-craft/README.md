# vibe-product-craft

这套 Skill 用于 Vibe Coding 开发，管四件事：先做单文件交互原型，清理界面里的 AI 套路和像素毛病，补齐键盘操作，保证本地点击响应不卡在大模型请求上。

- [SKILL.md](SKILL.md) 是给 Agent 读的执行规则
- [references/ui-craft-tokens-and-recipes.md](references/ui-craft-tokens-and-recipes.md) 放 CSS 变量与常见几何修复代码
- [references/architecture-and-stress-patterns.md](references/architecture-and-stress-patterns.md) 放本地优先架构与浏览器插件防冲突代码
- [scripts/audit_ui_craft.py](scripts/audit_ui_craft.py) 是零依赖的静态检查脚本

---

## 解决什么问题

大模型直接生成的前端和应用常有四类毛病。

第一类是模板味重。界面常带默认紫蓝渐变，层层套圆角卡片，用浅彩底配亮彩字做胶囊标签，在静态页面挂一个“已同步 / LIVE”绿点，甚至把给模型的提示词规则直接印在页面上。

第二类是版式乱跳和边角粗糙。一个项目里散着二十多种字号，切页面或开侧栏时正文在左对齐和居中之间来回跳；圆角框单侧加竖线会在上下角弯出小钩，网格边缘悬停放大被父容器切边，窄栏按钮被挤成竖排折行，原生下拉框和折叠三角也没处理。

第三类是折叠生硬且依赖鼠标。界面上到处写着“收起 / 折叠”文字按钮让人手动点，切句和提交也得把手从键盘移开去找鼠标。

第四类是交互卡顿和插件打架。点一下查词或操作要干等大模型两秒返回，长任务导入看不见进度，小模型核对文本时乱报漏译；做成浏览器插件后，双击选词又会触发系统选区，跟别的划词插件撞在一起。

`vibe-product-craft` 把这些经验收成 4 种入口模式和 6 项交付检查，让 Agent 交付前自己先过完筛。

---

## 目录结构

```text
vibe-product-craft/
├── README.md                                        # 使用说明（本文件）
├── SKILL.md                                         # Agent 执行规则与 6 项检查
├── references/
│   ├── ui-craft-tokens-and-recipes.md               # 配色、左基准线、防弯钩与边缘抽屉 CSS
│   └── architecture-and-stress-patterns.md          # SQLite、两段式响应、流式进度与插件隔离
└── scripts/
    └── audit_ui_craft.py                            # Python 3 静态检查脚本（零第三方依赖）
```

---

## 日常怎么调用

直接把对应的一句话发给已挂载本 Skill 的 Agent 即可。

**从头做新工具或重做旧项目**
> 用 `vibe-product-craft` 做这个产品。先理清本地优先范围和要保留的核心交互，定好配色与字号变量，先做一版单文件多界面共享状态的 `prototype.html` 给我确认，定稿后再写正式代码。

**对已有项目做只读界面体检（先看报告再决定改哪项）**
> 用 `vibe-product-craft` 对当前前端做一次只读体检，先输出带 `文件:行号` 的问题表和保留项说明，等我选定编号后再改代码。

**把正在做的界面直接打磨干净**
> 按 `vibe-product-craft` 的 6 项检查直接修好当前界面，并在浏览器里核对浅色和深色效果。

**解决交互卡顿或浏览器插件冲突**
> 按 `vibe-product-craft` 改造当前交互链路，高频点击改成本地先响应、后台补大模型结果，长耗时导入加上流式进度条，插件改成 Shadow DOM 隔离并用 `Option+单击` 避免撞其他插件。

---

## 六项界面与交互检查速览

| 检查项 | 具体标准 |
|---|---|
| **1. 去掉假状态与空话，一色一义** | 删掉静态常驻的“已同步 / 在线”绿点与印在页面上的提示词规则，也删掉空洞宣传语、按钮下方的复读提示和多层套娃卡片；浅深色用纯中性灰阶（不加泛黄护眼色）；正文高亮色只标正文词句，不挪作按钮或标签；只用一个低饱和品牌主色，去掉所有“浅彩底 + 亮彩字”胶囊 |
| **2. 固定左基准线与字号阶梯** | 所有主页面锁定同一宽度（如 `880px`）与统一左上标题起点，展开右侧辅助栏时左侧正文不横跳；用系统原生无衬线字体，界面字号不超过 6 档并提供 `Aa` 正文字号调节；段内紧凑，大模块间留 `26–36px` 空白，删掉多余分割线 |
| **3. 2× 像素细节与原生控件替换** | 圆角框左侧指示条用独立 `::before` 直胶囊，避免圆角弯钩；悬停选中时隐藏相邻行分割线；带 `overflow` 的网格不用 `scale()` 放大防切边；按钮加 `nowrap` 防竖折；用统一线宽 SVG 替换原生 `<select>` 和 `<details>` 三角；多行输入框自动增高 |
| **4. 顺动作自动退场与单屏单主按钮** | 删掉“收起 / 折叠”文字按钮，下滑阅读、连续打字或播放时自动收起次要栏，鼠标移到左边缘唤出带 `14px` 缓冲区的悬浮抽屉；不用 Emoji 当控件图标，不把不可点文字画成胶囊；每屏最多留一个深色实心主按钮，空输入与非焦点段退为线框 |
| **5. 全键盘操作与单步撤回** | 数字键切主视图，`[ / ]` 切子项，`← / →` 切上/下一条，`↑ / ↓` 移焦点，`Space` 播停，`⌘↵` 提交并跳下一待办，`/` 聚焦搜索，`?` 看快捷键，`Esc` 逐层退出（弹窗打开时锁住背景方向键）；高频点选支持 `⌘Z`、`⌫` 或再点一下直接撤回 |
| **6. 跨天与全流程闭环** | 跨天待办放在首页顶部单行轻提示里（做完即隐）；完整长内容支持圈选局部区间练习；待改列表展开自带原地修改框，不跳空白页；数据看板的数字点击直达对应筛选或行动 |

---

## 单独运行静态检查脚本

不启动大模型也能在终端直接扫描 HTML 原型、CSS 或前端源码目录。

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/audit_ui_craft.py /path/to/prototype.html
PYTHONDONTWRITEBYTECODE=1 python3 scripts/audit_ui_craft.py /path/to/web/src --json
```

退出码为 `0` 代表没扫出硬性几何错误；退出码为 `1` 代表扫出了圆角单侧边框弯钩或按钮缺 `nowrap` 等硬伤，同时会按行号报出配色、字号档数以及原生控件和文案问题。

---

## 维护与挂载位置

- **共享包唯一维护路径**：`~/Library/Mobile Documents/com~apple~CloudDocs/Agent Workspace/shared/skills/vibe-product-craft/`
- **本机软链入口**：通过 `shared/04-agent-context-core/共性设置/Skill库/link_shared_skills.py` 链接到 `~/.agents/skills/`、`~/.codex/skills/` 和 `~/.claude/skills/`。
