# lite · 限制版

给"只能读 SKILL.md、没有浏览器、没有 npx"的环境用。全部中文，11 个文件，101 KB。

## 装

```bash
cp -r skills/* /skills/
```

装完 `/skills` 下会多出四个目录：`ui-polish`、`ui-a11y-rules`、`web-motion`、`ai-slop-zh`。

## 四个技能各自管什么

### `ui-polish` — 手感
页面能用但"说不上哪里不对"的时候用。同心圆角、光学对齐、阴影叠层、命中区、
tabular 数字、图标描边、过渡时长表、按压态、弹层原点。

不改美术方向，不换配色。方向问题归 `frontend-design`。

### `ui-a11y-rules` — 硬规则
无障碍与交互规则，二值判断：依赖 aria、焦点可见、键盘可达、表单属性、对比度、
减动效、触控命中区。

输出格式是 `文件:行 + 规则 + 改法` 的表格，不做美学评价。

### `web-motion` — 动效
这份是整个包的由来：**AI 有审美，但不会写动效。**

- 24 个动作（入场 / 文字 / 相机 / 交互 / 转场 / 数据），每个带可跑代码和参数区间。
- 时序语法：时长、缓动、弹簧、错峰、呼吸、可中断、滚动驱动。
- 视频运镜 → 网页实现的等价换算表（哪些能搬、哪些要换）。
- 验收：静态审计 + 时间采样 + 真机三层，附"像 PPT"的五个病因。

### `ai-slop-zh` — 中文 AI 腔
四类可指认的句式：复读当回应、拿比较当程度、姿态代替内容、小说腔陈词。

- 每类给"病灶 / 为什么烦 / 怎么改"，附黑名单。
- 三条总规则：程度用数字、接内容不接句式、没内容就少说一句。
- 配扫描脚本，退出码 1 表示命中。

## 三个脚本

```bash
# 动效静态审计，退出码 1 表示有必须改的问题
python3 skills/web-motion/scripts/motion_audit.py src/

# 弹簧 → CSS linear()
python3 skills/web-motion/scripts/spring_linear.py            # 默认 pop: 320/26/1
python3 skills/web-motion/scripts/spring_linear.py drag 400   # 预设 + 自定义时长
python3 skills/web-motion/scripts/spring_linear.py 320 26 1 350 24

# 中文 AI 腔扫描，--warn 只报告不失败
python3 skills/ai-slop-zh/scripts/slop_audit.py README.md docs/
```

`motion_audit.py` 查的是：`transition: all`、动画布局属性、关键帧改布局、
缺 `prefers-reduced-motion`、无限动画、`transitionend` 串状态、常驻 `will-change`、
`setTimeout` 驱动动画、大半径模糊、过长的反馈时长。

`slop_audit.py` 查的是句式，不查文采。命中了也要人判断——引用、反面教材、测试用例都会被扫到。

## 已验证 / 未验证

| 项 | 状态 |
| --- | --- |
| 三个脚本在好/坏样例上跑通 | 已验证 |
| 弹簧默认参数输出 ζ=0.727，过冲 3.6% | 已验证 |
| AI 腔扫描对 13 句样例全中、对干净文本 0 误报 | 已验证 |
| 四个技能能被 `use_skill` 加载 | 已验证 |
| 真机掉帧、Safari 差异 | 未验证（本环境无浏览器） |

## 边界

- 这是重写版，不是上游原文件。细节密度低于上游，尤其镜头配方（24 vs 124）。
  要原汁原味请装 `full/`。
- 不含任何运行时依赖，也不含图片素材。
- 四个技能都不做美术方向决策。
- `ai-slop-zh` 只针对说明文、文案、对话；写小说不在射程内。
