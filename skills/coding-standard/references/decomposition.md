# Decomposition

Phases 0, 1 and 3: decoding the ask, breaking it apart, and deciding what to ask about.

---

## Phase 0 — Decode: three layers

Every coding request contains three layers. They are frequently different, and the
difference is where projects go wrong.

| Layer | Question | Example: "写个爬虫抓小红书" |
| --- | --- | --- |
| **Stated ask** | What did they literally say? | "Build a Xiaohongshu crawler" |
| **Actual need** | What would satisfy them? | A dataset of notes — title, likes, comments |
| **Underlying goal** | Why do they want it? | Market research on a product category |

### Why the gap matters

The stated ask constrains the solution space in ways the user didn't intend.

- Build the **stated ask** literally and you produce a crawler they run once, for a
  different query than they needed, with no way to change it.
- Build the **actual need** and you produce a parameterised data pull with a CSV output.
- Build the **underlying goal** and you might discover the data is already available
  somewhere that doesn't require scraping at all.

### Rule

Write all three layers down. **If layer 2 differs from layer 1, say so before building** —
one sentence, not a lecture:

```
你要的是爬虫，我理解你实际要的是数据本身。我按「能改关键词、输出 CSV」来做，
如果确实需要爬虫本身（比如要长期跑、要反爬对抗），说一声。
```

If all three layers are the same, the request is unambiguous and you can proceed silently.

---

## Phase 1 — Decompose: five lists

Break the request into five lists. The last two are the ones people skip, and they are
the ones that prevent scope creep.

### 1. Deliverables — what artefacts

```
- crawl.py          single file, runnable
- requirements.txt  pinned deps
- output.csv        generated at runtime, not shipped
```

### 2. Behaviours — what it must do

Each behaviour should be observable and testable.

```
- Given a keyword, fetch the first 3 pages of results
- Extract title, author, like count, note URL
- Write one row per note to CSV, UTF-8 with BOM (for Excel)
- Retry a failed request 3 times with exponential backoff
```

### 3. Constraints — what limits exist

```
- Python 3.12, stdlib + requests + beautifulsoup4 only
- Must run on macOS (the user's machine)
- Under 200 lines, single file
- Respect robots.txt; 1-2s between requests
```

### 4. Non-goals — what it must NOT do

**This is the list that keeps a project from growing teeth.**

```
- No login / no session cookies — public pages only
- No database, no persistence beyond the CSV
- No scheduling, no daemon, no cron
- No proxy rotation, no anti-bot evasion
- No pagination beyond page 3
```

Every item here is a feature someone will ask for later. Writing them down now means the
answer is already "that was explicitly out of scope", not a debate.

### 5. Unknowns — what you do not know

```
- Whether the target site requires JS rendering (unknown without testing)
- Whether the public listing is rate-limited
- Whether the user wants Simplified Chinese field names in the CSV
```

**Unknowns are not failures.** An unnamed unknown is a failure. A named unknown is a
task, a question, or a documented risk.

---

## Phase 3 — Decide: ask or assume

### The rule

**Ask only when the answer changes the code.**

Most ambiguities don't. Asking about them wastes the user's attention and makes you look
like you can't make a decision.

| Situation | Action | Why |
| --- | --- | --- |
| Ambiguity changes the architecture | **ASK** — one question | Wrong choice means a rewrite |
| Ambiguity changes only a default value | **ASSUME** + mark it | Cheap to change later |
| The user couldn't answer either | **ASSUME** + state the risk | Asking transfers no information |
| Missing info that is findable | **Look it up** | Don't outsource research to the user |

### Question budget: 3, hard cap

At most three questions before starting. Beyond that:

> Build the most likely version and show it. **A working wrong guess beats an interrogation.**

The user can correct a running program in one sentence. They cannot easily answer five
abstract questions about a thing that doesn't exist yet.

### What makes a question good

| Bad question | Why it's bad | Better |
| --- | --- | --- |
| "What kind of data do you want?" | Hands the work back | "I'll pull title, author, likes, URL — anything else?" |
| "How should it handle errors?" | Too abstract to answer | "If a page fails, retry 3× then skip. OK?" |
| "Do you want it to be fast?" | Meaningless | "Is 2s per request acceptable, or do you need it faster?" |
| "What's your architecture preference?" | The user has no reason to have one | Just pick one and say which. |

**Good questions offer a default.** The user confirms or corrects — they don't compose.

### What to assume versus what to ask

| Assume freely | Ask first |
| --- | --- |
| Formatting, naming, code style | Anything that changes the data model |
| Sensible defaults for retry / timeout | Anything that changes the public interface |
| Which library, when both are equivalent | Anything involving credentials or money |
| Output file naming | Anything irreversible |
| Logging verbosity | Anything with legal / ToS implications |
