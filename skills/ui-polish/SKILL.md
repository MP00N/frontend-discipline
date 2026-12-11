---
name: ui-polish
description: >-
  界面手感检查：同心圆角、光学对齐、阴影、命中区、tabular 数字、图标描边、时长与可中断。
  触发场景：说不出哪里别扭、调 hover / 按压 / 弹层、看着不够精致。不做美术方向。
  Trigger: UI feels slightly off; polish pass on radii, shadows, hit areas, motion timing.
compatibility: 纯文本，无脚本。浏览器检查需手动或用 Playwright 截图。
---

# UI Polish

只回答一个问题：**为什么差一口气，改哪一行。** 美术方向交给 `frontend-design`。

**用项目已有的样式系统表达修复**，不要为了一个圆角引入第二套方案。

## 检查姿势

1. DevTools Animations 面板调到 10% 速度。
2. 逐个状态走：默认、hover、focus、active、loading、空、错误、禁用。
3. 慢放时别扭的地方，就是全速时"说不上来"的地方。

没在浏览器里看过，结论标"未验证"。

## 五条最容易中的

| 现象 | 判据 | 改法 |
| --- | --- | --- |
| 嵌套元素圆角不对 | 外圆角 = 内圆角 + 间距 | 卡片 16 + padding 8 → 内层按钮 8 |
| 图标看着偏 | 几何居中 ≠ 视觉居中 | 手动挪 1~2px，看基线不看盒子 |
| 阴影发脏 | 单层大 blur | 近距小阴影 + 远距大阴影叠层 |
| 数字跳动 | 缺 `tabular-nums` | 表格、价格、计时器统一加 |
| 点不到 | 视觉 24px 不等于命中区 24px | 补到 40×40，移动端 44×44 |

## 动效时长

| 场景 | 时长 |
| --- | --- |
| hover / 按压 | 100~150ms |
| 弹层、菜单、tooltip | 150~200ms |
| 页面级入场 | 200~300ms |
| 出场 | 入场的 70~80% |

只过渡 `transform` / `opacity` / `filter`；按压 `scale(.97)`；弹层从触发点展开；
尊重 `prefers-reduced-motion`；一屏只有一个主角动效。

完整清单（含文字、图标、动效细则）：`references/checklist.md`。

## 交付

按发现逐条列，不写散文：

| 位置 | 问题 | 改法 | 验证 |
| --- | --- | --- | --- |
| `Card.tsx:42` | 内层半径 16，与外层不等距 | 改 8 | 截图 |

末尾分开写：**未验证的**、**没改的**（超范围的美术问题）。

## 边界

- 不换配色、不改信息架构、不引新依赖。
- 没有设计系统的项目先指出这一点：**没有系统的细节是随机数**。
- 文字内容归 `ai-slop-zh`，硬规则归 `ui-a11y-rules`；冲突见 `skill-router/references/precedence.md`。