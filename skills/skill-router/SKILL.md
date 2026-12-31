---
name: skill-router
description: >-
  Skill index and routing: for any non-trivial request, read the table first; load the body
  only on a match, at most two at a time.
  Load when: almost every non-trivial request; before writing, editing or reviewing code,
  building a page, comparing options, or touching a skill.
  Trigger: any non-trivial request — read the index first, then load at most two skills.
compatibility: Needs python3 (scripts/router.py). Without it the index below still works.
---

# Skill Router

**Skills do not load themselves.** Their descriptions sit in context, but nothing forces a
match. So: one index that is always read first, plus one hard rule — load only on a hit.

## Three rules

**All three are mandatory.** "I did not feel like loading it" is not an option.

1. **Read the table first.** One tool call costs far less than answering the whole question
   with the wrong discipline. A hit means load; only a miss means answer directly.
2. **At most two at once (UI tasks excepted).** Past the third, benefit drops and interference
   rises; if a third is truly needed, the task should be split. **UI tasks** run the whole
   mandatory chain from the inject block with no cap:
   direction -> values before writing -> acceptance after writing -> motion gate. Writing after
   loading only `ui-polish` gives a page that is both ugly and dead.
3. **Stop after loading.** Do not read the whole references tree "to be thorough" — read on
   demand. ("On demand" means references; it does not mean load fewer skills.)

## Index

<!-- BEGIN INDEX -->
| Skill | Load when |
| --- | --- |
| `code-guardian` | After writing or editing code, building a page or UI — needs a self-check |
| `coding-standard` | Before writing code: vague requirement, empty words, touching 2+ files; the start of any multi-file task |
| `git-love` | Committing, writing a commit message, branching, resolving conflicts, rolling back |
| `github-readme` | Writing or rewriting a GitHub README, adding badges / diagrams / languages, or auditing an existing README |
| `human-copy` | Text that reads like AI wrote it — full of echo-replies and clichés; or writing human-sounding copy |
| `motion-quality` | Writing or editing front-end motion, motion acceptance, drag / snap feel, CSS-JS quality review, static asset delivery |
| `prompt-enhancer` | The user's message is too short / vague / has typos / reads wrong / is bloated |
| `skill-guard` | Someone is about to edit / delete / audit a skill |
| `skill-router` | (this skill, already in context — do not load again) |
| `ui-a11y-rules` | **Every UI goes through this before delivery**; or a pre-ship accessibility audit |
| `ui-polish` | **New or redesigned UI** — set the values first (radius / shadow / spacing / timing); or a page works but feels off; details only (no motion implementation) |
| `web-motion` | **New or redesigned UI** (no motion = half done); entrance / transition / scroll-linked / drag inertia, or a page that moves like a slideshow |
| `workflow` | Any task that changes code / docs / ships a product — run this table first, then load the stage's skill |

_13 skill(s) · fingerprint f62cc95805dc0694_
<!-- END INDEX -->

## Commands

```bash
python3 scripts/router.py --refresh    # rebuild the index
python3 scripts/router.py --audit      # format check (name, description, links, script coverage)
python3 scripts/router.py --check      # is the index in sync with disk
python3 scripts/router.py --prompt     # paste-ready injection block: what + when per skill
python3 scripts/router.py --prompt --brief   # trigger-only, same size as before
python3 scripts/cost.py                # token cost per skill
```

The injection block prints, per skill: **what it does** (one line, `WHAT`) then **when to
load it** (`WHEN`). Upstream skills with no `WHAT` use the first sentence of their
description. The block is larger than a trigger-only list by design — a model can pick a
skill by function, not only by a trigger phrase.

## Conflict rulings

When two skills both apply and disagree, `references/precedence.md` decides — do not improvise
a ruling on the spot. The two most common pairs: copy (`human-copy` owns words, `ui-polish`
owns visuals) and report format (`coding-standard` owns structure, `code-guardian` owns findings).

## Invariants

- Load before answering, never mid-answer.
- When the user names a skill, the user wins.
- A stale index gets refreshed, not worked around.

Dispatch details, chain rules and how the injection prefix is generated: `references/dispatch.md`.
