# safety

Purpose: change an existing project without making it worse, and be able to undo it.
Excludes: does not design features, does not judge taste, does not replace version control.
Fallback: modules/verify.md
Execution-level: EXECUTED for snapshots and comparisons (scripts/baseline.py); DELEGATED for anything you restore by hand

## Rule zero: the numbers here are hypotheses

Every threshold in `references/rules.json` was measured on one artifact on one day. On another
project it can be wrong in both directions: a warn that is irrelevant, or a blocker that is
correct code.

- **Project reality outranks this package.** When a rule and the running page disagree, test the
  page, then say which one you followed and why.
- Never restructure a working project to satisfy the gate. If the gate is wrong, report the gate.
- Never delete a rule, raise a threshold, or split a stylesheet to make a colour turn green.
  That is a false report wearing a green tick.

## Procedure for any change to existing code

```
1. baseline      python3 scripts/baseline.py --dir <project> --label before
2. change ONE thing
3. compare       python3 scripts/baseline.py --dir <project> --compare <id>
4. if exit 1     regressions exist -> --restore <id>, then say what you reverted and why
5. if exit 0     keep it, run verify + browser_check, then re-baseline as "after"
```

One change at a time is not ceremony: with two changes in flight, a regression cannot be
attributed, and the only safe action becomes reverting both.

## What counts as a regression

| status | meaning | action |
| --- | --- | --- |
| new blocker | a rule that checks real breakage now fires | revert that change |
| browser assertion passed, now fails | behaviour broke | revert |
| new warn code | a new trade was made | allowed, but requires one sentence of justification |
| file removed | something was deleted | confirm it was intentional before continuing |
| score dropped, blockers equal | more justified trades | allowed; the score is advisory |

## Rollback discipline

- `baseline.py` copies the artifact into `state/backups/<id>/` before you touch it.
- `--restore <id>` copies those files back and lists what it restored.
- Never restore by regenerating a file from memory; that produces a file that resembles the
  original and fails a diff. If the backup is gone, say so instead of improvising.
- Files created after the baseline are not deleted by `--restore`; they are listed so the user
  decides. Automatic deletion of new files is how "rollback" loses work.
- If the project is under git, prefer git for the restore and use this module only for the
  before/after comparison.
- Snapshots live outside the skills tree (`$MQ_STATE_DIR`, default `~/.cache/motion-quality`).
  Writing generated state into the definition tree was a real mistake here: a backup containing
  `class="bar"` was read by another skill's scanner as leftover placeholder content and failed
  the delivery ritual. Generated state belongs in a cache, not next to the definitions.

## Reporting

State four lines: baseline id, what changed, comparison result, and whether a rollback happened.
If you reverted, say what the revert proved — that is data about the rule, not just the code.
