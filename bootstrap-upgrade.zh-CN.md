# 把这段发给你的 AI，让它自己升级

整段复制下面的内容，发给你那个已经装了 Frontend Discipline 的 AI 编码代理
（Claude Code / Codex / Cursor / 任意能执行命令的 agent）。
它故意写得很短：完整步骤由 AI 自己去取。

---

```
把我的 Frontend Discipline 工作流升级到最新版。

先读这个，它是完整的步骤：
  https://raw.githubusercontent.com/MP00N/frontend-discipline/main/upgrade-prompt.md

照着那个文件一步一步做：找到已装的技能目录（有 .frontend-discipline 清单的那个）→
拉最新代码 → 运行 upgrade.sh → 校验 → 确认我的指令文件里的调用规则是最新的。

不要删了重装。不要问我装的是哪一档 —— 清单里记着。
```

---

升级完，指令文件里的调用规则块会自动刷新（upgrade.sh 会替换
frontend-discipline:begin / end 之间的那段）。
开一个新会话，新版本才生效。
