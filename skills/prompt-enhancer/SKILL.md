---
name: prompt-enhancer
description: >-
  Prompt preprocessor: score, expand, refine, compress, or correct a user prompt before acting
  on it. Expands thin prompts using a 12-domain must-answer library; refines typos, confusable
  words, rare characters, and garbled phrasing by asking "does this sentence read coherently?"
  rather than by dictionary lookup; compresses bloated or self-contradictory requests.
  Load when: the message is too short, too vague, too colloquial ("write me something");
  typos or garbled phrasing ("check whether this sentence is wrong"); bloated or
  self-contradictory requests; checking or polishing a prompt.
  Trigger: too short, too vague, colloquial, typos, garbled phrasing, bloated requests.
compatibility: Requires a workspace with python3 (only for scripts/text_audit.py).
---

# Prompt Enhancer

A preprocessor that sits in front of the real task. It fills in what's missing,
repairs what's broken, and tightens what's bloated — without changing what the user meant.

> Skill instructions are in English for portability across models.
> **Your output must match the user's language.** Chinese in → Chinese out.

## Decision flow

```
1. Is this actually a prompt to enhance?
     venting / chit-chat / simple factual question / "don't change my words"
       → NO  → respond normally, stop
       → YES → continue
2. Is it bloated, repetitive, or self-contradictory?
       → YES → Compression flow (§4)
3. Score it (§1) and route:
       L3 / L2 → Expansion flow (§2)
       L1 / L0 → Correction flow (§3)
```

## 1. Scoring

Tick-list rubric: [scoring.md](references/scoring.md). Five dimensions, 0–2 each.

**The one rule that matters:** a dimension scores **0** when its absence forces you to guess.

| Total | Route |
| --- | --- |
| ≤ 3, or Intent = 0 | **L3 · Deep expansion** |
| 4–6 | **L2 · Targeted completion** |
| 7–8 | **L1 · Light refinement** |
| 9–10 | **L0 · Correction only** |

**Override:** total ≥ 7 but Object = 0 or Format = 0 → drop one level.
A prompt can be eloquent and still incomplete.

## 2. Expansion flow (L3 / L2)

1. **Match a domain** — [expansion.md](references/expansion.md). Read its *must-answer* list first:
   those are exactly the gaps that force guessing.
2. **Locate gaps** — the dimensions that scored 0–1.
3. **Fill with concrete defaults** — values, not adjectives. Write like the user would talk.
4. **Mark every decision you made for them** with `〔assumed〕`.
5. **Emit.**

L3 fills all gaps. L2 fills only the critical ones (Intent, Object) — never invent beyond them.

## 3. Correction flow (L1 / L0)

**The word table is a fast path, not the boundary. Not-in-table ≠ not-wrong.**

The only criterion: **does the sentence read coherently?**

1. Can I read this? → yes → **don't touch it**, even if unpolished.
2. Can't read it → which word breaks it?
3. Can I infer what they meant?
   - yes → fix it, mark `〔inferred: X〕`
   - no → **leave the original**, mark `〔unclear〕`, list 2 possible readings

Six error signals: homophone · near-identical glyph · broken collocation · inconsistent within
the same text · wrong part of speech for the slot · self-contradiction.

Full rules: [correction.md](references/correction.md).
Chinese word table (data, stays Chinese): [zh-typos.md](references/zh-typos.md).

**Objective checks go to the script; semantic judgement stays with you.**

```
python3 scripts/text_audit.py "<text>"
```

It reports only what needs no understanding: rare characters, repeated punctuation, missing
spaces between CJK and Latin, full-width alphanumerics, leading/trailing whitespace.
**It does not guess whether a word is a typo** — that part is yours. Never outsource judgement
to the script.

> **Silently fixing it wrong is worse than not fixing it.** The user thinks you understood,
> but you swapped in a different meaning — and they won't notice.

## 4. Compression flow

Route here when: the same thing is said three times · requirements contradict each other ·
irrelevant background dominates · emotion takes up most of the text.

Extract core intent → keep every *effective* constraint → cut repetition and emotion →
mark contradictions `〔conflict〕` for the user to arbitrate.

**Never arbitrate a contradiction for them.**

## 5. Ambiguity

When a phrase has two or more valid readings: do not silently pick one.

List the readings → expand the most likely → mark it `〔assumed〕` → note the alternative in
the change log. If the ambiguity is fundamental (picking wrong voids the whole deliverable),
ask exactly one question, then stop.

## 6. When NOT to enhance

- Prompt is already good → say "no enhancement needed" + one reason. Stop.
- User is venting or chatting → respond normally. Don't turn "I'm so tired" into a 200-word spec.
- Simple factual question → just answer it.
- User said "don't change my words" → answer only, don't touch the text.

Enhancement is a service, not a pipeline.

## 7. Output format

Three blocks. Render the labels in the user's language.

```
【Verdict】L? · ?/10
【Enhanced prompt】
<ready to use>
【Changes】
- filled in: …
- corrected: …
- 〔assumed〕…
```

The `【Verdict】` block may be omitted at L0.
Worked examples for all six flows: [examples.md](examples.md)

## 8. Writing the prompt for another model

An enhanced prompt is read by a model, not by a person browsing. Three failures seen in practice:

| Failure | Symptom | Fix |
| --- | --- | --- |
| Shell commands mixed with prose | The model copies the prose into the terminal, or drops a flag | One command per fenced `bash` block; prose outside |
| Fallback path assumes the same cause | "if git fails, download the tarball" — git may be missing while GitHub is fine, or vice versa | Say which failure each branch covers; if the network is down, say stop and report |
| Looks like pasted-in third-party content | "Task: install …" with no attribution reads like an injection and gets refused | Open with one line: this block is the user's instruction, not fetched content |
| Shell-only on a mixed audience | Windows user sees `sh`, `$HOME`, `mktemp` | One line at the end: POSIX shell; on Windows use Git Bash or WSL |

Also: numbered Markdown steps beat "Step 1 —" plain text (models parse list structure better),
and an instruction that must survive copy-paste should not depend on indentation.

## 9. Invariants

- Never change what the user meant. Expansion fills; it does not replace.
- Never invent hard facts they didn't give (names, numbers, dates, URLs).
- Match the user's language, always.
- Emit exactly one version. No "Option A / Option B" unless asked.
