# CSS 设计变量与 2× 像素几何修复配方

供 [SKILL.md](SKILL.md) 模式 A 与模式 B 直接复用的样式基准。

---

## 1. 纯中性灰阶、单一品牌主色与正文专用高亮色

把 `--accent` 换成用户确认的品牌色（下方示例采用 `chenjin.io` 翠涛绿，浅色 `#2f8e7d`，深色 `#6dc4b5`）。`--mark-*` 只用于正文词句高亮，不用于任何按钮、标签或图表。

```css
:root {
  /* 纯中性灰阶，零泛黄偏色 */
  --color-base-00: #ffffff;
  --color-base-10: #fafafa;
  --color-base-20: #f6f6f6;
  --color-base-25: #efefef;
  --color-base-30: #e4e4e4;
  --color-base-35: #dadada;
  --color-base-60: #707070;
  --color-base-70: #5c5c5c;
  --color-base-100: #222222;

  --bg-canvas: var(--color-base-00);
  --bg-surface: var(--color-base-00);
  --bg-elevated: var(--color-base-00);
  --bg-sidebar: var(--color-base-20);
  --bg-subtle: var(--color-base-10);
  --bg-hover: rgba(0, 0, 0, 0.05);
  --border: var(--color-base-30);
  --border-soft: rgba(0, 0, 0, 0.06);
  --border-strong: var(--color-base-35);

  --ink-heading: #1b1b1b;
  --ink-primary: var(--color-base-100);
  --ink-secondary: var(--color-base-70);
  --ink-tertiary: var(--color-base-60);

  /* 单一品牌主色与 4 阶热力图透明度 */
  --accent: #2f8e7d;
  --accent-soft: rgba(47, 142, 125, 0.10);
  --heat-0: rgba(0, 0, 0, 0.045);
  --heat-1: rgba(47, 142, 125, 0.18);
  --heat-2: rgba(47, 142, 125, 0.40);
  --heat-3: rgba(47, 142, 125, 0.68);
  --heat-4: #2f8e7d;

  /* 仅用于正文内部的目标词句高亮 */
  --mark-strong: rgba(255, 208, 0, 0.36);
  --mark-soft: rgba(255, 208, 0, 0.16);

  /* 6 档界面字号 + Aa 可调正文字号 */
  --t-xs: 11px;
  --t-sm: 12px;
  --t-ui: 13.5px;
  --t-sub: 16px;
  --t-h2: 24px;
  --t-h1: 28px;
  --t-body: 15px; /* 支持 14px | 15px | 16px | 18px 四档切换 */
  --lh-body: 1.68;

  --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "PingFang SC", "Hiragino Sans GB", sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, monospace;
}

[data-theme="dark"] {
  --color-base-00: #1e1e1e;
  --color-base-10: #242424;
  --color-base-20: #262626;
  --color-base-25: #2e2e2e;
  --color-base-30: #333333;
  --color-base-35: #3f3f3f;
  --color-base-60: #999999;
  --color-base-70: #b3b3b3;
  --color-base-100: #dadada;

  --bg-canvas: var(--color-base-00);
  --bg-surface: var(--color-base-10);
  --bg-elevated: #2a2a2a; /* 高于画布 #1e1e1e，保证深色浮窗层次分明 */
  --bg-sidebar: var(--color-base-20);
  --bg-hover: rgba(255, 255, 255, 0.065);
  --border-soft: rgba(255, 255, 255, 0.065);

  --ink-heading: #ececec;
  --accent: #6dc4b5;
  --accent-soft: rgba(109, 196, 181, 0.14);
  --heat-0: rgba(255, 255, 255, 0.055);
  --heat-1: rgba(109, 196, 181, 0.20);
  --heat-2: rgba(109, 196, 181, 0.42);
  --heat-3: rgba(109, 196, 181, 0.70);
  --heat-4: #6dc4b5;

  --mark-strong: rgba(255, 208, 0, 0.24);
  --mark-soft: rgba(255, 208, 0, 0.11);
}

/* 切换浅深色时关闭过渡动画，避免残影 */
.theme-switching, .theme-switching *, .theme-switching *::before, .theme-switching *::after {
  transition: none !important;
}
```

---

## 2. 统一 `880px` 左基准线与右侧栏外扩

所有主视图与子模式保持同一左起点，展开右侧辅助栏或校对栏时向右铺开，左侧正文列不移动。

```css
.app-canvas {
  padding: 36px 40px 80px; /* 顶部宏观留白 + 底部悬浮条安全间距 */
}
.view-shell {
  width: 100%;
  max-width: 880px; /* 全站统一宽度，不混用 680px 居中与 960px 左对齐 */
  margin: 0;        /* 固定左基准线；仅手动全屏沉浸时改为 margin: 0 auto */
}
.split-work-area {
  display: grid;
  grid-template-columns: minmax(0, 880px) 320px;
  gap: 32px;
  align-items: start;
}
```

---

## 3. 2× 像素细节修复写法

### 3.1 无弯钩的竖向焦点条与相邻分割线自动隐藏
圆角行不要写 `border-left` 或 `inset 3px 0 0`。改用独立 `::before` 直胶囊，并在悬停或选中时隐去上下碰撞的细分割线。

```css
.list-row {
  position: relative;
  border-radius: 7px;
  padding: 12px 14px;
}
.list-row::after {
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 1px;
  background: var(--border-soft);
}
.list-row:hover::after,
.list-row.kb-focus::after,
.list-row:has(+ .list-row:hover)::after,
.list-row:has(+ .list-row.kb-focus)::after {
  opacity: 0;
}
.list-row.kb-focus {
  background: var(--bg-subtle);
}
.list-row.kb-focus::before {
  content: "";
  position: absolute;
  left: 0;
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 99px;
  background: var(--accent);
}
```

### 3.2 热力图边缘格悬停防切边（不用 `scale()`）
```css
.heatmap-wrap {
  overflow-x: auto;
  padding: 3px;   /* 留出 3px 描边缓冲，最右列和最底行不会被切边 */
  margin: -3px;
}
.hm-cell:hover {
  box-shadow: 0 0 0 1.5px var(--ink-heading);
}
```

### 3.3 多栏首列负外边距悬停呼吸边（保持文字严格左对齐）
```css
.editorial-col:first-child {
  margin-left: -14px;
  padding-left: 14px;
  border-radius: 6px;
}
```

### 3.4 按钮防竖折与自定义 `<select>` / `<details>` / `<textarea>`
```css
.btn {
  white-space: nowrap;
  flex-shrink: 0; /* 防止窄栏下把按钮文字挤成两行 */
}
.ui-select {
  appearance: none;
  -webkit-appearance: none;
  height: 28px;
  padding: 0 26px 0 10px;
  border: 1px solid var(--border-strong);
  border-radius: 6px;
  background: var(--bg-surface) var(--select-chevron) no-repeat right 8px center / 12px 12px;
  font-size: var(--t-sm);
}
details.clean-details > summary { list-style: none; display: inline-flex; align-items: center; gap: 5px; }
details.clean-details > summary::-webkit-details-marker { display: none; }
textarea.clean-input { resize: none; overflow: hidden; } /* 在 input 事件与 ResizeObserver 中按 scrollHeight 更新高度 */
```

---

## 4. 左边缘悬浮抽屉（避开顶栏 + `14px` 防闪烁桥接区）

侧边栏自动收起后，悬浮抽屉在顶栏可见时从顶栏下方 `12px` 起浮（如 `38px` 顶栏对应 `top: 50px`），全屏顶栏隐藏时再贴回 `top: 12px`，并在左侧加 `14px` 透明桥接区避免鼠标移入时闪烁。

```css
.floating-drawer {
  position: fixed;
  left: 12px;
  top: 50px; /* 顶栏隐藏时切为 12px */
  bottom: 12px;
  width: 206px;
  border-radius: 10px;
  background: var(--bg-sidebar);
  box-shadow: var(--shadow-pop);
  z-index: 90;
}
.floating-drawer::before {
  content: "";
  position: absolute;
  left: -14px;
  top: 0;
  bottom: 0;
  width: 14px;
}
```
