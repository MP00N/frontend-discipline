# 别手搓：先查这几个库

**规则：要写一个通用 UI 组件之前，先查这张表。** 表里有的，用库，不要从零写。
手搓的轮子既慢又丑，还一定缺状态（空、加载、错误、禁用、键盘、焦点、读屏）。

10 个库全部 MIT，10 万星级别，维护活跃（2026-12 核实）。

| 要什么 | 用什么 | 包名 | 仓库 |
| --- | --- | --- | --- |
| 消息弹窗 / toast | Sonner | `sonner` | github.com/emilkowalski/sonner |
| 搜索面板 / 命令菜单 | cmdk | `cmdk` | github.com/pacocoursey/cmdk |
| 验证码输入 | input-otp | `input-otp` | github.com/guilhermerodz/input-otp |
| 数字滚动 | NumberFlow | `@number-flow/react` | github.com/barvian/number-flow |
| 轮播 | Embla Carousel | `embla-carousel` | github.com/davidjerleke/embla-carousel |
| 拖拽排序 | dnd-kit | `@dnd-kit/core` | github.com/clauderic/dnd-kit |
| 日历 / 日期选择 | DayPicker | `react-day-picker` | github.com/gpbl/react-day-picker |
| 文件拖拽上传 | React Dropzone | `react-dropzone` | github.com/react-dropzone/react-dropzone |
| 数据表格 | TanStack Table | `@tanstack/react-table` | github.com/TanStack/table |
| 气泡提示 / 浮层定位 | Floating UI | `@floating-ui/react` | github.com/floating-ui/floating-ui |

## 怎么用

1. **先查表。** 命中就用库，别写 `position: fixed` 的 toast，别写 `overflow-x: scroll` 的轮播。
2. **查不到再手写。** 手写时照样走 UI 硬基线（间距、圆角、命中区、动效时长）。
3. **样式自己控。** 这些库大多 headless 或低样式（cmdk / dnd-kit / TanStack Table / Floating UI 都是），
   外观用你自己的 token，不要引第二套设计系统。
4. **不要为了一个按钮引整个库。** 表里没有"按钮""输入框"——那些自己写，30 行以内。

## 别做的事

- 别用 `alert()` / `confirm()` / `prompt()` 当 UI。
- 别用 `<details>` 冒充下拉菜单，键盘与焦点行为不对。
- 别用 `position: absolute` 自己算浮层位置（会被 overflow 裁掉）→ Floating UI。
- 别用 `setTimeout` 模拟 toast 的进出场 → Sonner。
- 别用第三方"全能 UI 框架"覆盖自己的 token 系统。

## 说明

这条规则来自社区讨论（"别再让 AI 从零手搓组件"）。表里的库是核对过存在的，
星标与许可在 2026-12 属实；库本身还会更新，用前看一眼仓库的最近提交。
