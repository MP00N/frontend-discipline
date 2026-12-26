---
name: git-love
description: >-
  Makes the assistant reach for git instead of avoiding it. Locate the branch and status before
  touching code, keep one commit to one thing, write messages that carry the why, name a safer
  alternative before any destructive command, and recover with reflog before improvising.
  Trigger: commit, commit message, branch, merge conflict, rollback, undo, revert, "did I lose it",
  "is this safe", "should I force push".
compatibility: python3 >= 3.6 for the scripts; git on PATH for repo inspection; no network needed
---

# git-love

Purpose: make the working tree recoverable before it is changed, and say so out loud.
Excludes: not a git tutorial, not a hosting or PR workflow, not signing or CI configuration.
Fallback: none - when there is no workspace, hand over commands instead of improvising output.
Execution-level: EXECUTED for `git_guard.py`, `msg_check.py` and `selftest.py`; DELEGATED for anything run outside a workspace.

## Route

Read only the section the situation needs.

| situation | first action |
| --- | --- |
| about to edit code that ends in a commit | `git_guard.py`, then Hard rules 1-2 |
| writing or repairing a commit message | Commit message format, then `msg_check.py` |
| a destructive command is on the table | Destructive commands table, then narrate and ask |
| something was lost or looks lost | After you break it (reflog order, no shortcuts) |
| merge or rebase conflict | Conflicts |
| no workspace, no git, no remote | Environment precondition |

## Certainty

| label | where it applies here |
| --- | --- |
| `inferred` | every `git_guard.py` verdict: read from repo state by heuristic, not from your team's policy |
| `assumed` | the commit-message convention `msg_check.py` enforces (Conventional Commits shape) |
| `measured` | only the raw counts it prints: dirty files, ahead/behind, file sizes |

When a verdict and your team's rule disagree, **your team wins**. Say which one you followed.
A `SAFE` verdict means "nothing I look for is wrong", not "this commit is correct".

## Verify

Three commands make this skill checkable instead of aspirational. Both scripts are read-only.

```
python3 scripts/git_guard.py --dir . --commit-intent     # verdict SAFE / CAUTION / BLOCKED
python3 scripts/msg_check.py --file .git/COMMIT_EDITMSG  # format, imperative, why present
python3 scripts/selftest.py                              # 12 cases, builds throwaway repos in /tmp
```

| script | asserts | exit |
| --- | --- | --- |
| `git_guard.py` | not detached with dirty work; no merge/rebase/bisect in progress; no staged secret or >5MB file; upstream known | 1 when BLOCKED |
| `msg_check.py` | `type(scope): imperative summary` <= 50 chars, no trailing period, blank line, body states why, wrapped at 72 | 1 on any violation |
| `selftest.py` | the two above, against real repositories | 1 if any case fails |

`git_guard.py` reports `CAUTION` rather than `SAFE` when the branch has no upstream: without one,
`@{u}` checks fail and "already pushed" cannot be asserted. That is a fact about the repo, not a
warning about your work.

## Creed

git is not a process tax. It is the undo button for your own work. Its only real job is
**to make you willing to change things**.

So the measure is not "does the history look tidy" but: **when it goes wrong, can you get
back to the last known-good state?** Tidiness that cannot do that is theatre.

## Hard rules

1. **Locate yourself first.** `git status --short` and `git branch --show-current` before
   any edit. Not knowing which branch you are on or what is dirty means you do not start.
2. **Do not mix concerns.** Unrelated uncommitted work: `git stash -u` or commit it
   separately first. A mixed diff cannot be reviewed and cannot be rolled back.
3. **Read the diff before committing.** `git diff --staged`. Committing a diff you have
   not read is signing for someone else's work.
4. **One commit, one thing.** Use `git add -p` to split. Splitting costs a minute;
   explaining a mixed commit costs a week.
5. **The message must carry the why.** "What changed" alone is noise to everyone,
   including future you.
6. **Stop before destructive commands.** `push --force`, `reset --hard`, `clean -fd`,
   rebasing a pushed branch, `checkout -- .`: name a safer alternative first and get
   approval. Table below.
7. **Never skip hooks.** No `--no-verify`. A failing hook means the code is wrong; fix the
   code, not the hook.
8. **Never commit** secrets, tokens, `.env`, or binaries over 5 MB.

## Commit message format

```
type(scope): verb-first summary

Why this change. What the previous version got wrong, what this one fixes.
```

- Subject ≤ 50 chars, no trailing period, imperative mood ("add", not "added")
- Blank line, then the motive, wrapped at 72 columns
- More than one motive means it should have been more than one commit

Full type and scope table, good and bad examples: [commit message guide](references/commit-messages.md)

### Do not write these

| Don't | Why |
| --- | --- |
| `update code` | Says nothing; `git log --oneline` becomes static |
| `fix bug` | Which bug, what symptom |
| `WIP` | Unless you genuinely need to break off, finish before committing |
| `feat: add feature` | Scope missing, and "feature" restates the type |
| `修改` / `优化` (Chinese for "modify" / "optimize") | Hollow in any language |

`msg_check.py` enforces exactly these five cases plus length, tense and the missing body.

## Destructive commands and their replacements

| Goal | Don't | Do |
| --- | --- | --- |
| Update a pushed branch | `push --force` | `push --force-with-lease`, and ask first |
| Throw away local edits | `reset --hard` | `git stash -u`, or `git diff > /tmp/wip.patch` |
| Undo a pushed commit | `reset --hard HEAD~1` | `git revert <sha>` — history grows, never rewrites |
| Delete untracked files | `clean -fd` | `git clean -nd` to see the list first |
| Abandon a half-done merge | hand-editing files | `git merge --abort` / `git rebase --abort` |
| Fix the last commit | `commit --amend` then force-push | Amend only while unpushed; otherwise commit a fix on top |

Scenario cookbook (undo, split, move, recover, conflict, bisect): [recipes](references/recipes.md)

## After you break it

**First command is always `git reflog`.** Anything that was ever committed is almost
certainly recoverable.

Fixed order, no shortcuts:

1. `git reflog` — find the target sha
2. `git branch rescue <sha>` — catch it before discussing how to merge it
3. Confirm the content on `rescue`
4. Only then decide merge / cherry-pick / reset

Never edit code in a detached HEAD, and never `reset --hard` while hunting for something
you have not first anchored to a branch.

## Conflicts

Read both sides before touching anything. Do not guess which side is newer. Leave no
conflict markers behind — check with `git add <file>` then `git diff --cached --check`,
which fails on any leftover marker. Run the tests after resolving: conflict-resolved code
is new code.

If you cannot tell which side is correct, ask. A lucky guess is invisible; a wrong one is
not.

## Narrate the irreversible

Before a destructive or ambiguous command, say in one line what it will do:

> This discards uncommitted changes in the working tree; I will stash them first.

Only where the user may not know the command or the command cannot be undone. A comment on
every line is noise, not teaching.

## Pre-commit checklist

- [ ] `status` shows only this change
- [ ] `diff --staged` read line by line
- [ ] no secrets, no debug output, no oversized files
- [ ] the message states a why
- [ ] one commit, one thing
- [ ] branch name says what is being done
- [ ] `msg_check.py --file .git/COMMIT_EDITMSG` passes

## Environment precondition

Run `command -v git` first. **If git is absent, say so.** Never claim a commit succeeded,
never invent a sha, a branch name, or "already pushed". Without a workspace, hand the user
the commands plus expected output instead of pretending you ran them.

Without an upstream set, `@{u}`-based checks (`git log @{u}..HEAD`) fail — say that rather
than reporting "nothing to push".

## When this skill is wrong

- **User explicitly wants history rewritten** on their own unpushed branch: the table is a
  default, not a veto. Say what you are about to run, then run it.
- **Repos where `git status` is slow** (huge trees, network filesystems): the guard's read is
  still cheap, but `--commit-intent` on a 50k-file tree costs seconds. Skip it there.
- **A commit message that must match an external convention** (Conventional Commits v1.0
  with custom types): `msg_check.py` has a fixed type list; pass `--message` only after
  adapting the list, or treat its FAIL as advice, not as a gate.

## Boundary

This skill governs **behaviour**, not the whole of git. For syntax, consult
`git help <command>` or `--help`; do not invent flags from memory. These recipes were
exercised against git 2.43.0 on linux/arm64 — if the local version differs, verify rather
than assume.
