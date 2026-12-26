# Dispatch details

`SKILL.md` gives the three rules; this expands them. **Read only when the routing is unclear.**

## Match by request, not by topic

The question is not "is this a coding question" but "does this request hit a condition".

| Request | Hit? | Why |
| --- | --- | --- |
| write a function that reverses a string | no | clear, small, one shot |
| write something to handle some data | yes — coding-standard | empty words (data / handle) |
| check whether this sentence is wrong | yes — prompt-enhancer | proofreading |
| what is today's date | no | single lookup |
| check your work after writing it | yes — code-guardian | explicit self-check |
| look at the shadow on this card | yes — ui-polish | detail craft |

## Several hits: follow the chain

| Situation | Chain |
| --- | --- |
| vague coding request | `coding-standard` → write → `code-guardian` |
| the prompt has typos | `prompt-enhancer` → then see what the cleaned prompt asks |
| building a page / UI | `coding-standard` → write → `code-guardian` (add `ui-polish` for details) |
| about to change anything under `/skills` | `skill-guard` **first** |

**A chain ends at two skills.** The third only fills context.

## No hit

Answer directly. Never say "no skill needed". Routing is plumbing, not dialogue.

## The user named a skill

The user wins. "Check this with code-guardian" means code-guardian, even if the router would
have picked something else.

## The injection prefix

The rule line at the top of each turn is generated, not written by hand:

```bash
python3 scripts/router.py --prompt
```

After changing skills (adding, removing, renaming) it must be re-run, or the prefix silently
goes stale — which is exactly why this skill exists.

## Why the index goes stale

The index is computed from disk; it cannot invent a skill and cannot miss one. When things
change, run `--refresh`; never edit the index block by hand.

`--audit` checks: frontmatter parses, `name` equals the directory name, description length,
linked files exist, every script is covered by the self-test. It does not judge "is this
written well".
