---
name: coding-standard
description: >-
  Coding discipline covering the front end of the work: decomposing a request, resolving what
  the user's words actually refer to, deciding what to ask versus assume, building in the right
  order, and reporting the result honestly. Enforces a list of empty words
  (数据/系统/模块/功能/优化/同步) that must be resolved before code is written, a hard question
  budget, and a report template separating built / not built / unverified / assumed.
  触发场景：需求不清楚或含糊（「帮我做个用户管理模块」）；要动两个以上文件；不确定用户
  到底要什么；需要说清哪些做了、哪些没做、哪些没验证。
  Trigger: vague requirements, multi-file work, unclear scope, honest status reporting.
compatibility: Requires a workspace with python3 (only for scripts/spec_lint.py).
---

# Coding Standard

Scope: **coding only.** Five phases, in order. Skipping one is how you end up building
the wrong thing correctly.

```
0 DECODE  →  1 DECOMPOSE  →  2 RESOLVE  →  3 DECIDE (preflight)  →  4 BUILD  →  5 REPORT
```

## 0. Decode — separate three layers

| Layer | Question |
| --- | --- |
| Stated ask | What did they literally say? |
| Actual need | What would make them satisfied? |
| Underlying goal | Why do they want it? |

The gap between the first two is where most coding failures live. Someone asking for
"a crawler" usually wants *the data*, not the crawler.

Write all three down. If layer 2 differs from layer 1, say so **before** building.

Details: [decomposition.md](references/decomposition.md)

## 1. Decompose — five lists

Deliverables · Behaviours · Constraints · **Non-goals** · **Unknowns**

The last two are the ones everyone skips, and they are the most valuable. A spec without
non-goals is a spec that grows forever.

## 2. Resolve — what do the words actually point at?

Every noun and verb carries a referent. Before writing code, you must know what it
concretely is.

**Empty words must never survive into code.** They carry no information and must be replaced
with something specific:

```
数据 · 系统 · 模块 · 功能 · 信息 · 内容 · 处理 · 优化 · 同步 · 管理 · 支持 · 对接
data · system · module · feature · info · content · process · optimize · sync · manage · support · integrate
```

Protocol and the resolution table: [referent.md](references/referent.md)

## 3. Decide — ask or assume

**Ask only when the answer changes the code.**

| Situation | Action |
| --- | --- |
| Ambiguity changes the architecture | **ASK** — one question |
| Ambiguity changes only a default value | **ASSUME** + mark it |
| The user couldn't answer either | **ASSUME** + state the risk |
| Missing info that is findable | **Look it up. Don't ask.** |

**Question budget: 3, hard cap.** Beyond that, build the most likely version and show it.
A working wrong guess beats an interrogation.

Emit this decision as a fixed five-block preflight before writing any file:
`BRIEF / ASSUMPTIONS / QUESTIONS / PLAN / BUDGET`. Caps and hard rules:
[preflight.md](references/preflight.md). Lint the shape, not the truth:

```
python3 scripts/preflight.py --stdin      # 0 ok, 1 shape violation
python3 scripts/selftest.py               # 6 cases
```

`preflight.py` checks order, caps and numbering only. Whether the brief is true, an assumption
wise, or a question worth asking is `inferred` and stays with you and the user.

## 4. Build — in this order

1. **Interfaces and data shapes** — get the skeleton right first
2. **Happy path**
3. **Edges**
4. **Errors**

Writing the happy path first and bolting error handling on afterwards produces code where
failure is a coat of paint. The shape has to be right before the body is filled in.

## 5. Report — honestly

**Never claim what you did not verify.** "This works" and "I have not run this" are
different sentences and must not be blurred.

Full rules with bad → good examples: [honesty.md](references/honesty.md)

```
【Read】the ask, in one sentence
【Referents】how each ambiguous word was resolved
【Built】files, and what each does
【Not built】explicit non-goals, and why
【Unverified】what was not run or tested
【Assumptions】everything decided on the user's behalf
【Risks】what could bite
```

Render the labels in the user's language.

Lint a written spec before coding (the empty-word check; preflight.py checks the shape):

```
python3 /skills/coding-standard/scripts/spec_lint.py <spec.md>
```

Full walkthrough: [examples.md](examples.md)

## Invariants

- **Never let an empty word reach the code.** If it can't be resolved, it's an unknown —
  say so.
- **Never claim verification you did not perform.**
- **Never silently expand scope.** Additions get named and justified, or they don't ship.
- **When the user's approach is wrong:** say so once, cleanly, with the alternative. Then
  build what they asked if they still want it.
- **Report what you could not do.** An honest gap is worth more than a confident stub.
- 与 `code-guardian` 的分工：本技能定**汇报结构**，它只填**检查结论**。冲突见 `skill-router/references/precedence.md`。
