# Design System (with numbers)

> A rule without a number is not a rule. "Be restrained" is not a spec.
> "The primary colour appears in exactly four places" is.

---

## 1. Typography

### Type scale (1.25 ratio — don't invent your own)

```
12   secondary info / table notes / labels
14   secondary body / form labels / buttons
16   body (default)
20   section heading
25   page title
31   large heading / dashboard figures
39   landing-page hero
```

Body text **minimum 14px**; default 15–16px.

### Line height

| Context | Line height |
| --- | --- |
| Body (CJK) | 1.7 |
| Body (Latin) | 1.6 |
| Headings | 1.25 |
| Large figures / hero | 1.1 |
| Single-line controls (buttons, inputs) | 1 (height from padding) |

CJK glyphs are full squares with no x-height breathing room — they need one step more leading than Latin.

### Weight

Use **400 / 500 / 600** only.

- No 300 — thin weights look washed out at small sizes
- No 700+ — dense CJK strokes blur together
- For emphasis prefer colour or weight 600; never italic (CJK has no true italic)

### Families (max 2)

```css
--font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI",
             "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei",
             "Noto Sans SC", sans-serif;
--font-mono: ui-monospace, "SF Mono", "JetBrains Mono",
             Menlo, Consolas, monospace;
```

Add `font-variant-numeric: tabular-nums` in tables, or columns won't align.

### Measure

- CJK body: **25–35 characters per line**
- Latin body: **60–75 characters per line**
- Cap it: `max-width: 65ch` or `720px`

Nobody reads a 60-character-wide CJK line.

### Paragraphs

Space between paragraphs > line height. Use `margin-bottom` of at least 0.75 × line height.

### CJK / Latin mixing

Put one half-width space between CJK and Latin: `使用 Python 写脚本`.
Punctuation follows its own script — full-width in CJK, half-width in Latin and digits.

### Forbidden

- `text-align: justify` on CJK body text — produces huge gaps
- A full stop at the end of a heading
- Three or more font sizes inside one paragraph

---

## 2. Colour

### Semantic tokens, never raw hex

```css
--color-bg            /* page background */
--color-surface       /* cards, panels */
--color-surface-2     /* secondary panels, hover backgrounds */
--color-border
--color-border-strong
--color-text
--color-text-muted
--color-text-subtle   /* placeholder, disabled */
--color-primary
--color-primary-hover
--color-on-primary    /* text on primary */
--color-danger / --color-success / --color-warning / --color-info
```

Components reference `var(--color-text)`. Never `#333`.

### A neutral ramp you can use directly

**Light**

| token | value |
| --- | --- |
| bg | `#FAFAFA` |
| surface | `#FFFFFF` |
| surface-2 | `#F4F4F5` |
| border | `#E4E4E7` |
| border-strong | `#D4D4D8` |
| text | `#18181B` |
| text-muted | `#71717A` |
| text-subtle | `#A1A1AA` |

**Dark** (re-authored, not inverted)

| token | value |
| --- | --- |
| bg | `#09090B` |
| surface | `#18181B` |
| surface-2 | `#27272A` |
| border | `#27272A` |
| border-strong | `#3F3F46` |
| text | `#FAFAFA` |
| text-muted | `#A1A1AA` |
| text-subtle | `#71717A` |

### Semantic colours (fixed — don't hand-tune)

```
primary  #2563EB   hover #1D4ED8   on-primary #FFFFFF
danger   #DC2626
success  #16A34A
warning  #D97706
info     #0284C7
```

In dark mode drop lightness and saturation one step — don't reuse the same values.

### Hard rules

- **Primary appears in exactly four places**: primary button, link, current selection, error.
  Never as decoration.
- **Never pure black on pure white** (`#000` on `#fff` glares) → `#18181B` on `#FAFAFA`
- Express hierarchy with **lightness steps**, not stacked shadows:
  bg → surface → surface-2, 3–5% apart
- Body contrast ≥ **4.5:1**; ≥ 18px or bold ≥ **3:1**
- Colour is never the only carrier of information (an error needs an icon or text too)
- At most 3 non-neutral colours on one screen

---

## 3. Spacing and layout

### 8pt grid

Spacing scale: **4 / 8 / 12 / 16 / 24 / 32 / 48 / 64**

Those values only. `13px`, `17px`, `22px` get rejected.

### Inside < outside

A component's inner padding must be smaller than the gap between components, or grouping blurs.

```
card padding 16  →  gap between cards ≥ 24
```

### Vertical rhythm

Section gaps ≥ 2 × the gap between elements inside a section. Let whitespace carry hierarchy,
not dividers.

### Containers

| Context | Max width |
| --- | --- |
| Reading text | 720px / 65ch |
| Forms | 480px |
| Dashboard / admin | 1280–1440px |
| Landing content | 1120–1200px |

Page gutters: ≥ 24px mobile, ≥ 48px desktop. Content never touches the edge.

---

## 4. Radius, borders, shadows

```
--radius-sm: 6px      /* tags, small buttons */
--radius-md: 8px      /* buttons, inputs, cards — default */
--radius-lg: 12px     /* modals, large panels */
--radius-full: 9999px /* avatars, pills */
```

**One system, globally.** No 4px cards next to 12px cards.

- Border **or** shadow to express elevation — not both
- One soft shadow maximum:
  ```
  --shadow-sm: 0 1px 2px rgb(0 0 0 / 0.05);
  --shadow-md: 0 4px 12px rgb(0 0 0 / 0.08);
  ```
- Shadows mean "floating above the page" — only modals, dropdowns, and toasts earn one

---

## 5. Component specs

### Buttons

| Size | Height | Horizontal padding | Font |
| --- | --- | --- | --- |
| sm | 32 | 12 | 14 |
| md | 36 | 16 | 14 |
| lg | 44 | 20 | 16 |

- **At most one primary button per screen** (filled). The rest are secondary (outlined) or ghost (text)
- Label is a **verb**: "Save", "Send", "Delete" — not "OK", "Submit"
- Disabled: desaturate + `opacity: 0.5` + `cursor: not-allowed`. Not just grey
- Loading: **keep the original width** — swap the label or add a spinner, never reflow the layout
- Destructive actions use the danger colour and never sit beside the primary with equal weight

### Inputs

- **Label above the field.** Never use a placeholder as a label — it vanishes on input
- Height matches button md (36)
- Focus: `border-color: primary` + `box-shadow: 0 0 0 3px primary/15%`
- Error: border turns danger; the message sits **below** the field and says how to fix it

### Forms

- Single column. Two-column forms break on narrow screens
- Required marker consistent across the whole product
- Errors shown both in summary (on submit) and per field
- Submit button last, right-aligned or full-width

### Cards

- Padding ≥ 16
- Border or shadow, pick one
- No cards inside cards (three levels of nesting means the hierarchy isn't thought through)

### Tables

- Numeric columns **right-aligned with tabular figures**
- Text columns left-aligned
- Headers left-aligned
- Zebra striping **or** dividers — one, not both
- Row height ≥ 40, or scanning is painful

### States

| State | Treatment |
| --- | --- |
| Empty | One sentence of what's true + one clear action. Not "No data" |
| Loading < 300ms | No indicator at all — just render |
| Loading 300ms–1s | Spinner or progress bar |
| Loading > 1s | Skeleton matching the real content dimensions |
| Error | What happened + how to fix + a retry affordance |
| Success | Lightweight toast, auto-dismiss after 2–4s. No modal |

### Modals

- Structure: title + body + action row
- Click-outside closes — **except for destructive actions**, which require an explicit Cancel
- One modal layer maximum. Never a modal on a modal

---

## 6. Motion

| Context | Duration |
| --- | --- |
| hover / press / focus | 100–150ms |
| enter, exit, expand, collapse | 200–300ms |
| page-level transition | 300–500ms |

Easing:

```css
--ease-standard: cubic-bezier(0.2, 0, 0, 1);  /* default */
--ease-out:      cubic-bezier(0, 0, 0.2, 1);  /* entering */
--ease-in:       cubic-bezier(0.4, 0, 1, 1);  /* leaving */
```

Hard rules:

- **Animate `transform` and `opacity` only.** Animating `width/height/top/left` triggers reflow
- Short distances, short durations. No 800ms slow-motion
- No rotation, bouncing, or scale-spring flourishes
- Respect `@media (prefers-reduced-motion: reduce)` — disable all non-essential animation

---

## 7. Accessibility (measurable)

- Hit target ≥ **44×44px** on touch, ≥ 32×32 desktop
- Focus always visible: `outline: 2px solid primary; outline-offset: 2px`. **Never `outline: none`**
- Icon-only buttons need an `aria-label`
- Form `label` linked to `input` via `for` / `id`
- Contrast: body ≥ 4.5:1, large text ≥ 3:1
- Colour is never the only signal
- Keyboard reachable: tab order matches visual order; no focus traps

---

## 8. Breakpoints

```
sm   640px
md   768px
lg   1024px
xl   1280px
```

**Write mobile first.** Only looking right at desktop width means it isn't finished.

- Touch targets stay ≥ 44px on mobile
- Tables collapse to card lists or scroll horizontally (with a scroll hint)
- Never hardcode container width in `px`

---

## 9. Pre-delivery checklist

- [ ] Every font size is on the scale; nothing invented
- [ ] Every spacing value is a multiple of 4 and on the scale
- [ ] Radius consistent globally
- [ ] Primary colour only in the four permitted places
- [ ] At most one primary button per screen
- [ ] hover / focus / disabled / loading / error / empty states all present
- [ ] Focus ring visible, not removed by `outline: none`
- [ ] Contrast passes
- [ ] Dark mode re-authored, not inverted
- [ ] No horizontal scroll at 375px
- [ ] Motion animates only transform / opacity
- [ ] No emoji
