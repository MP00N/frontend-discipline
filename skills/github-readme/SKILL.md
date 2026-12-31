---
name: github-readme
description: >-
  Fixed format and rules for a GitHub project README: badges on top + a one-line position
  + language switcher + contents + diagrams (Mermaid / tables / directory tree) + body
  prose + verification record + license. Defines the order of every block, what is
  mandatory, and what is banned, and requires all language variants to stay in sync.
  Load when: starting a GitHub project, writing or rewriting a README, adding badges /
  architecture diagrams / a language switcher, an empty or scattered README, "explain this
  project clearly", "add a Chinese version". Also for auditing an existing README.
  Trigger: write or rewrite a GitHub README, add badges, architecture diagram, language switcher,
  table of contents, multilingual variants, or audit an existing README's structure.
compatibility: Needs python3 (only scripts/md_check.py, stdlib). Badges via shields.io,
  diagrams via Mermaid.
---

# GitHub README

A README is not a table of contents for the docs — it is the **one chance this project gets
to introduce itself**. The reader gives it 30 seconds, and in those 30 seconds it must answer
"what is this, who is it for, how do I run it, can I trust it".

This skill fixes one **skeleton**: the order is fixed, and a missing block means an incomplete page.

## 1. Skeleton (order is not negotiable)

```
1  badge row
2  title + one-line position
3  language switcher
4  demo: screenshot / GIF / architecture diagram
5  contents (required once there are more than 6 H2 sections)
6  what this is (3-5 lines: who it is for, which problem it solves)
7  quick start (commands you can copy verbatim)
8  core content (tables + diagrams, not long prose)
9  how it works / architecture diagram
10 verification record (what was actually run, what was not)
11 known limitations
12 FAQ
13 license and attribution
```

A README with fewer than 8 blocks is basically unwritten.

## 2. Badge row

Only **real, verifiable** badges — never padding.

| Badge | Markdown |
| --- | --- |
| license | `![license](https://img.shields.io/badge/license-MIT-blue)` |
| version | `![release](https://img.shields.io/badge/release-v1.2.0-green)` |
| language | `![lang](https://img.shields.io/badge/lang-zh%20%7C%20en-informational)` |
| stars (dynamic) | `![stars](https://img.shields.io/github/stars/OWNER/REPO?style=social)` |
| size | `![size](https://img.shields.io/badge/size-92%20KB-lightgrey)` |

Rules:

- **Never fake a number.** Stars use the dynamic badge, never a literal.
- At most 5 per row; wrap beyond that. Five is where a phone screen wraps badly.
- License, version and language are **mandatory**; the rest are optional.

## 3. Language switcher

Fixed form. It goes below the title — above or below the badges — but **must be visible on
the first screen**.

```markdown
English | 简体中文（README.zh-CN.md） | 繁體中文（README.zh-TW.md）
```

Rules:

- The current language is **not a link**; the others are.
- Order is fixed: English → Simplified → Traditional → others.
- **`README.md` is English** (the default); the rest are `README.<lang>.md`:
  `README.zh-CN.md`, `README.zh-TW.md`, `README.ja.md`. Chinese versions are secondary files.
- **Sync is a hard requirement**: when the structure of the main file changes (a new block,
  a new table column), every language changes in the same commit. Half-translated is worse
  than not translated — the reader assumes the other version is stale.
- Translation is not transliteration: fix the glossary first (e.g. "skill" is not "technique"),
  or the three versions drift apart.

## 4. Diagrams: three kinds, one job each

| Diagram | Use | When |
| --- | --- | --- |
| architecture / flow / sequence / state | **Mermaid** | 3+ modules, or there is a sequence in time |
| comparison / checklist / parameters | **Markdown table** | always beats prose |
| directory structure | **a tree in a code block** | more than 10 files |

### Mermaid syntax

````markdown
```mermaid
flowchart LR
    A[user request] --> B{rules check}
    B -->|hit| C[block and explain]
    B -->|pass| D[execute]
```
````

Rules:

- Node labels are **nouns**, not sentences; the explanation goes outside the diagram.
- At most 12 nodes per diagram; split beyond that.
- `LR` for flows, `TD` for hierarchy.
- Do not draw decorative Mermaid; if it does not fit, use a table.

### Directory tree

```
project/
├── lite/          one-line note
│   ├── skills/    one-line note
│   └── README.md
└── full/
```

Align the notes; the reader should know what each directory does at a glance.

## 5. The bar for body prose

"Detailed" does not mean "long". Every section must satisfy **one of three**:

| Type | Requirement | Counter-example |
| --- | --- | --- |
| Mechanism | Explain **why it is done this way**, and the cost of the alternative | "This feature performs excellently" |
| Procedure | Commands you can copy, with expected output | "Configure as needed" |
| Evidence | A **decidable number or condition** | "Keep it simple" |

If you cannot write one of those, delete the paragraph — do not fill it with adjectives.

### Every section must stand on its own

A reader may land mid-page from search. So:

- The first sentence of a section is the **conclusion**, not the background.
- Tables carry headers; never rely on context to infer a column's meaning.
- Code blocks state their language.

## 6. Verification record (easiest to skip, worth the most)

Three fixed columns; "tested" alone is not allowed:

```markdown
| Item | Status | Evidence |
| --- | --- | --- |
| build | ✅ verified | `npm run build` passed, 1.2 MB artifact |
| real device | ❌ unverified | no device |
| 1000 concurrent | ⚠️ partial | only up to 200 |
```

A README without this section asks the reader to guess how much to trust it.

## 7. Known limitations

Required, and it comes before the FAQ.

- State the **specific condition**: "does not work on Android 14", not "some environments".
- After each limitation, give the **workaround** or the reason it is accepted.

## 8. Banned

- Emoji in headings (unless the project is entertainment).
- Empty claims like "this project uses an advanced architecture".
- Pseudo-code that cannot run.
- GIFs over 200 KB; link or use a screenshot instead.
- Maintaining the full API reference in the README; link to it.
- Faking stars, download counts or sponsors.

## 9. Pitfalls that only show up when rendered (all hit in practice)

Markdown that looks right in an editor can render broken on GitHub. Every row below is a real case:

| Pitfall | Wrong | Right |
| --- | --- | --- |
| Mermaid label starts with `/` | `B[/skills directory]` → the whole diagram fails with `Lexical error` | quote it: `B["/skills directory"]` |
| Outer fence as long as the inner one | three backticks containing a three-backtick bash block → truncates early | four backticks outside, three inside |
| Contents anchor points at a heading that does not exist | heading renamed, contents not updated → click does nothing | run `md_check.py` against the real headings |
| A table row has an extra cell | three cells in a two-column table → the whole table shifts | cell count equals the header |
| Heading contains `X / Y` or parentheses | anchor becomes `#i-need-x-use-which`, nobody remembers it | plain words; compute anchors by hand if you must |
| FAQ `**Q: …**` directly followed by `A: …` (no blank line) | GFM joins adjacent lines into one paragraph → Q and A run together | put a blank line between every Q and its A |

Run it before committing:

```console
$ python3 scripts/md_check.py README*.md docs/
[mermaid-label] README.md:302  B[/skills directory] — quote it: B["/skills directory"]
[table-cols] README.md:88  row has 3 cells, header has 2
scanned 3 file(s) · 2 finding(s)
```

Exit code 1 = findings. It checks four things: unquoted Mermaid labels, nested fences, dead
anchors, table column counts.

## 10. Pre-ship checklist

```
[ ] first screen shows: one-line position + language bar + license badge
[ ] every command is copy-pasteable, with expected output
[ ] at least one Mermaid diagram or architecture diagram
[ ] at least one comparison table
[ ] verification record, separating verified / unverified
[ ] known limitations
[ ] all language variants have the same structure; switcher links work
[ ] every contents link resolves (click them)
[ ] no image over 200 KB
[ ] python3 scripts/md_check.py passes (render-time pitfalls)
```

## 11. Templates

Copyable skeleton: [references/template.md](references/template.md).
Multilingual glossary: [references/glossary.md](references/glossary.md).
