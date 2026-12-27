# Send this to your AI — it installs itself

Copy the block below into any coding agent (Claude Code / Codex / Cursor / any agent that can
run commands). It is deliberately short: the agent fetches the full procedure itself.

---

```
Install the Frontend Discipline workflow for me, then use it.

Read this first — it is the complete procedure:
  https://raw.githubusercontent.com/MP00N/frontend-discipline/main/install-prompt.md

Follow that file exactly, step by step: find the skills directory, clone
github.com/MP00N/frontend-discipline, install (--full), audit, and write the routing rules
into my instruction file (AGENTS.md / CLAUDE.md, wrapped in frontend-discipline:begin/end).

The one thing that matters most: after installing, you must actually load and obey the
skills. On any non-trivial request, check the index first; when a line matches, call
use_skill before doing anything. Never install them and then ignore them.
```

---

After install, the agent checks the index first and loads only what matches.
Start a new chat for it to take effect.

Default install is **full** (58 skills). Use **lite** (13 authored skills, zero deps) only for
unknown or restricted agents — that choice is the `--lite` flag in the full procedure.
