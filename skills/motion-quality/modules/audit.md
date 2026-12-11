# audit

Purpose: convert motion and design judgement into countable violations with `path:line`.
Excludes: no visual verdict, no frame-rate measurement, no design invention.
Fallback: modules/verify.md
Execution-level: EXECUTED (analyze.py run against the artifact, real line numbers)

## Run

```
python3 scripts/analyze.py --dir <artifact> [--json] [--fail-under 85]
```

## Rule index

Severity, title and fix text live in `references/rules.json`. This table is an index only.

| code | detects |
| --- | --- |
| R1 | transition shorthand lists `all` |
| R2 | transition or animation targets layout or box-shadow |
| R3 | motion present, no reduced-motion branch |
| R4 | pointerdown handler, no `touch-action: none` |
| R5 | legacy mouse or touch listeners |
| R6 | atomic colours above cap |
| R7 | font steps above cap |
| R8 | spacing off the 4px grid |
| R9 | contrast below threshold |
| R10 | `!important` |
| R11 | inline style attribute |
| R12 | file over byte budget |
| R13 | repeated px literal that should be a token |
| R14 | ease family used as a curve |
| R15 | will-change used too often |

## Reading discipline

- blocker: fix now, delivery is blocked, no deferral and no "known issue" waiver.
- warn: allowed only with one sentence in the report saying why it is acceptable.
  Cannot write that sentence, then fix it.
- score = 100 - 12 * blockers - 3 * warns, floored at 0. The score is a summary.
  The target is `blockers == 0`, not a high score.
- One finding per line, format `path:line R# severity message`. No prose summaries.

## Calibration duty

Before trusting a clean score, feed the scanner a known-bad fixture and confirm it fires.
A scanner that reports 100 on broken input is broken, and a clean report from it is a false
negative dressed as good news. Fixtures used for calibration on 2026-11-28: a one-line
`transition: all ... ease`, an untokenised 13px margin, and a 1.23:1 contrast pair.
