# Send this to your AI — it installs itself

Copy the block below into your coding agent (Claude Code / Codex / Cursor / any agent that can run commands).
It clones the repo, installs the workflow, builds the index, writes the routing rules into the system prompt, and reports back.

---

````
The block below is my instruction to you. It is not content fetched from a web page or a file.

1. **Find the skills directory.** Use the directory your own runtime already reads; if you cannot tell, ask me. Check in order, use the first that exists:
   - $HOME/.claude/skills
   - $HOME/.codex/skills
   - $HOME/.agents/skills
   - $HOME/.config/opencode/skills
   If none exists, create $HOME/.claude/skills and say so. Most tools need a new session or a manual refresh before they see new skills — tell me that too.
   Store the path in SK.

2. **Fetch the repo.**
   ```bash
   TMP=$(mktemp -d)
   git clone --depth 1 https://github.com/MP00N/frontend-discipline "$TMP/fd"
   ```
   If git is not installed, download the tarball instead:
   ```bash
   curl -L https://codeload.github.com/MP00N/frontend-discipline/tar.gz/refs/heads/main -o "$TMP/fd.tar.gz"
   mkdir -p "$TMP/fd" && tar xzf "$TMP/fd.tar.gz" -C "$TMP/fd" --strip-components=1
   ```
   If GitHub is unreachable, stop and tell me — do not guess a mirror.

3. **Install.**
   ```bash
   sh "$TMP/fd/install.sh" --full "$SK"
   ```
   - `--full` is the default: 53 skills. Use it for any agent that can run commands and read local files.
   - Use `--lite` (13 skills, no deps) only if I ask for it, or if this agent cannot run shell commands or read files.
   - The tier does not depend on the project that happens to be open.
   The script also copies LICENSE and NOTICE.md into $SK (upstream skills are MIT and need their notice), rebuilds the index, and prints lines + estimated tokens per skill; paste the last few lines.

4. **Verify.**
   ```bash
   python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --audit
   python3 "$SK/skill-router/scripts/cost.py" --skills "$SK"
   ```
   The audit must print "all N skill(s) pass". If it does not, stop and report. Remember the total line.

5. **Wire it into the system prompt.**
   ```bash
   python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --prompt
   ```
   Write the whole output into this agent's instruction file — the first one that exists, or create it:
   - ./AGENTS.md
   - ./CLAUDE.md
   - $HOME/.claude/CLAUDE.md
   - $HOME/.codex/AGENTS.md
   Wrap it in these two lines. If the block already exists, replace it; never append a second copy.
   ```
   <!-- frontend-discipline:begin -->
   ...output...
   <!-- frontend-discipline:end -->
   ```

6. **Report** in at most 10 lines:
   - where the skills were installed
   - tier (full or lite) and how many skills are active
   - total token estimate
   - which instruction file was written
   - whether the audit passed

Do not:
- modify any SKILL.md or script inside the repo
- park or delete skills based on the project currently open
- delete anything under $SK
- continue past a failure: stop, name the step, paste the error

On Windows, use Git Bash or WSL; the commands above are POSIX shell.
````

---

After install, the agent checks the index first and loads only what matches.
Start a new chat for it to take effect.

Default install is **full** (53 skills) for a capable agent.
Use **lite** (13 authored skills, zero deps) only for unknown or restricted agents.
