# Install Frontend Discipline — full procedure

This is the instruction an agent follows after the user says "install the frontend-discipline
prompt from github.com/MP00N/frontend-discipline". You (the agent) are reading it because the
user gave you the short message; this file is the detail.

Read this whole file once, then do the steps in order. Do not stop to ask questions unless a
step fails.

---

## What you are installing

A **workflow** for coding agents: five stages — clarify → plan → build → check → deliver —
each bound to a loadable **skill** (a `SKILL.md` the host reads on demand). Installed as:

- `skills/` — 13 authored skills (the lite tier, no dependencies)
- `vendors/` — 45 upstream skills (the full tier; MIT/Apache-2.0, unmodified)

Two tiers: **full** (58 skills) is the default; **lite** (13 skills) is for restricted agents.

## 1. Find the skills directory

Use the directory your own runtime already reads. Check in order; use the first that exists:

- `$HOME/.claude/skills`
- `$HOME/.codex/skills`
- `$HOME/.agents/skills`
- `$HOME/.config/opencode/skills`

If none exists, create `$HOME/.claude/skills` and say so. Most tools need a new session or a
manual refresh before they see new skills — tell the user that too.

Store the path in `SK`.

## 2. Fetch the repo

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

## 3. Install

```bash
sh "$TMP/fd/install.sh" --full "$SK"
```

- `--full` is the default: 58 skills. Use it for any agent that can run commands and read local files.
- Use `--lite` (13 skills, no deps) only if the user asks for it, or this agent cannot run
  shell commands or read files.
- **The tier does not depend on the project that happens to be open.** A fresh session
  tomorrow can be a frontend task.

The script copies `LICENSE` and `NOTICE.md` into `$SK`, rebuilds the index, and prints lines
and estimated tokens per skill; paste the last few lines.

## 4. Verify

```bash
python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --audit
python3 "$SK/skill-router/scripts/cost.py" --skills "$SK"
```

The audit must print `all N skill(s) pass`. If it does not, stop and report. Remember the
total line.

## 5. Wire it into the system prompt

```bash
python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --prompt
```

Write the whole output into this agent's instruction file — the first one that exists, or
create it:

- `./AGENTS.md`
- `./CLAUDE.md`
- `$HOME/.claude/CLAUDE.md`
- `$HOME/.codex/AGENTS.md`

Wrap it in these two lines. If the block already exists, replace it; never append a second copy.

```
<!-- frontend-discipline:begin -->
...output...
<!-- frontend-discipline:end -->
```

## 6. Learn to use the skills — this is the point

Installing is half the job. The other half is that you actually load and follow them.

**This is the rule set the block in step 5 contains. Read it, and follow it from now on:**

- **Load before acting.** When a request matches any line in the block below ("loaded when"),
  load that skill **before** writing code — with your host's skill tool (Claude Code calls it
  `Skill`; other hosts call it `use_skill` or you read the `SKILL.md` file directly). Never
  write first and load later.
  Only when nothing matches may you answer directly. "I did not feel like loading it" is not
  an option.
- **Read the index first.** `skill-router` first on any non-trivial request; it prints the full
  index of every installed skill — what it does and when to load it.
- **UI work runs the whole chain.** Direction (`frontend-design`) → values before writing
  (`ui-polish`, `web-motion`) → after writing (`ui-a11y-rules`, `code-guardian`) → motion gate
  (`motion-quality`). Loading only `ui-polish` and writing gives an ugly, dead page.
- **Unless the user says "skip", the full workflow runs** — five stages, and the UI chain
  where it applies. A skipped step must be named in the delivery; unnamed = not done.
- **One skill's trigger phrase is not an invitation to use only that one.** If another skill in
  the index also matches, load it too (up to two; UI chains are not capped).

Follow this from the **next** message. Do not wait to be reminded.

## 7. Report (at most 10 lines)

- where the skills were installed
- tier (full or lite) and how many skills are active
- total token estimate
- which instruction file was written
- whether the audit passed

## Do not

- modify any SKILL.md or script inside the repo
- park or delete skills based on the project currently open
- delete anything under `$SK`
- continue past a failure: stop, name the step, paste the error

On Windows, use Git Bash or WSL; the commands above are POSIX shell.
