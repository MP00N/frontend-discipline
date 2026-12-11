# Commit message guide

## Subject line

```
type(scope): summary
```

- `type` — the nature of the change, from the table below. Required.
- `scope` — which part of the repo it touches. Optional but strongly preferred. Use an
  existing directory or domain name; never invent a synonym for one that already exists.
- `summary` — verb-first, what changed, ≤ 50 characters, no trailing period.

## Types

| Type | Use for | Anti-pattern |
| --- | --- | --- |
| `feat` | New user-visible capability | Calling an internal refactor a feat |
| `fix` | Fixing a describable defect | "Tweaked something" filed as fix |
| `refactor` | Restructure with no behaviour change | Also changing behaviour under this label |
| `perf` | Only for speed | No before/after numbers |
| `docs` | Docs, comments, README | Code changes smuggled in |
| `test` | Test-only changes | Implementation and tests together, labelled test |
| `build` | Dependencies, build scripts, packaging | — |
| `ci` | Pipeline config | — |
| `chore` | Housekeeping that does not affect the artefact | Hiding a feat here to avoid review |
| `revert` | Rolling back a specific commit | Hand-written revert that does not say what it reverts |

If the repo already has its own convention, **the repo wins**. Check
`git log --oneline -20` before inventing one.

## Good and bad

```
# Good
fix(auth): reject requests with expired tokens

Validation compared only the signature and never checked the exp claim, so an
expired token still passed for up to 24 hours. Verify exp explicitly after the
signature check and add a regression test for a stale token.
```

```
# Bad: what changed, not why; and it hides two changes
update code
```

```
# Bad: three unrelated things in one commit, so rollback takes all three
feat(order): add export, fix rounding, bump deps
```

```
# Good: split into three
feat(order): export orders by date range
fix(order): round amounts in cents to avoid float drift
build: upgrade pandas to 2.2.3
```

## Body

- Blank line after the subject
- Explain motive: what the old version got wrong, why this approach, what trade-off you
  accepted
- Wrap at 72 columns
- Never write "address review comments" — write what the comment was and what changed

## Breaking changes

Separate paragraph at the end:

```
BREAKING CHANGE: /v1/orders.status changed from integer to string
```

Include the migration path in the body. Downstream teams cannot guess it.

## Language

Match the repo. If the last hundred subjects are English, write English; if they are
Chinese, write Chinese. Never mix within one history. When mixing scripts inside a line,
put a space between CJK and Latin or digits.
