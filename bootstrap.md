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
Run: sh "$TMP/fd/install.sh" --lite "$SK"
(use --full instead of --lite only if the user explicitly asked for the full tier)
The script rebuilds the index and prints lines + estimated tokens per skill; paste the last few lines.

Step 4 — tune to this project (do it yourself, do not ask first)
Decide which skills this working directory will actually use, based on the files present, not on guesses.
Parking moves a folder to "$SK/.parked/" — nothing is deleted, one command brings it back.
  - Any HTML / CSS / JS / TS / TSX / Vue / Svelte / Astro file or UI config
      -> keep everything
  - Backend / CLI / script project, no UI files
      -> park ui-polish, ui-a11y-rules, web-motion, motion-quality,
         better-ui, better-typography, better-colors, better-layout,
         better-motion, better-accessibility
  - Docs or writing only
      -> keep only skill-router, skill-guard, workflow, ai-slop-zh, github-readme, prompt-enhancer;
         park the rest
  - Not sure -> keep everything
Never park: skill-router, skill-guard, workflow.
Run it in one call (names that are not installed are skipped automatically):
  python3 "$SK/skill-router/scripts/tune.py" --skills "$SK" --park name1,name2,...
Tell the user in 2 lines which skills were parked and why.

Step 5 — verify
  python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --audit
must print "all N skill(s) pass"; otherwise stop and report.
  python3 "$SK/skill-router/scripts/cost.py" --skills "$SK"
remember the total line.

Step 6 — wire it into the system prompt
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

Step 7 — report (at most 10 lines)
  - where the skills were installed
  - how many skills are active, how many parked (and why)
  - total token estimate
  - which instruction file was written
  - whether the audit passed

Do NOT:
  - modify any SKILL.md or script inside the repo
  - install --full unless the user asked for it
  - delete anything under $SK (use --park; --restore brings it back)
  - continue past a failure: stop, name the step and paste the error
```

---

After install, the agent checks the index first and loads only what matches.
Start a new chat for it to take effect.

Default install is **lite** (the complete workflow, 13 authored skills, zero deps).
The full tier adds 40 upstream skills; change `--lite` to `--full`.
