# budget

Purpose: cap the token and byte cost of a run before any artifact exists.
Excludes: does not lower quality gates, and does not permit skipping modules to save cost.
Fallback: modules/tokens.md
Execution-level: SIMULATED (a discipline; byte counts are measured by scripts/analyze.py)

## Read budget

- One module at a time: read, produce, then read the next. Never preload the set.
- Whole chain = SKILL.md + registry + 6 modules. Cap `thresholds.token_budget` (4400),
  measured ~4150 on 2026-11-28. Estimate = ascii_chars / 4 + non_ascii_chars, enforced by
  `scripts/selftest.py` case `token budget`.
- Never copy module text into SKILL.md. Duplication is how instructions silently diverge.
- English is the default for new rules: same meaning, roughly 40% fewer tokens than CJK prose.

## Write budget

Caps live in `references/rules.json` -> `budget_bytes`. Referenced, never restated.
Exceeding a cap is R12, a warn, and requires one sentence of justification in the report.

## Delivery budget

| situation | output |
| --- | --- |
| editing an existing file | changed hunks only |
| creating a file | full text, no rule restatement |
| report | one line per finding: `path:line R# severity message` |

## Cost cuts, in priority order

1. Define a value once, reference it everywhere. Duplicated constants are the main bloat source.
2. Comments state why, never what. `// increment counter` is deleted.
3. Tables instead of prose whenever the content is a mapping.
4. Delete any sentence that restates a rule already written elsewhere in the package.

## Self-check

`scripts/analyze.py --json` reports `bytes` per file. Compare against `budget_bytes`.
Report the ratio; do not silently accept an overrun.
