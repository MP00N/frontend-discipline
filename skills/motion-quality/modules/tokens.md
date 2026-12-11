# tokens

Purpose: fix the visual base (colour, type, space, radii, curves, spring) as variables before any component code exists.
Excludes: no motion logic (see motion), no build pipeline (see backend).
Fallback: modules/budget.md
Execution-level: EXECUTED (tokens.css was generated and is parsed by analyze.py)

## Why UI reads as cheap

| symptom | cause | rule |
| --- | --- | --- |
| the screen glares | pure #000 on pure #fff | use near-black and near-white families |
| palette soup | more than 6 atomic colours, no roles | R6 |
| broken rhythm | more than 4 font steps, ad-hoc spacing | R7, R8 |
| inconsistent shape | radii and shadows invented per component | R13 |

## Required token groups

| group | count | constraint |
| --- | --- | --- |
| colour | 6 max | each carries a role: paper, ink, accent, muted, line, one optional surface |
| type | 3-4 | ratio 1.25-1.33; display may use clamp() |
| space | 8 steps | multiples of 4; 1px allowed for hairlines only |
| radius | 2-3 | 8 small, 16 container, 999 pill |
| shadow | 2 max | MUST NOT be animated (R2) |
| curve | 2 bezier | standard 200ms, enter 320ms |
| spring | k, c | values live in rules.json -> thresholds.spring |

## Aesthetic predicates (auditable, not taste)

1. Exactly one visual protagonist per screen: one element may use the accent at area scale.
2. Hierarchy comes from weight and whitespace. Borders separate; they never decorate a container.
3. No #000 and no #fff anywhere.
4. At most three alignment lines: left edge, centre axis, right edge of content.
5. Contrast: body at least `thresholds.contrast_body`, text at least 24px at least
   `thresholds.contrast_large`, computed, not eyeballed (R9).

## Contrast verification syntax

Put this on its own line inside the css file:

```
/* @contrast --foreground-var --background-var */
```

analyze.py resolves both variables and computes the WCAG ratio. A variable that does not
resolve is R9 warn. A ratio below the large-text floor is R9 blocker.

## Output

One `css/tokens.css`: `:root` variables plus a three-line comment stating the palette intent.
A raw hex value or a raw px spacing value inside a component file is a defect (R6, R8, R13).
