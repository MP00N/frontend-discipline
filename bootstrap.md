# Send this to your AI — it installs itself

Copy the whole block below into your coding agent (Claude Code / Codex / Cursor / any agent that can run commands).
It clones the repo, installs the workflow, tunes it to the current project, builds the index,
writes the routing rules into the system prompt, and reports back.

---

```
Task: install the Frontend Discipline workflow and wire it into the current agent. Do the steps in order; do not stop to ask questions unless a step fails.

Repo: https://github.com/MP00N/frontend-discipline

Step 1 — locate the skills directory
Check in order and use the first one that exists; if none exists, create $HOME/.claude/skills.
  $HOME/.claude/skills
  $HOME/.codex/skills
  $HOME/.agents/skills
  $HOME/.config/opencode/skills
Store it in SK.

Step 2 — fetch the repo
TMP=$(mktemp -d)
If git exists: git clone --depth 1 https://github.com/MP00N/frontend-discipline "$TMP/fd"
  retry up to 3 times; if git is missing or still fails, download
  https://codeload.github.com/MP00N/frontend-discipline/tar.gz/refs/heads/main
  and extract to "$TMP/fd".

Step 3 — install
Run: sh "$TMP/fd/install.sh" --full "$SK"
  --full is the default: 53 skills, for an agent that can run commands and read local files.
  Use --lite instead (13 self-authored skills, zero deps) only when the user asks for the small tier,
  or when this agent cannot run shell commands or cannot read files — an unknown or restricted agent.
Do not pick the tier from what project happens to be open. A fresh environment can turn into a
frontend task tomorrow; a Go CLI repo today is not a reason to drop the frontend skills.
The script rebuilds the index and prints lines + estimated tokens per skill; paste the last few lines.

Step 4 — verify
  python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --audit
must print "all N skill(s) pass"; otherwise stop and report.
  python3 "$SK/skill-router/scripts/cost.py" --skills "$SK"
remember the total line.

Step 5 — wire it into the system prompt
Run: python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --prompt
Write the whole output into the current agent's instruction file. Use the first one that exists, or create it:
  ./AGENTS.md
  ./CLAUDE.md
  $HOME/.claude/CLAUDE.md
  $HOME/.codex/AGENTS.md
Wrap it in these two lines; if the block already exists, replace it — never append a second copy:
  <!-- frontend-discipline:begin -->
  ...output...
  <!-- frontend-discipline:end -->

Step 6 — report (at most 10 lines)
  - where the skills were installed
  - tier (full or lite) and how many skills are active
  - total token estimate
  - which instruction file was written
  - whether the audit passed

Do NOT:
  - modify any SKILL.md or script inside the repo
  - park or delete skills based on what project is currently open
  - delete anything under $SK
  - continue past a failure: stop, name the step and paste the error
```

---

After install, the agent checks the index first and loads only what matches.
Start a new chat for it to take effect.

Default install is **full** (53 skills) for a capable agent.
Use **lite** (13 authored skills, zero deps) only for unknown or restricted agents.
