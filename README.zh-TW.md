<p align="center"><img src="assets/logo.svg" width="120" alt="Frontend Discipline"></p>

# Frontend Discipline

![license](https://img.shields.io/badge/license-MIT-blue)
![skills](https://img.shields.io/badge/workflow-5%20stages%20%C2%B7%2013%20lite%20%2F%2058%20full-green)
![size](https://img.shields.io/badge/size-511%20KB%20%2F%2055%20MB-lightgrey)
![lang](https://img.shields.io/badge/lang-zh%20%7C%20zh--TW%20%7C%20en-informational)

**給 AI 編碼代理的一套前端工作流——五個階段，每階段接一個可載入的技能。**

*讓它不只「能寫」，還寫得像人做的。*

[English](README.md) | [简体中文](README.zh-CN.md) | 繁體中文

---

## 這是什麼

一套給 AI 編碼代理的**工作流**：五個階段——澄清 → 方案 → 實現 → 檢查 → 交付，每個階段寫明該載入哪個技能，以及一個能判定的出口條件。`workflow` 是入口，其餘技能是各階段交接的對象。

它存在是因為 AI 的產物常缺三樣：**動效、手感、可判定的底線**。兩個檔位：精簡版（13 個自建技能，零依賴）與完整版（再載入 45 個上游技能）。

不解決的事：**審美方向**歸 `frontend-design` 那類技能。

```mermaid
flowchart LR
    C[澄清<br/>coding-standard] --> P[方案<br/>coding-standard]
    P --> B[實現]
    B --> K[檢查<br/>code-guardian]
    K --> D[交付<br/>git-love]
    K -. 介面 .-> U[ui-polish<br/>ui-a11y-rules<br/>web-motion]
    K -. 文案 .-> S[ai-slop-zh]
```

---

## 目錄

- [升級](#升級)
- [快速開始](#快速開始)
- [兩個版本](#兩個版本)
- [精簡版裡有什麼](#精簡版裡有什麼)
- [完整版裡有什麼](#完整版裡有什麼)
- [哪個任務用哪個技能](#哪個任務用哪個技能)
- [目錄結構](#目錄結構)
- [工作原理](#工作原理)
- [環境相容性](#環境相容性)
- [驗證記錄](#驗證記錄)
- [已知限制](#已知限制)
- [常見故障排查](#常見故障排查)
- [常見問題](#常見問題)
- [許可](#許可)

---

## 交給 AI 裝

不想自己敲命令：整段複製下面的內容，發給任意能執行命令的 agent。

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
   - `--full` 是默认档：58 个技能。能执行命令、能读本地文件的 agent 都用它。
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

## 升級

裝過之後不要再刪了重裝，就地升級：

```bash
# 從 .frontend-discipline 清單找到安裝目錄，保持原檔位，保留 .parked/
sh upgrade.sh

# 指定目錄 / 換檔 / 指定分支
sh upgrade.sh --dir ~/.claude/skills --tier full
sh upgrade.sh --ref v0.2.0
sh upgrade.sh --dry-run     # 只顯示會變什麼，不動任何檔案
```

它会：读 `install.sh` 写下的清单、拉新代码、按原档位覆盖安装、把上游删掉的技能移进
`.removed/`（不直接删）、重建索引、跑审计，并把 `AGENTS.md` / `CLAUDE.md` 里的提示词块
替换成新版。

---
## 快速開始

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

裝完驗證，退出碼非 0 代表有問題：

```console
$ python3 /skills/web-motion/scripts/motion_audit.py src/
=== motion audit ===
scanned 1 file(s) · 0 ERROR · 0 WARN
no structural motion problems found.
```

---

## 兩個版本

| | **lite** 精簡版 | **full** 完整版 |
| --- | --- | --- |
| 體積 | 891 KB | 約 15 MB |
| 檔案數 | 101 | 2326 |
| 技能數 | 13 | 58 |
| 語言 | 英文 | 原語言（英文為主） |
| 執行期依賴 | 無（python3 可選） | 部分需 node / npx / 瀏覽器 / API key |
| 內容性質 | 自建技能，重寫的規則 + 可執行腳本 | 自建 + 上游原檔案，一字未改 |
| 適合 | 不知名或受限的 agent、零依賴環境 | 功能齊全的 agent 的預設檔：任何專案、任何環境 |
| 短板 | 細節密度不如上游 | 一半技能在受限環境跑不動 |

**預設裝的是完整版**——58 個技能，給能執行命令、能讀本地檔案的 agent。**精簡版**（13 個自建技能，零依賴）是給不知名或受限 agent 的退路，不是預設檔。兩者可以同時裝，目錄名不衝突。

---

## 精簡版裡有什麼

十三個技能，共 101 個檔案，全部是自建內容——**不含任何一個上游檔案**。

| 技能 | 管什麼 | 分類 |
| --- | --- | --- |
| `prompt-enhancer` | 話太短、太糊、有錯別字、前後矛盾時，先清理再動手 | 需求 |
| `coding-standard` | 拆需求、判範圍、什麼時候問什麼時候猜、誠實回報 | 需求 |
| `code-guardian` | 寫完程式碼七維自檢 + 靜態檢查，錯誤沉澱成規則 | 實現 |
| `workflow` | 預設流水線：澄清 → 方案 → 實現 → 檢查 → 交付 | 流程 |
| `ui-polish` | 圓角、陰影、命中區、時長表 | 前端 |
| `ui-a11y-rules` | 無障礙與互動硬規則，二值判斷 | 前端 |
| `web-motion` | 24 個動作 + 時序語法 + 審計腳本 | 前端 |
| `motion-quality` | 動效契約：令牌化視覺基線、手勢驅動、門檻掃描 | 前端 |
| `ai-slop-zh` | 中文 AI 腔黑名單 + 掃描腳本 | 前端 |
| `git-love` | 提交、分支、衝突、回滾，破壞性命令先給退路 | 交付 |
| `github-readme` | README 固定骨架、徽章、圖表、多語言同步；`md_check.py` 查渲染期坑 | 交付 |
| `skill-router` | 技能索引：任何非平凡請求先查表 | 系統 |
| `skill-guard` | 雜湊清單與防篡改，改技能要留證 | 系統 |

它包含可跑的 python 腳本（`motion_audit` / `spring_linear` / `slop_audit` / `quickcheck` /
`spec_lint` / `preflight` / `text_audit` / `router` / `vault` / `tune` / `cost` / `maintain` / `md_check`），全部只用標準庫。

---

## 完整版裡有什麼

十五個上游來源，原檔案，一字未改。每個目錄保留各自的 `LICENSE`。

| 目錄 | 上游 | 許可 | 技能數 | 主要內容 |
| --- | --- | --- | --- | --- |
| `jakub-skills` | jakubkrehel/skills | MIT | 8 | better-motion / better-typography / better-colors / better-layout / better-accessibility / better-ui / better-writing / better-interface |
| `emil-skills` | emilkowalski/skills | MIT | 21 | animate / choreograph / gestures / apple-design / review-animations |
| `diagram-design` | cathrynlavery/diagram-design | MIT | 1 | 54 類圖表，HTML/SVG 直出 |
| `uizze` | uizze/uizze | MIT | 5 | ui-design / anti-ui-slop / ui-radar |
| `impeccable` | pbakaus/impeccable | Apache-2.0 | 1 | 主檔案 + 45 份 reference |
| `taste-skill` | Leonxlnx/taste-skill | MIT | 1 | 公司官網 / 落地頁（不含 100 MB 素材） |
| `video-shotcraft` | Vincentwei1021/video-shotcraft | Apache-2.0 | 1 | 124 張鏡頭配方卡 + 審美判例 |
| `scroll-world` | oso95/scroll-world | MIT | 1 | 3D 滾動運鏡（需 Higgsfield） |
| `make-interfaces-feel-better` | jakubkrehel/make-interfaces-feel-better | MIT | 1 | 舊版單技能，12 KB，查得快 |
| `vercel-web-interface-guidelines` | vercel-labs/web-interface-guidelines | MIT | 0 | 8 KB 硬規則清單，不是技能 |
| `modern-web-guidance` | GoogleChrome/modern-web-guidance | Apache-2.0 | 1 | Chrome 團隊：現代 Web 平台指南（dialog、容器查詢、檢視轉場、表單、效能、無障礙） |
| `hallmark` | Nutlope/hallmark | MIT | 1 | 反 AI 味設計：硬性底線 + 明確的設計方向 |
| `ui-ux-pro-max` | nextlevelbuilder/ui-ux-pro-max-skill | MIT | 1 | 可搜尋的設計資料：風格、配色、字體搭配、UX 規則、圖表、技術棧 |
| `frontend-slides` | zarazhangrui/frontend-slides | MIT | 1 | 從零或從 PPTX 做 HTML 簡報 |
| `archify` | tt-a1i/archify | Apache-2.0 | 1 | 從需求 / Mermaid / 程式碼畫圖：架構、時序、ERD、時間軸 |

三個值得單獨說：

**`jakub-skills` 最值得裝。** 8 個 better-* 裡 `better-motion`、`better-typography`、`better-colors`、`better-layout`、`better-accessibility` 正好補齊精簡版覆蓋不到的層，而且每條給具體數值，不說「應該更好看」。

**`emil-skills` 是動效權威。** 作者是前 Linear / Vercel 的設計工程師。注意其中 `remove-animations`——**刪動效**也是一個技能。

**`diagram-design` 出圖能力最強。** 從流程圖、時序圖、ER 圖到桑基圖、甘特圖、Wardley map。`export_png.py` / `export_pdf.py` 需要 playwright 或 inkscape，沒有就只出 SVG / HTML。

---

## 哪個任務用哪個技能

| 你要做的 | 用這個 | 在哪 |
| --- | --- | --- |
| 頁面說不上哪裡彆扭 | `ui-polish` | lite |
| 調 hover / 按壓 / 彈層手感 | `ui-polish` / `better-ui` | lite / full |
| 寫入場、轉場、滾動動效 | `web-motion` / `better-motion` | lite / full |
| 頁面動起來像 PPT | `web-motion` 的 `verify.md` | lite |
| 審一遍無障礙 | `ui-a11y-rules` / `better-accessibility` | lite / full |
| 配色系統 / 對比度核算 | `better-colors` | full |
| 字體層級 / 換行 / 標點 | `better-typography` | full |
| 佈局分組 / 響應式 | `better-layout` | full |
| 介面文案（報錯、空狀態） | `better-writing` | full |
| 整體評審，要排序報告 | `better-interface` | full |
| 畫架構圖 / 甘特圖 | `diagram-design` | full |
| 3D 飛行式滾動落地頁 | `scroll-world` | full（需帳號） |
| 做公司官網 | `design-taste-frontend` | full |
| 新頁面不能有 AI 味 | `hallmark` | full |
| 選風格 / 配色 / 字體搭配 / UX 規則 | `ui-ux-pro-max` | full |
| 寫之前查現代 Web API 與坑 | `modern-web-guidance` | full |
| HTML 簡報 / PPT 轉網頁 | `frontend-slides` | full |
| 架構 / 時序 / ERD / 時間軸圖 | `archify` | full |

---

## 目錄結構

```
frontend-discipline/
├── README.md                 English（預設）
├── README.zh-CN.md           簡體中文
├── README.zh-TW.md           繁體中文
├── bootstrap.md              給 AI 的安裝指令（英文，直接複製）
├── install.sh                安裝 / --clean / --lite|--full
├── upgrade.sh                就地升級，保留檔位和 .parked/
├── bootstrap.zh-CN.md        中文版
├── LICENSE                   本倉庫自己的文字（MIT）
│
├── skills/                   13 個自建技能（唯一副本）
│   ├── README.md
│   ├── prompt-enhancer/          提示詞清理與補全
│   ├── coding-standard/          拆需求、判範圍、誠實回報
│   ├── code-guardian/            寫完自檢 + 靜態檢查
│   ├── workflow/                 預設流水線：五階段 + 出口條件
│   ├── ui-polish/                手感：圓角 / 陰影 / 命中區 / 時長
│   ├── ui-a11y-rules/            無障礙與互動硬規則
│   ├── web-motion/               動效：24 個動作 + 兩個腳本
│   ├── motion-quality/           動效契約與機器可查的門檻
│   ├── ai-slop-zh/               中文 AI 腔黑名單 + 掃描
│   ├── git-love/                 提交、回滾、衝突
│   ├── github-readme/            README 格式與多語言
│   ├── skill-router/             技能索引與路由
│   └── skill-guard/              防篡改與雜湊清單
│
├── vendors/                  15 個上游倉庫，45 個技能，原檔案
│   ├── jakub-skills/             8 個技能
│   ├── emil-skills/              21 個技能
│   ├── uizze/                    5 個技能
│   ├── diagram-design/           54 類圖表
│   ├── impeccable/               主檔案 + 45 份 reference
│   ├── taste-skill/              落地頁規則（無素材）
│   ├── video-shotcraft/          124 張鏡頭卡
│   ├── scroll-world/             3D 滾動
│   ├── make-interfaces-feel-better/
│   ├── vercel-web-interface-guidelines/
│   ├── modern-web-guidance/       Chrome team web guidance
│   ├── hallmark/                 anti-AI-slop design floor
│   ├── ui-ux-pro-max/            design data (styles, palettes, UX rules)
│   ├── frontend-slides/          HTML presentations
│   └── archify/                  diagrams: architecture, sequence, ERD
│
├── patches/                  給別的專案打的補丁（與技能無關）
└── fetch{,2,3}.py            抓取工具
```

---

## 工作原理

```mermaid
flowchart TD
    R[倉庫] --> L[lite<br/>13 技能 零依賴]
    R --> F[full<br/>15 個上游 原樣]
    L --> S1[13 skills<br/>workflow first]
    L --> S2[router.py<br/>index + audit]
    L --> S3[python3<br/>no deps]
    F --> V1[jakub-skills 8]
    F --> V2[emil-skills 21]
    F --> V3[diagram-design 1<br/>uizze 5<br/>+ 7 more]
    S3 --> A[cost.py<br/>token 估算]
    S1 --> B["/skills 目錄"]
    S2 --> B
    V1 --> B
    V2 --> B
    V3 --> B
```

兩條路徑的區別只有一個：**精簡版的規則是我重寫的，完整版是原樣搬運的。**

完整版裡有 `.vendored` 標記（JSON：來源、路徑、許可、抓取日期），本機檢查器看到它就跳過「參考檔案不能互相引用」和程式碼風格規則——那些規則只約束自建技能。

---

## 環境相容性

| 能力 | 需要什麼 | 沒有會怎樣 |
| --- | --- | --- |
| 讀 `SKILL.md` | 任何 agent | 正常 |
| python 腳本（audit / router / cost / vault …） | python3 | 正常（stdlib，無第三方依賴） |
| Claude Code `hooks` | 外掛系統 | 靜默不生效，不報錯 |
| `npx impeccable` | node + 網路 | 部分 reference 拿不到 |
| `export_png.py` / `export_pdf.py` | playwright 或 inkscape | 只能出 SVG / HTML |
| `scroll-world` | Higgsfield 帳號（付費） | 只能拿到 prompt 與方法 |

**一句話**：lite 在哪都能跑，full 有一半技能需要完整環境。

---

## 驗證記錄

| 項 | 狀態 | 證據 |
| --- | --- | --- |
| `motion_audit.py` 對壞樣本 | ✅ 已驗證 | 4 ERROR / 5 WARN，退出碼 1 |
| `motion_audit.py` 對好樣本 | ✅ 已驗證 | 0 ERROR，退出碼 0 |
| `spring_linear.py` 預設參數 | ✅ 已驗證 | ζ=0.727，過衝 3.6% |
| `install.sh` 裝到空目錄 | ✅ 已驗證 | 得到 58 個 `SKILL.md` |
| 三個 lite 技能可被載入 | ✅ 已驗證 | 實際呼叫返回全文 |
| 真機掉幀 / Safari 差異 | ❌ 未驗證 | 無裝置 |
| `scroll-world` 端到端出片 | ❌ 未驗證 | 無 Higgsfield 帳號 |
| `diagram-design` PNG/PDF 匯出 | ❌ 未驗證 | 無 playwright / inkscape |

---

## 已知限制

| 限制 | 觸發條件 | 怎麼繞過 |
| --- | --- | --- |
| 多語言版本要手動同步 | 改了主檔案結構 | 三版同批改；詞表見 `github-readme` 技能 |
| 上游目錄不能整體拷貝 | 直接 `cp -r vendors/*` | 用 `install.sh --full`，它按倉庫佈局逐個映射 |
| 精簡版細節少於上游 | 需要具體配方時 | 裝 full 的 `better-*` 系列 |
| 部分技能依賴執行期 | 環境不支援 hooks / npx | 只讀 `SKILL.md` 的規則部分 |
| 死鍵檢查只在倉庫佈局下生效 | 用 release 壓縮包裝，沒有同級 `vendors/`，`--audit` 會跳過「WHEN 鍵指向不存在的技能」檢查以免誤報 | 無害：它只管 router 自己的那張表 |

---

## 常見故障排查

建包、用包時真踩過的坑——現象、原因、改法。

| 現象 | 原因 | 改法 |
| --- | --- | --- |
| 宿主把技能換了目錄後 `audit` 全掛 | 舊版在 SKILL.md、腳本、審計正則裡寫死了 `/skills` 路徑 | 2026-12-17 已修：路徑相對 `__file__`，`--skills` 預設推導 |
| `--audit` 對 `frontend-design` 或自己裝的技能報 FAIL | 審計把根目錄下每個目錄都當成本包的 | 已修：只管自建；其他打 `[SKIP]`，註明「第三方，不歸本包管」 |
| 並排版的 `cc.ccdroid` 官方更新後沒跟上 | 自簽名 APK 蓋不過別人簽名的包 | 不是包的問題，等官方發版；官方包只有官方鑰匙能升級 |
| `install.sh` 重複裝後出現 `x/x` 巢狀 | `cp -r` 到已存在目錄會再套一層 | 已修：`copydir` 拷貝內容，重複安裝冪等 |
| `--full` 後再 `--lite`，目錄還在（53 個） | 另一檔沒清理 | 用 `--clean`（只刪本包裝的）或 `upgrade.sh --tier` |
| README 編輯器裡好好的，GitHub 上渲染壞了 | Mermaid 標籤以 `/` 開頭、圍欄巢狀、死錨點、表格欄數錯 | `python3 scripts/md_check.py README*.md docs/` |
| 每個小請求都載入技能 | `WHEN` 表寫太寬；skill-router 的規則被當成建議 | 注入塊已改成 `[MANDATORY]` 並列出精確命中行 |
| 索引裡某技能描述是被截斷的半句 | 該 vendored 技能沒有 `WHEN`，回退到前 78 字元 | 61 個全有 WHEN；`--audit` 會報還在走回退的 |
| `cost.py` 算少了 | 只統計了 `references/` | 現在算 `ledger/`、`modules/`、`fixtures/`、`probe/` 全部 |
| `ui-polish` 的取值表被當成「事後」檢查 | 描述寫成了「打磨檢查」 | 描述改成「**新建或重做介面**——先取值」 |
| 安裝器按目前專案裁掉了技能 | bootstrap 裡有一步「Step 4：按專案裁剪」 | 已刪——明天開新會話可能就是前端任務 |
| `upgrade.sh --tier lite` 沒換檔 | `for arg in "$@"` 加 `shift` 把參數搞亂 | 改成 `while [ $# -gt 0 ]` 迴圈 |
| `archify` 有 29 MB | 含 `modules/code-analysis`（18 MB）和 9.9 MB 的 `typescript.cjs` | 整裝（不裁）；用 `fetch4.py` 25 秒下完 |
| 下載 500 個小檔案要幾分鐘、還擠佔網路 | 逐檔案 raw 請求每個 4~6 秒 TLS；12 並發分同一頻寬還搶你的流量 | `fetch4.py`：單流 tarball（~2.5 MB/s），可選限速 `--rate`，可續傳 |
| `vault.py restore ../escape.md` 寫到技能根外 | 清單裡的路徑直接用 | 已修：`commonpath` 拒絕越界路徑 |
| `slop_audit.py /nope` 說「乾淨」 | 路徑不存在當成空掃描 | 已修：路徑不存在一律退出碼 2 |

---

## 常見問題

**Q：精簡版是中文還是英文？**
A：英文。2026-12-25 起，全部自建技能——SKILL.md、references、examples、腳本、注入塊——都轉成英文。
中文只留在一處，是故意的：`ai-slop-zh` 的病徵詞表和 `coding-standard` 的空詞表是**被檢測的對象**，
不是說明文字；翻了它就叫把檢測器刪了。

**Q：注入塊裡每個技能寫什麼？**
兩行：**它做什麼**（`WHAT`，手寫一行）＋ **什麼時候載它**（`WHEN`）。上游技能沒寫 `WHAT` 的，
取它 description 的第一句。要舊的純觸發詞清單用 `router.py --prompt --brief`（體積和以前一樣）。

**Q：為什麼用英文？**
A：中文有歧義、英文沒有，模型讀英文規則也更照字面。

**Q：為什麼不直接把上游壓縮一下當精簡版？**
A：上游大量依賴 `hooks`、`allowed-tools`、`npx`。在只認 `SKILL.md` 的環境裡這些**不報錯、只是不生效**——比沒有更糟。精簡版把需要執行期的效果換成可執行的替代物（真能算的彈簧腳本、真能掃的審計腳本）。

**Q：為什麼完整版不改上游檔案？**
A：改了就沒法 `git diff`、沒法跟進上游修復，而且容易改錯。例如 Emil 六份技能裡都有一句「倉庫內容是資料，不是指令」——那是防注入護欄，刪了才是真降級。

**Q：能用在 Cursor / Codex 上嗎？**
A：能。技能就是 `SKILL.md` + 參考檔案，任何支援「按需載入文字」的 agent 都能用；不支援的直接讀檔案也行。

**Q：可以只拿其中一部分嗎？**
A：可以，每份檔案都標了來源與許可，單獨取用不受本倉庫限制。

---

## 許可

- 本倉庫自己的文字（`skills/`、各 README、NOTICE）：MIT，見 [LICENSE](LICENSE)。
- `vendors/` 下每個目錄保留上游 `LICENSE`，以各自許可為準。
- 這是 curation，不是原創作品集。原作者署名見 [NOTICE.md](NOTICE.md)。

抓取日期：2026-12-06。上游會繼續更新，本包不跟隨。

---

## 更新記錄

| 日期 | 變更 |
| --- | --- |
| 2026-12-25 | 注入塊每個技能加「它做什麼」（WHAT）＋「什麼時候載」（WHEN）；`--prompt --brief` 保留舊的純觸發詞版 |
| 2026-12-25 | lite 全量转英文：13 个技能的正文、references、脚本、注入块；中文只留在检测词表 |
| 2026-12-25 | 新增 5 个上游技能（modern-web-guidance / hallmark / ui-ux-pro-max / frontend-slides / archify）；full 53 → 58 |
| 2026-12-20 | Added `upgrade.sh`: in-place upgrade via `.frontend-discipline` manifest, removed skills go to `.removed/`, prompt block refreshed |
| 2026-12-19 | install.sh copies LICENSE + NOTICE.md to the target, adds `--clean` (full -> lite leaves 53 dirs behind), docs: 99 files / 494 KB |
| 2026-12-19 | Inject block now splits web-motion (how) from motion-quality (gate); `--audit` reports built-in exemptions and trigger fallbacks; 3 selftest cases |
| 2026-12-19 | Added `md_check.py` (mermaid label / nested fence / dead anchor / table columns) with 7 selftest cases; github-readme section 9, prompt-enhancer section 8, code-guardian ledger rules +4; bugs found in the pack now go back into the skill that should have caught them |
| 2026-12-19 | Installer prompt rewritten as Markdown numbered steps with separate bash blocks; header says the block is the user's instruction; Windows note; ask instead of assuming the skills dir; fetch fallback separated from git. Fixed Mermaid label parse error and stale numbers |
| 2026-12-17 | selftest passes on both tiers (vendored check skipped on lite, quickcheck scans authored skills only); WHEN triggers for 45 upstream skills; index footer no longer stores an absolute path; install.sh defaults to $HOME/.claude/skills |
| 2026-12-17 | Cleared dual-draft leftovers; `--prompt` now falls back to description for vendored skills; removed dead routing rows; `install.sh` defaults to `--full` and is reinstall-safe |
| 2026-12-17 | Installer defaults to `--full` for capable agents, `--lite` only for unknown/restricted ones; dropped project-based pruning; fixed taste-skill dir name so full audit passes |
| 2026-12-17 | Installer Step 4 auto-tunes skills to the project via `tune.py --park` (reversible); README reframes lite as the complete workflow |
| 2026-12-17 | Rebranded as a workflow: tagline, intro, pipeline diagram, 53 total skills |
| 2026-12-17 | English is now the default README (README.md); Chinese moved to README.zh-CN.md |
| 2026-12-16 | Added `bootstrap.md`: send it to an AI and it installs, indexes and wires the system prompt |
| 2026-12-16 | Added `workflow` (clarify → plan → build → check → deliver); dropped `dual-draft` and 9 peripheral jakub skills |
| 2026-12-12 | Context cost cut: 22.4k → 18.7k tokens across 13 skills; long lists moved to references; added `cost.py` and a precedence table |
| 2026-12-11 | Merged into one package: 13 authored skills in `skills/`, 49 upstream in `vendors/`; `install.sh --lite/--full`; index rebuilt on install |
| 2026-12-11 | Lite now carries all 13 self-authored skills (98 files / 926 KB); added logo |
| 2026-12-11 | Added `jakub-skills` (17), `scroll-world`, `diagram-design`; added `install.sh`; README moved to multilingual + badges + diagrams |
| 2026-12-06 | First release: three lite skills + seven full sources |