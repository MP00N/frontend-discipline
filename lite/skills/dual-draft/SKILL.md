---
name: dual-draft
description: >-
  Head-to-head self-review for small deliverables. Produces two blind independent drafts of one
  frozen spec along a forced divergence axis, scores them dimension by dimension against a
  weighted rubric, declares a winner or a tie, then merges the best of both into one shippable
  result. Built for small outputs under ~200 lines where the user can afford roughly 3x the wait.
  触发场景：要比较两种做法；「PK 一下」「哪个更好」；要第二意见；小产出但决策风险高
  （涉及钱、安全、数据丢失）。
  Trigger: compare two approaches, "which is better", second opinion, high-stakes small output.
compatibility: Requires a workspace with python3 (only for scripts/score.py).
---

# Dual Draft

Two blind drafts of one frozen spec, scored per dimension, then merged.

> **The deliverable is the merge, not the winner.**
> The head-to-head is a means of discovering what each draft got right.

## 0. Gate — is this in scope?

Read [gates.md](references/gates.md). Short version:

| | |
| --- | --- |
| **In scope** | one file · one function · one query · one regex · one config · under ~200 lines · a single clear deliverable |
| **Out of scope** | multi-file projects · exploratory work · obvious answers · pure retrieval · time-pressured requests |

State the cost honestly before starting: **two generations plus one judging pass ≈ 3× the wait.**
If it's out of scope, say so in one line and just answer the question normally.

## 1. Freeze the spec

Write out the exact spec both drafts will answer. Same text, verbatim, for both.

Do not let them drift. A comparison between two slightly different questions is worthless —
you'll end up judging which question was better, not which answer.

## 2. Pick exactly ONE divergence axis

From [divergence.md](references/divergence.md). **State it before generating.**

| Axis | Draft A | Draft B |
| --- | --- | --- |
| Paradigm | idiomatic / conventional | a genuinely different approach |
| Dependencies | stdlib only | best available library |
| Priority | readability first | performance / footprint first |
| Failure mode | fail fast, raise | degrade gracefully, return a result |
| Generality | narrow, exactly the spec | general, handles adjacent cases |

One axis only. Two axes makes the comparison unreadable and the divergence unmotivated.

## 3. Generate A — blind

Write draft A in full, to the frozen spec, along side A of the axis.

## 4. Generate B — blind

Write draft B in full, to the same frozen spec, along side B of the axis.

**B must not see A.** If B sees A, B polishes A, and you have one draft plus a diff —
not two independent attempts. This is the single most important rule in the skill.

## 5. Judge

Score each draft **independently, dimension by dimension** against
[rubric.md](references/rubric.md). Never ask "which is better".

Compute the totals with the script — the judge must not touch the arithmetic:

```
python3 /skills/dual-draft/scripts/score.py --rubric code \
  --scores '{"correctness":[5,4],"constraints":[4,4],"edges":[3,5]}'
```

`--list-rubrics` shows the dimensions and weights. `--json` for machine-readable output.

Inside the tie band → declare a tie and merge. A tie is a valid outcome, not a failure.

## 6. Synthesise

The final answer is **one merged deliverable**, plus the reasoning:

```
【Gate】in scope · ~3× cost · axis: <axis>
【Draft A】<full code>
【Draft B】<full code>
【Judge】
  dimension        weight    A    B   note
  ...
  total            —         78   84
【Winner】B by 6.0 — <one sentence why>
【Graft from A】<what A did better, and where it goes in the merge>
【Both missed】<a defect neither draft fixed>
【Final】<the merged, shippable version>
```

Render the labels in the user's language.

Worked example: [examples.md](examples.md)

## Invariants

- **Blind generation is non-negotiable.** B never sees A.
- **Per-dimension scoring, A fully then B fully.** Never interleaved, never holistic.
- **Every score cites a quoted line** from the draft as evidence.
- **The judge must name at least one defect in each draft.** A perfect score from a
  same-model judge is a red flag, not a result.
- **Never reward length, confidence, or comment density.**
- The merge is always produced — even when one draft wins outright.
