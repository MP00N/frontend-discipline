# Worked Examples

---

## 1. The cold-start problem this skill exists for

**Without the router:**

```
User: 帮我做个用户管理模块，支持数据同步

Model: （直接开始写代码）
        class UserManager:
            def sync(self, data): ...
```

No skill loaded. The empty words `模块` / `数据` / `同步` were never resolved. The model
wrote a plausible-looking class against a requirement nobody had pinned down. The user has
no way to tell that anything was skipped — the output looks complete.

**With the router:**

```
User: 帮我做个用户管理模块，支持数据同步

Model: [loads skill-router → index says coding-standard matches: "要写代码但需求不清楚"]

       [loads coding-standard]
       → "用户管理模块" and "数据同步" are empty words
       → 数据 and 同步 cannot be resolved → two unknowns
       → the sync direction changes the architecture → ask

       「数据同步」我不确定指的是什么，这一条会决定整个模块是 CRUD 还是数据管道。
       同步的是用户数据吗？从哪同步到哪？
```

Same request, different discipline. The difference is one tool call that happened because
something told the model to make it.

---

## 2. Multi-match → follow the chain

**Request:** `写个脚本把 CSV 里的数据清洗一下，弄干净点`

Index scan hits two rows:

| Skill | Load when |
| --- | --- |
| `coding-standard` | 要写代码但需求不清楚，或要动两个以上文件 |
| `prompt-enhancer` | 用户的话太短 / 太模糊 / 有错别字 / 需求啰嗦 |

`弄干净点` is vague, and `数据` is an empty word. But `prompt-enhancer` is about correcting
a prompt, and there is nothing *wrong* with this prompt — it's just underspecified. That's
`coding-standard`'s job.

```
[loads coding-standard]

"清洗" 和 "弄干净" 都是空词。要还原成具体动作：
- 去掉空行？
- 统一日期格式？哪种？
- 手机号 / 邮箱的格式校验？
- 去重按哪一列？

先给一个默认版本：去空行 + 日期统一为 ISO + 按 id 去重 + 去掉全空的行。
不对的话告诉我改哪条。
```

One load, not two. The chain says `coding-standard` → write → `code-guardian`, and
`prompt-enhancer` isn't on it because nothing is broken.

---

## 3. User names a skill → they win

**Request:** `用 dual-draft 比较一下这两个排序实现`

The router might have said: small, single file, comparison → `dual-draft`. Same answer.

But consider:

**Request:** `用 code-guardian 检查一下这个函数`

The router's index says `code-guardian` is for "写完或改完代码". The user hasn't written
anything — they're handing over existing code. Strictly, the trigger doesn't match.

**The user still wins.** Load `code-guardian`.

The router covers the cases the user didn't spell out. It does not override them.

---

## 4. No match → say nothing

**Request:** `今天几号`

```
[no skill loaded]

Model: 2026年10月1日，星期三。
```

**Not this:**

```
今天几号这个问题不需要加载任何 skill，我直接回答：2026年10月1日。
```

The router is plumbing. Announcing that you checked and found nothing is noise.

---

## 5. Stale index → refresh, don't work around it

**Situation:** you look at `/skills` and see `net-recon` sitting there, but the index has
no row for it.

**Wrong:**

```
[guesses what net-recon probably does and routes to it]
```

**Right:**

```
$ python3 /skills/skill-router/scripts/router.py --check
[STALE] the index does not match what is on disk under /skills
...
run: router.py --refresh

$ python3 /skills/skill-router/scripts/router.py --refresh
refreshed index in /skills/skill-router/SKILL.md
6 skill(s) · fingerprint 3f8a1c9e2b4d6a07

[UNMAPPED] net-recon
These skills exist but have no trigger line in WHEN (inside router.py).
Add one, then refresh again. The generator will not invent it.
```

Then tell the user:

```
skill-router 的索引过期了 —— /skills 里多了 net-recon 但我没有它的触发条件，
所以它之前永远不会被路由到。已经刷新了索引，但 net-recon 还缺一行说明。
它的触发条件是什么？
```

**A stale index is worse than no index**: it routes confidently to the wrong place, and it
silently omits whatever is missing.

---

## 6. Over-loading is also a failure

**Request:** `好烦啊今天`

**Wrong:**

```
[loads prompt-enhancer → its short-circuit list says "venting, do not enhance"]
[loads coding-standard → nothing to decompose]
[answers anyway]
```

**Right:**

```
[loads nothing]

Model: 说吧，什么事。
```

The router fixes under-loading. It does not license replacing judgement with a checklist.

---

## Quick reference

| Situation | Action |
| --- | --- |
| One row matches | Load it, then answer |
| Several rows match | Load the first in the chain, read, then decide |
| User named a skill | Load that one, regardless of the index |
| No row matches | Answer directly, say nothing |
| Torn between load and not | **Load** |
| A skill exists but isn't indexed | `--refresh`, tell the user |
| Chit-chat, venting, one-liner facts | Load nothing |
