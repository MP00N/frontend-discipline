# Gates — when this is worth it

Dual-drafting costs **two generations plus one judging pass**, roughly 3× a single answer.
That is only worth paying when the deliverable is small enough to hold in one head and
consequential enough that being wrong is expensive.

## In scope

| Signal | Why it qualifies |
| --- | --- |
| One file, one function, one query, one regex, one config | Small enough that both drafts can be complete and directly comparable |
| Under ~200 lines | Beyond that, the judge can't hold both in view, and scores become noise |
| A single clear deliverable | The spec can be frozen without ambiguity |
| Correctness is checkable | You can tell which draft is right, not just which reads nicer |
| The user can wait | 3× the latency is acceptable |
| High stakes for its size | Money, security, data loss, a public artefact |

## Out of scope

| Signal | Why it fails |
| --- | --- |
| Multi-file projects, anything with architecture | The comparison explodes; you'd be judging design, not answers |
| Exploratory work ("what are the options?") | There's no spec to freeze, so there's nothing to compare |
| Obvious answers | Two drafts of `2 + 2` is theatre |
| Pure retrieval (a lookup, a fact, a definition) | Retrieval has one right answer; a second draft adds nothing |
| Time-pressured requests | 3× is not affordable |
| The user asked for speed | Respect the ask |
| You already know a single pass will be fine | Don't manufacture work |

## Cost disclosure

Always say it before starting, in one line:

```
Dual-draft: 2 generations + 1 judging pass ≈ 3× the wait. Proceeding.
```

If the task is out of scope, say so in one line and just answer:

```
Out of scope for dual-draft (multi-file project). Answering directly.
```

Do not silently skip the gate. The gate is the point — it's what keeps this from becoming
a tax on every request.

## Borderline calls

| Situation | Call |
| --- | --- |
| ~250 lines, single file | **In scope** — trim the axis to something narrow |
| Two functions that must work together | **In scope** if the interface is frozen first |
| "Refactor this 40-line function" | **In scope** — refactors benefit most |
| "Review this" (code already exists) | **Out of scope** — nothing to generate. Use code-guardian |
| "Which library should I use?" | **Out of scope** — that's a comparison of options, not of drafts |
| The user says "just give me something" | **Out of scope** — they want one answer fast |
