# Referent Resolution

Phase 2. **What do the user's words actually point at?**

Every noun and verb in a request carries a referent — a real thing in the world. Before
writing code you must know what that thing concretely is. This is the single most common
source of "correct code that solves the wrong problem".

---

## 1. The rule

> **An empty word must never survive into code.**

An empty word is a noun or verb that carries no information. It feels like content but
resolves to nothing. `模块`, `数据`, `优化` — these are the words people use when they
haven't decided what they mean.

The rule is mechanical: **if a word is on the empty list below and you cannot state what
it concretely resolves to, you are not ready to write code.**

---

## 2. The empty-word list

Each entry: what it must resolve to, and what a resolved version looks like.

| Empty word | Must resolve to | Resolved example |
| --- | --- | --- |
| 数据 / data | which fields, from where, in what shape | `orders(id, user_id, amount, created_at)` from Postgres |
| 系统 / system | which component, which boundary | "the checkout service" — not "the system" |
| 模块 / module | a file, a class, or a function — name it | `token_refresh.py` → `refresh_access_token()` |
| 功能 / feature | a trigger and an observable result | "clicking Export downloads a CSV of the current filter" |
| 信息 / info | which specific attributes | "name, email, last login" — not "user info" |
| 内容 / content | which type, from where, in what format | "markdown body, from the `posts` table" |
| 处理 / process | input → named transform → output | "strip HTML, collapse whitespace, truncate to 200 chars" |
| 优化 / optimize | which metric, from what value to what value | "p95 latency from 800ms to under 200ms" |
| 同步 / sync | direction, frequency, conflict rule | "pull A→B every 5 min; A wins on conflict" |
| 管理 / manage | which operations, by whom | "create, rename, delete; admin only" |
| 支持 / support | to what degree, under what conditions | "Chrome 110+; no IE; no mobile Safari" |
| 对接 / integrate | which API, which auth, which direction | "Stripe webhook, HMAC-verified, inbound only" |

**English equivalents:** data · system · module · feature · info · content · process ·
optimize · sync · manage · support · integrate.

---

## 3. Referent types

Not every referent is an empty word. Five kinds, each needing a different treatment.

### Type A — Concrete objects
`用户表` · `orders 表` · `config.json` · `README`

**Treatment:** confirm the specifics. Which table? Which fields? Which file?

### Type B — Abstract concepts
`推荐算法` · `缓存策略` · `权限模型`

**Treatment:** name the actual technique. "Recommendation algorithm" resolves to
collaborative filtering, content-based, rules, or random. They are not interchangeable.
Pick one, state it, let the user correct.

### Type C — Named entities
`小红书` · `Stripe` · `微信支付` · `公司内部系统`

**Treatment:** verify three things — **access** (do we have credentials / an API?),
**legality** (does this violate a ToS or a law?), **availability** (does the endpoint
exist?). A named entity is not a plan.

### Type D — Empty words
The list in §2.

**Treatment:** must be replaced. Never accept them. Never code against them.

### Type E — Verbs
`优化` · `处理` · `同步` · `重构` · `对接` · `接入`

**Treatment:** a verb without a metric or a target is not an instruction.
"Optimize this" → optimize *what*, from *what value* to *what value*.

---

## 4. Resolution protocol

For each weighted noun and verb in the request:

```
1. List it.
2. Do I know concretely what this is?
     YES → write the resolution down. Move on.
     NO  → step 3
3. Is it inferable from context?
     YES → state the inference explicitly, mark it 〔assumed〕
     NO  → step 4
4. Is it findable by looking it up?
     YES → look it up. Do not ask the user.
     NO  → it is an UNKNOWN. Write it in the Unknowns list.
```

**Step 4 is the important one.** An unresolved referent that goes into the Unknowns list
is a managed risk. The same referent, silently guessed, is a landmine.

---

## 5. Worked example

> **Request:** `帮我做个用户管理模块，支持数据同步`

Every weighted word, resolved:

| Word | Type | Resolution |
| --- | --- | --- |
| 用户 / user | A · concrete | the existing `users` table: `id, email, name, role, created_at` |
| 管理 / manage | D · empty | 〔assumed〕list, create, edit, deactivate. Admin role only. |
| 模块 / module | D · empty | 〔assumed〕`user_admin.py` — one file, not a service |
| 支持 / support | D · empty | 〔assumed〕internal tool, Chrome only, no mobile |
| 数据 / data | D · empty | **UNKNOWN** — which data? users? orders? both? |
| 同步 / sync | D+E · empty | **UNKNOWN** — from where to where? how often? who wins on conflict? |

Two words resolved to concrete things, three assumed and marked, two left as genuine
unknowns.

**Before writing a line of code, say this:**

```
我理解「用户管理模块」是：对 users 表的增删改查，管理员权限，单文件。
〔假设〕列表/新建/编辑/停用四个操作。
但「数据同步」我不确定 —— 同步的是用户数据还是别的？从哪同步到哪？
这个不确定的话，整个模块的数据流向就定不下来，所以先问一句。
```

That is the difference between a spec and a vibe.
