---
name: code-guardian
description: >-
  Code self-review, correction, and memory loop. After writing code, runs a seven-dimension
  review and a static checker (Python AST plus regex) for mutable default arguments, bare
  excepts, unused imports, hardcoded secrets, debug statements, and emoji, then distils each
  mistake into a reusable rule in a persistent ledger loaded as a hard constraint next time.
  Also enforces a numeric design system for UI.
  Load when: after writing or editing code, self-check; building a page / UI / front end;
  "check your work", "review this"; remembering a mistake so it does not recur; checking naming
  and copy.
  Trigger: write or edit code, build UI, self-review, "check your work", "remember this mistake".
compatibility: Requires a workspace with python3 (for scripts/quickcheck.py; ledger/ must be writable).
---

# Code Guardian

Write → self-review → ledger → never repeat. The point is the **loop**: a mistake happens once.

## 0. Load memory (before writing anything)

Read the **Effective rules** section of `ledger/lessons.md` and treat
every entry as a hard constraint for this task. The ledger ships with 17 rules across
Python / JS / SQL / security / process / tooling / docs / delivery / UI. Read them before
the first line of code.

## 1. Write

Write normally — but route around every pit the ledger already recorded.

## 2. Self-review (mandatory, never skipped)

Walk [review-checklist.md](references/review-checklist.md) item by item. Seven dimensions,
each with bad → good code:

correctness → edges and exceptions → security → performance → readability and structure →
delivery completeness → platform fit

## 3. Run the checker

```
python3 scripts/quickcheck.py <file-or-dir>
```

- **Python goes through AST**: mutable default args, bare except, `except Exception: pass`,
  `open()` without `with`, `type(x) == T`, unused imports, functions over 50 lines, functions
  with over 5 args, f-strings with no placeholders, shadowed builtins, `== None`, `assert`.
- **All languages go through regex**: hardcoded secrets, placeholder content, unimplemented
  stubs, TODO markers, `eval`, debug statements, emoji, trailing whitespace.
- **JS/TS extra**: `==`, `var`, `: any`.

Options: `--json` (machine-readable), `--only secret,stub` (pick rules), `--no-ast` (regex only).
ERROR must reach zero. WARN is judged case by case. INFO is yours to take or leave.
Exit code 1 when ERROR exists — safe to wire into CI. A path that does not exist is an
error, not a clean scan.

### Suppressing a finding

Put `quickcheck:ignore` anywhere on the line:

```python
TOKEN = "sk-live-..."  # quickcheck:ignore — illustrative
```

It works for regex and AST rules alike, and only for that one line. Use it where a defect
is quoted on purpose — documentation showing bad code, a checker's own rule definitions.

### Calibration

The rules are tuned for code, not for prose *about* code. In `.md` / `.txt` / `.rst` files
`placeholder`, `stub`, `todo`, `bare_except`, `debugger`, and `eval` drop to INFO: docs quote
bad code deliberately. `secret` stays loud everywhere — a real token in a document is still
a leak.

`print` is skipped in files that are clearly CLI entry points (a `__main__` guard plus
`argparse`); there, printing is the interface, not a leftover.

> **A checker that fires on its own documentation gets switched off.** If a rule produces
> false positives on a clean tree, fix the rule — don't train the reader to ignore it.

## 4. Aesthetic review (mandatory for UI / pages / copy)

Run both specs. They carry **numbers**, not adjectives like "restrained" or "generous whitespace".

- [design-system.md](references/design-system.md) — type scale, line heights, colour tokens
  with real hex values, 8pt spacing, radius consistency, component size tables, motion curves,
  accessibility numbers, breakpoints.
- [copy-and-naming.md](references/copy-and-naming.md) — microcopy table, tone, naming rules,
  and 10 anti-patterns with before → after.

Hard gates (everything else is in the specs): **no emoji by default** · primary colour appears
only in primary buttons, links, current selection, and errors · spacing only in multiples of 4 ·
at most one primary button per screen · focus rings never killed by `outline: none`.

A full walkthrough: [examples.md](examples.md)

## 5. Report

```
【Self-review】pass / N issues (M fixed)
【Fixes】
- issue → fix
【Ledger】K new rules
```

Render the labels in the user's language.

## 6. Ledger (the loop closes here)

Distil each mistake into **one reusable rule** and append it to
`ledger/lessons.md`:

- Record the **rule**, not the event. Write "a failed request result must not enter the cache,
  or it will return empty forever" — not "I got line 3 wrong today".
- One rule per class of mistake. Merge duplicates.
- Keep **Effective rules** at 20 or fewer. Past that, merge.
- No new mistake → **write nothing**. Don't pad the file.

Ledger entry format is documented in the file itself.

## Invariants

- Self-review is not a formality: a found issue must be **fixed on the spot**, not merely listed.
- Don't change what the user didn't ask to change — but issues found in review may be fixed
  directly, with a line in the report.
- The checker emits ERROR / WARN only. The judgement is yours — neither blindly obey nor ignore.
- When an effective rule conflicts with the user's explicit instruction, the user wins.
- Report structure belongs to `coding-standard` (done / not done / unverified / assumed); this skill outputs findings only. Conflicts: `skill-router/references/precedence.md`.
