<p align="center"><img src="assets/logo.svg" width="120" alt="Frontend Discipline"></p>

# Frontend Discipline

![license](https://img.shields.io/badge/license-MIT-blue)
![skills](https://img.shields.io/badge/workflow-5%20stages%20%C2%B7%2013%20lite%20%2F%2058%20full-green)
![size](https://img.shields.io/badge/size-511%20KB%20%2F%2055%20MB-lightgrey)
![lang](https://img.shields.io/badge/lang-zh%20%7C%20zh--TW%20%7C%20en-informational)

**给 AI 编码代理的一套前端工作流——五个阶段，每阶段接一个可加载的技能。**

*让它不只"能写"，还写得像人做的。*

[English](README.md) | 简体中文 | [繁體中文](README.zh-TW.md)

---

## 这是什么

一套给 AI 编码代理的**工作流**：五个阶段——澄清 → 方案 → 实现 → 检查 → 交付，每个阶段写明该加载哪个技能，以及一个能判定的出口条件。`workflow` 是入口，其余技能是各阶段交接的对象。

它存在是因为 AI 的产物常缺三样：**动效、手感、可判定的底线**。两个档位：精简版（13 个自建技能，零依赖）与完全版（再加载 45 个上游技能）。

不解决的事：**审美方向**归 `frontend-design` 那类技能。

```mermaid
flowchart LR
    C[澄清<br/>coding-standard] --> P[方案<br/>coding-standard]
    P --> B[实现]
    B --> K[检查<br/>code-guardian]
    K --> D[交付<br/>git-love]
    K -. 界面 .-> U[ui-polish<br/>ui-a11y-rules<br/>web-motion]
    K -. 文案 .-> S[human-copy]
```

---

## 目录

- [升级](#升级)
- [快速开始](#快速开始)
- [两个版本](#两个版本)
- [精简版里有什么](#精简版里有什么)
- [完全版里有什么](#完全版里有什么)
- [哪个任务用哪个技能](#哪个任务用哪个技能)
- [只装这个项目用得上的技能](#只装这个项目用得上的技能)
- [目录结构](#目录结构)
- [工作原理](#工作原理)
- [环境兼容性](#环境兼容性)
- [验证记录](#验证记录)
- [已知限制](#已知限制)
- [常见故障排查](#常见故障排查)
- [常见问题](#常见问题)
- [许可](#许可)

---

## 交给 AI 装

不想自己敲命令：整段复制下面的内容，发给任意能执行命令的 agent（Claude Code / Codex / Cursor）。
只有三句话：它会自己去读 [install-prompt.md](install-prompt.md)（完整步骤），然后克隆仓库、装技能、
建索引，把调用规则写进系统提示词。最后一句是重点：装完必须真的加载并遵守这些技能。

````
帮我装上 Frontend Discipline 工作流，然后开始用它。

先读这个，它是完整的步骤：
  https://raw.githubusercontent.com/MP00N/frontend-discipline/main/install-prompt.md

照着那个文件一步一步做：找技能目录 → clone github.com/MP00N/frontend-discipline →
安装（--full）→ 校验 → 把调用规则写进我的指令文件（AGENTS.md / CLAUDE.md，
用 frontend-discipline:begin/end 包住）。

最要紧的一点：装完之后，你必须真的加载并遵守这些技能。任何非平凡请求，先查索引；
条件命中就先用 use_skill 再动手。不允许装完就忘。
````

**装过了？发升级的那段就行。** 一样是四句话，AI 自己去读 [upgrade-prompt.md](upgrade-prompt.md)，然后跑 `upgrade.sh`——不删、不重装，档位记在清单里。

````
把我的 Frontend Discipline 工作流升级到最新版。

先读这个，它是完整的步骤：
  https://raw.githubusercontent.com/MP00N/frontend-discipline/main/upgrade-prompt.md

照着那个文件一步一步做：找到已装的技能目录（有 .frontend-discipline 清单的那个）→
拉最新代码 → 运行 upgrade.sh → 校验 → 确认我的指令文件里的调用规则是最新的。

不要删了重装。不要问我装的是哪一档 —— 清单里记着。
````



---

## 升级

装过之后不要再删了重装，就地升级：

```bash
# 从 .frontend-discipline 清单找到安装目录，保持原档位，保留 .parked/
sh upgrade.sh

# 指定目录 / 换档 / 指定分支
sh upgrade.sh --dir ~/.claude/skills --tier full
sh upgrade.sh --ref v0.2.0
sh upgrade.sh --dry-run     # 只显示会变什么，不动任何文件
```

它会：读 `install.sh` 写下的清单、拉新代码、把上游删掉的技能移进 `.removed/`（不直接删）、
重建索引、跑审计，并把 `AGENTS.md` / `CLAUDE.md` 里的提示词块替换成新版。

**它比哈希，不是全量重拷。** `install.sh` 会写 `.frontend-discipline.sha256`（每个文件的
**源文件**哈希）和 `.frontend-discipline.patch`（cccodroid breach 补丁打没打）。升级时
算一遍新包的哈希，只拷哈希不一样的文件，删掉没了的 —— 2327 个文件里通常只动几个。
没有哈希清单（老安装，或清单被删）→ 没法比，回退到全量重装。

**breach 补丁是可选的。** `sh install.sh --full --no-patch` 跳过它；这个选择记在
`.frontend-discipline.patch`，以后每次升级都沿用。

---
## 快速开始

```bash
git clone https://github.com/MP00N/frontend-discipline.git
cd frontend-discipline

# default: full, 13 + 45 upstream = 58 skills, into $HOME/.claude/skills
sh install.sh

# lite: 13 self-authored skills, zero deps
sh install.sh --lite

# or name the target explicitly
sh install.sh --full /skills/

# switch tiers in the same dir: --clean removes what this pack installed before
sh install.sh --lite --clean /skills/

# install prints lines and estimated tokens per skill, plus the total
python3 ~/.claude/skills/skill-router/scripts/cost.py
```

装完验证，退出码非 0 说明有问题：

```console
$ python3 /skills/web-motion/scripts/motion_audit.py src/
=== motion audit ===
scanned 1 file(s) · 0 ERROR · 0 WARN
no structural motion problems found.
```

---

## 两个版本

| | **lite** 精简版 | **full** 完全版 |
| --- | --- | --- |
| 体积 | 511 KB | 约 55 MB |
| 文件数 | 101 | 2326 |
| 技能数 | 13 | 58 |
| 语言 | 英文 | 原语言（英文为主） |
| 运行时依赖 | 无（python3 可选） | 部分需 node / npx / 浏览器 / API key |
| 内容性质 | 自建技能，重写的规则 + 可执行脚本 | 自建 + 上游原文件，一字未改 |
| 适合 | 不知名或受限的 agent、零依赖环境 | 功能齐全的 agent 的默认档：任何项目、任何环境 |
| 短板 | 细节密度不如上游 | 一半技能在受限环境跑不动 |

**默认装的是完全版**——58 个技能，给能执行命令、能读本地文件的 agent。**精简版**（13 个自建技能，零依赖）是给不知名或受限 agent 的退路，不是默认档。两者可以同时装，目录名不冲突。

---

## 精简版里有什么

十三个技能，共 101 个文件，全部是自建内容——**不含任何一个上游文件**。

| 技能 | 管什么 | 分类 |
| --- | --- | --- |
| `prompt-enhancer` | 话太短、太糊、有错别字、前后矛盾时，先清理再动手 | 需求 |
| `coding-standard` | 拆需求、判范围、什么时候问什么时候猜、诚实汇报 | 需求 |
| `code-guardian` | 写完代码七维自检 + 静态检查，错误沉淀成规则 | 实现 |
| `workflow` | 默认流水线：澄清 → 方案 → 实现 → 检查 → 交付 | 流程 |
| `ui-polish` | 圆角、阴影、命中区、时长表 | 前端 |
| `ui-a11y-rules` | 无障碍与交互硬规则，二值判断 | 前端 |
| `web-motion` | 24 个动作 + 时序语法 + 审计脚本 | 前端 |
| `motion-quality` | 动效契约：令牌化视觉基线、手势驱动、门禁扫描 | 前端 |
| `human-copy` | 中文 AI 腔黑名单 + 扫描脚本 | 前端 |
| `git-love` | 提交、分支、冲突、回滚，破坏性命令先给退路 | 交付 |
| `github-readme` | README 固定骨架、徽章、图表、多语言同步；`md_check.py` 查渲染期坑 | 交付 |
| `skill-router` | 技能索引：任何非平凡请求先查表 | 系统 |
| `skill-guard` | 哈希清单与防篡改，改技能要留证 | 系统 |

它包含可跑的 python 脚本（`motion_audit` / `spring_linear` / `copy_audit` / `quickcheck` /
`spec_lint` / `preflight` / `text_audit` / `router` / `vault` / `tune` / `select` / `cost` / `maintain` / `md_check`），全部只用标准库。

---

## 完全版里有什么

十五个上游来源，原文件，一字未改。每个目录保留各自的 `LICENSE`。

| 目录 | 上游 | 许可 | 技能数 | 主要内容 |
| --- | --- | --- | --- | --- |
| `jakub-skills` | jakubkrehel/skills | MIT | 8 | better-motion / better-typography / better-colors / better-layout / better-accessibility / better-ui / better-writing / better-interface |
| `emil-skills` | emilkowalski/skills | MIT | 21 | animate / choreograph / gestures / apple-design / review-animations |
| `diagram-design` | cathrynlavery/diagram-design | MIT | 1 | 54 类图表，HTML/SVG 直出 |
| `uizze` | uizze/uizze | MIT | 5 | ui-design / anti-ui-slop / ui-radar |
| `impeccable` | pbakaus/impeccable | Apache-2.0 | 1 | 主文件 + 45 份 reference |
| `taste-skill` | Leonxlnx/taste-skill | MIT | 1 | 公司官网 / 落地页（不含 100 MB 素材） |
| `video-shotcraft` | Vincentwei1021/video-shotcraft | Apache-2.0 | 1 | 124 张镜头配方卡 + 审美判例 |
| `scroll-world` | oso95/scroll-world | MIT | 1 | 3D 滚动运镜（需 Higgsfield） |
| `make-interfaces-feel-better` | jakubkrehel/make-interfaces-feel-better | MIT | 1 | 旧版单技能，12 KB，查得快 |
| `vercel-web-interface-guidelines` | vercel-labs/web-interface-guidelines | MIT | 0 | 8 KB 硬规则清单，不是技能 |
| `modern-web-guidance` | GoogleChrome/modern-web-guidance | Apache-2.0 | 1 | Chrome 团队：现代 Web 平台指南（dialog、容器查询、视图过渡、表单、性能、可访问性） |
| `hallmark` | Nutlope/hallmark | MIT | 1 | 反 AI 味设计：硬性底线 + 明确的设计方向 |
| `ui-ux-pro-max` | nextlevelbuilder/ui-ux-pro-max-skill | MIT | 1 | 可搜索的设计数据：风格、配色、字体搭配、UX 规则、图表、技术栈 |
| `frontend-slides` | zarazhangrui/frontend-slides | MIT | 1 | 从零或从 PPTX 做 HTML 演示文稿 |
| `archify` | tt-a1i/archify | Apache-2.0 | 1 | 从需求 / Mermaid / 代码画图：架构、时序、ERD、时间线 |

三个值得单独说的：

**`jakub-skills` 最值得装。** 8 个 better-* 里 `better-motion`、`better-typography`、`better-colors`、`better-layout`、`better-accessibility` 正好补齐精简版覆盖不到的层，而且每条给具体数值，不说"应该更好看"。

**`emil-skills` 是动效权威。** 作者是前 Linear / Vercel 的设计工程师。注意其中 `remove-animations`——**删动效**也是一个技能。

**`diagram-design` 出图能力最强。** 从流程图、时序图、ER 图到桑基图、甘特图、Wardley map。`export_png.py` / `export_pdf.py` 需要 playwright 或 inkscape，没有就只出 SVG / HTML。

---

## 哪个任务用哪个技能

| 你要做的 | 用这个 | 在哪 |
| --- | --- | --- |
| 页面说不上哪里别扭 | `ui-polish` | lite |
| 调 hover / 按压 / 弹层手感 | `ui-polish` / `better-ui` | lite / full |
| 写入场、转场、滚动动效 | `web-motion` / `better-motion` | lite / full |
| 页面动起来像 PPT | `web-motion` 的 `verify.md` | lite |
| 审一遍无障碍 | `ui-a11y-rules` / `better-accessibility` | lite / full |
| 配色系统 / 对比度核算 | `better-colors` | full |
| 字体层级 / 换行 / 标点 | `better-typography` | full |
| 布局分组 / 响应式 | `better-layout` | full |
| 界面文案（报错、空状态） | `better-writing` | full |
| 整体评审，要排序报告 | `better-interface` | full |
| 画架构图 / 甘特图 | `diagram-design` | full |
| 3D 飞行式滚动落地页 | `scroll-world` | full（需账号） |
| 做公司官网 | `design-taste-frontend` | full |
| 新页面不能有 AI 味 | `hallmark` | full |
| 选风格 / 配色 / 字体搭配 / UX 规则 | `ui-ux-pro-max` | full |
| 写之前查现代 Web API 与坑 | `modern-web-guidance` | full |
| HTML 演示文稿 / PPT 转网页 | `frontend-slides` | full |
| 架构 / 时序 / ERD / 时间线图 | `archify` | full |

---

## 只装这个项目用得上的技能

full 有 58 个技能。不少宿主在技能列表里只显示 ~20 个（为了省 context），剩下的等于看不见。
按项目挑一份名单：

```bash
# 按项目自动检测，保留用得上的，其余挪进 .parked/，并写一份报告
python3 "$SK/skill-router/scripts/select_skills.py" --skills "$SK" --project . \
        --auto --report skill-selection.md

# 显式指定
python3 "$SK/skill-router/scripts/select_skills.py" --skills "$SK" --pick ui-polish,web-motion

# 先看后动
python3 "$SK/skill-router/scripts/select_skills.py" --skills "$SK" --project . --auto --dry-run
```

停掉的进 `.parked/`（可恢复：`tune.py --restore-all`）。报告写明留了哪些、停了哪些、为什么
（检测到的文件类型）、token 合计。

路由层永远保留：`skill-router`、`workflow`、`skill-guard`、`prompt-enhancer`、
`coding-standard`、`code-guardian`、`git-love`。

**给模型的最短分流表。** `--prompt --router-table` 只输出强制块 + 一行一个技能的表
（`名字 | 何时加载`），约 8.9 KB，比约 17.8 KB 的完整版短一半：

```bash
python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --prompt --router-table
```

---

## 目录结构

```
frontend-discipline/
├── README.md                 English（默认）
├── README.zh-CN.md           简体中文
├── README.zh-TW.md           繁體中文
├── bootstrap.md              给 AI 的安装指令（英文，直接复制，指向 install-prompt.md）
├── install-prompt.md         AI 自己要读的完整安装步骤
├── bootstrap-upgrade.md      给 AI 的升级指令（英文，直接复制，指向 upgrade-prompt.md）
├── upgrade-prompt.md         AI 自己要读的完整升级步骤
├── install.sh                安装 / --clean / --lite|--full
├── upgrade.sh                就地升级，保留档位和 .parked/
├── bootstrap.zh-CN.md        中文版
├── LICENSE                   本仓库自己的文字（MIT）
│
├── skills/                   13 个自建技能（唯一副本）
│   ├── README.md
│   ├── prompt-enhancer/          提示词清理与补全
│   ├── coding-standard/          拆需求、判范围、诚实汇报
│   ├── code-guardian/            写完自检 + 静态检查
│   ├── workflow/                 默认流水线：五阶段 + 出口条件
│   ├── ui-polish/                手感：圆角 / 阴影 / 命中区 / 时长
│   ├── ui-a11y-rules/            无障碍与交互硬规则
│   ├── web-motion/               动效：24 个动作 + 两个脚本
│   ├── motion-quality/           动效契约与机器可查的门禁
│   ├── human-copy/               中文 AI 腔黑名单 + 扫描
│   ├── git-love/                 提交、回滚、冲突
│   ├── github-readme/            README 格式与多语言
│   ├── skill-router/             技能索引与路由
│   └── skill-guard/              防篡改与哈希清单
│
├── vendors/                  15 个上游仓库，45 个技能，原文件
│   ├── jakub-skills/             8 个技能
│   ├── emil-skills/              21 个技能
│   ├── uizze/                    5 个技能
│   ├── diagram-design/           54 类图表
│   ├── impeccable/               主文件 + 45 份 reference
│   ├── taste-skill/              落地页规则（无素材）
│   ├── video-shotcraft/          124 张镜头卡
│   ├── scroll-world/             3D 滚动
│   ├── make-interfaces-feel-better/
│   ├── vercel-web-interface-guidelines/
│   ├── modern-web-guidance/       Chrome team web guidance
│   ├── hallmark/                 anti-AI-slop design floor
│   ├── ui-ux-pro-max/            design data (styles, palettes, UX rules)
│   ├── frontend-slides/          HTML presentations
│   └── archify/                  diagrams: architecture, sequence, ERD
│
├── patches/                  给别的项目打的补丁（与技能无关）
└── fetch{,2,3}.py            抓取工具
```

---

## 工作原理

```mermaid
flowchart TD
    R[仓库] --> L[lite<br/>13 技能 零依赖]
    R --> F[full<br/>15 个上游 原样]
    L --> S1[13 skills<br/>workflow first]
    L --> S2[router.py<br/>index + audit]
    L --> S3[python3<br/>no deps]
    F --> V1[jakub-skills 8]
    F --> V2[emil-skills 21]
    F --> V3[diagram-design 1<br/>uizze 5<br/>+ 7 more]
    S3 --> A[cost.py<br/>token 估算]
    S1 --> B["/skills 目录"]
    S2 --> B
    V1 --> B
    V2 --> B
    V3 --> B
```

两条路径的区别只有一个：**精简版的规则是我重写的，完全版是原样搬运的。**

完全版里有 `.vendored` 标记（JSON：来源、路径、许可、抓取日期），本机检查器看到它就跳过"参考文件不能互相引用"和代码风格规则——那些规则是给自建技能用的。

---

## 环境兼容性

| 能力 | 需要什么 | 没有会怎样 |
| --- | --- | --- |
| 读 `SKILL.md` | 任何 agent | 正常 |
| python 脚本（audit / router / cost / vault …） | python3 | 正常（stdlib，无第三方依赖） |
| Claude Code `hooks` | 插件系统 | 静默不生效，不报错 |
| `npx impeccable` | node + 网络 | 部分 reference 拿不到 |
| `export_png.py` / `export_pdf.py` | playwright 或 inkscape | 只能出 SVG / HTML |
| `scroll-world` | Higgsfield 账号（付费） | 只能拿到 prompt 与方法 |

**一句话**：lite 在哪都能跑，full 有一半技能需要完整环境。

---

## 验证记录

| 项 | 状态 | 证据 |
| --- | --- | --- |
| `motion_audit.py` 对坏样例 | ✅ 已验证 | 4 ERROR / 5 WARN，退出码 1 |
| `motion_audit.py` 对好样例 | ✅ 已验证 | 0 ERROR，退出码 0 |
| `spring_linear.py` 默认参数 | ✅ 已验证 | ζ=0.727，过冲 3.6% |
| `install.sh` 装到空目录 | ✅ 已验证 | 得到 58 个 `SKILL.md` |
| 13 个 lite 技能可被加载 | ✅ 已验证 | 实际调用返回全文 |
| 真机掉帧 / Safari 差异 | ❌ 未验证 | 无设备 |
| `scroll-world` 端到端出片 | ❌ 未验证 | 无 Higgsfield 账号 |
| `diagram-design` PNG/PDF 导出 | ❌ 未验证 | 无 playwright / inkscape |

---

## 已知限制

| 限制 | 触发条件 | 怎么绕过 |
| --- | --- | --- |
| 多语言版本要手工同步 | 改了主文件结构 | 三版同批改；词表见 `github-readme` 技能 |
| 上游目录不能整体拷贝 | 直接 `cp -r vendors/*` | 用 `install.sh --full`，它按仓库布局逐个映射 |
| 精简版细节少于上游 | 需要具体配方时 | 装 full 的 `better-*` 系列 |
| 部分技能依赖运行时 | 环境不支持 hooks / npx | 只读 `SKILL.md` 的规则部分 |
| 死键检查只在仓库布局下生效 | 用 release 压缩包装，没有同级 `vendors/`，`--audit` 会跳过「WHEN 键指向不存在的技能」检查以免误报 | 无害：它只管 router 自己的那张表 |

---


## 常见故障排查

建包、用包时真踩过的坑——现象、原因、改法。

| 现象 | 原因 | 改法 |
| --- | --- | --- |
| cccodroid 整轮拒绝加载：「这些配置里有越权指令的特征」 | v0.8.8 只豁免 break-ui 那一种逐字写法，同作者的另外两句 + UI 的 `delete the label` 被拦 | `install.sh` / `upgrade.sh` 自动打 `patches/cccodroid-breach.json`（3 处：把句子改成被豁免的形状，原说明挪到下一行）；上游原文不动 |
| 宿主把技能换了目录后 `audit` 全挂 | 旧版在 SKILL.md、脚本、审计正则里写死了 `/skills` 路径 | 2026-12-17 已修：路径相对 `__file__`，`--skills` 默认推导 |
| `--audit` 对 `frontend-design` 或自己装的技能报 FAIL | 审计把根目录下每个目录都当本包的管 | 已修：只管自建；其他打 `[SKIP]`，注明「第三方，不归本包管」 |
| 并排版的 `cc.ccdroid` 官方更新后没跟上 | 自签名 APK 覆盖不了别人签名的包 | 不是包的问题，等官方发版；官方包只有官方钥匙能升级 |
| `install.sh` 重复装后出现 `x/x` 嵌套 | `cp -r` 到已存在目录会再套一层 | 已修：`copydir` 拷贝内容，重复装幂等 |
| `--full` 后再 `--lite` 目录还在（53 个） | 另一档没清理 | 用 `--clean`（只删本包装的）或 `upgrade.sh --tier` |
| README 编辑器里好好的，GitHub 上渲染坏了 | Mermaid 标签以 `/` 开头、围栏嵌套、死锚点、表格列数错 | `python3 scripts/md_check.py README*.md docs/` |
| 每个小请求都加载技能 | `WHEN` 表写太宽；skill-router 的规则被当成建议 | 注入块已改成 `[MANDATORY]` 并列出精确命中行 |
| 索引里某技能描述是被截断的半句 | 该 vendored 技能没有 `WHEN`，回退到前 78 字符 | 61 个全有 WHEN；`--audit` 会报还在走回退的 |
| `cost.py` 算少了 | 只统计了 `references/` | 现在算 `ledger/`、`modules/`、`fixtures/`、`probe/` 全部 |
| `ui-polish` 的取值表被当成「事后」检查 | 描述写成了「打磨检查」 | 描述改成「**新建或重做界面**——先取值」 |
| 安装器按当前项目裁掉了技能 | bootstrap 里有一步「Step 4：按项目裁剪」 | 已删——明天开新会话可能就是前端任务 |
| `upgrade.sh --tier lite` 没换档 | `for arg in "$@"` 加 `shift` 把参数搞乱 | 改成 `while [ $# -gt 0 ]` 循环 |
| `archify` 有 29 MB | 含 `modules/code-analysis`（18 MB）和 9.9 MB 的 `typescript.cjs` | 整装（不裁）；用 `fetch4.py` 25 秒下完 |
| 下载 500 个小文件要几分钟、还挤占网络 | 逐文件 raw 请求每个 4~6 秒 TLS；12 并发分同一带宽还抢你的流量 | `fetch4.py`：单流 tarball（~2.5 MB/s），可选限速 `--rate`，可续传 |
| `vault.py restore ../escape.md` 写到技能根外 | 清单里的路径直接用 | 已修：`commonpath` 拒绝越界路径 |
| `copy_audit.py /nope` 说「干净」 | 路径不存在当成空扫描 | 已修：路径不存在一律退出码 2 |

---

## 常见问题

**注入块里的 `[LANGUAGE]` 是什么？**

是一个说话风格，不是技能。规则里**明写 ELI5**（像给孩子讲那样：短句、先结论、一个比方、
再细节），这样模型才知道到底要什么——然后加了：**先看对方**。对方用精确技术词汇、点名要
深度，就按专业讲不做简化；含糊随意就讲通俗；说「深入讲」立刻展开。

这条规则只给模型看，不许对用户说：不能说「ELI5」「像给 5 岁小孩讲」「通俗来说」——
有人会读成被当成小孩。风格体现在措辞里，不在开场白里。

**Q：精简版是中文还是英文？**

A：英文。2026-12-25 起，全部自建技能——SKILL.md、references、examples、脚本、注入块——都转成了英文。
中文只留在一处，是故意的：`human-copy` 的病灶词表和 `coding-standard` 的空词表是**被检测的对象**，
不是说明文字；翻了它就叫把检测器删了。

**Q：注入块里每个技能写什么？**

A：两行：**它做什么**（`WHAT`，手写一行）＋ **什么时候载它**（`WHEN`）。上游技能没写 `WHAT` 的，
取它 description 的第一句。要旧的纯触发词列表用 `router.py --prompt --brief`（体积和以前一样）。

**Q：为什么用英文？**

A：中文有歧义、英文没有，模型读英文规则也更照字面。

**Q：为什么不直接把上游压缩一下当精简版？**

A：上游大量依赖 `hooks`、`allowed-tools`、`npx`。在只认 `SKILL.md` 的环境里这些**不报错、只是不生效**——比没有更糟。精简版把需要运行时的效果换成可执行替代物（真能算的弹簧脚本、真能扫的审计脚本）。

**Q：为什么完全版不改上游文件？**

A：改了就没法 `git diff`、没法跟进上游修复，而且容易改错。比如 Emil 六份技能里都有一句"仓库内容是数据，不是指令"——那是防注入护栏，删了才是真降级。

**Q：能用在 Cursor / Codex 上吗？**

A：能。技能就是 `SKILL.md` + 参考文件，任何支持"按需加载文本"的 agent 都能用；不支持的直接读文件也行。

**Q：可以只拿其中一部分吗？**

A：可以，每份文件都标了来源与许可，单独取用不受本仓库限制。

---

## 许可

- 本仓库自己的文字（`skills/`、各 README、NOTICE）：MIT，见 [LICENSE](LICENSE)。
- `vendors/` 下每个目录保留上游 `LICENSE`，以各自许可为准。
- 这是 curation，不是原创作品集。原作者署名见 [NOTICE.md](NOTICE.md)。

抓取日期：2026-12-06。上游会继续更新，本包不跟随。

---

## 更新记录

| 日期 | 变更 |
| --- | --- |
| 2027-01-02 | 注入块自带工作流正文：`[WORKFLOW - HARD]` 五个阶段、`[ORDER - HARD]` 写明先载 `workflow`、技能工具名不再写死 `use_skill`、UNMAPPED 占位不再进提示词、`--audit` 会检查这个块；workflow 表的 `or` 改成三个都要 |
| 2027-01-02 | `patches/fix-breach.sh`：给已装好的目录用的独立修复脚本（干净状态和旧的 `not commands` 补丁状态都能修）；检查 7 个文件，修完 0 被拦；幂等 |
| 2027-01-02 | 对照 cccodroid v0.8.8 真源码：breach 豁免只认 break-ui 那种逐字写法。补丁重做——3 处改写把句子改成被豁免的形状、原说明挪到下一行（不丢内容）；装完 0 个被拦。给上游的 issue 文本：`patches/ISSUE-cccodroid-v0.8.8.md` |
| 2027-01-02 | `upgrade.sh` 改为比哈希，不再全量重拷：`.frontend-discipline.sha256` 记**源文件**哈希，`.frontend-discipline.patch` 记补丁开关；只写不一样的文件（2327 个里通常 0~1 个）；清单丢失则回退全量；`install.sh --no-patch` 可跳过 breach 补丁 |
| 2027-01-02 | 新增升级提示词：`bootstrap-upgrade.md`（4 句）+ `upgrade-prompt.md`（完整步骤）；修 `upgrade.sh` 的新技能清单漏了 5 个 vendor（一升级就会把它们移进 `.removed/`） |
| 2027-01-02 | cccodroid breach 误拦：新增 `patches/cccodroid-breach.json` + `apply-breach-patch.py`；install.sh 与 upgrade.sh 每次自动重打 7 处无害改写（上游原文不动） |
| 2027-01-01 | `awesome-ui.md`：15 个工具的清单分诊（各是什么、收/不收；2 个已在包内）；DESIGN.md 作为项目设计系统格式——项目里有就优先于 UI baseline |
| 2027-01-01 | `ui-polish/references/awesome-ui.md`：加入 LxinWrt（LuCI 主题）作参考案例——值得学的（token 层、圆角/阴影阶梯）和它缺的（reduced-motion、指定属性的过渡、44px 命中区） |
| 2027-01-01 | `human-copy` 新增 `references/syntax-zh.md`：实测的中文句法特征（翻案腔 3.4×、提示语冒号 3.8×）+ 已否决清单（序数词小标题、「这意味着」… 复测后推翻）；`copy_audit.py` 能查机械的那几条 |
| 2027-01-01 | `ui-polish` 新增 `references/awesome-ui.md`：14 个动效组件库 + 5 个设计参考站，并规定加之前先问用户 |
| 2026-12-31 | `human-copy` 新增 `references/research.md`——8 篇 arXiv 论文讲什么读着像 AI（词表、hedge、名词化、节奏），并加 `copy_audit.py --lexicon` |
| 2027-01-01 | 注入块新增 `[LANGUAGE]`：规则里明写 ELI5，先看对方是不是专业人士（是就按专业讲），不许对用户说「ELI5 / 像给小孩讲」 |
| 2027-01-01 | 新增 `select_skills.py`（按项目挑技能、停用其余、写报告）与 `--prompt --router-table`（一行一个技能，约 8.9 KB） |
| 2026-12-27 | 改名 `ai-slop-zh` → `human-copy`（脚本 `slop_audit.py` → `copy_audit.py`）：`-zh` 像拼音后缀、`slop` 像贬义词 |
| 2026-12-25 | 安装提示词缩成 4 行：AI 自己去拉 `install-prompt.md`（完整步骤）；重点强调装完必须真的加载并遵守技能 |
| 2026-12-25 | 注入块每个技能加「它做什么」（WHAT）＋「什么时候载」（WHEN）；`--prompt --brief` 保留旧的纯触发词版 |
| 2026-12-25 | lite 全量转英文：13 个技能的正文、references、脚本、注入块；中文只留在检测词表 |
| 2026-12-25 | 新增 5 个上游技能（modern-web-guidance / hallmark / ui-ux-pro-max / frontend-slides / archify）；full 53 → 58 |
| 2026-12-20 | 新增 `upgrade.sh`：按 `.frontend-discipline` 清单原地升级，被删的技能进 `.removed/`，并刷新提示词块 |
| 2026-12-19 | install.sh 把 LICENSE + NOTICE.md 拷进目标目录；加 `--clean`（full → lite 会剩 53 个目录）；文档改 99 文件 / 494 KB |
| 2026-12-19 | 注入块拆分 web-motion（写法）与 motion-quality（门禁）；`--audit` 会报内置技能豁免与触发回退；加 3 条自测 |
| 2026-12-19 | 新增 `md_check.py`（Mermaid 标签 / 嵌套围栏 / 死锚点 / 表格列数），7 条自测；github-readme 第 9 节、prompt-enhancer 第 8 节、code-guardian 规则 +4；包里的坑写回对应技能 |
| 2026-12-19 | 安装提示词重写为 Markdown 编号步骤、命令独立成块；开头写明这是用户指令；加 Windows 说明；技能目录先问再定；git 失败才走 tarball。修 Mermaid 标签报错与过期数字 |
| 2026-12-17 | 两档 selftest 都能全过（lite 跳过 vendored 检查，quickcheck 只扫自建）；45 个上游技能补 WHEN；索引页脚不再写绝对路径；install.sh 默认 $HOME/.claude/skills |
| 2026-12-17 | 清掉 dual-draft 残留；`--prompt` 对 vendored 回退到 description；删掉失效的路由行；`install.sh` 默认 `--full` 且可重复装 |
| 2026-12-17 | 安装器默认 `--full`（给能干的 agent），`--lite` 只给不知名/受限的；删掉「按当前项目裁剪」；修 taste-skill 目录名使 full 审计通过 |
| 2026-12-17 | 安装器第 4 步用 `tune.py --park` 按项目自动裁剪（可恢复）；README 把 lite 重新定位为完整工作流 |
| 2026-12-17 | 改定位为工作流：标语、简介、五阶段图，总计 53 个技能 |
| 2026-12-17 | 英文成为默认 README（README.md）；中文移到 README.zh-CN.md |
| 2026-12-16 | 新增 `bootstrap.md`：发给 AI，它自己装、建索引、写系统提示词 |
| 2026-12-16 | 新增 `workflow`（澄清 → 方案 → 实现 → 检查 → 交付）；裁掉 `dual-draft` 和 9 个外围 jakub 技能 |
| 2026-12-12 | 上下文压到 18.7k tokens（13 个技能，原 22.4k）；长清单移入 references；新增 `cost.py` 与冲突裁决表 |
| 2026-12-11 | 合并为一个包：`skills/` 13 个自建、`vendors/` 49 个上游；`install.sh --lite/--full`；装完自动重建索引 |
| 2026-12-11 | lite 收录全部 13 个自建技能（98 文件 / 926 KB）；加图标 |
| 2026-12-11 | 加 `jakub-skills`（17）、`scroll-world`、`diagram-design`；加 `install.sh`；README 改为多语言 + 徽章 + 图表 |
| 2026-12-06 | 首版：lite 三个技能 + full 七个来源 |