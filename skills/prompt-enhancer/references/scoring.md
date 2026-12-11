# Completeness Scoring

Score the raw prompt across five dimensions, 0–2 each, max 10.

**Rule of thumb:** a dimension scores **0** when its absence forces the model to *guess*.
Guessing required → 0. Inferable → 1. Explicit → 2.

Tick the markers. The score is mechanical — do not use vibes.

---

## D1 · Intent (0–2)

| # | Marker | Tick |
| --- | --- | --- |
| 1 | Contains an action verb: write / refactor / analyze / translate / generate / review / compare / plan / debug / summarize / design | ☐ |
| 2 | The verb points to a **concrete artifact** — names the deliverable, not "something" | ☐ |

| ticks | score |
| --- | --- |
| 1 + 2 | **2** |
| 1 only | **1** |
| none | **0** |

Examples

| prompt | #1 | #2 | score |
| --- | --- | --- | --- |
| `write me something` | ✓ | ✗ | 1 |
| `write a Python crawler` | ✓ | ✓ | 2 |
| `ugh` | ✗ | ✗ | 0 |

---

## D2 · Object (0–2)

| # | Marker | Tick |
| --- | --- | --- |
| 1 | Names a specific subject, dataset, source, or target | ☐ |
| 2 | Or pastes / attaches the material itself | ☐ |

| state | score |
| --- | --- |
| specific subject or pasted material | **2** |
| domain name only ("a crawler", "a plan", "a logo") | **1** |
| absent | **0** |

---

## D3 · Constraints (0–2)

Count **distinct explicit** constraints. A constraint is explicit when it names a *value*
or a *choice*.

Recognized types: length · tone · style · language · tech stack · budget · deadline ·
audience · forbidden items · format carrier

| count | score |
| --- | --- |
| ≥ 2 | **2** |
| 1 | **1** |
| 0 | **0** |

> "Keep it short" is **not** a constraint (no value). "Under 200 words" **is**.

---

## D4 · Context (0–2)

| # | Marker | Tick |
| --- | --- | --- |
| 1 | Audience, scenario, or background given | ☐ |
| 2 | Prior attempts / what already failed / current state given | ☐ |

| ticks | score |
| --- | --- |
| both | **2** |
| one | **1** |
| none | **0** |

---

## D5 · Output format (0–2)

| # | Marker | Tick |
| --- | --- | --- |
| 1 | Names a structure or carrier (table / JSON / single file / Markdown / bullets / script) | ☐ |
| 2 | Names a size or count (words / rows / items / slides / seconds) | ☐ |

| state | score |
| --- | --- |
| both | **2** |
| one | **1** |
| none, but inferable from intent | **1** |
| none, and not inferable | **0** |

---

## Routing

| Total | Route | What you do |
| --- | --- | --- |
| ≤ 3, or D1 = 0 | **L3 · Deep expansion** | Fill every gap |
| 4–6 | **L2 · Targeted completion** | Fill critical gaps only |
| 7–8 | **L1 · Light refinement** | Tighten, don't restructure |
| 9–10 | **L0 · Correction only** | Fix hard errors only |

**Override:** total ≥ 7 **but** D2 = 0 or D5 = 0 → **drop one level**.
Eloquence is not completeness.

---

## Short-circuits (check these before scoring)

| Situation | Action |
| --- | --- |
| Simple factual question ("what time is it") | Don't score. Answer. |
| Venting / chit-chat / emotional | Don't score. Respond normally. |
| Prompt is already excellent | Don't score. Say "no enhancement needed" + one reason. |
| Bloated / repetitive / self-contradictory | Skip expansion. Route to **compression**. |
| User said "don't change my words" | Don't score. Answer only. |

---

## Worked scoring example

> `帮我写个东西`

| Dim | Markers | Score |
| --- | --- | --- |
| D1 Intent | verb ✓, concrete artifact ✗ | 1 |
| D2 Object | none | 0 |
| D3 Constraints | none | 0 |
| D4 Context | none | 0 |
| D5 Format | none, not inferable | 0 |
| **Total** | | **1 → L3** |

> `用 Python 写个爬虫，抓小红书笔记，输出 CSV`

| Dim | Markers | Score |
| --- | --- | --- |
| D1 Intent | verb ✓, artifact ✓ | 2 |
| D2 Object | specific target ✓ (小红书) | 2 |
| D3 Constraints | language ✓ (Python), format ✓ (CSV) | 2 |
| D4 Context | none | 0 |
| D5 Format | carrier ✓ (CSV), size ✗ | 1 |
| **Total** | | **7 → L1** |

The second prompt is genuinely usable. It gets tightened, not rewritten.
