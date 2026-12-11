# handoff

Purpose: connect this skill to the skills already installed, using a text contract instead of an API.
Excludes: does not merge rule sets, does not re-audit what a peer already owns, does not call peers automatically.
Fallback: modules/verify.md
Execution-level: SIMULATED for the loader, EXECUTED for the seam probe (scripts/peers.py reads the peer files)

## Two modes (optional linkage)

| mode | enable | behaviour |
| --- | --- | --- |
| solo (default) | nothing set | this package's own verdicts are final; R16/R17 are the only a11y signal; handoff prints `mode: solo` |
| linked | `MQ_LINKED=1` or `peers.py --linked` | peers are named in the handoff and their verdicts take precedence: a11y to `ui-a11y-rules`, feel to `ui-polish` |

Mode is decided per run and never persisted; unset the variable to return to solo.
The default is solo on purpose: on a machine without the peers, claiming `linked` would promise
a handoff that nothing can keep.

`git-love` was advisory until 2026-11-28: documentation only, no scripts, reportedly stopped
mid-way. It now ships `git_guard.py`, `msg_check.py` and 12 self-test cases, so it is linked
again. The advisory state stays for the next half-built peer: a skill cited as a required step
must be checkable, or it turns a gap into a silent assumption.

## Discovery, not a guest list

Roles are inferred at run time from each installed `SKILL.md`. The vocabulary lives in
`references/ecosystem.json`; adding a role is a data edit. `peers.py --missing` names the roles
this machine cannot fill, so an absent peer is a stated gap rather than a silent assumption.

## The constraint

Skills cannot invoke each other. There is no plugin bus. Integration is therefore two things only:
a stated order, and a text block the next skill reads. Anything else is theatre.

## Chain position

```
prompt-enhancer  -> only if the request is garbled
coding-standard  -> resolve empty words: what is being built, for whom
motion-quality   -> build, scan, gate (this package)
ui-a11y-rules    -> semantics, focus, keyboard verdict  (owns the a11y decision)
ui-polish        -> radii, shadows, hit areas, press feel
code-guardian    -> self-review, ledger
git-love         -> commit discipline
```

Skip any link whose precondition is not met. Do not load a peer to look thorough.

## Ownership (prevents two skills stating different numbers)

| subject | owner | rule |
| --- | --- | --- |
| duration, curve, spring | this skill (`rules.json`) | peers cite the file, never restate the value |
| contrast ratio | `ui-a11y-rules` is the final verdict; R9 is a pre-check | if the two disagree, the executable pre-check wins as a warning, the peer wins as a decision |
| aria, focus, keyboard semantics | `ui-a11y-rules` | R16/R17 are machine pre-checks with known false negatives |
| radii, shadows, hit areas, press states | `ui-polish` | this skill does not judge them |
| requirement closure | `coding-standard` | if requirements are open, stop; a clean scan is not a product |

Conflict rule: when two skills state the same number, the one with an executable check wins.
If neither is executable, the more conservative value wins (higher contrast, shorter duration).

## Handoff block (paste into the next skill's turn)

```
## HANDOFF
from: motion-quality
artifact: <path>
scan: score=<n> blockers=<n> warns=<n> rules=v3
gate_exit: 0
delegated: hand-feel, visual quality, real-device fps
linked_peers: <from scripts/peers.py --handoff>
next: ui-a11y-rules -> ui-polish -> code-guardian -> git-love
note: a11y and feel verdicts belong to the peers above; this skill only pre-checks them.
```

Generate it rather than typing it: `python3 scripts/peers.py --handoff`.

## Conditional behaviour (saves work, not just words)

- `ui-a11y-rules` installed: treat R16/R17 as pre-checks and hand the verdict over.
  Not installed: R16/R17 are the only a11y signal you have; say so in the report.
- `ui-polish` installed: do not re-litigate radii or press scale; its numbers win.
- `git-love` installed: before committing, re-run `verify.py`; a red gate is not a commit candidate.

## Probe before claiming

`python3 scripts/peers.py` prints `linked / installed-no-seam / absent` per peer, based on reading
their actual `SKILL.md`. A peer that is not installed must be reported `absent`, never assumed.
