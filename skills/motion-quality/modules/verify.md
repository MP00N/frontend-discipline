# verify

Purpose: run assertions that can fail, before anything is called deliverable.
Excludes: no visual verdict, no hand-feel verdict, no performance profiling.
Fallback: modules/motion.md
Execution-level: EXECUTED (6 assertions, exit code observed)

## The gate is blockers == 0, not a score

A warning is a design trade that carries a written reason. Enough justified trades must not be
able to fail a project on arithmetic. The score is reported as advisory; a score gate exists only
when the caller asks for one with `--threshold N`.

This replaced an earlier version that hard-required `score >= 85` while the same document claimed
"the target is blockers == 0". Two rules that contradict each other mean the stricter one silently
wins; that is how a correct project gets marked red.

## Layout is discovered, not assumed

The earlier version demanded exactly `css/tokens.css` + `css/motion.css` + `js/motion.js`, so a
correct single-stylesheet project failed on `files`, `css order` and `reduced motion` at once.
Now:

| asserted | when |
| --- | --- |
| at least one `.html` and one `.css` exists | always |
| `blockers == 0` | always |
| `tokens.css` linked before `motion.css` | only if both exist; otherwise SKIP with the reason |
| `prefers-reduced-motion` present | only if the css actually declares motion; otherwise SKIP |
| gzip + ETag + 304 + `/api/motion-config` | always |
| `state/verify.md` roundtrip | always |

A SKIP is not a PASS. It names what was not checked, so the report cannot imply coverage it lacks.

## Run

```
python3 scripts/verify.py --dir <artifact>
python3 scripts/verify.py --dir <artifact> --threshold 85   # opt-in score gate
```

The script binds port 0, starts and stops its own server, leaves no listener behind.

## On failure

Report the assertion name, the actual returned value, and the fix. Lowering a threshold to pass is
a false report, not a workaround.

## Never claim

Hand-feel, visual quality, real-device frame rate. Name the exact human checks instead, or run
`modules/browser.md` when a browser is available.
