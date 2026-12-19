---
name: github-readme
description: >-
  GitHub 项目 README 的固定格式与写法：顶部徽章 + 一句话定位 + 语言切换条 + 目录 + 图表（Mermaid / 表格 /
  目录树）+ 详细文字 + 验证记录 + 许可。规定每个区块的顺序、必需要素与禁止事项，并要求多语言版本同步。
  触发场景：新建 GitHub 项目、要写或重写 README、要加徽章 / 架构图 / 语言切换、README 太空或太散、
  「把这个项目介绍写清楚」「加个多语言」。也可用于检查现有 README 是否合格。
  Trigger: write or rewrite a GitHub README, add badges, architecture diagram, language switcher,
  table of contents, multilingual variants, or audit an existing README's structure.
compatibility: 需要 python3（仅 scripts/md_check.py，标准库）。徽章走 shields.io，图表走 Mermaid。
---

# GitHub README

README 不是文档的目录，是**这个项目唯一一次自我介绍的机会**。
读者只给 30 秒：这 30 秒里他要能回答"这是什么、给谁用、怎么跑、靠不靠得住"。

这个 skill 规定一套**固定骨架**：顺序不能乱，缺一块就是残缺。

## 一、骨架（顺序不可调）

```
1  徽章行
2  标题 + 一句话定位
3  语言切换条
4  演示：截图 / 动图 / 架构图
5  目录（超过 6 个二级标题时必须）
6  这是什么（3~5 行，说清给谁解决什么问题）
7  快速开始（能直接复制的命令）
8  核心内容（表格 + 图，不用大段散文）
9  工作原理 / 架构图
10 验证记录（哪些真跑过，哪些没有）
11 已知限制
12 常见问题
13 许可与署名
```

少于 8 个区块的 README，基本等于没写。

## 二、徽章行

只放**真实可验证**的，不要凑数。

| 徽章 | Markdown |
| --- | --- |
| 许可 | `![license](https://img.shields.io/badge/license-MIT-blue)` |
| 版本 | `![release](https://img.shields.io/badge/release-v1.2.0-green)` |
| 语言 | `![lang](https://img.shields.io/badge/lang-zh%20%7C%20en-informational)` |
| 星标（动态） | `![stars](https://img.shields.io/github/stars/OWNER/REPO?style=social)` |
| 体积 | `![size](https://img.shields.io/badge/size-92%20KB-lightgrey)` |

规则：

- **不许伪造数字**。星标用动态徽章，不写死。
- 一行最多 5 个，超过就换行。手机屏幕上超过 5 个会折成两行，很乱。
- 许可、版本、语言这三个是**必选**，其余按需。

## 三、语言切换条

固定写法，位置在标题下方、徽章之上或之下都行，但**必须在首屏可见**。

```markdown
English | 简体中文（README.zh-CN.md） | 繁體中文（README.zh-TW.md）
```

规则：

- 当前语言的**不加链接**，其余加链接。
- 顺序固定：English → 简体 → 繁體 → 其他。
- **`README.md` 用英文**（默认语言），其余是 `README.<lang>.md`：`README.zh-CN.md`、`README.zh-TW.md`、`README.ja.md`。中文是副文件，不占主位。
- **同步是硬要求**：改了主文件的结构（加区块、改表格列），其余语言必须同批改。
  只改一页比不写多语言更糟——读者会以为另一版是旧的。
- 翻译不是直译：术语表要先定（例如 "skill" 不翻成"技术"），否则三版术语各自飞。

## 四、图表：三种，各管一件事

| 图 | 用什么 | 什么时候用 |
| --- | --- | --- |
| 架构 / 流程 / 时序 / 状态 | **Mermaid** | 有 3 个以上模块、或有时序关系时 |
| 对比 / 清单 / 参数 | **Markdown 表格** | 永远优先于散文 |
| 目录结构 | **代码块画树** | 文件超过 10 个时 |

### Mermaid 的写法

````markdown
```mermaid
flowchart LR
    A[用户请求] --> B{规则检查}
    B -->|命中| C[拦截并说明]
    B -->|放行| D[执行]
```
````

规则：

- 节点文字用**名词**，不用整句；一句话说明放节点外。
- 一张图不超过 12 个节点，超了就拆两张。
- 横向 `LR` 适合流程，纵向 `TD` 适合层级。
- 不要用 Mermaid 画装饰图；画不出来就用表格。

### 目录树

```
project/
├── lite/          一句话说明
│   ├── skills/    一句话说明
│   └── README.md
└── full/
```

对齐说明文字，读者扫一眼就知道每个目录干什么。

## 五、详细文字的标准

"详细"不等于"长"。每一节必须满足**三选一**：

| 类型 | 要求 | 反例 |
| --- | --- | --- |
| 机制说明 | 说清**为什么这样做**，给替代方案的代价 | "本功能性能优秀" |
| 操作说明 | 命令可直接复制，含预期输出 | "按需配置即可" |
| 判断依据 | 给**可判定的数字或条件** | "注意保持简洁" |

写不出来的内容，删掉，不要用形容词填。

### 每节的开头必须能独立成立

读者可能从搜索直接跳到某一节。所以：

- 每节第一句是**结论**，不是背景。
- 表格要有表头，不要靠上下文推断列含义。
- 代码块标明语言。

## 六、验证记录（最容易被跳过，也最值钱）

固定三列，不允许只写"已测试"：

```markdown
| 项 | 状态 | 证据 |
| --- | --- | --- |
| 构建 | ✅ 已验证 | `npm run build` 通过，产物 1.2 MB |
| 真机 | ❌ 未验证 | 无设备 |
| 并发 1000 | ⚠️ 部分 | 只压到 200 |
```

没有这一节的 README，等于让读者自己猜可信度。

## 七、已知限制

必须写，而且必须先于"常见问题"。

- 限制要写**具体条件**："在 Android 14 上不生效"，不是"部分环境不兼容"。
- 每个限制后面写**替代方案**或"接受它"的理由。

## 八、禁止事项

- 不用 emoji 堆标题（除非项目本身就是娱乐向）。
- 不写"本项目采用先进的架构"这类空话。
- 不贴无法运行的伪代码。
- 不放超过 200 KB 的 GIF；用链接或截图代替。
- 不在 README 里维护完整 API 文档；给链接。
- 不伪造 star 数、下载量、赞助商。

## 九、渲染期才暴露的坑（都踩过）

Markdown 在编辑器里看着对，GitHub 上渲染出来是坏的。下面每一条都有真实案例：

| 坑 | 错的样子 | 对的样子 |
| --- | --- | --- |
| Mermaid 标签以 `/` 开头 | `B[/skills directory]` → 整图报 `Lexical error` | 加引号：`B["/skills directory"]` |
| 外层围栏和内层一样长 | 外层三个反引号里又嵌三个反引号的 bash 块 → 提前截断 | 外层用四个反引号，内层三个 |
| 目录锚点指向不存在的标题 | 改了标题没改目录 → 点了没反应 | 跑 `md_check.py` 对照实际标题 |
| 表格某行多一格 | 两列表格里某行写了三个单元格 → 整表错位 | 单元格数等于表头 |
| 标题带 `X / Y` 这类括号/斜杠 | 锚点变成 `#i-need-x-use-which`，自己都记不住 | 标题写成普通词；锚点要手算 |

跑一遍再提交：

```console
$ python3 scripts/md_check.py README*.md docs/
[mermaid-label] README.md:302  B[/skills directory] — quote it: B["/skills directory"]
[table-cols] README.md:88  row has 3 cells, header has 2
scanned 3 file(s) · 2 finding(s)
```

退出码 1 = 有命中。检查四类：Mermaid 未加引号的标签、嵌套围栏、死锚点、表格列数。

## 十、发布前检查

```
[ ] 首屏能看到：一句话定位 + 语言条 + 许可徽章
[ ] 所有命令可直接复制，含预期输出
[ ] 至少一张 Mermaid 或一张架构图
[ ] 至少一个对比表格
[ ] 有验证记录，且区分已验证 / 未验证
[ ] 有已知限制
[ ] 多语言版本结构一致，切换链接可达
[ ] 目录链接全部有效（点一遍）
[ ] 没有超过 200 KB 的图片
[ ] python3 scripts/md_check.py 通过（渲染期坑）
```

## 十一、模板

完整骨架可复制版见 [references/template.md](references/template.md)。
多语言词表见 [references/glossary.md](references/glossary.md)。