---
name: workflow
description: >-
  The default pipeline: clarify -> plan -> build -> check -> deliver, each stage with an
  entry and an exit condition, naming which skill to load. Load when: any task that changes
  code, edits docs or ships a product; read this table before picking skills by feel.
  Trigger: any task that changes code or ships something — run this pipeline before loading others.
compatibility: Plain text rules, no scripts, no dependencies.
---

# Workflow

**This is a hard process, not a suggestion.** Any task that changes code, edits docs or ships
a product runs stage 0 through stage 4. **Unless the user explicitly says to skip a stage, all
five stages run — none may be dropped.** "The user did not ask" is not permission to skip:
the default is the full pass.

Non-UI tasks load at most two skills; **UI tasks run the whole mandatory chain from the
inject block with no cap**.

| Stage | Do | Load | Exit condition |
| --- | --- | --- | --- |
| 0 clarify | turn one sentence into a decidable goal | `coding-standard` | goal / constraint / acceptance each written down |
| 1 plan | list the files to change and **what you will not do** | same (decomposition) | file list <= 5 lines, includes the rollback |
| 2 build | write only what the plan says | none | it runs / it opens |
| 3 check | flag your own mistakes first | `code-guardian`; for UI **all three**: `ui-polish` + `ui-a11y-rules` + `code-guardian` | 0 ERROR; every WARN has a reason |
| 4 deliver | say what you did and did not do | `git-love`; add `github-readme` if a README changed | report has an "unverified" section |

## Stage 0: clarify

- **One question at a time.** Offer 2–4 concrete options; never ask "do you want X or not".
- Anything findable in code or files: look it up, do not ask.
- After 3 questions still unclear: stop and list the open points for the user to pick from.
- If the prompt itself is garbled, run `prompt-enhancer` first, then scope the task.

## Stage 1: plan

Written down, not just thought through:

1. Which files change (list them; more than 5 means it should be split).
2. **State what you will not do** — this line is mandatory.
3. How it will be verified (command, screenshot, which page opens).

## Stage 2: build

For UI work, set the direction before writing: `frontend-design` (if installed; else use
`design-taste-frontend`, `impeccable` or `hallmark` from the full tier) → `ui-polish`
values → `web-motion` motion. When the user gives no constraint, **follow the UI baseline in
the inject block** — do not go loose because nobody is watching; nobody watching is exactly
when it turns ugly.

Four minimal-change rules (after Karpathy):

1. **Do not fill gaps by guessing.** Not enough information → back to stage 0.
2. **No over-design.** No abstraction layer for a simple task.
3. **Change only what the task needs.** Do not refactor unrelated files along the way.
4. **Keep unrelated code and its formatting.** Do not reflow or restyle comments.

## Stage 3: check

- Code: `code-guardian` seven-dimension review + static check.
- UI: **all of them** — `ui-polish` (craft) + `ui-a11y-rules` (hard rules) + `code-guardian`;
  with motion add `motion-quality` (gate) and `web-motion` (how to write). Read the `ui-polish`
  and `web-motion` values *before* writing, not after.
- Copy: `human-copy` (when there is copy).
- Markdown: `github-readme`'s `md_check.py` (render-time pitfalls: Mermaid labels, nested
  fences, dead anchors, table columns).
- Skill files themselves changed: run `skill-guard` first.
- **Fix findings on the spot**, do not write a list for next time.

## Stage 4: deliver

- Commit through `git-love`: `git status` first, small commits, state the escape hatch before
  any destructive command.
- Report in three blocks: **what was done / what was not / what was not verified**.
- Paste the screenshot or command output; "verified" alone is not a report.
- **Write the pitfall back into the skill.** Fixing a bug is not finished until the rule that
  should have caught it exists (rules → `code-guardian/ledger/lessons.md`; checks → a script
  plus a self-test case), or the next person steps on it.

## When to leave this line

Only these three cases may skip the full pass; **everything else runs it**:

- The user **explicitly says** "skip / just one step / leave that for now" → obey, but name
  the skipped step in the delivery.
- A pure question, lookup or chat (no file produced) → do not start.
- The task is exactly one skill's scope (e.g. "review this PR") → use that skill and enter at
  its stage.

**The user naming a skill does not mean only that step runs.** It selects the entry point;
the checks still apply unless the user explicitly says "only this step".

**Leaving out a stage and calling it done = a failed delivery.** The report must list: what
was done / which step was skipped, why, whether the user asked for the skip / what was not verified.

## Relation to other skills

`skill-router` answers "which skills exist"; this skill answers "in what order". Conflict
rulings: `skill-router/references/precedence.md`.
