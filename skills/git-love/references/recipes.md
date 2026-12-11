# Recipes

Every command here was exercised against git 2.43.0 unless marked otherwise. Substitute
real paths; never run a destructive line you have not read.

Order inside each recipe is deliberate: **anchor first, then act.**

---

## I edited files and want them back

```bash
git diff                    # see exactly what you would lose
git stash push -u -m "wip: before trying the other approach"
```

`-u` includes untracked files; without it they stay behind and stay confusing. To keep the
changes outside git instead:

```bash
git diff > /tmp/wip.patch   # tracked files only
```

Restore:

```bash
git stash list              # confirm the entry before popping
git stash pop               # apply and drop; use `git stash apply` to keep the entry
```

Discard a single file's unstaged edits, once you are certain:

```bash
git checkout -- path/to/file
```

## Undo my last commit, keep the work

```bash
git reset --soft HEAD~1     # commit gone, changes still staged
git reset HEAD~1            # commit gone, changes unstaged but present in the tree
```

`--soft` keeps the index, mixed (default) unstages. Both leave the file contents alone.
`--hard` destroys them — reach for that only after a stash and only on an unpushed commit.

## Undo a commit that is already pushed

```bash
git revert <sha>            # creates a new commit that reverses it
git push
```

Never `reset --hard` a shared branch. `revert` keeps history append-only, so everyone
else's clone stays valid.

## I lost a commit / deleted a branch

```bash
git reflog                                    # HEAD movements, newest first
git branch rescue <sha-from-reflog>           # anchor it before doing anything else
git switch rescue
git log --oneline -5                          # confirm the content is what you wanted
```

Only now decide whether to merge, cherry-pick, or reset onto it. `reflog` entries expire —
by default after 90 days for reachable, 30 days for unreachable commits — so anchor early.

## I am in a detached HEAD and made commits

```bash
git switch -c rescue          # keeps all commits made while detached
```

Do this before anything else. Commits made in detached HEAD are collectable.

## Move my last commit onto a new branch

```bash
git branch feature/x          # new branch points at current commit
git reset --hard HEAD~1       # only if this commit was not meant for the current branch
git switch feature/x
```

## Split one commit into two

```bash
git reset HEAD~1              # changes back in the working tree, unstaged
git add -p path/to/file       # stage only the first concern, hunk by hunk
git diff --staged             # verify
git commit -m "type(scope): first concern"
git add -A
git commit -m "type(scope): second concern"
```

Interactive `-p` needs a TTY. Without one, stage whole files, or stage then
`git restore --staged` the parts you do not want yet.

## Fix the message / add a forgotten file to the last commit

```bash
git add forgotten.txt
git commit --amend --no-edit        # keep message, add file
git commit --amend                  # rewrite message
```

Only while the commit is unpushed. If it is pushed, amend plus force-push rewrites public
history — commit a fix on top instead.

## Resolve a conflict without guessing

```bash
git status                          # files listed as "both modified"
# open each file, read both sides, keep the correct combination
git add resolved-file
git diff --cached --check           # fails loudly on leftover <<<<<<< markers
git merge --continue                # or: git rebase --continue
```

`git diff --cached --check` is the reliable marker check: it reports
`leftover conflict marker` and exits non-zero. Plain `git diff --check` misses untracked
files, so stage first. Then run the tests — resolved code is untested code.

Abandon it entirely:

```bash
git merge --abort
git rebase --abort
git cherry-pick --abort
```

## Find which commit broke it

```bash
git log -L 40,60:src/file.py        # history of those lines only
git blame -w -C -L 40,60 src/file.py  # who last touched each line, ignoring whitespace/moves
```

Bisect when the range is wide:

```bash
git bisect start
git bisect bad                      # current state is broken
git bisect good <known-good-sha>
# test, then repeat: git bisect good / git bisect bad
git bisect reset                    # always — returns you to where you started
```

## Check what I am about to push

```bash
git log @{u}..HEAD --oneline        # commits the remote does not have
git diff @{u}...HEAD --stat         # files touched by them
```

Without an upstream this errors — that is a signal to set one, not to assume "nothing to
push".

## I need to force-push anyway

```bash
git push --force-with-lease
```

It refuses if the remote moved since your last fetch, which is the exact case that destroys
a colleague's work. Plain `--force` does not check. Even with `--force-with-lease`, ask
first on any shared branch.

---

## Never run these on a shared branch

| Command | Damage |
| --- | --- |
| `push --force` | Overwrites others' commits with no check |
| `reset --hard <sha>` | Local history rewritten; recoverable only via reflog |
| `clean -fd` | Deletes untracked files permanently — no reflog for untracked |
| `checkout -- .` | Discards every unstaged edit in the tree, silently |
| `filter-branch` / `filter-repo` | Rewrites every sha; requires coordinated re-clone |
