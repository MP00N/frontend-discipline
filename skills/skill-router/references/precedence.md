# Conflict resolution

When two skills both apply and disagree, **this table decides; do not improvise a ruling.**
Improvising costs the model more on back-and-forth than reading either skill.

| Situation | Who decides | How the other is used |
| --- | --- | --- |
| copy wording vs visual layout | `ai-slop-zh` owns the words | `ui-polish` owns visuals only, never rewrites copy |
| report structure vs findings | `coding-standard` sets structure (done / not done / unverified / assumed) | `code-guardian` fills "findings" only, never invents a second format |
| how motion is written vs whether it passes | `web-motion` owns how | `motion-quality` owns the gate; write first, verify after — never use the gate as the way to write |
| a11y checklist vs code dimension | `ui-a11y-rules` owns the verdict | `code-guardian`'s a11y dimension is supplementary; the checklist wins |
| motion duration | `ui-polish`'s timing table | `web-motion`'s move library owns shape only |
| authored skill vs upstream on the same ground | authored wins (workflow, single voice) | upstream supplies numbers and recipes (e.g. `better-motion` curves) |
| dirty prompt vs vague requirement | `prompt-enhancer` cleans the language first | then hand the cleaned text to `coding-standard` to scope |

## Three tie-breakers

1. **The more specific one wins.** A number beats an adjective.
2. **The later one wins.** On the same issue, a skill loaded later only supplements — never
   overturns, unless it explicitly says "overrides".
3. **The narrower one wins.** A skill that owns one thing (`ai-slop-zh` owns Chinese voice)
   beats a general one.

## Do not

- Do not write both versions "to satisfy both" — that pushes the conflict onto the reader.
- Do not restate another skill's content inside your own (e.g. copying copy rules into `ui-polish`).
- A real conflict missing from this table: apply the three tie-breakers, then add the row here.
