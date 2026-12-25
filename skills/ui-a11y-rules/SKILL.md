---
name: ui-a11y-rules
description: >-
  前端硬规则审查清单：语义与 aria、焦点可见性、表单属性与错误定位、键盘可操作性、对比度、
  媒体替代文本、减动效、触控命中区。逐条可判对错，输出为「文件:行 + 规则 + 改法」的紧凑表格。
  触发场景：**任何界面交付前必须过一遍**（不是可选项）；写完或改完页面要过一遍无障碍与交互硬规则；上线前审查；「检查一下这个表单」；
  「有没有 a11y 问题」；要让 UI 达到基本可用与合规。不做美学判断。
  Trigger: accessibility audit, a11y review of UI code, focus states, form labels, keyboard
  traps, aria-live, contrast, alt text, reduced motion, tap targets, pre-ship checklist.
compatibility: 纯文本规则，无脚本、无网络依赖。可配合 grep 定位，但结论需人工确认。
---

# UI A11y Rules

一份**可判对错**的清单。每条都是二值判断：要么违规，要么不违规。
美学、风格、品牌调性不在这里 —— 那些交给 `frontend-design`；细节手感交给 `ui-polish`。

## 怎么审

1. 先定范围：`$ARGUMENTS` 是文件、目录还是 diff。只看这次改动的部分，除非用户要全量。
2. 逐文件对照下面的规则，**只记录违规**。
3. 输出成表格，**牺牲语法换密度**：

| 文件:行 | 规则 | 改法 |
| --- | --- | --- |
| `Login.tsx:88` | 图标按钮缺 `aria-label` | 加 `aria-label="关闭"` |

4. 末尾一行统计：`审查 N 个文件，X 处违规，Y 项已合规`。
5. 拿不到浏览器或 DOM 的项（对比度、焦点顺序、屏幕阅读器朗读）标 `未验证`，不要猜。

## 一、语义与 aria

- 图标按钮必须有 `aria-label`。
- 表单控件必须有 `<label>` 或 `aria-label`。
- 图片必须有 `alt`；纯装饰用 `alt=""`。
- 装饰性图标加 `aria-hidden="true"`，否则会被念出来。
- 用语义标签（`button` / `a` / `label` / `table`）优先，不要先上 ARIA 再补语义。
- 动作按钮用 `<button>`，导航用 `<a>` 或 `<Link>`。**`<div onClick>` 一律违规**。
- 异步提示（toast、校验结果）要 `aria-live="polite"`。
- 标题层级不跳级（`h1` → `h2`，不要直接 `h4`）。
- 正文前有跳转链接（skip link），或至少主内容有 landmark。
- 标题锚点加 `scroll-margin-top`，避免被吸顶头挡住。

## 二、焦点

- 交互元素必须有可见焦点：`focus-visible:ring-*` 或等效样式。
- **`outline: none` 且没有替代焦点样式，一律违规。**
- 用 `:focus-visible` 而不是 `:focus`，否则鼠标点击也会出焦点环。
- 复合控件用 `:focus-within` 给整组加焦点态。
- 吸顶头、吸底栏、浮层**不得遮住被聚焦的元素**。
- 弹窗内焦点要困住（focus trap），关闭后焦点回到触发元素。
- `Esc` 能关闭所有浮层；关闭后不要留下不可见但仍可聚焦的节点。

## 三、键盘

- 所有交互元素能被 Tab 到达；自定义控件要有 `onKeyDown` / `onKeyUp`。
- 键盘操作不能依赖 hover。
- 拖拽类交互要有键盘或按钮替代（至少上/下移按钮）。
- 不要在 `keydown` 里 `preventDefault` 掉 Tab。

## 四、表单

- 每个输入有 `name` 和合适的 `autocomplete`。
- `type` 用对（`email` / `tel` / `url` / `number`），移动端另配 `inputmode`。
- **不许阻止粘贴**（`onPaste` + `preventDefault` 违规）。
- 标签可点（`htmlFor` 或包裹控件）。
- 邮箱、验证码、用户名的输入框关掉拼写检查（`spellCheck={false}`）。
- 复选框 / 单选框：标签与控件共享一个点击区，不留死区。
- 提交按钮在请求开始前保持可用；请求中显示进度并禁用，防止连点。
- 错误信息紧贴字段显示；提交时把焦点移到第一个错误字段。
- 占位符以 `…` 结尾并给出示例格式，不要把 label 塞进 placeholder。
- 非登录字段加 `autocomplete="off"`，避免密码管理器误触发。
- 有未保存改动时离开要提醒（`beforeunload` 或路由守卫）。

## 五、对比、动效与触控

- 正文对比度至少 4.5:1，大字（≥18.66px 粗体或 ≥24px）至少 3:1。
- **不许只用颜色表达状态**（错误、选中、必填），要配图标或文字。
- 尊重 `prefers-reduced-motion`，关掉位移与缩放，保留透明度。
- 没有自动播放的、超过 5 秒的循环动画；有就提供暂停。
- 触控命中区至少 44×44 CSS px（移动端），桌面 40×40 起步。
- 媒体内容需要字幕 / 文字稿 / 描述；媒体控件要能用键盘操作。

## 六、输出纪律

- 不写「建议考虑」，直接写「违规 + 改法」。
- 不为通过检查而删功能；做不到的写进「已知不修」并说明原因。
- 不顺手重构风格、不换组件库、不改设计稿。那是另一个任务。
- 审查完不要自动改代码，除非用户明确要求「直接改」。

## 来源

规则整理自 Vercel Labs《Web Interface Guidelines》（github.com/vercel-labs/web-interface-guidelines，MIT），
按中文工作流重排并补充了判定方式，非逐字搬运。
