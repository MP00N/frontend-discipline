---
name: human-copy
description: >-
  Chinese "AI voice" blacklist and rewrite rules: echoing as an answer, comparison as
  magnitude, posture instead of content, novelistic clichés.
  Load when: copy reads AI-generated, full of "I've noted that / steadier than before /
  my heart skipped a beat", or when writing copy that must sound human.
  Trigger: Chinese copy that reads AI-generated; echo-replies, fake restraint, cliché metaphor.
compatibility: Plain text + python3 script (copy_audit.py), no third-party deps.
---

# Chinese AI Voice

One test: **mistaking acknowledgment for output.**

You ask something; the reply is "I've noted that" — it answered nothing, it performed "I am
listening". More characters, no more information.

## Four categories

| Category | Looks like | Rewrite |
| --- | --- | --- |
| Echo as answer | "I've noted that" / "fine, I accept that" / "that landed" | delete the reception; give the content |
| Comparison as magnitude | "steadier than before" / "heavier than the last one" | use a number; no number means no judgement |
| Posture instead of content | "you go, I'll follow" / "sleep, I'll keep watch" | delete the gesture, keep the one thing it meant |
| Novelistic cliché | "my heart skipped a beat" / "the string of reason snapped" | write the behaviour and its consequence, not the emotion's name |

Full word list and per-pattern criteria: `references/patterns.md` (read only when named).

## English prose: what the research found

Five arXiv papers (survey 2510.05136; "delve" 2412.11385; human-LLM coevolution 2502.09606;
34-language shifts 2605.25358; essay comparison 2304.14276; stylometry 2507.00838; AI
humanizers 2612.43079) point at the same handful of signals. Detail and citations:
[references/research.md](references/research.md).

| Signal | Do instead |
| --- | --- |
| AI lexicon — delve, intricate, underscore, pivotal, meticulous, showcase, realm, seamless, robust, leverage | cut, or say the plain word |
| Inflated plain words — significant, comprehensive, crucial, key, vital | say the number |
| "what matters is…", "it is important to note…" | state the thing; no announcement |
| No hedging anywhere | hedge sometimes: probably, seems, unless, that said |
| Nominalizations — "a decision was made" | "we decided" |
| Uniform sentence length, same three-item list shape | break the rhythm |
| Small vocabulary, the same verb twice in a paragraph | vary the words |

They are signals to reduce, not a mask: the papers also show "humanizers" fail because the
difference is whether the writer had something specific to say.

## Chinese sentence structure (实测)

Beyond "says nothing", there is a syntax layer: 翻案腔（「不是…而是…」）, 提示语冒号,
起手式（「说白了」）, 翻译腔, 顿号罗列过密, 相邻句结构同款. Measured multipliers and the
full rewrite rules: [references/syntax-zh.md](references/syntax-zh.md).
`copy_audit.py` flags the mechanical ones.

**Read the "已否决" section before editing anything.** Four widely-claimed tells were
overturned by a matched-pair retest (序数词小标题, 「这意味着」, 冒号引列表, 概括代替数字)
— they are *not* AI markers. Single "this reads like AI" is a candidate, not a verdict.

## Three rules

1. **Magnitude gets a number.** Bad: this time it was much faster. Good: 1.2s this time,
   3.4s before.
2. **Answer the content, not the phrasing.** Respond to what they said, not to how they said it.
3. **If there is nothing to say, say less.** Filler hurts more than silence.

## Use the script, do not memorise the list

```console
$ python3 scripts/copy_audit.py README.md docs/
[echo] README.md:12  I've noted that
[compare] README.md:18  steadier than before
```

Exit code 1 = hits found; `--warn` reports only. **Read the hit lines only — do not put the
whole word list into context.**

## Boundaries

- Aimed at prose, copy and chat replies; fiction is out of scope.
- Metaphor is not banned; **stale metaphor used as a conclusion** is.
- A hit is not proof (quotation, counter-example, test fixture) — a human decides.
- Split with `ui-polish`: visual details belong there, words belong here. Conflicts:
  `skill-router/references/precedence.md`.

## Language note

This skill exists because Chinese AI-writing habits are specific to Chinese — the patterns and
the regex list in `patterns.md` / `copy_audit.py` stay in Chinese on purpose. The rules, and
everything an English-speaking model needs to apply them, are here.
