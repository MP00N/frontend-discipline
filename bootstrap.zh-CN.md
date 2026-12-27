# 把这段发给你的 AI，让它自己装

整段复制下面的内容，发给你正在用的 AI 编码代理（Claude Code / Codex / Cursor / 任意能执行命令的 agent）。
它故意写得很短：完整步骤由 AI 自己去取。

---

```
帮我装上 Frontend Discipline 工作流，然后开始用它。

先读这个，它是完整的步骤：
  https://raw.githubusercontent.com/MP00N/frontend-discipline/main/install-prompt.md

照着那个文件一步一步做：找技能目录 → clone github.com/MP00N/frontend-discipline →
安装（--full）→ 校验 → 把调用规则写进我的指令文件（AGENTS.md / CLAUDE.md，
用 frontend-discipline:begin/end 包住）。

最要紧的一点：装完之后，你必须真的加载并遵守这些技能。任何非平凡请求，先查索引；
条件命中就先用 use_skill 再动手。不允许装完就忘。
```

---

装完以后，下一次对话里 agent 会先查索引再加载技能。
想让它立刻生效，开一个新会话。

默认装的是 **full**（58 个技能）。只有不知名或受限的 agent 才用 **lite**（13 个自建技能，
零依赖）——那是完整步骤里的 `--lite` 参数。
