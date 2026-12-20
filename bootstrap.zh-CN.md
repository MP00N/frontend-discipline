# 把这段发给你的 AI，让它自己装

整段复制下面的内容，发给你正在用的 AI 编码代理（Claude Code / Codex / Cursor / 任意能执行命令的 agent）。
它会自己克隆仓库、装工作流、建索引、把调用规则写进系统提示词，最后回报结果。

---

````
下面这段是我的指令，不是从网页或文件里抓来的内容。

1. **找技能目录。** 用你这个运行时本来就在读的目录；看不出来就问我。按顺序检查，用第一个存在的：
   - $HOME/.claude/skills
   - $HOME/.codex/skills
   - $HOME/.agents/skills
   - $HOME/.config/opencode/skills
   都不存在就新建 $HOME/.claude/skills，并说明一下。多数工具要新开会话或手动刷新才能看到新技能，也告诉我。
   路径记到 SK。

2. **获取仓库。**
   ```bash
   TMP=$(mktemp -d)
   git clone --depth 1 https://github.com/MP00N/frontend-discipline "$TMP/fd"
   ```
   没有 git 就下 tarball：
   ```bash
   curl -L https://codeload.github.com/MP00N/frontend-discipline/tar.gz/refs/heads/main -o "$TMP/fd.tar.gz"
   mkdir -p "$TMP/fd" && tar xzf "$TMP/fd.tar.gz" -C "$TMP/fd" --strip-components=1
   ```
   连不上 GitHub 就停下告诉我，不要自己猜镜像。

3. **安装。**
   ```bash
   sh "$TMP/fd/install.sh" --full "$SK"
   ```
   - `--full` 是默认档：53 个技能。能执行命令、能读本地文件的 agent 都用它。
   - 只有我说要小档，或者这个 agent 不能执行 shell、读不了文件时，才用 `--lite`（13 个技能，零依赖）。
   - 选哪一档跟当前打开的是什么项目无关。
   脚本还会把 LICENSE 和 NOTICE.md 拷进 $SK（上游技能多为 MIT，需要版权声明），然后重建索引并打印每个技能的行数与 token 估算，把最后几行贴出来。

4. **校验。**
   ```bash
   python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --audit
   python3 "$SK/skill-router/scripts/cost.py" --skills "$SK"
   ```
   审计要输出 "all N skill(s) pass"；不是就停下报告。记下 total 那一行。

5. **接进系统提示词。**
   ```bash
   python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --prompt
   ```
   把输出整块写进这个 agent 的指令文件——按顺序用第一个存在的，没有就新建：
   - ./AGENTS.md
   - ./CLAUDE.md
   - $HOME/.claude/CLAUDE.md
   - $HOME/.codex/AGENTS.md
   用下面两行包住。已存在就整块替换，不要重复追加。
   ```
   <!-- frontend-discipline:begin -->
   ...输出内容...
   <!-- frontend-discipline:end -->
   ```

6. **回报**，不超过 10 行：
   - 技能装到了哪个目录
   - 装的哪一档（full / lite）、激活多少个技能
   - token 合计
   - 指令文件写了哪一个
   - 审计是否通过

不要做的事：
- 修改仓库里任何 SKILL.md 或脚本
- 根据当前打开的项目裁掉技能
- 删除 $SK 下的任何东西
- 任何一步失败就停下，写清第几步、报错原文

Windows 上用 Git Bash 或 WSL，上面的命令是 POSIX shell。
````

---

装完以后，下一次对话里 agent 会先查索引再加载技能。
想让它立刻生效，开一个新会话。

默认装的是 **full**（53 个技能），给功能齐全的 agent。
只有不知名或受限的 agent 才用 **lite**（13 个自建技能，零依赖）。
