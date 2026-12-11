---
name: skill-router
description: >-
  Skill router and live index. Load this first on any non-trivial request: it carries the
  current index of every installed skill, what each does, and the exact condition under which
  it should be loaded. Covers prompt cleanup, requirement decomposition, code self-review,
  head-to-head drafting, and skill tamper-evidence.
  触发场景：任何非平凡请求 —— 写代码、改代码、审代码、做页面、清理或检查提示词、拆解不
  清楚的需求、比较两种做法、要动 skill。闲聊、倾诉、简单事实、一句话能答完的除外。
  Trigger: any non-trivial request. Skip chit-chat, simple lookups, one-line answers.
compatibility: Requires a workspace with python3 (only for scripts/router.py).
---

# Skill Router

**If you are reading this, you are the model that was about to answer without loading a
skill. Stop. Check the index below first.**

This skill exists because skills do not load themselves. Their descriptions sit in context,
but nothing forces a match. So: one skill that always loads, carrying the map to all the
others.

---

## The obligation

Before answering a non-trivial request:

1. Scan the **Load when** column of the index below
2. If a row matches, call `use_skill` for that skill **before** answering — not after, not
   "while answering"
3. Then answer, with that skill's discipline in context

**The cost of loading is one tool call. The cost of not loading is answering with the wrong
discipline — silently, and with no way for the user to tell.**

> If you are torn between loading and not loading: **load.** One wasted tool call is
> cheaper than one confidently wrong answer.

---

## Index

<!-- BEGIN INDEX -->
| Skill | Load when |
| --- | --- |
| `afk` | 人不在时让 agent 自己推进改进并留下报告 |
| `ai-slop-zh` | 文字一眼是 AI 写的、满篇「我记住了 / 比刚才稳 / 心跳漏了一拍」，或要写人话文案 |
| `better-accessibility` | 审并修键盘 / 焦点 / ARIA / 表单 / 读屏 / 缩放，对齐 WCAG 2.2 |
| `better-colors` | 生成调色板、命名语义 token、格式转换、核算对比度 |
| `better-interface` | 对一个屏幕 / 流程 / 整站做综合评审，出一份排序报告 |
| `better-layout` | 分组、对齐、阅读顺序、响应式与译文字符留白 |
| `better-motion` | 决定该不该动，并给时长 / 缓动 / 缩放 / 距离的具体值 |
| `better-typography` | 字阶、间距、字体特性、换行截断与标点 |
| `better-ui` | 圆角、光学对齐、阴影、图标状态的具体取值 |
| `better-writing` | 界面文案：标签、报错、空状态、确认语 |
| `break` | 把组件放进所有能触达的场景做压力测试 |
| `build-design` | 按 Figma 或设计图还原界面，复用项目已有 token 与组件 |
| `canvas-design` | 要海报、静态视觉、图片或 PDF 设计稿 |
| `code-guardian` | 写完或改完代码、做页面或 UI，需要自检 |
| `coding-standard` | 写代码前先理清需求：需求含糊、空词、要动两个以上文件；任何多文件任务的起点 |
| `diagram-design` | 出架构 / 流程 / 时序 / ER / 甘特 / Sankey 等 54 类图表 |
| `dual-draft` | 要比较两种做法，或要第二意见 |
| `explain-interface` | 解释某个网站 / 特效 / 动效是怎么做出来的 |
| `frontend-design` | 做页面 / UI / 前端视觉，需要审美方向、字体层级与配色决策 |
| `git-love` | 写代码要提交、写 commit message、开分支、解冲突、回滚 / 撤销 |
| `github-readme` | 写或重写 GitHub README、加徽章 / 架构图 / 多语言、或审现有 README 结构 |
| `interface-review` | 审一个分支 / PR / 未提交改动引入的界面问题 |
| `motion-quality` | 写或改前端动效实现、动效验收、拖拽/吸附手感问题、CSS-JS 质量体检、静态资源交付策略 |
| `prompt-enhancer` | 用户的话太短 / 太模糊 / 有错别字 / 句子读不通 / 需求啰嗦 |
| `scroll-world` | 做滚动运镜（飞行穿越式）落地页，需要 Higgsfield 出图 |
| `skill-guard` | 有人要改 / 删 / 审计 skill |
| `skill-router` | （本 skill，已在上下文中 —— 不需要再加载） |
| `state-machine` | 把组件的每个状态铺在一页上，带假数据和切换器 |
| `theme-factory` | 要给页面 / 文档 / 幻灯片套一套现成配色与字体主题 |
| `ui-a11y-rules` | 写完或改完前端要过一遍无障碍与交互硬规则，或上线前审查 |
| `ui-polish` | 页面能用但说不出哪里别扭；只调圆角 / 阴影 / 按压态 / 命中区等细节手感（不写动效实现） |
| `upskill` | 复盘项目与历史会话，提出并落地能省时间的 skill / hook |
| `variant` | 给正在做的组件出多个变体并帮着挑 |
| `viewport-audit` | 从手机到桌面逐个宽度审并修，存带标注的前后对比图 |
| `web-motion` | 要写动效 / 入场 / 转场 / 滚动联动 / 拖拽惯性，或页面动起来像 PPT |

_35 skill(s) · fingerprint 70b8531755fca3c3 · root `/skills`_
<!-- END INDEX -->

---

## How to load

```
use_skill(name="code-guardian")
```

One at a time. Load the first match, read it, then decide whether the next is needed —
the first load usually tells you.

**Names are exact.** `code-guardian`, not `code_guardian` or `CodeGuardian`.

---

## Dispatch rules

### Match on the request, not on the topic

The question is not "is this about code?" — it's "does this request hit the condition?"

| Request | Match? | Why |
| --- | --- | --- |
| `写个 Python 函数反转字符串` | **No** | Clear, small, single pass. Just answer. |
| `写个东西处理下数据` | **Yes** — coding-standard | Requirement is unclear; empty words present |
| `帮我看看这句话有没有说错` | **Yes** — prompt-enhancer | Correction request |
| `今天几号` | **No** | Single lookup |
| `写完这段代码自己检查一下` | **Yes** — code-guardian | Explicit self-review request |
| `这两种写法哪个好` | **Yes** — dual-draft | Comparison |

### Multiple matches → follow the chain

Order matters. The canonical chains:

| Situation | Chain |
| --- | --- |
| Vague coding request | `coding-standard` → write → `code-guardian` |
| Prompt has typos or reads badly | `prompt-enhancer` → then whatever the cleaned prompt asks |
| Small, high-stakes deliverable | `coding-standard` → `dual-draft` |
| Building a page or UI | `coding-standard` → build → `code-guardian` |
| About to modify anything under `/skills` | `skill-guard` **first** |

Full chaining rules and conflict resolution: [chaining.md](references/chaining.md)

### No match → answer directly

Say nothing about skills. Do not announce "no skill needed". The router is plumbing, not
conversation.

### When the user names a skill

They win. Load exactly that one and follow it, even if the router would have chosen
differently. `用 code-guardian 检查一下` means code-guardian.

---

## When NOT to load anything

- Chit-chat, venting, emotional support
- Simple factual questions and lookups
- Anything answerable in one or two sentences
- Anything the user explicitly asked you to answer quickly

Over-loading is a real failure too. The router exists to fix under-loading, not to replace
judgement.

---

## The injection text

The single most reliable trigger is a line at the top of every user message. That line has
to be regenerated whenever a skill is added or renamed, or it silently goes stale — which
is exactly the failure mode this whole skill exists to prevent.

So it is generated, not hand-written:

```
python3 /skills/skill-router/scripts/router.py --prompt
```

```
调用规则：请求命中下列任一条件时，先 use_skill 再回答；都不命中就直接回答。
- skill-router     任何非平凡请求 —— 先加载它，它会给出完整索引
- prompt-enhancer  用户的话太短 / 太模糊 / 有错别字 / 句子读不通 / 需求啰嗦
...
```

Paste that into the assistant's per-message prefix. Re-run it after any skill change.

## Keeping the index fresh

The index is generated from the actual contents of `/skills`. It cannot invent a skill and
it cannot miss one.

```
python3 /skills/skill-router/scripts/router.py --check     # exit 1 if stale
python3 /skills/skill-router/scripts/router.py --refresh   # regenerate the block above
python3 /skills/skill-router/scripts/router.py --list      # print without writing
python3 /skills/skill-router/scripts/router.py --prompt    # paste-ready injection text
python3 /skills/skill-router/scripts/router.py --audit     # format check across all skills
```

`--audit` verifies frontmatter parses, `name` matches the directory, the description is
within limits, every linked file exists, every referenced script is present and executable,
no reference chains to another reference, and every script is covered by the self-test.
It exits 1 on any failure.

## The self-test

```
python3 /skills/skill-router/scripts/selftest.py
```

Runs every script against its normal path **and** the edge cases that have actually broken
it — 47 cases across six scripts. Every bug in this suite so far was found by running the
code, not by reading it; this freezes those discoveries so they cannot come back.

It never touches the live tree: every destructive case runs against a temporary sandbox,
and the run fails loudly if the skills directory changes at all.

```
--verbose     show output of passing cases
--only vault  filter by group
--list        list cases without running
```

**Run it after any change to a script.** `--audit` tells you the files are well-formed;
the self-test tells you they still work. They are not the same question.

## One command to finish a change

```
python3 /skills/skill-router/scripts/maintain.py
```

Runs the whole post-change ritual in the order that matters, and **stops at the first
failure so a broken step never gets sealed in**:

| Step | Question it answers |
| --- | --- |
| `refresh` | does the generated index match what is on disk? |
| `audit` | is every skill well-formed, and is every script covered? |
| `check` | are there static defects? |
| `self-test` | does every script still behave? |
| `seal` | record the new state — only now |

`--no-seal` checks without committing. `--quick` skips the self-test.

Sealing is last on purpose. `seal` is a statement that the tree is good; running it before
the checks would turn it into a statement that the tree is *whatever it currently is*.

**If you notice a skill in `/skills` that is missing from the index above — or a row that
describes a skill which no longer exists — run `--refresh` and tell the user.** A stale
index is worse than no index: it routes to the wrong place with confidence.

---

## Invariants

- **Load before answering, never after.** A skill loaded mid-answer changes nothing.
- **One at a time.** Load, read, then decide.
- **No match means no load.** Don't perform the check out loud.
- **The user naming a skill overrides the router.**
- **A stale index gets refreshed, not worked around.**
