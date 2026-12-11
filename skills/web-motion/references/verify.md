# 验收

动效最容易被"我觉得挺顺"骗过去。三层验收，能做的都做，做不到的标注。

## 第一层 · 静态（总能做）

```
python3 /skills/web-motion/scripts/motion_audit.py src/
```

查的是**结构性问题**，不是审美：

- `transition: all`
- 动画布局属性（`top` / `left` / `width` / `height` / `margin`）
- 缺 `prefers-reduced-motion`
- UI 反馈时长超过 300ms
- `animation ... infinite` 却没提供暂停
- `setTimeout` / `transitionend` 串动画
- `will-change` 常驻
- 大半径 `blur()` 参与动画

ERROR 必须改，WARN 逐条判断并在报告里说明保留理由。

## 第二层 · 时间采样（不需要眼睛）

把节拍表的每个数写下来，和代码里的数对一遍：

| 检查 | 方法 |
| --- | --- |
| 总时长 | 单项时长 + 错峰 × (n-1)，算出来和预期比 |
| 起止 | 在 `transitionend` 处打一行 `console.log(performance.now())`，看是否落在预期区间 |
| 可中断 | 动画中途再触发一次，确认是从当前值接管（不是闪回起点） |
| 位移 | `getComputedStyle` 读 `transform` 矩阵，确认位移量与设计一致 |
| 层级 | 主角/次角/背景三档时长是否真的不同 |
| 呼吸 | 表演段落里是否有 ≥300ms 的静止 |

数值对不上就是错，不用看。**这一步能抓掉一半问题。**

## 第三层 · 真机（有条件才做）

- 手机上看一遍，尤其 iOS Safari 与中低端安卓。
- DevTools → Animations 面板把速度调到 10%，逐个状态走：默认 / hover / focus / active / loading / 空 / 错误。
- Performance 面板录 3 秒，看是否掉帧、是否有紫色 Layout 条。
- 开系统「减少动态效果」，确认降级后可用且不"瞬移"。
- 省电模式跑一遍（降频会放大掉帧）。

## 报告怎么写

```
动效清单：6 个动作（3 反馈 / 2 结构 / 1 表演）
静态审计：0 ERROR，2 WARN（第 41 行 blur 动画 8px，已降到 4px；第 88 行 infinite 已加暂停）
时间采样：错峰 40ms × 6 = 200ms，总时长 420ms，预期 400~450，通过
真机：未验证（无设备）
```

## 常见"像 PPT"的五个病

| 症状 | 病根 | 药 |
| --- | --- | --- |
| 每块内容一起淡入 | 没有错峰、没有主次 | 加 40ms 错峰，主角拉长到 400ms |
| 一动完就下一段，喘不过气 | 没有 hold | 每段落定后加 300~500ms 静止 |
| 全程匀速，看着"平" | 用了 `linear` 或 `ease` | 换 `ease-out`，加大位移给加速度 |
| 所有东西都在动 | 装饰动画过多 | 只留一个主角，其余静止 |
| 点完没反应，过一会才动 | 等数据 / 等 `transitionend` | 立即给乐观反馈，数据到了再修正 |
