# Module registry

Loading mechanism: file-based indirection. The host loads this file only; a module is read
when and only when its row matches. This is a SIMULATED plugin loader, not a host API.

## Grammar (validated by scripts/selftest.py)

- exactly 5 columns per row
- `module` is lowercase, and `modules/<module>.md` must exist
- `requires` is a comma list drawn from: FILE_READ, FILE_WRITE, EXEC, NET, SUBAGENT
- `fallback` names a module that exists, or `none`

| module | use when | requires | cost | fallback |
| --- | --- | --- | --- | --- |
| budget | first step of every run; "too many tokens", "stop pasting whole files", "be faster" | FILE_READ | 1 read, under 300 tokens | tokens |
| tokens | palette, type, spacing; "looks cheap", "template feel", "no taste" | FILE_WRITE | 1 css file, about 40 lines | motion |
| motion | drag, snap, spring, hand-feel, keyboard path, jank | FILE_WRITE, EXEC | 1 css + 1 js, about 150 lines | audit |
| backend | compression, caching, 304, slow first load, remote tuning | EXEC, FILE_WRITE | 1 server + 1 local request | verify |
| audit | "quality analysis", "audit this", "any violations", "why does it feel off" | EXEC | 1 scan, under 2 s | verify |
| verify | "can this ship", "acceptance", "run the gate" | EXEC, FILE_WRITE | 6 assertions, about 3 s | audit |
| safety | "changing existing code", "do not make it worse", "rollback", "is this safe" | FILE_READ, FILE_WRITE, EXEC | 1 snapshot, about 2 s | verify |
| browser | "does it actually work", "it looks broken", "hand-feel", a11y in a real engine | EXEC | 12 assertions, about 8 s | verify |
| handoff | "connect to other skills", "chain it", "integrate", "publish to GitHub" | FILE_READ, EXEC | 1 probe, under 2 s | verify |

default_chain: budget -> tokens -> motion -> backend -> audit -> verify -> browser

change_chain: safety -> audit -> (motion) -> audit -> verify -> browser

`change_chain` applies to existing projects. Baseline first, one edit, compare, roll back on
any regression. Never restructure a working project to satisfy a gate.

## Routing overrides

- Judgement wanted, no code wanted: read `tokens` only, output predicates, create no files.
- Artifact exists, audit only: start at `audit`, skip the first four rows.
- Any blocker from `audit`: return to `motion`, then re-run `audit`. Never jump to `verify`.
- Delivering into a team that already runs other skills: read `handoff` before `verify`.
  It states chain position, ownership of shared numbers, and the text block the next skill reads.
- `EXEC` absent (tier 1 and below): every script step becomes DELEGATED. Give the command,
  mark it "not executed", and forbid the words "verified" and "ran".

## Contract key mapping

This package uses English contract keys on purpose (AI-facing). The parent compiler
`tiered-skill-compiler` uses Chinese keys for the same contract:

| here | parent |
| --- | --- |
| Purpose | 解决 |
| Excludes | 不解决 |
| Fallback | 退回 |
| Execution-level | 执行等级 |
