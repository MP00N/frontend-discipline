---
name: ui-polish
description: >-
  UI craft check: concentric radii, optical alignment, shadows, hit areas, tabular numbers,
  icon stroke, timing and interruptibility.
  Load when: **built or redesigned any UI** (set radii / shadows / hit areas / timing from
  here before writing, not after), something feels slightly off, tuning hover / press /
  popover, not refined enough. Not art direction.
  Trigger: UI feels slightly off; polish pass on radii, shadows, hit areas, motion timing.
compatibility: Plain text, no scripts. Browser checks are manual or via Playwright screenshots.
---

# UI Polish

Answers one question only: **why is it one click short, and which line fixes it.** Art
direction belongs to `frontend-design`.

**This is the value table you read before building UI, not a retoucher you run afterwards.**
When starting a new page, fix radii, shadows, spacing and timing from here first — otherwise
you build an ugly default and then rescue it one spot at a time.

**Express the fix through the project's existing style system.** Do not introduce a second
scheme for one corner radius.

**If the project has a `DESIGN.md`, it wins.** That file (Google's DESIGN.md format: YAML
tokens + prose rationale) is the project's own design system — read it before writing and
follow its tokens for colour, type and radius; the generic values below are the fallback
when there is none. Format and linter: `npx @google/design.md lint DESIGN.md`.

## How to look

1. DevTools Animations panel at 10% speed.
2. Walk every state: default, hover, focus, active, loading, empty, error, disabled.
3. Whatever looks off at 10% is the thing you could not name at full speed.

Not seen in a browser → mark the conclusion "unverified".

## Look up the library before writing your own

**Do not write generic components from scratch.** Toast, command menu, OTP input, number
roll, carousel, drag sort, calendar, file upload, data table, popover — all ten have mature
MIT libraries; use them. The table is [references/libraries.md](references/libraries.md).

Hand-rolled wheels are slow, ugly, and always missing states (empty / loading / error /
disabled / keyboard / focus / screen reader). **Only what is not in the table (buttons,
inputs, cards) gets written by hand — and it still follows the values below.**

**Want a motion-heavy kit? Ask first.** For the look (ripple, liquid metal, glow border,
particle loader, 3D card, jelly motion) there is a second tier: curated motion component
kits and design reference sites, in
[references/awesome-ui.md](references/awesome-ui.md). They add dependencies and a visual
style, so **name 2–3 candidates and let the user pick** — never add one silently. The user
may also hand you a link directly; that counts as picking it.

## The five misses

| Symptom | Rule | Fix |
| --- | --- | --- |
| Nested radii wrong | outer radius = inner radius + gap | card 16 + padding 8 → inner button 8 |
| Icon looks off-centre | geometric centre ≠ optical centre | nudge 1–2px, align to the baseline not the box |
| Shadow looks dirty | one big blur | near small shadow + far large shadow, stacked |
| Numbers jitter | missing `tabular-nums` | add to tables, prices, timers |
| Cannot hit it | 24px visual ≠ 24px hit area | pad to 40×40, 44×44 on mobile |

## Motion timing

| Context | Duration |
| --- | --- |
| hover / press | 100–150ms |
| popover, menu, tooltip | 150–200ms |
| page-level entrance | 200–300ms |
| exit | 70–80% of entrance |

Transition `transform` / `opacity` / `filter` only; press `scale(.97)`; popovers open from
their trigger; honour `prefers-reduced-motion`; one hero motion per screen.

Full list (text, icons, motion details): `references/checklist.md`.

## Delivery

List findings one per row, no prose:

| Where | Problem | Fix | Verified by |
| --- | --- | --- | --- |
| `Card.tsx:42` | inner radius 16 does not match the outer | set 8 | screenshot |

End with two separate lines: **unverified**, **not changed** (art direction, out of scope).

## Boundaries

- Do not change the palette, the information architecture, or add dependencies.
- A project with no design system: say so first — **details without a system are random numbers**.
- Copy belongs to `human-copy`, hard rules to `ui-a11y-rules`; conflicts in
  `skill-router/references/precedence.md`.
