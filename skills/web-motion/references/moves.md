# The move library · 24

Each move: intent → parameters → code. The ranges were tuned by hand — do not invent your own.

## A · Entrance

### 1. stagger-rise
Intent: a group of cards arriving one after another. Most used, most abused.
Params: 12–16px travel, 220ms each, 40ms stagger, `cubic-bezier(.25,.46,.45,.94)`.

```js
const items = document.querySelectorAll('.card');
items.forEach((el, i) => {
  el.animate(
    [{ opacity: 0, transform: 'translateY(14px)' }, { opacity: 1, transform: 'none' }],
    { duration: 220, delay: i * 40, easing: 'cubic-bezier(.25,.46,.45,.94)', fill: 'both' }
  );
});
```

### 2. mask-wipe
Intent: content feels "brushed" in — more directional than a fade.
Params: 260–400ms, `ease-out`. Use `clip-path`, never `height`.

```css
.reveal { clip-path: inset(0 100% 0 0); transition: clip-path 320ms cubic-bezier(.25,.46,.45,.94); }
.reveal.in { clip-path: inset(0 0 0 0); }
```

### 3. scale-settle
Intent: a popover, toast or card "lands" in place with a little inertia.
Params: `scale(.94) → 1`, 220ms, light overshoot curve.

```css
.pop { transform: scale(.94); opacity: 0; transition: transform 220ms cubic-bezier(.34,1.4,.64,1), opacity 160ms ease-out; }
.pop.in { transform: none; opacity: 1; }
```

## B · Text

### 4. word-relay
Intent: a title appears word by word, with natural punctuation rhythm. Better than a whole-line fade.
Params: 40–70ms per word, no travel, opacity + a slight `translateY(6px)` only.

```js
title.innerHTML = words.map(w => `<span>${w}</span>`).join(' ');
[...title.children].forEach((s, i) => s.animate(
  [{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }],
  { duration: 260, delay: i * 55, easing: 'ease-out', fill: 'both' }));
```

### 5. blur-slide
Intent: focus "snapping in", good for big titles.
Params: `blur(6px) → 0`, 10px travel, 300ms. **Never on long text** (unreadable while blurred).

```css
.t { filter: blur(6px); opacity: 0; transform: translateY(10px); transition: 300ms ease-out; }
.t.in { filter: blur(0); opacity: 1; transform: none; }
```

### 6. count-up
Intent: readings, currency, metrics.
Params: 400–900ms, must use `tabular-nums`, decelerate at the end.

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

CSS must set `font-variant-numeric: tabular-nums`.

### 7. type-on
Intent: terminal, code, chat. **Short strings only** — long text makes the user wait.
Params: 25–45ms per character; caret blinks as a 1s square wave.

```js
let i = 0;
const tick = () => { el.textContent = text.slice(0, ++i); if (i < text.length) setTimeout(tick, 35); };
tick();
```

Caret: `border-right: 2px solid; animation: caret 1s steps(1) infinite;`.

## C · Camera and depth

### 8. crash-zoom
Intent: press the viewer's eye onto one target — "look at this".
Params: a 6-frame dash (≈120ms) `ease-in`, zoom 1→2.2–2.6, optional 3–6% settle back.
**Once per page at most.**

```css
.target { transform-origin: 50% 40%; transition: transform 140ms cubic-bezier(.55,.06,.68,.19); }
.stage.zoom .target { transform: scale(2.3); }
```

Settle-back variant: after 80ms ease to `scale(2.2)` with `cubic-bezier(.34,1.56,.64,1)`.

### 9. slow-push
Intent: a polite "please look" emphasis. First-screen background or hero image drifts larger.
Params: 1→1.04 over 6–12s, `linear` or a very slow `ease-out`, can loop back and forth.

```css
@keyframes push { from { transform: scale(1); } to { transform: scale(1.04); } }
.hero-img { animation: push 9s ease-in-out infinite alternate; }
```

(One of the few acceptable permanent animations — slow enough to be nearly still. Must stop
under reduced motion.)

### 10. depth-parallax
Intent: create depth. Foreground fast, background slow.
Params: background 0.2–0.4×, foreground 1×, never above 1.2×.

```js
addEventListener('scroll', () => {
  const y = scrollY;
  back.style.transform  = `translate3d(0, ${y * .25}px, 0)`;
  mid.style.transform   = `translate3d(0, ${y * .5}px, 0)`;
}, { passive: true });
```

Use `translate3d` to stay on the compositor; `passive: true` is not optional.

### 11. cursor-flyover
Intent: demonstrate "this is how the user clicks". Good for demo videos and landing pages.
Params: move over 600–900ms `ease-in-out`; click is `scale(1→.88→1)` over 180ms.

```js
cursor.animate(
  [{ transform: 'translate(0,0)' }, { transform: `translate(${x}px,${y}px)` }],
  { duration: 800, easing: 'cubic-bezier(.45,.05,.55,.95)', fill: 'forwards' }
);
```

Cursor shape via SVG; add a short trail (same colour at 20% opacity, delayed 80ms as a second layer).

## D · Interaction feedback

### 12. press-spring
Intent: the basic feedback on every clickable element.
Params: `scale(.97)`, 120ms down; release rebounds in 160ms.

```css
.btn { transition: transform 160ms cubic-bezier(.34,1.4,.64,1); }
.btn:active { transform: scale(.97); transition-duration: 90ms; }
```

### 13. sheet-from-origin
Intent: menu, popover and sheet grow out of the corner you clicked — not from screen centre.
Params: 150–200ms, `scale(.96) + opacity`, `transform-origin` pointing at the trigger.

```js
const r = trigger.getBoundingClientRect(), p = panel.getBoundingClientRect();
panel.style.transformOrigin = `${r.left + r.width/2 - p.left}px ${r.top + r.height - p.top}px`;
```

### 14. toggle-morph
Intent: switch knob, tab indicator. **Slide the knob — never cross-fade two states.**
Params: 180–240ms spring; the indicator uses `translateX` plus a width change (width relayouts;
acceptable for a small element).

```css
.knob { transform: translateX(0); transition: transform 200ms cubic-bezier(.34,1.3,.64,1); }
[aria-checked="true"] .knob { transform: translateX(20px); }
```

### 15. hover-magnet
Intent: a button that follows the pointer a little, feeling "alive".
Params: follow amplitude ≤ 6px, damped interpolation, returns over 400ms on leave.
**Never on every item in a list.**

```js
btn.addEventListener('pointermove', e => {
  const r = btn.getBoundingClientRect();
  btn.style.transform = `translate(${(e.clientX - r.left - r.width/2) * .2}px, ${(e.clientY - r.top - r.height/2) * .2}px)`;
});
btn.addEventListener('pointerleave', () => { btn.style.transform = ''; });
```

### 16. drag-inertia
Intent: carousel, card stack, bottom sheet.
Params: `transition: none` while dragging; on release project using the last 100ms of velocity,
cap at 14 px/frame, snap with a 40ms spring.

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

## E · Transitions

### 17. shared-element
Intent: list item → detail page, the same object grows in place — visually "no navigation".
Params: 300–420ms, the browser interpolates natively.

```js
document.querySelector('.thumb').style.viewTransitionName = 'hero';
document.startViewTransition(() => renderDetail());
```

### 18. iris-wipe
Intent: open a hole from one point to reveal the next view.
Params: 400–600ms, `ease-in-out`, radius past the screen diagonal.

```css
::view-transition-new(root) { animation: iris 520ms ease-in-out; clip-path: circle(0 at var(--x) var(--y)); }
@keyframes iris { to { clip-path: circle(150% at var(--x) var(--y)); } }
```

### 19. hidden-cut
Intent: two pieces of content must swap at the same spot without a visible jump.
Params: a veil in the page background colour sweeps across (120ms in / 120ms out); cut at its
most opaque point. **The cut must be covered**, or it flashes.

```css
@keyframes veil { 0%{opacity:0} 50%{opacity:1} 100%{opacity:0} }
.veil { background: var(--bg); animation: veil 240ms ease-in-out; }
```

Swap the DOM in JS at the 120ms mark.

## F · Data and ambient

### 20. chart-draw
Intent: a line or area chart "draws" itself.
Params: estimated from path length, `length / 800` seconds; `ease-out`.

```js
const len = path.getTotalLength();
path.style.strokeDasharray = len;
path.animate([{ strokeDashoffset: len }, { strokeDashoffset: 0 }],
  { duration: len / 0.8, easing: 'ease-out', fill: 'forwards' });
```

### 21. gauge-sweep
Intent: ring progress, score gauges.
Params: 600–900ms, `ease-out`, with a count-up in sync.

```css
.ring { stroke-dasharray: 283; stroke-dashoffset: 283; transition: stroke-dashoffset 800ms cubic-bezier(.25,.46,.45,.94); }
```

### 22. marquee-loop
Intent: logo wall, announcement ticker.
Params: 20–40s per cycle, `linear`, duplicate the content for seamlessness, pause on hover.

```css
.track { display: flex; animation: roll 30s linear infinite; }
.track:hover { animation-play-state: paused; }
@keyframes roll { to { transform: translateX(-50%); } }
```

Under reduced motion turn it into a static grid — do not freeze it mid-cycle.

### 23. glow-sweep
Intent: a highlight sweeping a CTA or card edge, once.
Params: 700–900ms, **once**, `ease-in-out`. **One per page at most.**

```css
.sweep::after {
  content: ''; position: absolute; inset: 0; border-radius: inherit;
  background: linear-gradient(105deg, transparent 40%, rgb(255 255 255 / .35) 50%, transparent 60%);
  transform: translateX(-120%); transition: transform 800ms ease-in-out;
}
.sweep:hover::after { transform: translateX(120%); }
```

### 24. flip-insert
Intent: list add/remove/reorder without a flash.
Params: 250–350ms; record old positions, mutate the DOM, translate back, then release.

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

## Do not

- Stack sub-frames for motion blur (40 composite layers; mobile drops frames).
- `transition: all`.
- Animate `height` / `top` / `width` / `margin`.
- Run three or more endless decorative animations at once.
- Chain animations with `setTimeout`.
- Let motion play under `prefers-reduced-motion: reduce`.
- Put crash-zoom on the same page twice.
