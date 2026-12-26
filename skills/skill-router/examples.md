# Worked Examples

---

## 1. The cold-start problem this skill exists for

**Without the router:**

```
User: build me a user management module with data sync

Model: (starts writing code immediately)
        class UserManager:
            def sync(self, data): ...
```

No skill loaded. The empty words `module` / `data` / `sync` were never resolved. The model
wrote a plausible-looking class against a requirement nobody had pinned down. The user has
no way to tell that anything was skipped — the output looks complete.

**With the router:**

```
User: build me a user management module with data sync

Model: [loads skill-router → index says coding-standard matches: "writing code, requirement unclear"]

       [loads coding-standard]
       → "user management module" and "data sync" are empty words
       → data and sync cannot be resolved → two unknowns
       → the sync direction changes the architecture → ask

       "Data sync" is not specific enough — it decides whether this is CRUD or a pipeline.
       Which data, from where to where?
```

Same request, different discipline. The difference is one tool call that happened because
something told the model to make it.

---

## 2. Multi-match → follow the chain

**Request:** `write a script to clean up a CSV, make it tidy`

The index scan hits two rows:

| Skill | Load when |
| --- | --- |
| `coding-standard` | writing code with an unclear requirement, or touching 2+ files |
| `prompt-enhancer` | the message is too short / vague / has typos / is bloated |

`make it tidy` is vague, and `data` is an empty word. But `prompt-enhancer` is about
correcting a prompt, and nothing is *wrong* with this prompt — it is just underspecified.
That is `coding-standard`'s job.

```
[loads coding-standard]

"clean" and "tidy" are both empty words. Pin them down to concrete actions:
- drop blank lines?
- normalise dates? to which format?
- validate phone / email format?
- dedupe on which column?

Default proposal: drop blank lines + ISO dates + dedupe on id + drop all-empty rows.
Tell me which one is wrong.
```

One load, not two. The chain says `coding-standard` → write → `code-guardian`, and
`prompt-enhancer` is not on it because nothing is broken.

---

## 3. User names a skill → they win

**Request:** `use ui-polish to look at this card's shadow`

The router might have said: radius / shadow detail → `ui-polish`. Same answer.

But consider:

**Request:** `use code-guardian to check this function`

The router's index says `code-guardian` is for "after writing or editing code". The user has
not written anything — they handed over existing code. Strictly, the trigger does not match.

**The user still wins.** Load `code-guardian`.

The router covers the cases the user did not spell out. It does not override them.

---

## 4. No match → say nothing

**Request:** `what's the date today`

```
[no skill loaded]

Model: 2026-10-01, Wednesday.
```

**Not this:**

```
This question does not need any skill loaded; answering directly: 2026-10-01.
```

The router is plumbing. Announcing that you checked and found nothing is noise.

---

## 5. Stale index → refresh, don't work around it

**Situation:** you look at `/skills` and see `net-recon` sitting there, but the index has
no row for it.

**Wrong:**

```
[guesses what net-recon probably does and routes to it]
```

**Right:**

```
$ python3 scripts/router.py --check
[STALE] the index does not match what is on disk under /skills
...
run: router.py --refresh

$ python3 scripts/router.py --refresh
refreshed index in SKILL.md
6 skill(s) · fingerprint 3f8a1c9e2b4d6a07

[UNMAPPED] net-recon
These skills exist but have no trigger line in WHEN (inside router.py).
Add one, then refresh again. The generator will not invent it.
```

Then tell the user:

```
The skill-router index was stale — /skills gained net-recon but there is no trigger for it,
so it would never have been routed to. I refreshed the index, but net-recon still needs a
trigger line. What should it match on?
```

**A stale index is worse than no index**: it routes confidently to the wrong place, and it
silently omits whatever is missing.

---

## 6. Over-loading is also a failure

**Request:** `ugh, what a day`

**Wrong:**

```
[loads prompt-enhancer → its short-circuit list says "venting, do not enhance"]
[loads coding-standard → nothing to decompose]
[answers anyway]
```

**Right:**

```
[loads nothing]

Model: Go on, what happened.
```

The router fixes under-loading. It does not license replacing judgement with a checklist.

---

## Quick reference

| Situation | Action |
| --- | --- |
| One row matches | Load it, then answer |
| Several rows match | Load the first in the chain, read, then decide |
| User named a skill | Load that one, regardless of the index |
| No row matches | Answer directly, say nothing |
| Torn between load and not | **Load** |
| A skill exists but isn't indexed | `--refresh`, tell the user |
| Chit-chat, venting, one-liner facts | Load nothing |
