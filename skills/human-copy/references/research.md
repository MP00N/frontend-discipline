# What the research says: what makes text read as AI

Evidence-backed, not folklore. Five papers, each with the finding and the writing rule that
follows from it. Source list at the bottom (arXiv ids).

---

## 1. Formal and impersonal, not warm and specific

**Finding** (survey of the field, 2510.05136): AI-generated text is more likely to be *formal
and impersonal* — more nouns, determiners and adpositions, fewer adjectives and adverbs —
with **lower lexical diversity**, a smaller vocabulary and more repetition.

**Rule**
- Prefer the concrete noun over the abstract clause: "the button" not "the interactive element".
- Let adjectives and verbs carry a little; a sentence of pure nouns reads like a form.
- **Vary the words.** Do not reach for the same verb twice in one paragraph. Repetition of a
  small vocabulary is one of the strongest signals.

## 2. The AI lexicon: a handful of words that spike

**Finding** (2412.11385): 21 focal words show a big frequency jump in scientific abstracts
after LLMs arrived — **delve, intricate, underscore, pivotal, meticulous, showcase, tapestry,
realm, nuanced** and similar. The effect tracks RLHF (models reward "impressive" wording),
not architecture.

**Finding** (2502.09606): "delve" dropped after it was pointed out in early 2024 — authors
edited it out — but **"significant" kept rising**. Detection by word list is a moving target.

**Rule**
- Avoid the cliché set: *delve into, intricate, underscore, pivotal, meticulous, showcase,
  tapestry, realm, nuanced, robust, seamless, leverage, harness, embark*.
- Also watch the plain-but-inflated ones: *significant, comprehensive, crucial, vital, key*.
- The list changes. The rule that does not: **if the word sounds like a press release, cut it.**

## 3. Cross-language convergence: "emphasize"-type verbs

**Finding** (2605.25358): across **34 languages**, semantically related concepts recur —
"emphasize"-type verbs appear in 24 of 34 languages. The same move (highlight / emphasize /
underscore the point) is the LLM default everywhere.

**Rule**
- Do not open with "this emphasizes…", "it is important to note that…", "what matters here
  is…". State the thing; let the reader see that it matters.
- A claim that needs emphasis gets a number or an example, not the verb "emphasize".

## 4. Fewer discourse and epistemic markers

**Finding** (2304.14276, 18k essays): ChatGPT essays scored higher on quality but their
style had **fewer discourse and epistemic markers** — fewer "however", "although", "I think",
"arguably", "probably" — and **more nominalizations** and greater lexical diversity.

**Rule**
- Real writing hedges. Use *probably, I think, seems, unless, on the other hand, that said*.
  A text with no hedge anywhere reads like a brochure.
- Prefer the verb to the nominalization: "we decided" not "the decision was made".
- Do not smooth every join: "but", "so", "still" are fine sentence starters.

## 5. Perplexity: too regular to be human

**Finding** (2603.23219): AI prose is **less surprising** — lower perplexity, more uniform
sentence rhythm than human writing. Stylometric classifiers separate them with 8 features.

**Finding** (2507.00838): punctuation and syntactic patterns alone classify human vs LLM text
with accuracy 0.79–1.0 in short (10-sentence) samples.

**Rule**
- **Break the rhythm.** A three-word sentence after a long one is normal in human writing and
  suspiciously rare in AI writing. Do not make every sentence the same length.
- Do not use the same list shape (three items, comma, three items) in every paragraph.
- Punctuation: human writing is uneven. One em dash is fine; a pair in every sentence is a tell.

## 6. What "humanizer" tools actually do (and do not)

**Finding** (2612.43079): four commercial "AI humanizers" rewrite even human-written text
(character-level edit distance 0.26–0.64) and **do not converge on a single human style** —
there is no one set of features that makes text "human".

**Rule**
- There is no checklist to pass. The features above are **signals to reduce**, not a mask to
  apply: if you sprinkle in hedges and vary rhythm without changing what you are saying, the
  text is still empty.
- The real difference is **whether the writer had something to say.** If there is nothing
  specific, say less.

---

## Seven rules to apply (short form)

1. Cut the AI lexicon: *delve, intricate, underscore, pivotal, meticulous, showcase, realm,
   seamless, robust, leverage*.
2. Cut the inflated plain words: *significant, comprehensive, crucial, key, vital*.
3. Do not announce importance ("what matters is", "it is important to note"); show it.
4. Hedge sometimes: *probably, seems, I think, unless, that said*.
5. Use verbs, not nominalizations: "we decided", not "a decision was made".
6. Break the rhythm: mix short and long sentences; do not use the same list shape twice.
7. Vary the vocabulary; do not reuse the same verb in one paragraph.

## Sources

| id | title |
| --- | --- |
| 2510.05136 | Linguistic Characteristics of AI-Generated Text: A Survey |
| 2412.11385 | Why Does ChatGPT "Delve" So Much? Lexical Overrepresentation in LLMs |
| 2502.09606 | Human-LLM Coevolution: Evidence from Academic Writing |
| 2605.25358 | AI-Associated Lexical Shifts Across 34 Languages |
| 2304.14276 | AI, write an essay for me: human-written vs ChatGPT-generated essays |
| 2603.23219 | Decoding AI Authorship: Can LLMs Truly Mimic Human Style? |
| 2507.00838 | Stylometry recognizes human and LLM-generated texts in short samples |
| 2612.43079 | "Human" by What Standard? How AI Humanizers Enact Human-Like Writing |

Fetched 2026-12-31 from export.arxiv.org. Abstracts only; the numbers quoted are the
papers' own.
