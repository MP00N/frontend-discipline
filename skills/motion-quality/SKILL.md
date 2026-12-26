---
name: motion-quality
description: >-
  Front-end motion implementation contract with machine-checkable gates. Tokenised visual
  base, gesture-driven motion maths, thin delivery server, static quality scanner, delivery gate.
  Bans: transition:all, animating layout or box-shadow, ease as a follow curve.
  Trigger: build or review UI motion; output "feels cheap" or templated; motion acceptance;
  CSS/JS quality audit; static asset compression and caching; server-driven motion parameters.
runtime-tier: 2
tier-evidence: probe/report.md
compatibility: python3 >= 3.6, stdlib only; FILE_READ + FILE_WRITE required; NET optional
token-budget: full chain (SKILL + registry + 6 modules) capped at 5400 tokens, measured ~5.1k
language: en
---

# motion-quality

Read this file to route only. Do not read module bodies before a registry row matches.

## 0. Keywords

| term | binding force |
| --- | --- |
| MUST / MUST NOT | hard constraint; violation = blocker; delivery blocked |
| SHOULD / SHOULD NOT | default; deviating requires one stated reason in the report |
| MAY | optional, never assumed |

## 0.1 Certainty

Everything here carries one label:

| label | means | you may say |
| --- | --- | --- |
| `measured` | counted or computed in this environment | "4.71:1", "11331 bytes" |
| `inferred` | a heuristic over code or prose | "this looks like a layout animation" |
| `assumed` | a convention nobody verified here | "Conventional Commits" |

- Never present `inferred` or `assumed` as `measured`.
- When a label and the running project disagree, **the project wins**; report which label you
  followed and why.
- Every threshold in this package was taken on 2026-11-28, in one environment, on one artifact.
  They are hypotheses about that artifact, not facts about yours. Verify before you trust them.
- `analyze.py` prints the label per finding; `peers.py` prints it per role; `verify.py` says out
  loud that its gate is a heuristic, not a proof.

## 1. Procedure

```
read references/registry.md
loop:
  match exactly one row by its use_when column
  read modules/<module>.md          # one file, not two
  execute it
  append its conclusion to state/stage-N.md   # conclusion only, no reasoning
  required capability missing -> take that row's fallback, and say so
until the chain ends
```

default_chain: budget -> tokens -> motion -> backend -> audit -> verify -> browser

Existing project? Use change_chain instead, and do not skip step 1:
  safety (baseline + backup) -> audit -> one edit -> audit --compare -> verify -> browser
Any regression returns you to the backup, not to a fresh guess.

Order rationale (do not reorder): budget before tokens (cheap decisions before expensive
artifacts), tokens before motion (no component code before the base is fixed), motion before
backend (the riskiest layer gets scanned first), audit before verify (verify consumes audit),
and browser last: a clean scan is not evidence of behaviour, and that ordering makes it hard to
fake done.

## 2. Hard constraints

Rule numbers are defined in `references/rules.json`. This table maps intent to enforcement.

| intent | enforced by |
| --- | --- |
| follow displacement equals pointer displacement, no interpolation | R1, R2 |
| animate transform and opacity only | R2 |
| no `transition: all` | R1 |
| no `ease` family as a follow curve | R14 |
| reduced-motion branch must exist and must jump, not animate | R3 |
| Pointer Events + touch-action:none + pointer capture | R4, R5 |
| body contrast above threshold, verified not eyeballed | R9 |
| no hardcoded visual constants outside tokens | R6, R7, R8, R13 |

## 3. Gates

`python3 scripts/verify.py --dir <artifact>` MUST exit 0. The gate is `blockers == 0`.
The score is advisory; `--threshold N` opts into a score gate, because a warning is a design
trade with a written reason and enough justified trades must not fail a project on arithmetic.
Structure is discovered, not assumed: `css order` and `reduced motion` SKIP (with the reason)
when the artifact does not have that shape.
`python3 scripts/browser_check.py --dir <artifact>` adds behaviour: generic assertions
(overflow, crushed text, hit targets, focus) for any page, plus component assertions when it
finds `[data-sheet]` or `[data-seg]`. A SKIP is not a PASS.

## 4. Honesty contract

- `EXECUTED` only if this process captured real stdout and an exit code.
- Hand-feel, visual quality and real-device frame rate are NEVER `EXECUTED` here.
  Emit them as `DELEGATED` and name the exact human check.
- A clean score from a scanner that was never fed a known-bad fixture is not evidence.
- A 100 score was once observed on a page that rendered one character per line. Static shape is
  not behaviour; `browser_check.py` exists because of that day.

## 5. Peer integration

Skills cannot call each other, so integration is a stated order plus a text block.
Read `modules/handoff.md` before handing work to another skill.

```
python3 scripts/peers.py            # map every installed skill to a role
python3 scripts/peers.py --missing  # which roles this machine cannot fill
python3 scripts/peers.py --plan     # ordered route for this machine, gaps named
python3 scripts/peers.py --handoff  # the block the next skill reads
```

No skill name is hardcoded. `peers.py` reads every installed `SKILL.md`, matches its description
against the vocabulary in `references/ecosystem.json`, and infers a role (guard, router,
requirements, a11y, feel, review, vcs, motion, theme, visual, compare, prompt). Supporting a new
skill means adding keywords there, not editing code. A skill nobody anticipated is reported as
`unknown` and must be read before it is cited.

Two modes, default **solo**: own verdicts are final and the handoff says `mode: solo`.
`linked` (`MQ_LINKED=1` or `peers.py --linked`) names the peers and defers a11y and feel to them.
`git-love` ships `git_guard.py` and `msg_check.py` with 12 self-test cases, so it is linked again;
its commit-policy verdicts are advisory, its scripts are checkable.

Ownership is fixed: this skill owns duration, curve and spring values; `ui-a11y-rules` owns the
accessibility verdict (R16/R17 are machine pre-checks only); `ui-polish` owns radii, shadows and
press feel. Two skills must never state the same number independently.
- The move library and how-to-write belong to `web-motion`; this skill owns the gate and acceptance only. Conflicts: `skill-router/references/precedence.md`.
