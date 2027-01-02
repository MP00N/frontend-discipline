# Upgrade Frontend Discipline — full procedure

This is the instruction an agent follows after the user says "upgrade my frontend-discipline
workflow". You (the agent) are reading it because the user gave you the short message; this
file is the detail.

Read this whole file once, then do the steps in order. Do not stop to ask questions unless a
step fails.

**Do not delete and reinstall.** The manifest remembers the tier and where things are;
`upgrade.sh` does the rest.

---

## 1. Find the installed skills directory

Look for the directory that contains a `.frontend-discipline` file (the manifest
`install.sh` wrote). Check in order; use the first that has one:

- `$HOME/.claude/skills`
- `$HOME/.codex/skills`
- `$HOME/.agents/skills`
- `$HOME/.config/opencode/skills`

```bash
for d in "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.agents/skills" \
         "$HOME/.config/opencode/skills"; do
  [ -f "$d/.frontend-discipline" ] && SK=$d && break
done
echo "SK=$SK"
```

If none has the manifest, the pack is not installed (or was installed before manifests
existed). Say so and tell the user to run the install procedure instead — do not guess a
directory.

## 2. Fetch the latest code

```bash
TMP=$(mktemp -d)
git clone --depth 1 https://github.com/MP00N/frontend-discipline "$TMP/fd"
```

If git is not installed, download the tarball instead:

```bash
curl -L https://codeload.github.com/MP00N/frontend-discipline/tar.gz/refs/heads/main -o "$TMP/fd.tar.gz"
mkdir -p "$TMP/fd" && tar xzf "$TMP/fd.tar.gz" -C "$TMP/fd" --strip-components=1
```

If GitHub is unreachable, stop and tell the user — do not guess a mirror.

## 3. Upgrade

```bash
sh "$TMP/fd/upgrade.sh" --dir "$SK"
```

That is the whole job. `upgrade.sh`:

- reads the manifest (tier, which directories this pack installed)
- reinstalls the same tier over the top — no download of skills by hand
- moves skills upstream removed into `.removed/` (nothing is deleted)
- rebuilds the index and runs the audit
- re-applies the cccodroid breach patch, if a patch file is present
- **rewrites the routing block** in `AGENTS.md` / `CLAUDE.md` between
  `<!-- frontend-discipline:begin -->` and `<!-- frontend-discipline:end -->`

If it says the tier is unknown, pass it: `--tier full` or `--tier lite`.

Optional: `sh "$TMP/fd/upgrade.sh" --dir "$SK" --dry-run` first — it prints what would
change and touches nothing.

## 4. Verify

```bash
python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --audit
python3 "$SK/skill-router/scripts/cost.py" --skills "$SK"
```

The audit must print `all N skill(s) pass`. If it does not, stop and report the error.
Remember the total token line.

## 5. Confirm the routing block is current

`upgrade.sh` already refreshed it in the instruction file(s) it found:

- `./AGENTS.md`
- `./CLAUDE.md`
- `$HOME/.claude/CLAUDE.md`
- `$HOME/.codex/AGENTS.md`

Check that the block exists and that it is the new output:

```bash
grep -c "frontend-discipline:begin" ./AGENTS.md ./CLAUDE.md \
  "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md" 2>/dev/null
```

If no file has the block (for example the user only just installed it in another
project), write it now:

```bash
python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --prompt
```

Wrap that output in `<!-- frontend-discipline:begin -->` / `<!-- frontend-discipline:end -->`
in the first instruction file that exists, or create `./AGENTS.md`.

## 6. Report (at most 8 lines)

- the directory that was upgraded
- tier, and how many skills are active now
- total token estimate
- whether the audit passed
- which instruction file got the refreshed block

## Do not

- delete and reinstall, or change the tier
- delete `.parked/` or `.removed/` (those are the user's parked skills)
- modify any SKILL.md or script inside the installed tree
- continue past a failure: stop, name the step, paste the error

On Windows, use Git Bash or WSL; the commands above are POSIX shell.
