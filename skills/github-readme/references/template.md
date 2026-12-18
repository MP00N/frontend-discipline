# README 模板（可复制）

把 `OWNER/REPO`、`项目名`、`一句话定位` 换掉即可。

````markdown
# 项目名

![license](https://img.shields.io/badge/license-MIT-blue)
![release](https://img.shields.io/badge/release-v0.1.0-green)
![lang](https://img.shields.io/badge/lang-zh%20%7C%20en-informational)

一句话定位：给谁，解决什么问题，不解决什么。

English | 简体中文（README.zh-CN.md）

![截图](docs/screenshot.png)

---

## 目录

- [这是什么](#这是什么)
- [快速开始](#快速开始)
- [核心内容](#核心内容)
- [工作原理](#工作原理)
- [验证记录](#验证记录)
- [已知限制](#已知限制)
- [常见问题](#常见问题)
- [许可](#许可)

## 这是什么

三到五行。第一句是结论：这是一个 ____，给 ____ 用，解决 ____。

不解决的事也写一句，避免读者误解。

## 快速开始

```bash
git clone https://github.com/OWNER/REPO.git
cd REPO
make install      # 预期输出：installed to ~/.local/bin
```

最小可运行示例：

```bash
REPO --demo
# 预期：打印 hello
```

## 核心内容

| 模块 | 做什么 | 不做什么 |
| --- | --- | --- |
| A | 一句话 | 一句话 |
| B | 一句话 | 一句话 |

## 工作原理

```mermaid
flowchart LR
    U[调用方] --> G{入口}
    G -->|命中| X[处理]
    G -->|未命中| Y[拒绝并说明]
```

一段话解释这张图里最容易误解的那条边。

## 验证记录

| 项 | 状态 | 证据 |
| --- | --- | --- |
| 构建 | ✅ 已验证 | 命令 + 产物大小 |
| 真机 | ❌ 未验证 | 原因 |
| 极端情况 | ⚠️ 部分 | 测到哪一步 |

## 已知限制

| 限制 | 条件 | 替代方案 |
| --- | --- | --- |
| 具体限制 | 在什么情况下触发 | 怎么办，或为什么接受 |

## 常见问题

**Q：为什么不用 X？**
A：一句话理由 + 代价。

**Q：能在 Y 上用吗？**
A：能 / 不能，条件是什么。

## 许可

MIT。第三方署名见 NOTICE。
````