# skills · authored skills (13)

**13 skills, 101 files, 511 KB. All authored here — no upstream files.**

For environments that can only read `SKILL.md` — no browser, no npx. English text throughout;
the python scripts use the standard library only.

**Language:** all 13 skills are English (SKILL.md, references, examples, scripts, inject block).
The only Chinese left is the detector's own vocabulary — `ai-slop-zh`'s pattern list and
`coding-standard`'s empty-word table — because translating those would delete the check.

## Install

```bash
cp -r skills/* "$SK"/
```

`sh install.sh --lite "$SK"` is the same as `cp -r skills/* "$SK"/` — thirteen directories.

## Why these thirteen

They cover one delivery end to end; this is not a "front-end only" pack:

```
unclear requirement  →  prompt-enhancer / coding-standard
write code           →  code-guardian (self-check) / workflow (five-stage pipeline)
build UI             →  ui-polish / ui-a11y-rules / web-motion / motion-quality / ai-slop-zh
deliver              →  git-love / github-readme
the skills themselves →  skill-router / skill-guard
```

| Skill | Covers | Group |
| --- | --- | --- |
| `prompt-enhancer` | too short, too vague, typos, contradictions: clean up before acting | scoping |
| `coding-standard` | scope a requirement, decide ask vs assume, report honestly | scoping |
| `code-guardian` | seven-dimension review + static check (mutable defaults, bare excepts, hardcoded secrets…) | build |
| `workflow` | default pipeline: clarify → plan → build → check → deliver | flow |
| `ui-polish` | radii, shadows, hit areas, timing table, optical alignment | front end |
| `ui-a11y-rules` | accessibility and interaction hard rules, yes/no, output `file:line / rule / fix` | front end |
| `web-motion` | 24 moves + timing grammar + two scripts | front end |
| `motion-quality` | motion contract: tokenised base, gesture-driven maths, gate scanner | front end |
| `ai-slop-zh` | Chinese AI-voice patterns + blacklist + scanner | front end |
| `git-love` | commit, branch, conflict, rollback; state the escape hatch before any destructive command | delivery |
| `github-readme` | fixed README skeleton, badges, diagrams, multilingual sync | delivery |
| `skill-router` | skill index: read the table before any non-trivial request | system |
| `skill-guard` | hash manifest and tamper evidence; skill edits leave a record | system |

`frontend-design` / `canvas-design` / `theme-factory` are **not here** — they ship with the
host app, and they are large (canvas-design alone has 5.6 MB of fonts); bundling them again
makes no sense.

## The scripts

| Script | Does | Needs |
| --- | --- | --- |
| `web-motion/motion_audit.py` | static motion audit, 10 classes of structural problem | python3 |
| `web-motion/spring_linear.py` | spring parameters → CSS `linear()` | python3 |
| `ai-slop-zh/slop_audit.py` | Chinese AI-voice scan | python3 |
| `code-guardian/quickcheck.py` | static code check | python3 |
| `coding-standard/spec_lint.py` | empty words in a spec (data / system / module…) | python3 |
| `coding-standard/preflight.py` | pre-build scope check | python3 |
| `prompt-enhancer/text_audit.py` | prompt typos and garbled phrasing | python3 |
| `skill-router/router.py` | skill index generation and audit | python3 |
| `skill-guard/vault.py` | hash manifest, sealing, verification | python3 |

All standard library only; no network.

```bash
# the three you will use most
python3 "$SK"/web-motion/scripts/motion_audit.py src/
python3 "$SK"/ai-slop-zh/scripts/slop_audit.py README.md docs/
python3 "$SK"/code-guardian/scripts/quickcheck.py .
```

## Verified / unverified

| Item | Status |
| --- | --- |
| all 13 skills load through `use_skill` | verified |
| `motion_audit` on one good and one bad sample | verified (0 ERROR / 4 ERROR) |
| `spring_linear` default ζ=0.727, 3.6% overshoot | verified |
| `slop_audit` 13 hits on the sample, 0 false positives on clean text | verified |
| `skill-router --audit` on all 13 | verified |
| real-device dropped frames, Safari differences | unverified (no browser here) |

## Boundaries

- Less detail than upstream. For recipes (124 shot cards, 54 diagram types, 17 better-*),
  use `sh install.sh --full` to add the 45 upstream skills.
- No skill here makes art-direction decisions — that is `frontend-design`.
- `ai-slop-zh` covers prose, copy and chat; fiction is out of scope.
