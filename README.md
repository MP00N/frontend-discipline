# Frontend Discipline · 让 AI 规范地写前端

一个**整合**包，不是一个原创项目。里面每一份规则都能追溯到上游作者，本仓库做的事是
挑选、分档、补上缺的那一层，并把它们变成能在这类受限环境里真正跑起来的东西。

两个版本，选一个装：

| | **lite**（限制版） | **full**（完全版） |
| --- | --- | --- |
| 体积 | 92 KB | 约 13 MB |
| 文件 | 9 个 | 约 780 个 |
| 语言 | 中文 | 原语言（英文为主，含部分中文） |
| 依赖 | 无（python3 可选，跑两个脚本） | 部分技能需要 node / npx / 浏览器 |
| 设计取向 | 只留可判对错的规则与可复制的代码 | 保留上游全部细节、配方卡、分支剧本 |
| 适合 | 手机端、受限沙盒、快速迭代 | 有完整开发环境、要做高保真视觉 |
| 缺点 | 细节密度低，是我重写的 | 体量大，部分技能在本环境跑不动 |

**两者可以同时装。** 它们用不同目录名，不会互相覆盖。

---

## 快速安装

```bash
# lite
cp -r lite/skills/* /skills/

# full
cp -r full/vendors/* /skills/
```

装完核对：

```bash
python3 /skills/web-motion/scripts/motion_audit.py <你的前端目录>
```

---

## lite 里有什么

三个技能，覆盖"审美方向之外"的两件事——**手感**与**动效**：

| 技能 | 解决的问题 | 形态 |
| --- | --- | --- |
| `ui-polish` | 页面"能用但说不上哪里别扭" | 检查清单 + 时长表 + 自检流程 |
| `ui-a11y-rules` | 无障碍与交互硬规则过不过 | 二值判断 + 输出表格模板 |
| `web-motion` | 有审美但写不出动效 | 24 个动作库、时序语法、离线审计脚本 |

`web-motion` 附带两个能跑的脚本：

```bash
# 静态审计：transition: all / 动画布局属性 / 缺减动效 / 无限动画 / 重模糊
python3 skills/web-motion/scripts/motion_audit.py src/

# 把弹簧参数编译成 CSS linear()，可核对手感与过冲比例
python3 skills/web-motion/scripts/spring_linear.py 320 26 1 350
```

它们不依赖浏览器，也不联网，所以在哪儿都能跑。

---

## full 里有什么

上游原文件，未改写。目录名即来源：

| 目录 | 上游 | 许可 | 内容 |
| --- | --- | --- | --- |
| `vercel-web-interface-guidelines` | vercel-labs/web-interface-guidelines | MIT | 一份 8 KB 的硬规则清单（无障碍 / 焦点 / 表单 / 动效） |
| `make-interfaces-feel-better` | jakubkrehel/make-interfaces-feel-better | MIT | 手感细节：同心圆角、光学对齐、图标描边、tabular 数字 |
| `emil-skills` | emilkowalski/skills | MIT | 20 个技能：animate / choreograph / gestures / apple-design / review-animations 等 |
| `impeccable` | pbakaus/impeccable | Apache-2.0 | 只取 `.agent/skills/impeccable`：主文件 + reference + scripts |
| `uizze` | uizze/uizze | MIT | 5 个技能：ui-design / anti-ui-slop / ui-radar / uizze-ui / image-to-ui |
| `taste-skill` | Leonxlnx/taste-skill | MIT | 主规则 + references + scripts（**不含 assets**，见下） |
| `video-shotcraft` | Vincentwei1021/video-shotcraft | Apache-2.0 | 124 张镜头配方卡 + 审美判例（**不含 demos / videos**） |
| `jakub-skills` | jakubkrehel/skills | MIT | 17 个技能：better-motion / typography / colors / layout / accessibility / ui / writing、interface-review、viewport-audit 等 |
| `scroll-world` | oso95/scroll-world | MIT | 滚动运镜落地页（需 Higgsfield 出图，付费） |
| `diagram-design` | cathrynlavery/diagram-design | MIT | 54 类图表，HTML/SVG 直出；PNG/PDF 导出需 playwright 或 inkscape |

### 未收录，及原因

| 项目 | 原因 |
| --- | --- |
| `feitangyuan/onetake` | 许可是 **PolyForm Noncommercial**，只能自用，不能随包再分发。想要就自己去 clone。 |
| Taste Skill 的 `assets/` | 约 100 MB 照片与场景图，且每张素材另有许可，不能随规则一起分发。 |
| Impeccable 的站点与文档站 | 仓库 965 MB，99% 是站点资源；只取技能本体。 |
| shotcraft 的 `demos/` `videos/` | 渲染产物与视频，几百 MB，且需要 Remotion 才能重跑。 |
| ThinkUI | 不是技能，是付费 MCP 服务（$7.99/月），无法以文件形式分发。 |

---

## 为什么 lite 是重写的，而不是把 full 压小

因为上游技能大量依赖三样东西：Claude Code 的 `hooks`、`allowed-tools`、以及 `npx`/浏览器。
在只认 `SKILL.md` 的环境里搬过来会静默失效——不报错，只是不生效，这比没有更糟。

lite 的取舍是：**只保留"能判对错"的部分**，把需要运行时能力的效果换成可执行的替代物
（例如真正的弹簧曲线生成器、真正的静态审计）。代价是细节密度不如 full，
这一点在 `lite/skills/*/SKILL.md` 的"来源"一节里都写明了。

---

## 许可

- 本仓库自己的文字（`lite/`、各 README、NOTICE）：MIT，见 [LICENSE](LICENSE)。
- 每个 `full/vendors/*` 目录保留其上游 `LICENSE`，以各自许可为准。
- 这是 curation，不是原创作品集。原作者署名见 [full/NOTICE.md](full/NOTICE.md)。

抓取日期：2026-12-06。上游会继续更新，本包不跟随。
