# 把这段发给你的 AI，让它自己装

整段复制下面的内容，发给你正在用的 AI 编码代理（Claude Code / Codex / Cursor / 任意能执行命令的 agent）。
它会自己克隆仓库、装技能、建索引、把调用规则写进系统提示词，最后回报结果。

---

```
任务：安装 Frontend Discipline 工作流，并接进当前 agent。按顺序执行，不要中途提问。

仓库：https://github.com/MP00N/frontend-discipline

第 1 步 · 找技能目录
按顺序检查，用第一个存在的目录；都不存在就新建 $HOME/.claude/skills。
  $HOME/.claude/skills
  $HOME/.codex/skills
  $HOME/.agents/skills
  $HOME/.config/opencode/skills
结果记到变量 SK。

第 2 步 · 获取仓库
TMP=$(mktemp -d)
有 git 时：git clone --depth 1 https://github.com/MP00N/frontend-discipline "$TMP/fd"
  失败重试 3 次；git 不可用或仍失败，就下载
  https://codeload.github.com/MP00N/frontend-discipline/tar.gz/refs/heads/main
  解压到 "$TMP/fd"。

第 3 步 · 安装
运行：sh "$TMP/fd/install.sh" --lite "$SK"
（只有用户明确说"要完整版"才用 --full 代替 --lite）
脚本会自动重建技能索引并打印每个技能的行数与 token 估算，把最后几行贴出来。

第 4 步 · 校验
  python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --audit
需要输出 "all N skill(s) pass"；不是就停下报告。
  python3 "$SK/skill-router/scripts/cost.py" --skills "$SK"
记下 total 那一行。

第 5 步 · 接进系统提示词
运行：python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --prompt
把输出整块写进当前 agent 的指令文件。按顺序找第一个存在的，没有就新建：
  ./AGENTS.md
  ./CLAUDE.md
  $HOME/.claude/CLAUDE.md
  $HOME/.codex/AGENTS.md
用这两行包住，已存在就把旧块整块替换，不要重复追加：
  <!-- frontend-discipline:begin -->
  ...输出内容...
  <!-- frontend-discipline:end -->

第 6 步 · 回报（不超过 10 行）
  - 技能装到了哪个目录
  - 装了多少个技能
  - token 合计
  - 指令文件写了哪一个
  - 审计是否通过

不要做的事：
  - 不要修改仓库里任何 SKILL.md 或脚本。
  - 不要装 --full，除非用户明确要求。
  - 任何一步失败就停下，写清第几步、报错原文，不要自己改方案。
```

---

装完以后，下一次对话里 agent 会先查索引再加载技能。
想让它立刻生效，开一个新会话。

装的是 **lite**（13 个自建技能）。想要全量（加上 40 个上游技能）把命令里的 `--lite` 改成 `--full`。
