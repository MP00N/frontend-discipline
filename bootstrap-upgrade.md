# Send this to your AI — it upgrades itself

Copy the block below into the agent that already has Frontend Discipline installed
(Claude Code / Codex / Cursor / any agent that can run commands). It is deliberately short:
the agent fetches the full procedure itself.

---

```
Upgrade my Frontend Discipline workflow to the latest version.

Read this first — it is the complete procedure:
  https://raw.githubusercontent.com/MP00N/frontend-discipline/main/upgrade-prompt.md

Follow that file exactly: find the installed skills directory (the one with a
.frontend-discipline manifest), fetch the latest code, run upgrade.sh, verify the audit,
and confirm the routing rules in my instruction file are current.

Do not delete and reinstall. Do not ask me which tier — the manifest remembers it.
```

---

After the upgrade the routing block in your instruction file is refreshed automatically
(upgrade.sh rewrites the part between frontend-discipline:begin / end).
Start a new chat for the new version to take effect.
