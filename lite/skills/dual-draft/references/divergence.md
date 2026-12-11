# Divergence Axes

Two drafts from the same model trend toward the same answer. The second one becomes a
polish of the first. Forcing a **single, named divergence axis** is what makes the
comparison meaningful — the drafts must be different *for a stated reason*, not different
by accident.

Pick **one** axis. State it before generating. Two axes makes the comparison unreadable
and the divergence unmotivated.

---

## The five axes

### 1. Paradigm
**A:** the idiomatic, conventional approach — what a competent engineer would write first.
**B:** a genuinely different approach to the same problem.

| Problem | A | B |
| --- | --- | --- |
| Parse a duration string | regex | hand-written state machine |
| Dedupe preserving order | `dict.fromkeys` | seen-set plus list comprehension |
| Retry with backoff | recursive helper | explicit loop with a deadline |
| Aggregate records | `collections.Counter` | manual loop with a dict |

**When to pick it:** the problem has more than one natural shape and the tradeoff is
about clarity versus machinery.

---

### 2. Dependencies
**A:** standard library only. Nothing to install.
**B:** the best available library for the job.

**When to pick it:** the deployment surface matters — a script that must run anywhere
versus an application that already has a dependency tree.

Tradeoff being tested: **portability versus leverage.**

---

### 3. Priority
**A:** readability and maintainability first — the person reading this in six months.
**B:** performance and footprint first — fewer allocations, fewer passes, less memory.

**When to pick it:** the code runs in a hot path, or handles data large enough that the
naive version will hurt.

Tradeoff being tested: **clarity versus speed.** Do not let B win on a 20-item list, and
do not let A win on a 20-million-row file.

---

### 4. Failure mode
**A:** fail fast. Raise on anything unexpected; the caller handles it.
**B:** degrade gracefully. Return a result object, or a partial result with a warning.

**When to pick it:** the caller's expectations are unclear, or the failure path is where
the real design question lives.

Tradeoff being tested: **strictness versus resilience.** Note that "graceful" is often
just "silent" in disguise — the judge should check whether B actually reports the problem.

---

### 5. Generality
**A:** narrow. Solves exactly the frozen spec, nothing more.
**B:** general. Handles adjacent cases the spec implies but doesn't state.

**When to pick it:** you're unsure whether the spec is the real requirement or a proxy
for it.

Tradeoff being tested: **YAGNI versus foresight.** Generality that the user didn't ask
for is a cost, not a feature — the judge should weigh it accordingly.

---

## Choosing an axis

| If the risk is… | Pick |
| --- | --- |
| "It works but nobody can read it" | Priority (A = readability) |
| "It'll break on real input" | Failure mode |
| "It only works on my machine" | Dependencies |
| "We solved the wrong problem" | Generality |
| "There might be a much better way to do this" | Paradigm |

## Rules

- **One axis.** Not two.
- **Name it in the output** so the user can see what was actually being tested.
- **Both sides must be defended honestly.** Do not write a strawman B so A can win.
  If side B of the axis produces clearly worse code, say so — that *is* the finding.
- **The axis is not a verdict.** It exists to force divergence; which side wins is decided
  by the rubric, not by the axis.
