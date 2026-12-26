# Timing grammar

Nine times out of ten, motion does not look wrong — **duration, curve, stagger and hold**
are wrong. Those four numbers.

## 1. Duration

| Distance / change | Duration | Note |
| --- | --- | --- |
| state colour, focus ring | 80–120ms | longer feels sticky |
| press rebound | 100–150ms | release returns at once |
| small element entrance (<100px travel) | 150–240ms | never over 300 |
| panel / sheet / drawer | 200–320ms | close at 70–80% |
| full-screen transition | 300–500ms | longer reads as a hang |
| performance layer (first screen assembly) | 600–2000ms | must pair with holds |
| scroll-driven | bound to scroll distance | no fixed duration, see §8 |

**Rule of thumb**: longer travel gets longer duration, but growth is sub-linear. 8px takes
120ms, 400px takes 400ms — not 6000ms.

## 2. Curves

```css
--ease-out-quad:  cubic-bezier(.25, .46, .45, .94);   /* default entrance */
--ease-out-cubic: cubic-bezier(.215, .61, .355, 1);   /* a more expensive entrance */
--ease-in-quad:   cubic-bezier(.55, .085, .68, .53);  /* exit, leaving */
--ease-in-out:    cubic-bezier(.455, .03, .515, .955);
--ease-spring-ish: cubic-bezier(.34, 1.56, .64, 1);   /* light overshoot */
```

- **Entrance uses ease-out** (fast start, slow settle); exit uses ease-in. The reverse reads as
  something dragging.
- **Never default to `ease`.** Soft at both ends — the main source of cheap feel.
- **Keep overshoot restrained**: `cubic-bezier(.34, 1.56, .64, 1)` overshoots about 8%, enough.
  20% overshoot looks like jelly.
- Large travel (>200px) or gesture inertia: a spring, not a bezier.

## 3. Springs

Three parameters: `stiffness` (higher is faster), `damping` (lower bounces more), `mass`.

| Feel | stiffness | damping | Visual duration |
| --- | --- | --- | --- |
| UI element (steady, almost no bounce) | 400 | 40 | ~250ms |
| popover appearing (light bounce) | 320 | 26 | ~350ms |
| drag return (obvious rebound) | 260 | 22 | ~450ms |
| exaggerated (use with care) | 200 | 14 | ~600ms |

Damping ratio `ζ = damping / (2 * sqrt(stiffness * mass))`:

- `ζ >= 1`: no bounce, settles steadily (large panels)
- `0.7 <= ζ < 1`: slight overshoot, the "good UI" feel
- `ζ < 0.6`: obvious bounce, drag and small elements only

Express a spring in CSS by sampling it into `linear()`:

```
python3 scripts/spring_linear.py 320 26 1 350
```

It prints a `linear(...)` and a suggested duration, ready for `transition-timing-function`.
In JS use WAAPI's `easing` or integrate it yourself — see §4 on velocity carrying over.

## 4. Velocity carries over (drag and release)

At the moment of release the animation **must take over the pointer's instantaneous velocity**,
or the feel instantly turns fake.

1. Sample the last ~100ms of pointer movement and compute `v` (px/ms).
2. Start from the current position at release — never jump back to the origin.
3. Project with `v`: `target = current + v * decay time`, then snap to the nearest stop.
4. Cap the velocity (e.g. 14 px/frame), or a flick sends it off screen.

While dragging: **change `transform` only, no `transition`** — otherwise every frame chases the
pointer and it feels springy/rubbery.

## 5. Stagger and breathing

- Stagger adjacent elements by **30–60ms**. Beyond 80ms the wait becomes noticeable.
- A group of 8 elements: `0, 40, 80, ... 280ms`; after the last lands, hold 300ms.
- Either `transition-delay` or `animation-delay` works, but **total = single duration +
  (n-1) × stagger** — and you must be able to state that number.
- **A hold is not wasted time**: a 2-second performance segment usually needs 0.5–0.8s of stillness.

## 6. Hierarchy

| Role | Travel | Opacity | Duration |
| --- | --- | --- | --- |
| hero (first-screen title, main image) | 24–48px or scale 0.9→1 | 0→1 | long |
| secondary (cards, lists) | 8–16px | 0→1 | medium |
| background (grid, texture) | 0–4px or opacity only | 0.4→1 | short or none |

**The hierarchy gap must be visible**: hero 400ms, secondary 240ms, background 120ms. All 300ms
means there is no hero.

## 7. Interruptibility

Ask before writing: **the user clicks again halfway through — what happens?**

- Use a CSS transition (interruptible, takes over from the current value) — not `@keyframes` +
  `forwards` queued behind each other.
- With WAAPI, read the current value via `getComputedStyle` before `cancel()` and start there.
- Never use `transitionend` as a state machine; state comes from data, motion only expresses it.
- Expand/collapse on one shared transform variable interrupts naturally.

## 8. Scroll-driven

```css
@supports (animation-timeline: view()) {
  .card {
    animation: rise linear both;
    animation-timeline: view();
    animation-range: entry 10% cover 35%;
  }
}
@keyframes rise { from { opacity: 0; transform: translateY(24px); } }
```

- Progress follows scroll position — **not** "play once when scrolled into view". For play-once,
  use `entry` in `animation-range`.
- Do not also fire `IntersectionObserver` on the same element — they fight.
- Unsupported browsers degrade to static (wrapped in `@supports`), never to "never appears".
- On wide horizontal pages use `scroll-timeline` to share one axis across elements — that is
  what makes a continuous camera move feel continuous.

## 9. Numbers and charts

- Number rolls need `tabular-nums` or the width jitters.
- Counters run 400–900ms; the last digit changes too fast to read. Currency gets 900ms plus a hold.
- Line draw: `stroke-dasharray` + `stroke-dashoffset`; duration ≈ path length / 800.
- Bar growth: `scaleY` + `transform-origin: bottom`, never `height` (it relayouts).
