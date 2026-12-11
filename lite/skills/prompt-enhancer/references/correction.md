# Correction Rules

## 0. Principle: the judgement is yours, not the table's

**The table is an accelerator, not the boundary. Not-in-table ≠ not-wrong.**

There is exactly one criterion: **does this sentence read coherently?**

The word table (see `zh-typos.md`, linked directly from SKILL.md) covers a few dozen
high-frequency terms.
Everything else is yours to judge. Any fragment that doesn't read, flag it — even if the
table has never heard of it. Conversely, anything that *does* read, leave alone, even if
it's unpolished.

---

## 1. Three-step procedure

```
STEP 1 — Can I read this sentence?
  YES → do not change it. Even if unpolished, non-standard, or ungrammatical.
  NO  → step 2

STEP 2 — Can I localize which word breaks it?
  YES → step 3
  NO  → the whole sentence is broken → §3, row 3

STEP 3 — Can I infer what they meant?
  YES → fix it, mark 〔inferred: X〕
  NO  → DO NOT CHANGE IT. Keep the original, mark 〔unclear〕, list 2 readings.
```

> **Silently fixing it wrong is worse than not fixing it.**
> The user believes you understood — but you substituted a different meaning,
> and they will never notice.

---

## 2. Six signals that a word is wrong

These catch errors the table doesn't list. More signals hit → more certain.

### S1 · Homophone (IME picked the wrong character)
The cause of most typos.

```
在/再   的/得/地   做/作   以/已   象/像   那/哪   带/戴   需/须
反应/反映   部署/部属   权利/权力   启用/起用
```

Example: 「我在说一遍」doesn't read → 在/再 are homophones → infer 「我再说一遍」.

### S2 · Near-identical glyph (OCR / shape-based input error)

```
己/已/巳    未/末     戊/戌/戍     日/曰
茶/荼       拆/折     辨/辩/辫     侯/候
```

Example: 「己经」→ 己 is "self", it cannot mark completion → 已经.

### S3 · Broken collocation
Chinese collocations are rigid. If it doesn't read, the collocation is likely wrong.

```
「服务气」✗ → 服务器
「登陆后台」✗ → 登录后台
   登录 = log in (into a system)
   登陆 = land (from the sea)
「校检文件」✗ → 校验文件
```

### S4 · Inconsistent within the same text
The same concept written two ways in one passage → **at least one is wrong**.
This is the most reliable signal — it needs no semantic understanding at all.

### S5 · Wrong part of speech for the slot
Homophones with different grammatical roles; the slot decides.

```
部署 (verb)   「把项目部署到服务器」✓
部属 (noun, subordinate)  「他是我的部属」✓
「部属到服务器」✗ → 部署
```

### S6 · Self-contradiction

```
「把这个红色的蓝色按钮改成绿色」
「请在 3 天内用一个月完成」
```

---

## 3. "Meaning is unclear" — three outcomes, never one

| Situation | Action | Marker |
| --- | --- | --- |
| Word is wrong, meaning is inferable | Fix it | `〔inferred: X〕` |
| Word is fine, but two readings exist | Keep it, list the readings | `〔ambiguous: A / B〕` |
| Sentence is broken, meaning not inferable | **Keep the original**, say what breaks, offer 2 readings | `〔unclear〕` |

The third row is where restraint matters most: **never invent a meaning just to produce a
fluent-looking version.**

### Worked cases

```
INPUT   把那个配置项阀值调一下，别让它老是崩馈
ACTION  阀值 → 阈值   (S3 broken collocation: 配置项 pairs with 阈值)
        崩馈 → 崩溃   (S2 near-glyph + S3 broken collocation)
OUTPUT  把那个配置项的阈值调一下，别让它老是崩溃
```

```
INPUT   这个模块得重新部属一下，不然上线会出问题
ACTION  Reads, but 部属 is a noun (subordinate); the slot needs a verb → 部署
        Not in the table. Caught by S1 (homophone) + S5 (part of speech).
OUTPUT  这个模块得重新部署一下，不然上线会出问题
```

```
INPUT   把数据导出来给我看看那个东西
ACTION  Second half doesn't read. 那个东西 has no referent; cannot infer.
        → DO NOT GUESS
OUTPUT  把数据导出来给我看看〔unclear: 指哪张表？还是要看某个指标？〕
```

---

## 4. Rare characters

Scan with:

```
python3 /skills/prompt-enhancer/scripts/text_audit.py "<text>"
```

Then classify — do not blanket-replace.

| Case | Action |
| --- | --- |
| User meant a common word, typed a rare char | Replace, note it in the change log |
| Rare char is a **proper noun** (name, place, brand) | Keep, add reading or note |
| Rare char is a **quotation / classical / dialect** | Keep, untouched |
| Uncertain | Keep, mark `〔unclear〕` |

---

## 5. Do NOT touch

- Deliberate colloquialisms, dialect, slang, jargon
- Quotations, code, commands, proper nouns
- Source text intentionally kept in another language
- **Ungrammatical but perfectly clear** phrasing — unless the user asked for polish
- Anything you merely find "inelegant" or "not formal enough"

The goal is **clarity**, not standardisation.

> **If your edit reads worse than the original, you edited wrong.**
