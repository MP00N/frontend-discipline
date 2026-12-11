# browser

Purpose: assert behaviour in a real engine, because layout collapse, focus loss and click-after-drag are invisible to every static rule.
Excludes: does not judge taste, does not measure frame rate, does not replace a human on a real device.
Fallback: modules/verify.md
Execution-level: EXECUTED when chromium is present (12 assertions); DELEGATED otherwise, and the skip must be reported

## Why this module exists

A static score of 100 was observed on an artifact whose `max-width` resolved to 64px, so every
line rendered one character wide. Rules check the shape of the code; only an engine checks the
result. Treat a clean scan without this module as "not proven", never as "done".

## Run

```
python3 scripts/browser_check.py --dir <artifact>
python3 scripts/browser_check.py --dir <artifact> --exe /path/to/chrome
```

Exit 0 pass, 1 fail, 2 skipped (no browser). A skip is not a pass: say `behaviour NOT verified`.

## Assertions

| suite | marker | asserts |
| --- | --- | --- |
| generic | always | no horizontal overflow; no text crushed into a column under 120px; interactive targets at least 24px; Tab reaches a focusable element |
| sheet | `[data-sheet]` | starts offscreen; closed = aria-hidden + inert; opens to its stop; drag down snaps closed; attributes follow the snap; Escape closes |
| segmented | `[data-seg]` | exactly one checked; thumb has non-zero width; drag selects the projected segment; ArrowLeft moves selection |

## Two defect classes only this module finds

1. **Intent derived from pixels.** Setting `inert` from animation progress re-applies it while the
   surface is still opening, which blurs the element and kills the keyboard path. Derive state from
   intent (an `opened` flag), never from a transform value.
2. **Click after drag.** The browser fires a `click` on the original target after a drag; a naive
   click handler overwrites the snapped result and the control appears to jump back. Suppress clicks
   for about 400ms after a drag that moved more than 4px.

Both are listed here rather than in `rules.json`: a regex cannot distinguish them from correct code,
and a rule that fires on correct code is worse than no rule.
