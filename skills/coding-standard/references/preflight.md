# Preflight

Purpose: close the requirement in a fixed, cheap shape before any file is written.
Excludes: does not design, does not write code, does not replace a spec for large work.
Fallback: SKILL.md §3 Decide
Execution-level: SIMULATED (a template and a linter; `preflight.py` checks the shape, not the truth)

## The shape

Emit exactly these five blocks, in this order. Nothing else before them.

```markdown
## BRIEF
What is being built, for whom, and what "done" looks like. Max 3 lines.

## ASSUMPTIONS
Up to 5 lines. Each is reversible, cheap, and written down. An assumption that is not
written here returns later as a bug.

## QUESTIONS
Up to 3. Only questions whose answer changes the architecture. Delete the block when empty.
Number them so the user can answer "1: A, 2: B".

## PLAN
Up to 5 numbered steps, each one shippable on its own. Name the verification command per step.

## BUDGET
Expected rounds, max lines per reply, and which checks are mechanical rather than read by the model.
```

## Hard rules

1. **Three questions, hard cap.** A fourth means the request is not ready: stop and build the
   most likely version instead of interrogating. This matches SKILL.md §3.
2. **Findable information is never a question.** Read the file, run the command, look at the tree.
   Asking something a `ls` could answer is the most expensive kind of laziness.
3. **Assumptions outrank silence.** Not writing an assumption down does not remove the risk;
   it only hides it until the third round.
4. **A question must name its branch.** "Which structure?" is noise. "Single stylesheet or
   three-file split? A = single, B = split" is answerable.
5. **No prose outside the five blocks** until the user answers or the plan starts.

## Cost discipline

| item | cap | why |
| --- | --- | --- |
| preflight output | 18 lines | it must be cheaper than one round of rework |
| questions | 3 | beyond this the user cannot hold the shape in their head |
| model-side verification | 0 | anything checkable goes to a script |
| reply after each build step | 12 lines | long reports cost more than the artifact |

## When to skip

- One-line answers, chit-chat, pure lookups.
- The artifact already exists and the change is a single known line.
- The user said "just do it" and the decision is reversible: write the assumptions and go.

## Machine check

```
python3 scripts/preflight.py --stdin      # 0 ok, 1 shape violation
python3 scripts/preflight.py spec.md
```

The linter checks shape and caps only. It cannot tell whether the brief is true, whether an
assumption is wise, or whether a question was worth asking. Those are `inferred` judgements
and belong to the model and the user, not to a regex.
