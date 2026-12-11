# 动作库 · 24

每个动作：意图 → 参数 → 代码。参数区间是手调出来的，别自己发明数字。

## A · 入场

### 1. stagger-rise（错峰上浮）
意图：一组卡片依次就位。最常用，也最容易被用滥。
参数：位移 12~16px，单项 220ms，错峰 40ms，`cubic-bezier(.25,.46,.45,.94)`。

```js
const items = document.querySelectorAll('.card');
items.forEach((el, i) => {
  el.animate(
    [{ opacity: 0, transform: 'translateY(14px)' }, { opacity: 1, transform: 'none' }],
    { duration: 220, delay: i * 40, easing: 'cubic-bezier(.25,.46,.45,.94)', fill: 'both' }
  );
});
```

### 2. mask-wipe（遮罩揭示）
意图：内容像被"刷"出来，比淡入更有方向感。
参数：260~400ms，`ease-out`。用 `clip-path` 而非 `height`。

```css
.reveal { clip-path: inset(0 100% 0 0); transition: clip-path 320ms cubic-bezier(.25,.46,.45,.94); }
.reveal.in { clip-path: inset(0 0 0 0); }
```

### 3. scale-settle（落位）
意图：弹层、toast、卡片"放"到位置上，带一点惯性。
参数：`scale(.94) → 1`，220ms，轻过冲曲线。

```css
.pop { transform: scale(.94); opacity: 0; transition: transform 220ms cubic-bezier(.34,1.4,.64,1), opacity 160ms ease-out; }
.pop.in { transform: none; opacity: 1; }
```

## B · 文字

### 4. word-relay（逐词接力）
意图：标题按词出现，句读自然。比整句淡入有节奏。
参数：每词 40~70ms，位移 0，只做 opacity + 轻微 `translateY(6px)`。

```js
title.innerHTML = words.map(w => `<span>${w}</span>`).join(' ');
[...title.children].forEach((s, i) => s.animate(
  [{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }],
  { duration: 260, delay: i * 55, easing: 'ease-out', fill: 'both' }));
```

### 5. blur-slide（模糊滑入）
意图：焦点"合焦"，适合大标题。
参数：`blur(6px) → 0`，位移 10px，300ms。**不要用于长文本**（模糊期间无法阅读）。

```css
.t { filter: blur(6px); opacity: 0; transform: translateY(10px); transition: 300ms ease-out; }
.t.in { filter: blur(0); opacity: 1; transform: none; }
```

### 6. count-up（数字滚动）
意图：读数、金额、指标。
参数：400~900ms，必须 `tabular-nums`，末段减速。

```js
function count(el, to, ms = 700) {
  const t0 = performance.now();
  const step = now => {
    const p = Math.min(1, (now - t0) / ms);
    el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3))).toLocaleString();
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
```

CSS 必须加 `font-variant-numeric: tabular-nums`。

### 7. type-on（打字）
意图：终端、代码、对话。**只给短句**，长文本用户会等。
参数：每字符 25~45ms，光标闪烁 1s 方波。

```js
let i = 0;
const tick = () => { el.textContent = text.slice(0, ++i); if (i < text.length) setTimeout(tick, 35); };
tick();
```
光标用 `border-right: 2px solid; animation: caret 1s steps(1) infinite;`。

## C · 相机与深度

### 8. crash-zoom（急推）
意图：把视线一把按到某个目标上，"看这个"。
参数：6 帧左右的冲刺（≈120ms）`ease-in`，zoom 1→2.2~2.6，到位后可选 3~6% 回弹。
**全页最多用一次。**

```css
.target { transform-origin: 50% 40%; transition: transform 140ms cubic-bezier(.55,.06,.68,.19); }
.stage.zoom .target { transform: scale(2.3); }
```
回弹款：到位后 80ms 用 `cubic-bezier(.34,1.56,.64,1)` 收到 `scale(2.2)`。

### 9. slow-push（缓推）
意图："请看"的礼让式强调。首屏背景或主图轻微放大。
参数：1→1.04，6~12s，`linear` 或极缓 `ease-out`，可循环往复。

```css
@keyframes push { from { transform: scale(1); } to { transform: scale(1.04); } }
.hero-img { animation: push 9s ease-in-out infinite alternate; }
```
（这是少数可接受的常驻动画，因为它慢到几乎不动。开了减动效要停。）

### 10. depth-parallax（多层视差）
意图：制造纵深。前景快、背景慢。
参数：背景 0.2~0.4 倍速，前景 1 倍，别超过 1.2。

```js
addEventListener('scroll', () => {
  const y = scrollY;
  back.style.transform  = `translate3d(0, ${y * .25}px, 0)`;
  mid.style.transform   = `translate3d(0, ${y * .5}px, 0)`;
}, { passive: true });
```
用 `translate3d` 走合成层；`passive: true` 不能省。

### 11. cursor-flyover（假光标）
意图：演示"用户会这样点"。演示视频与落地页都好用。
参数：移动 600~900ms `ease-in-out`，点击是 `scale(1→.88→1)` 共 180ms。

```js
cursor.animate(
  [{ transform: 'translate(0,0)' }, { transform: `translate(${x}px,${y}px)` }],
  { duration: 800, easing: 'cubic-bezier(.45,.05,.55,.95)', fill: 'forwards' }
);
```
光标形状用 SVG，末尾带一点"尾迹"（同色 20% 透明度、延迟 80ms 的第二层）。

## D · 交互反馈

### 12. press-spring（按压）
意图：所有可点元素的基本反馈。
参数：`scale(.97)`，120ms，松手 160ms 回弹。

```css
.btn { transition: transform 160ms cubic-bezier(.34,1.4,.64,1); }
.btn:active { transform: scale(.97); transition-duration: 90ms; }
```

### 13. sheet-from-origin（从触发点展开）
意图：菜单、popover、sheet 从被点的那个角长出来，而不是从屏幕中心。
参数：150~200ms，`scale(.96) + opacity`，`transform-origin` 指向触发元素。

```js
const r = trigger.getBoundingClientRect(), p = panel.getBoundingClientRect();
panel.style.transformOrigin = `${r.left + r.width/2 - p.left}px ${r.top + r.height - p.top}px`;
```

### 14. toggle-morph（开关）
意图：开关滑块、tab 指示器。**滑块平移，不要两个状态互相淡入淡出**。
参数：180~240ms 弹簧；指示器用 `translateX` + 宽度变化（宽度变化会重排，量少可接受）。

```css
.knob { transform: translateX(0); transition: transform 200ms cubic-bezier(.34,1.3,.64,1); }
[aria-checked="true"] .knob { transform: translateX(20px); }
```

### 15. hover-magnet（磁吸）
意图：按钮轻微追随指针，增加"活"的感觉。
参数：跟随幅度 ≤ 6px，用阻尼插值，离开后 400ms 归位。**不要用于列表中的每个元素。**

```js
btn.addEventListener('pointermove', e => {
  const r = btn.getBoundingClientRect();
  btn.style.transform = `translate(${(e.clientX - r.left - r.width/2) * .2}px, ${(e.clientY - r.top - r.height/2) * .2}px)`;
});
btn.addEventListener('pointerleave', () => { btn.style.transform = ''; });
```

### 16. drag-inertia（拖拽 + 惯性吸附）
意图：轮播、卡片堆、底部抽屉。
参数：拖拽中 `transition: none`；松手用最近 100ms 的速度投影，上限 14 px/帧，吸附 40ms 弹簧。

```js
let track = 0, last = { t: 0, x: 0 }, v = 0;
el.addEventListener('pointermove', e => {
  const now = performance.now();
  if (now - last.t > 0) v = (e.clientX - last.x) / (now - last.t);
  last = { t: now, x: e.clientX };
  track += e.movementX;
  el.style.transform = `translateX(${track}px)`;
});
el.addEventListener('pointerup', () => {
  const projected = track + Math.max(-14, Math.min(14, v * 160));
  const snap = Math.round(projected / cardWidth) * cardWidth;
  el.style.transition = 'transform 300ms cubic-bezier(.34,1.2,.64,1)';
  el.style.transform = `translateX(${snap}px)`;
});
```

## E · 转场

### 17. shared-element（共享元素）
意图：列表项 → 详情页，同一个东西连续放大，视觉上"没有跳转"。
参数：300~420ms，浏览器原生做插值。

```js
document.querySelector('.thumb').style.viewTransitionName = 'hero';
document.startViewTransition(() => renderDetail());
```

### 18. iris-wipe（圆形遮罩）
意图：从一个点"开一个洞"露出下一个画面。
参数：400~600ms，`ease-in-out`，半径盖过屏幕对角。

```css
::view-transition-new(root) { animation: iris 520ms ease-in-out; clip-path: circle(0 at var(--x) var(--y)); }
@keyframes iris { to { clip-path: circle(150% at var(--x) var(--y)); } }
```

### 19. hidden-cut（隐藏切点）
意图：两段内容必须在同一位置切换，但不想看到"跳"。
参数：用一个与底色同色的遮罩快速过一下（120ms 进 / 120ms 出），切点在遮罩最不透明处。
要点：**切点必须被挡住**，否则就是闪烁。

```css
@keyframes veil { 0%{opacity:0} 50%{opacity:1} 100%{opacity:0} }
.veil { background: var(--bg); animation: veil 240ms ease-in-out; }
```
JS 在 120ms 处替换 DOM。

## F · 数据与环境

### 20. chart-draw（图表绘制）
意图：折线/面积图"画"出来。
参数：按路径长度估算，`length / 800` 秒；`ease-out`。

```js
const len = path.getTotalLength();
path.style.strokeDasharray = len;
path.animate([{ strokeDashoffset: len }, { strokeDashoffset: 0 }],
  { duration: len / 0.8, easing: 'ease-out', fill: 'forwards' });
```

### 21. gauge-sweep（仪表）
意图：环形进度、分数表。
参数：600~900ms，`ease-out`，数字同步 count-up。

```css
.ring { stroke-dasharray: 283; stroke-dashoffset: 283; transition: stroke-dashoffset 800ms cubic-bezier(.25,.46,.45,.94); }
```

### 22. marquee-loop（无缝循环）
意图：logo 墙、滚动公告。
参数：20~40s 一轮，`linear`，必须复制一份内容保证无缝，hover 暂停。

```css
.track { display: flex; animation: roll 30s linear infinite; }
.track:hover { animation-play-state: paused; }
@keyframes roll { to { transform: translateX(-50%); } }
```
减动效时改成静态网格，别硬停在一半。

### 23. glow-sweep（扫光）
意图：CTA、卡片边缘的高光扫过，强调一次。
参数：700~900ms，只扫**一次**，`ease-in-out`。**一个页面最多一处。**

```css
.sweep::after {
  content: ''; position: absolute; inset: 0; border-radius: inherit;
  background: linear-gradient(105deg, transparent 40%, rgb(255 255 255 / .35) 50%, transparent 60%);
  transform: translateX(-120%); transition: transform 800ms ease-in-out;
}
.sweep:hover::after { transform: translateX(120%); }
```

### 24. flip-insert（列表插入连续性）
意图：列表增删、排序时不要"闪一下"。
参数：250~350ms，先记录旧位置，改 DOM，再反向位移并回弹。

```js
const first = new Map([...list.children].map(el => [el.dataset.id, el.getBoundingClientRect()]));
render();
for (const el of list.children) {
  const a = first.get(el.dataset.id); if (!a) continue;
  const b = el.getBoundingClientRect();
  const dx = a.left - b.left, dy = a.top - b.top;
  if (dx || dy) el.animate([{ transform: `translate(${dx}px,${dy}px)` }, { transform: 'none' }],
    { duration: 300, easing: 'cubic-bezier(.25,.46,.45,.94)' });
}
```

---

## 别做的事

- 逐帧子帧叠加做运动模糊（40 层合成，移动端必掉帧）。
- `transition: all`。
- 动画 `height` / `top` / `width` / `margin`。
- 无限装饰动画同时开三个以上。
- 用 `setTimeout` 串动画。
- 让动效在 `prefers-reduced-motion: reduce` 下照演。
- 同一个页面里 crash-zoom 出现两次。
