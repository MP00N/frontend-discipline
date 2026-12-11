# Capability basis (inherited, not re-probed)

Source: `skills-wip/tiered-skill-compiler/probe/report.md`, same machine, 2026-11-28T08:06Z-08:10Z.
This package does not re-run the nine checks. It consumes them.

| capability | verdict | consequence here |
| --- | --- | --- |
| FILE_READ | AVAILABLE | budget/tokens/motion can load and write |
| FILE_WRITE | AVAILABLE | artifacts and state/ are writable |
| EXEC | AVAILABLE | analyze / verify / serve run for real, may be marked EXECUTED |
| NET | LIMITED (6-14 s per call, no curl) | no web fonts; header checks use python urllib |
| SUBAGENT | ABSENT | no parallel audit; serial stages with state/ handoff |
| tool-level parallel | LIMITED (measured serial) | never promise concurrent scanning |
| persistence | AVAILABLE | stage handoff allowed |

runtime-tier stays 2. If the environment changes, re-run the parent `scripts/probe.py`
and update this file before touching `runtime-tier`.

## Two findings specific to this package

1. `eval_javascript` is a QuickJS sandbox with no DOM and no fetch. It cannot validate motion
   hand-feel or rendering. Hand-feel is therefore DELEGATED by design, not by choice.
2. **Revised 2026-11-28:** a browser IS available in this workspace - chromium 130.0.6723.31 at
   `/opt/pw/browsers/chromium-1140/chrome-linux/chrome`, driven by the installed playwright module
   (its expected revision 1234 is missing, so `executable_path` must be passed explicitly).
   `scripts/browser_check.py` therefore upgrades behaviour from DELEGATED to EXECUTED.
   What the browser proved on its first run: a 100-score artifact rendered one character per line
   because `max-width` used a spacing token. Static rules could not see it. Do not call a static
   score evidence of a working page.
   Still DELEGATED: taste, real-device frame rate, and anything requiring a second screen size.

## Language and token measurement (2026-11-28)

Estimator: `ascii_chars / 4 + non_ascii_chars`.

| version | modules only | full chain (SKILL + registry + 6 modules) |
| --- | --- | --- |
| Chinese | ~6481 tokens | ~7000 tokens |
| English (current) | 2821 tokens | 4097 tokens |

Reading the same content in English costs about 40% fewer tokens. Numbers are measured,
not estimated by feel; `selftest.py` recomputes the chain figure on every run.
