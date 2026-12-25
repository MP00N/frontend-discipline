---
name: skill-router
description: >-
  技能索引与路由：任何非平凡请求先查表，命中才载入正文，一次最多两个。
  触发场景：几乎每个非平凡请求；写代码、改代码、审代码、做页面、比较方案、动 skill 前。
  Trigger: any non-trivial request — read the index first, then load at most two skills.
compatibility: 需要 python3（scripts/router.py）。没有也能用，索引就在下面。
---

# Skill Router

**技能不会自己加载。** 它们的 description 在上下文里，但没有任何机制强制匹配。
所以：一个永远先读的索引，加上一条硬规则——命中才展开。

## 三条规则

**这三条是强制的。** 没有"懒得载"这个选项。

1. **先查表，再动手。** 一次 tool call 的成本，远低于用错纪律答完一整题。
   命中就必须载，没命中才可以直接回答。
2. **一次最多载两个（UI 任务例外）。** 第三个起，收益下降、互相干扰上升；真需要第三个，
   说明该拆任务。**UI 任务**按注入块的强制链全部走完，不受此限：
   定方向 → 写前取值 → 写后验收 → 动效门禁。只载 `ui-polish` 一个就开写，页面会又丑又死。
3. **载完就停。** 别为了"周全"把整页 references 全读了——按需再读。
   （"按需"指 references 不用全读；不是指技能可以少载。）

## 索引

<!-- BEGIN INDEX -->
| Skill | Load when |
| --- | --- |
| `ai-slop-zh` | 文字一眼是 AI 写的、满篇「我记住了 / 比刚才稳 / 心跳漏了一拍」，或要写人话文案 |
| `code-guardian` | 写完或改完代码、做页面或 UI，需要自检 |
| `coding-standard` | 写代码前先理清需求：需求含糊、空词、要动两个以上文件；任何多文件任务的起点 |
| `git-love` | 写代码要提交、写 commit message、开分支、解冲突、回滚 / 撤销 |
| `github-readme` | 写或重写 GitHub README、加徽章 / 架构图 / 多语言、或审现有 README 结构 |
| `motion-quality` | 写或改前端动效实现、动效验收、拖拽/吸附手感问题、CSS-JS 质量体检、静态资源交付策略 |
| `prompt-enhancer` | 用户的话太短 / 太模糊 / 有错别字 / 句子读不通 / 需求啰嗦 |
| `skill-guard` | 有人要改 / 删 / 审计 skill |
| `skill-router` | （本 skill，已在上下文中 —— 不需要再加载） |
| `ui-a11y-rules` | **任何界面交付前必须过一遍**无障碍与交互硬规则；或上线前审查 |
| `ui-polish` | **新建或重做界面**时先取值（圆角/阴影/间距/时长）；或页面能用但说不出哪里别扭；只调细节手感（不写动效实现） |
| `web-motion` | **新建或重做界面**（没动效 = 只做一半）；要写动效 / 入场 / 转场 / 滚动联动 / 拖拽惯性，或页面动起来像 PPT |
| `workflow` | 任何要动代码 / 改文档 / 交付产品的任务——先走这张表，再按阶段加载别的技能 |

_13 skill(s) · fingerprint 489c3c95997376f8_
<!-- END INDEX -->

## 命令

```bash
python3 scripts/router.py --refresh    # 重建索引
python3 scripts/router.py --audit      # 格式检查（名字、描述、链接、脚本覆盖）
python3 scripts/router.py --check      # 索引与磁盘是否一致
python3 scripts/cost.py                # 每个技能的 token 成本
```

## 冲突裁决

两个技能都适用、要求又打架时，以 `references/precedence.md` 为准，不现场调和。
最长见的两组：文案（`ai-slop-zh` 管文字，`ui-polish` 管视觉）、汇报格式（`coding-standard` 管结构，`code-guardian` 管结论）。

## 不变式

- 载入在回答之前，不是回答中途。
- 用户点名某个技能时，用户优先。
- 索引过期就刷新，不要绕过去用旧表。

调度细则、链式规则、注入前缀的生成方式：`references/dispatch.md`。