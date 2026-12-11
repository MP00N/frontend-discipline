# skills · 自建技能（13 个）

**13 个技能，98 个文件，926 KB。全部自建，不含任何上游文件。**

给"只能读 `SKILL.md`、没有浏览器、没有 npx"的环境用。中文为主，十个 python 脚本只用标准库。

## 装

```bash
cp -r skills/* /skills/
```

`sh install.sh --lite /skills` 等价于 `cp -r skills/* /skills/`，装完多出十三个目录。

## 为什么是这十三个

它们覆盖一次交付的完整链路，不是"前端专用包"：

```
需求不清楚  →  prompt-enhancer / coding-standard
写代码      →  code-guardian（自检）/ dual-draft（两稿对比）
做界面      →  ui-polish / ui-a11y-rules / web-motion / motion-quality / ai-slop-zh
交付        →  git-love / github-readme
技能自己    →  skill-router / skill-guard
```

| 技能 | 管什么 | 分类 |
| --- | --- | --- |
| `prompt-enhancer` | 话太短、太糊、有错别字、前后矛盾：先清理再动手 | 需求 |
| `coding-standard` | 拆需求、判范围、什么时候问什么时候猜、诚实汇报 | 需求 |
| `code-guardian` | 七维自检 + 静态检查（可变默认参数、裸 except、硬编码密钥…） | 实现 |
| `dual-draft` | 小产出、高风险时写两盲稿，逐维打分再合并 | 实现 |
| `ui-polish` | 圆角、阴影、命中区、时长表、光学对齐 | 前端 |
| `ui-a11y-rules` | 无障碍与交互硬规则，二值判断，输出 `文件:行 / 规则 / 改法` | 前端 |
| `web-motion` | 24 个动作 + 时序语法 + 两个脚本 | 前端 |
| `motion-quality` | 动效契约：令牌化基线、手势驱动数学、门禁扫描 | 前端 |
| `ai-slop-zh` | 中文 AI 腔四类病灶 + 黑名单 + 扫描 | 前端 |
| `git-love` | 提交、分支、冲突、回滚；破坏性命令先给退路 | 交付 |
| `github-readme` | README 固定骨架、徽章、图表、多语言同步 | 交付 |
| `skill-router` | 技能索引：任何非平凡请求先查表 | 系统 |
| `skill-guard` | 哈希清单与防篡改，改技能要留证 | 系统 |

`frontend-design` / `canvas-design` / `theme-factory` **不在这里**——它们是随应用分发的，体积也大（canvas-design 光字体就 5.6 MB），重复打包没有意义。

## 十个脚本

| 脚本 | 干什么 | 需要什么 |
| --- | --- | --- |
| `web-motion/motion_audit.py` | 动效静态审计，10 类结构问题 | python3 |
| `web-motion/spring_linear.py` | 弹簧参数 → CSS `linear()` | python3 |
| `ai-slop-zh/slop_audit.py` | 中文 AI 腔扫描 | python3 |
| `code-guardian/quickcheck.py` | 代码静态检查 | python3 |
| `coding-standard/spec_lint.py` | 需求里的空话词（数据/系统/模块…） | python3 |
| `coding-standard/preflight.py` | 动手前的范围检查 | python3 |
| `dual-draft/score.py` | 两稿逐维打分 | python3 |
| `prompt-enhancer/text_audit.py` | 提示词病句与错别字 | python3 |
| `skill-router/router.py` | 技能索引生成与审计 | python3 |
| `skill-guard/vault.py` | 哈希清单、封存、校验 | python3 |

全部只用标准库，不联网。

```bash
# 最常用的三条
python3 /skills/web-motion/scripts/motion_audit.py src/
python3 /skills/ai-slop-zh/scripts/slop_audit.py README.md docs/
python3 /skills/code-guardian/scripts/quickcheck.py .
```

## 已验证 / 未验证

| 项 | 状态 |
| --- | --- |
| 13 个技能能被 `use_skill` 加载 | 已验证 |
| `motion_audit` 好/坏样例各一例 | 已验证（0 ERROR / 4 ERROR） |
| `spring_linear` 默认 ζ=0.727、过冲 3.6% | 已验证 |
| `slop_audit` 13 句样例全中、干净文本 0 误报 | 已验证 |
| `skill-router --audit`：35 个技能全过 | 已验证 |
| 真机掉帧、Safari 差异 | 未验证（本环境无浏览器） |

## 边界

- 细节密度低于上游。要配方（124 张镜头卡、54 类图表、17 个 better-* ）请用 `sh install.sh --full` 装上游那 49 个。
- `skill-router` 和 `skill-guard` 的脚本里写死了 `/skills` 路径，装到别处要改。
- `motion-quality` 的前端门禁需要 node 环境，只有静态部分能在这跑。
- 十三个技能都不做美术方向决策——那是 `frontend-design` 的事。
- `ai-slop-zh` 只针对说明文、文案、对话；写小说不在射程内。