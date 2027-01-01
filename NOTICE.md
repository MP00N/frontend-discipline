# 归属与许可（NOTICE）

## 目录与归属

| 目录 | 归属 | 许可 |
| --- | --- | --- |
| `skills/` | 本仓库作者自建（13 个技能） | MIT，见根目录 LICENSE |
| `vendors/` | 下列 10 个上游项目 | 各自 LICENSE，见每个目录 |

`vendors/` 下的文件均为上游原文件，版权归原作者。本仓库只做筛选与搬运，
未修改其内容（个别目录仅做了裁剪：只取技能本体，去掉站点、素材与渲染产物）。

抓取日期：2026-12-06。

| 目录 | 作者 / 仓库 | 许可 | 收录范围 | 未收录 |
| --- | --- | --- | --- | --- |
| `vercel-web-interface-guidelines` | Vercel Labs · github.com/vercel-labs/web-interface-guidelines | MIT | 全部（4 个文件） | — |
| `make-interfaces-feel-better` | Jakub Krehel · github.com/jakubkrehel/make-interfaces-feel-better | MIT | 全部（9 个文件） | — |
| `emil-skills` | Emil Kowalski · github.com/emilkowalski/skills | MIT | `skills/` 下 21 个技能 + README | — |
| `impeccable` | Paul Bakaus · github.com/pbakaus/impeccable | Apache-2.0 | `.agent/skills/impeccable/`（SKILL.md + reference/ + scripts/） | 文档站、示例站、构建产物 |
| `uizze` | UIZZE · github.com/uizze/uizze | MIT | `skills/` 下 5 个技能 | `integrations/`（基准测试与录制） |
| `taste-skill` | Leonxlnx · github.com/Leonxlnx/taste-skill | MIT | `skills/taste-skill/` 的 SKILL.md / references / scripts | `assets/`（约 100 MB 照片，各自另有许可） |
| `video-shotcraft` | Vincentwei1021 · github.com/Vincentwei1021/video-shotcraft | Apache-2.0 | `references/`（124 张镜头配方卡 + 审美判例）+ SKILL.md | `demos/` `videos/` `workbench/` `jianying-export/` |
| `jakub-skills` | Jakub Krehel · github.com/jakubkrehel/skills | MIT | `skills/` 下 8 个技能（better-motion / better-typography / better-colors / better-layout / better-accessibility / better-ui / better-writing / better-interface）；另有 9 个外围技能（afk / break / variant / state-machine / upskill / build-design / explain-interface / interface-review / viewport-audit）未收录 | — |
| `scroll-world` | oso95 · github.com/oso95/scroll-world | MIT | 全部（SKILL.md + references + scrub engine） | — |
| `diagram-design` | Cathryn Lavery · github.com/cathrynlavery/diagram-design | MIT | `skills/diagram-design/`（54 类图表 + 导出脚本 + 参考） | `assets/`（示例产物，约 35 MB） |
| `modern-web-guidance` | Google Chrome · github.com/GoogleChrome/modern-web-guidance | Apache-2.0 | `skills/modern-web-guidance/`（SKILL.md + 284 篇 guides） | — |
| `hallmark` | Nutlope · github.com/Nutlope/hallmark | MIT | `skills/hallmark/`（SKILL.md + references + scripts） | `site/` `docs/` `eval/` |
| `ui-ux-pro-max` | Next Level Builder · github.com/nextlevelbuilder/ui-ux-pro-max-skill | MIT | `.claude/skills/ui-ux-pro-max/`（SKILL.md + data + scripts + references） | `cli/` `src/` `stack/` `screenshots/` |
| `frontend-slides` | Zara Zhang · github.com/zarazhangrui/frontend-slides | MIT | 全部（SKILL.md + templates + scripts） | — |
| `archify` | tt-a1i · github.com/tt-a1i/archify | Apache-2.0 | `archify/`（SKILL.md + bin + references + modules + renderers） | `docs/` `examples/` `test/` `website/` |

## 明确未收录

**`feitangyuan/onetake`（PolyForm Noncommercial 1.0.0）**
其许可只允许非商业使用，且不允许以本包形式再分发。本仓库因此只提及它的方法论
（"单镜到底、每个节拍从前一个长出来"），不包含它的任何文件。需要原文件请自行访问仓库。

**ThinkUI** 是付费 MCP 服务，不是可分发文件。

## 注意

- `uizze` 的部分内容改编自 `impeccable`（其 NOTICE 自述），两者同源，装的时候知道这一点。
- `taste-skill` 的 SKILL.md 含 Claude Code 专用 `hooks` 与 `${CLAUDE_SKILL_DIR}` 变量，
  在不支持 hooks 的运行环境里这部分不会生效。
- `impeccable` 的 SKILL.md 声明了 `allowed-tools` 与 `npx impeccable *`，需要联网与 node。
- `video-shotcraft` 是视频生产技能（Remotion），本包只收其**方法论与镜头配方**，
  不包含可运行的视频工程。

## 参考过但未收录的（引用其公开结论，不搬文件）

| 项目 | 作者 / 仓库 | 许可 | 怎么用的 |
| --- | --- | --- | --- |
| Lieflat Less AI Tone | github.com/larashero3-dotcom/lieflat-less-ai-tone | CC BY-NC 4.0 | 两轮对照实测的结论（翻案腔、提示语冒号等倍数；已否决清单）被参考，写进 `human-copy/references/syntax-zh.md`。**没有复制它的文件或脚本**，措辞与例子为本仓库重写。 |
