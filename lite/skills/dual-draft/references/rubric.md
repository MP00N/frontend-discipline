# Judging Rubric

## The one rule

**Score each draft independently, dimension by dimension. Never ask "which is better".**

Holistic preference is where judges cheat. A judge that decides a winner first will
rationalise every score toward it — that is not a judgement, it's a justification.
Per-dimension scoring, done separately for A and B, makes that structurally harder.

## Anti-bias rules (mandatory)

1. **Blind generation.** B never sees A. Enforced before judging even starts.
2. **Score A on every dimension first. Then score B.** Do not interleave.
3. **Every score cites a quoted line** from the draft as evidence. No quote, no score.
4. **Never reward length.** More code is not more correct.
5. **Never reward confidence.** Assertive comments are not evidence.
6. **Never reward comment density.** A well-named function needs no comment.
7. **A tie is a valid outcome.** Inside the tie band, declare a tie and merge.
8. **Name at least one defect in each draft.** A perfect score from a same-model judge is
   a red flag, not a result.

## Scale (0–5)

| Score | Meaning |
| --- | --- |
| 0 | Broken, or the requirement is missing entirely |
| 1 | Major gaps — works in the happy path only |
| 2 | Works, but with notable holes |
| 3 | Solid; minor nits |
| 4 | Correct and clean |
| 5 | Nothing you would change |

---

## Code rubric

| Dimension | Weight | What it means |
| --- | --- | --- |
| `correctness` | 3 | Does it do exactly what the frozen spec asked? |
| `constraints` | 3 | Does it honour every stated constraint — language, deps, length, style? |
| `edges` | 2 | Empty / null / boundary / malformed input handled |
| `security` | 2 | Injection, traversal, secrets, unsafe deserialisation |
| `simplicity` | 2 | Least machinery that solves the problem |
| `readability` | 2 | Names, structure, comment quality |
| `delivery` | 2 | Runs as-is; dependencies and run steps included |

Total weight: 16. Maximum raw score: 80.

---

## Prose rubric

| Dimension | Weight | What it means |
| --- | --- | --- |
| `requirement` | 3 | Answers the actual ask, not an adjacent one |
| `constraints` | 3 | Length, tone, format, banned items all respected |
| `structure` | 2 | Order and hierarchy serve the reader |
| `specificity` | 2 | Concrete over abstract; numbers over adjectives |
| `accuracy` | 2 | No invented facts, names, numbers, or quotes |
| `voice` | 2 | Register matches the brief |
| `delivery` | 2 | Usable as-is, without a second pass |

Total weight: 16. Maximum raw score: 80.

---

## Tie band

Weighted totals within **5 points** (on the 0–100 normalised scale) → **tie**.

A tie means: **merge, and say so.** Do not break a tie by picking the one that "felt
better". If the rubric genuinely cannot separate them, the honest output is "these are
equivalent; here is the merge", not a coin flip dressed as a verdict.

---

## Computing the score

The judge supplies scores. The script does the arithmetic — the judge must not.

```
python3 /skills/dual-draft/scripts/score.py --rubric code \
  --scores '{"correctness":[5,4],"constraints":[4,4],"edges":[3,5],"security":[4,4],"simplicity":[4,3],"readability":[4,3],"delivery":[3,4]}'
```

- `--list-rubrics` prints the available rubrics with weights
- `--json` emits machine-readable output
- The script exits non-zero if a dimension is missing, so an incomplete judgement can't pass

---

## Evidence format

For each dimension, the judge writes:

```
correctness  A=5  B=4
  A: handles the `1h30m` case directly — "return hours * 3600 + minutes * 60"
  B: rejects bare minutes — "raise ValueError('missing unit')" — spec did not ask for that
```

A score without a quoted line is not a score. Reject it and redo that dimension.
