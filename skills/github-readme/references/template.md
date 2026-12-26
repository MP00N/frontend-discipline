# README template (copyable)

Replace `OWNER/REPO`, the project name and the one-line position.

````markdown
# Project name

![license](https://img.shields.io/badge/license-MIT-blue)
![release](https://img.shields.io/badge/release-v0.1.0-green)
![lang](https://img.shields.io/badge/lang-zh%20%7C%20en-informational)

One-line position: for whom, which problem it solves, what it does not solve.

English | 简体中文（README.zh-CN.md）

![screenshot](docs/screenshot.png)

---

## Contents

- [What this is](#what-this-is)
- [Quick start](#quick-start)
- [Core content](#core-content)
- [How it works](#how-it-works)
- [Verification](#verification)
- [Known limitations](#known-limitations)
- [FAQ](#faq)
- [License](#license)

## What this is

Three to five lines. The first sentence is the conclusion: this is a ____, for ____, that
solves ____.

State what it does not solve too, so the reader is not misled.

## Quick start

```bash
git clone https://github.com/OWNER/REPO.git
cd REPO
make install      # expected: installed to ~/.local/bin
```

Smallest runnable example:

```bash
REPO --demo
# expected: prints hello
```

## Core content

| Module | Does | Does not |
| --- | --- | --- |
| A | one line | one line |
| B | one line | one line |

## How it works

```mermaid
flowchart LR
    U[caller] --> G{entry}
    G -->|hit| X[handle]
    G -->|miss| Y[refuse and explain]
```

One paragraph explaining the edge in this diagram that is easiest to misread.

## Verification

| Item | Status | Evidence |
| --- | --- | --- |
| build | ✅ verified | command + artifact size |
| real device | ❌ unverified | reason |
| extremes | ⚠️ partial | how far it was tested |

## Known limitations

| Limitation | Condition | Workaround |
| --- | --- | --- |
| the specific limit | when it triggers | what to do, or why it is accepted |

## FAQ

**Q: why not use X?**
A: one-line reason + the cost.

**Q: does it work on Y?**
A: yes / no, and the condition.

## License

MIT. Third-party attribution in NOTICE.
````
