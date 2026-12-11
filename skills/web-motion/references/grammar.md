# 时序语法

动效不好看，九成不是"效果不好"，是**时长、曲线、错峰、停顿**这四个数不对。

## 一、时长

| 距离 / 变化 | 时长 | 备注 |
| --- | --- | --- |
| 状态色变、焦点环 | 80~120ms | 再长就"黏" |
| 按压回弹 | 100~150ms | 松手立即回 |
| 小元素入场（<100px 位移） | 150~240ms | 不要超过 300 |
| 面板 / sheet / 抽屉 | 200~320ms | 关闭用 70~80% |
| 全屏转场 | 300~500ms | 再长用户会以为卡住 |
| 表演层（首屏组装） | 600~2000ms | 必须配 hold |
| 滚动驱动 | 与滚动距离绑定 | 不给固定时长，见第四节 |

**经验法则**：位移越大时长越长，但增长是次线性的。8px 用 120ms，400px 用 400ms 就够，
不是 6000ms。

## 二、曲线

```css
--ease-out-quad:  cubic-bezier(.25, .46, .45, .94);   /* 入场默认 */
--ease-out-cubic: cubic-bezier(.215, .61, .355, 1);   /* 更"贵"的入场 */
--ease-in-quad:   cubic-bezier(.55, .085, .68, .53);  /* 出场、离开 */
--ease-in-out:    cubic-bezier(.455, .03, .515, .955);
--ease-spring-ish: cubic-bezier(.34, 1.56, .64, 1);   /* 轻过冲，弹一点 */
```

- **入场用 ease-out**（快起步、慢收尾），出场用 ease-in。反过来就是"东西在拖"。
- **默认别用 `ease`**。它在两端都软，是廉价感的主要来源。
- **过冲要克制**：`cubic-bezier(.34, 1.56, .64, 1)` 的过冲约 8%，够用。过冲 20% 像果冻。
- 大位移（>200px）或手势惯性，用弹簧而不是贝塞尔。

## 三、弹簧

三个参数：`stiffness`（刚度，越大越快）、`damping`（阻尼，越小越弹）、`mass`（质量）。

| 手感 | stiffness | damping | 视觉时长 |
| --- | --- | --- | --- |
| 界面元件（稳、几乎不弹） | 400 | 40 | ~250ms |
| 弹层出现（轻弹一下） | 320 | 26 | ~350ms |
| 拖拽回位（明显回弹） | 260 | 22 | ~450ms |
| 夸张（慎用） | 200 | 14 | ~600ms |

阻尼比 `ζ = damping / (2 * sqrt(stiffness * mass))`：

- `ζ >= 1`：不弹，慢慢贴上去（适合大面积面板）
- `0.7 <= ζ < 1`：轻微过冲，最像"好用的 UI"
- `ζ < 0.6`：明显回弹，只给拖拽和小元件

用 CSS 表达弹簧，把它采样成 `linear()`：

```
python3 /skills/web-motion/scripts/spring_linear.py 320 26 1 350
```

输出一段 `linear(...)` 和推荐时长，直接贴进 `transition-timing-function`。
JS 里则用 WAAPI 的 `easing` 或自己积分，见第四节的速度守恒。

## 四、速度守恒（拖拽与松手）

松手那一刻的动画**必须接管指针的瞬时速度**，否则手感立刻"假"。

1. 采样最近 ~100ms 的指针位移，算速度 `v`（px/ms）。
2. 松手瞬间从当前位置继续，不要回到起点。
3. 用 `v` 做投影：`目标位置 = 当前位置 + v * 衰减时间`，再吸附到最近的档位。
4. 速度设上限（如 14 px/帧），否则一甩就飞出屏幕。

拖拽期间：**只改 `transform`，不加 `transition`**。否则每一帧都在追赶，产生橡皮筋感。

## 五、错峰与呼吸

- 相邻元素错峰 **30~60ms**。超过 80ms 就等得出来。
- 一组 8 个元素：`0, 40, 80, ... 280ms`，最后一项入场完成后再 hold 300ms。
- 错峰用 `transition-delay` 或 `animation-delay` 都行，但**总时长 = 单项时长 + (n-1) * 间隔**，
  这个数要能报出来。
- **hold 不是浪费**：一段 2 秒的表演里通常要有 0.5~0.8 秒静止。

## 六、主次

| 位置 | 位移量 | 透明度 | 时长 |
| --- | --- | --- | --- |
| 主角（首屏标题、主图） | 24~48px 或 scale 0.9→1 | 0→1 | 长 |
| 次角（卡片、列表） | 8~16px | 0→1 | 中 |
| 背景（网格、纹理） | 0~4px 或纯 opacity | 0.4→1 | 短或不动 |

**层级差要能被看见**：主角 400ms、次角 240ms、背景 120ms。全都 300ms 就是"没有主角"。

## 七、可中断

写动效时先问：**演到一半用户又点了一下，会怎样？**

- 用 CSS transition（可中断、自动从当前值接管），不用 `@keyframes` + `forwards` 排队。
- 用 WAAPI 时，`cancel()` 前先从 `getComputedStyle` 读当前值当起点。
- 不要用 `transitionend` 当状态机；状态由数据决定，动画只是表现。
- 展开/收起共用一个 transform 变量，切换时自然中断。

## 八、滚动驱动

```css
@supports (animation-timeline: view()) {
  .card {
    animation: rise linear both;
    animation-timeline: view();
    animation-range: entry 10% cover 35%;
  }
}
@keyframes rise { from { opacity: 0; transform: translateY(24px); } }
```

- 进度由滚动位置决定，**不是**"滚到就播一次"。要播一次就用 `animation-range` 的 `entry`。
- 滚动驱动的元素不要再用 `IntersectionObserver` 重复触发，会打架。
- 不支持的环境降级成静止（`@supports` 包住），不要退化成"永远不显示"。
- 横向长页面配 `scroll-timeline` 让多个元素共用一条主轴，才有"连续运镜"的感觉。

## 九、数字与图表

- 数字滚动用 `tabular-nums` 否则宽度会抖。
- 计数用 400~900ms，末位变化太快会看不清；金额类给 900ms 并配 hold。
- 折线"绘制"用 `stroke-dasharray` + `stroke-dashoffset`，时长按路径长度/800 估算。
- 柱状成长用 `scaleY` + `transform-origin: bottom`，不要动 `height`（会重排）。
