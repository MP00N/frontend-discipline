# Full checklist

`SKILL.md` lists only the five most common misses; this is the whole set. **Read on demand —
do not memorise the page.**

## 1. Shape and surface

- **Concentric radii**: outer radius = inner radius + gap. Card 16px with 8px padding → the
  button inside is 8px.
- **Optical alignment beats geometric**: circular, triangular and pointed icons drift when
  centred geometrically; nudge 1–2px. Align text to icon by baseline, not by box.
- **Separate with a stroke**: a 1px translucent black or white line (`rgb(0 0 0 / .06)`) is
  cleaner than a grey fill.
- **Stacked shadows**: a near small shadow (1px 2px, low alpha) + a far large shadow (8px 24px,
  lower alpha). A single `0 4px 24px` looks dirty.
- **Image stroke**: light images bleed on white — add a 1px inset stroke.
- **Hit area decoupled from visual size**: a 24px icon button gets a 40×40 hit area (44×44 on
  mobile), via padding or a pseudo-element — never by enlarging the icon.

## 2. Text

- **Numbers use `font-variant-numeric: tabular-nums`**: tables, prices, timers, percentages,
  progress.
- **Measure**: body text at most ~70 characters; add `max-width` beyond that.
- **Heading wrap**: `text-wrap: balance`; body `pretty` to avoid orphans.
- **Font smoothing**: `-webkit-font-smoothing: antialiased` only for light text on a dark
  ground — on a light ground it thins the glyphs.
- **Chinese hierarchy** comes from size and colour contrast, not stacked weights. If only
  400/500/700 exist, do not pretend there is a 600.

## 3. Motion

| Context | Duration | Note |
| --- | --- | --- |
| hover / press feedback | 100–150ms | past 200ms it sticks to the cursor |
| popover, menu, tooltip | 150–200ms | pair with a slight 0.96→1 scale |
| page-level entrance | 200–300ms | first screen only |
| exit | 70–80% of entrance | leaving is fast |

- Transition `transform` / `opacity` / `filter` only — never `transition: all`.
- Press state `scale(0.97)`, not 0.9.
- `transform-origin` points at the trigger, not the centre.
- Animation must be interruptible: use a CSS transition, not a queued `animation`.
- Entrance never animates `top` / `left` / `height`.
- Under `prefers-reduced-motion: reduce` keep opacity, drop translation and scaling.
- One hero motion per screen; decorative loops are noise by default.

## 4. Icons

- One stroke width across the whole interface: 1.5 or 2.
- State via `currentColor`; never swap icon files for hover.
- Do not use a filled variant for hover — the visual weight jumps.
- Sizes snap to 16 / 20 / 24.

## 5. Delivery format

| Where | Problem | Fix | Verified by |
| --- | --- | --- | --- |
| `Card.tsx:42` | inner button radius 16 mismatches the outer | set inner to 8 | screenshot compare |

Close with two lines: **unverified**, **not changed**.
