# Worked Example: one full run

**Request:** `帮我做个用户管理模块，支持数据同步`

Short, plausible, and almost entirely made of empty words. This is the case the standard
exists for.

---

## Phase 0 — Decode

| Layer | Content |
| --- | --- |
| **Stated ask** | A user-management module with data sync |
| **Actual need** | Probably: a way to see and edit users in the existing system |
| **Underlying goal** | Unknown — could be onboarding, could be data cleanup, could be a migration |

Layer 2 already differs from layer 1: they said "module", they almost certainly want
*working screens or endpoints*. Say so before building.

---

## Phase 1 — Decompose

**Deliverables**
```
- user_admin.py     the module
```

**Behaviours**
```
- list users
- create a user
- edit a user's name / role
- deactivate a user
```

**Constraints**
```
- Python 3.12
- must not break the existing users table schema
```

**Non-goals**
```
- no authentication (the app already has it)
- no hard delete — deactivate only
- no audit log
- no bulk import
```

**Unknowns**
```
- what "data sync" refers to — which data, which direction
- whether users exist in more than one place
- which operations need admin rights
```

---

## Phase 2 — Resolve

| Word | Type | Resolution |
| --- | --- | --- |
| 用户 / user | A · concrete | the existing `users` table: `id, email, name, role, created_at` |
| 管理 / manage | D · empty | 〔assumed〕list / create / edit / deactivate |
| 模块 / module | D · empty | 〔assumed〕`user_admin.py`, one file |
| 支持 / support | D · empty | 〔assumed〕internal tool, no mobile |
| 数据 / data | D · empty | **UNKNOWN** |
| 同步 / sync | D + E · empty | **UNKNOWN** |

Two concrete, three assumed, two unknown. **That ratio is normal for a one-line request.**

---

## Phase 3 — Decide

Do the unknowns change the architecture? Yes — "sync" determines whether this is a CRUD
module or a data-pipeline component. That is exactly the case where you **ask**.

Budget: 3. Use one.

```
我理解「用户管理模块」是：对现有 users 表的列表 / 新建 / 编辑 / 停用，单文件，管理员权限。
〔假设〕不做硬删除，也不做审计日志 —— 如果不对告诉我。

「数据同步」我不确定指的是什么，这一条会决定整个模块是 CRUD 还是数据管道，
所以先问一句：同步的是用户数据吗？从哪同步到哪？
```

One question, with a default offered for everything else. Not an interrogation.

---

## Phase 4 — Build

Assume the answer comes back: *"from the old HR system, nightly, HR wins."*

Build order:

1. **Data shape** — decide the user record first, confirm it maps onto the existing table
2. **Interface** — `list_users()`, `create_user()`, `update_user()`, `deactivate_user()`,
   and the sync entry point `sync_from_hr()`
3. **Happy path** — the four CRUD operations, then the sync
4. **Edges** — duplicate email, missing required field, unknown HR record shape
5. **Errors** — distinguish "HR returned nothing" from "HR unreachable"

The sync's conflict rule is settled before the happy path is written, because "HR wins" is
a decision that shapes the update function's signature.

---

## Phase 5 — Report

```
【理解】对现有 users 表的增删改查，加上从 HR 系统夜间同步，HR 覆盖本地。
【参照物】
  「用户管理」→ users 表的四个操作
  「模块」→ user_admin.py，单文件
  「数据同步」→ HR → 本地，每晚一次，HR 优先
【做了】
  user_admin.py — 四个 CRUD 函数 + sync_from_hr()
  schema 未改动，复用了现有的 users 表
【没做】
  硬删除 —— 按〔假设〕只做停用
  审计日志 —— 没要求，而且会改变表结构
  同步失败重试 —— 没要求，但见下面的风险
【没验证】
  没有运行过。这个环境里连不上数据库，也没有 HR 接口的凭证。
  四个 CRUD 的 SQL 我逐条检查过；sync_from_hr() 的字段映射是按你给的
  HR 字段列表写的，但那个列表可能不是最新的。
【假设】
  〔假设〕「管理」= 列表/新建/编辑/停用
  〔假设〕管理员权限由上层中间件处理，模块本身不做鉴权
  〔假设〕停用 = 置 active=false，不删行
【风险】
  sync_from_hr() 是整表覆盖 —— 如果 HR 那边某天返回空列表（接口挂了但返回 200），
  本地用户会被全部置为停用。建议加一条「返回为空则中止」的保护，一行代码。
  要我加吗？
```

Note what that report does:

- It names the assumption that shaped the schema decision
- It says **what was not verified** and **why** — not a vague "untested", but the specific
  reason the environment couldn't test it
- It surfaces a real failure mode the user hadn't considered, and offers a one-line fix
  **without building it** (Rule 7)
- It doesn't claim the code works

---

## The same request, reported dishonestly

For contrast — this is what the standard exists to prevent:

```
✅ 用户管理模块已完成  <!-- quickcheck:ignore — 反面教材 -->
- 支持用户的增删改查
- 支持从 HR 系统同步数据
- 代码结构清晰，注释完整
```

Six claims, four of them unverifiable, one of them false (there is no hard delete), and
the failure mode that will actually bite is nowhere in sight.

---

## Quick reference: the honesty report when nothing went wrong

Even a clean run gets a full report:

```
【理解】…
【参照物】…
【做了】…
【没做】无 —— 需求范围内的都做了
【没验证】没有 —— 我在 Python 3.12 下跑过，附了测试用例
【假设】只有一条：…
【风险】没有发现
```

**An empty section that is stated is information. An empty section that is omitted is a
lie of omission.**
