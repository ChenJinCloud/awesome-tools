# 本地优先零等待架构与复杂环境工程模式

供 [SKILL.md](SKILL.md) 模式 C 与模式 D 参考的代码结构。

---

## 1. 本地 SQLite 存储与可切换模型适配层

- **本地数据库**：优先使用 Node 22 内置 `node:sqlite`（开启 `PRAGMA journal_mode = WAL; PRAGMA foreign_keys = ON;`），单文件保存在已加入 `.gitignore` 的 `.local-state/` 目录下，无需编译 C++ 扩展，本地读取在 `5ms` 内完成。
- **通用模型接口**：在 `.env.local` 配置 `AI_PROVIDER`、`AI_BASE_URL`、`AI_API_KEY`、`AI_MODEL_FAST` 和 `AI_MODEL_REASONING`，统一走 OpenAI 兼容 `/chat/completions` 协议。切换 Gemini 官方兼容端点、OpenRouter、OpenAI 或国内中转只需改 3 行环境变量，不改业务代码。
- **按任务复杂度分层路由**：
  - `AI_MODEL_FAST` 负责单句语境词义和简单结构提取。
  - `AI_MODEL_REASONING` 负责译文核对、逐句写作校对和长访谈说话人拆分。调用时传入文档标题与领域信息，并要求模型先逐词核对用户已写出的内容再判断遗漏，按文档所属领域解释多义术语，把硬伤纠错与地道替换分开输出，完整改写稿默认折叠。

---

## 2. 两段式 `0ms` 点击响应模式

不要在点击或查词动作上同步等待大模型（通常耗时 1.5–3 秒）。

```js
// 第一段（<30ms）：前端立即弹出浮窗并发声，本地词典或 SQLite 缓存秒回核心结果并落库
openPopoverImmediately({ term, status: "loading-context" });
playCachedAudioNonBlocking(term);

const fast = await api.post("/api/lookup?stage=fast", { term, contextSentence });
applyHighlightAndBaseMeaning(fast);

// 第二段（后台异步）：大模型静默补全句内语境解释，返回后热更新仍打开的浮窗
api.post("/api/lookup?stage=enrich", { id: fast.id, term, contextSentence })
  .then((enriched) => patchOpenPopoverIfMatching(fast.id, enriched))
  .catch(() => {}); // 失败不打断主流程，第一段数据已完整保存
```

---

## 3. NDJSON 流式进度条与常驻错误提示

耗时超过 1 秒的导入或分批任务使用 `application/x-ndjson` 实时推送进度，不用卡住不动的按钮或 2 秒就消失的弹窗。

```js
// 服务端：POST /api/import?stream=1
res.setHeader("Content-Type", "application/x-ndjson; charset=utf-8");
const emit = (event) => res.write(JSON.stringify({ ts: Date.now(), ...event }) + "\n");

try {
  emit({ type: "progress", step: "正在读取元信息与字幕列表…" });
  emit({ type: "progress", step: `正在整理说话人分段（${batch}/${total}）…` });
  emit({ type: "done", item });
} catch (err) {
  emit({ type: "error", message: humanizeImportError(err) });
} finally {
  res.end();
}
```

前端在输入框正下方渲染单行状态条，显示旋转指示、当前步骤和实时秒数；收到 `error` 时把错误原因固定留在输入框下方，并保留用户原本粘贴的链接方便直接重试。

---

## 4. 高保真富文本（Inline Runs）与双音源切换

1. **保留行内格式的 Inline Runs**：把段落存成带类型的片段数组，例如 `[{ t: "text", v: "打开 " }, { t: "code", v: "config.json" }, { t: "text", v: "，然后重启。" }]`。不要在 `<code>`、`<a>`、`<strong>` 前后硬塞空格再取纯 `.textContent`，否则会把紧跟其后的逗号和句号顶出多余空格。
2. **拦截登录墙与持久化源信息**：入库前拦截 `Log in or sign up` 等未登录空壳页并提示明确失败原因；每条导入内容在数据库持久化保存 `{ authorHandle, siteName, feedUrl, channelId }`，保证刷新后仍能一键订阅或监控该作者/频道（在 YouTube、Substack、Medium、X 等多创作者平台按频道或作者 ID 去重，不能按主域名去重）。
3. **原声流与本地缓存神经语音双切**：远端长音视频通过后端 `HTTP 206 Range` 流式代理按时间戳秒级跳转（锁定原始语言音轨，避开自动配音轨）；神经 TTS 合成过的词句 MP3 按 `sha256(voice + text)` 永久缓存在本地磁盘（二次回放约 `4ms`），播放当前段时后台自动预加载下一段。

---

## 5. 浏览器插件（MV3）宿主隔离与零选区防冲突

外部网页自带复杂样式，且用户常装有其他划词翻译或笔记插件。

1. **Shadow DOM 样式隔离**：浮窗挂载在 `attachShadow({ mode: "open" })` 内并自带独立样式变量，互不污染。
2. **默认采用零选区触发手势**：浏览器 `dblclick` 和拖选会改变 `window.getSelection()`，直接触发页面上所有其他划词工具栏。默认改为 **`Option/Alt + 单击`**（通过 `document.caretRangeFromPoint(e.clientX, e.clientY)` 计算词边界，不产生浏览器选区，配合 `e.preventDefault(); e.stopPropagation()`），并在插件弹窗提供 `Option+点`（默认）、`单击正文`（同样不产生选区，自动避开链接与按钮）和 `双击` 三档供切换。
3. **已渲染 DOM 剪藏与本地配对鉴权**：遇到 Cloudflare 或需登录页面时直接将浏览器已渲染 DOM 发送至本地 `/api/import-html`；所有插件接口强制校验 `X-Extension-Token` 配对码（缺失或错误返回 `401`）并限制允许的 Origin。
