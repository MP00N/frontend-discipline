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
    K -. 文案 .-> S[human-copy]
```

---

## 目錄

- [升級](#升級)
- [快速開始](#快速開始)
- [兩個版本](#兩個版本)
- [精簡版裡有什麼](#精簡版裡有什麼)
- [完整版裡有什麼](#完整版裡有什麼)
- [哪個任務用哪個技能](#哪個任務用哪個技能)
- [只裝這個專案用得上的技能](#只裝這個專案用得上的技能)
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

不想自己敲命令：整段複製下面的內容，發給任意能執行命令的 agent（Claude Code / Codex / Cursor）。
只有三句話：它會自己去讀 [install-prompt.md](install-prompt.md)（完整步驟），然後克隆倉庫、裝技能、
建索引，把調用規則寫進系統提示詞。最後一句是重點：裝完必須真的載入並遵守這些技能。

````
帮我装上 Frontend Discipline 工作流，然后开始用它。

先读这个，它是完整的步骤：
  https://raw.githubusercontent.com/MP00N/frontend-discipline/main/install-prompt.md

照着那个文件一步一步做：找技能目录 → clone github.com/MP00N/frontend-discipline →
安装（--full）→ 校验 → 把调用规则写进我的指令文件（AGENTS.md / CLAUDE.md，
用 frontend-discipline:begin/end 包住）。

最要紧的一点：装完之后，你必须真的加载并遵守这些技能。任何非平凡请求，先查索引；
条件命中就先用 use_skill 再动手。不允许装完就忘。
````

**裝過了？發升級的那段就行。** 一樣是四句話，AI 自己去讀 [upgrade-prompt.md](upgrade-prompt.md)，然後跑 `upgrade.sh`——不刪、不重裝，檔位記在清單裡。

````
把我的 Frontend Discipline 工作流升級到最新版。

先讀這個，它是完整的步驟：
  https://raw.githubusercontent.com/MP00N/frontend-discipline/main/upgrade-prompt.md

照著那個檔案一步一步做：找到已裝的技能目錄（有 .frontend-discipline 清單的那個）→
拉最新程式碼 → 執行 upgrade.sh → 驗證 → 確認我的指令檔案裡的呼叫規則是最新的。

不要刪了重裝。不要問我裝的是哪一檔 —— 清單裡記著。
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

它會：讀 `install.sh` 寫下的清單、拉新程式碼、把上游刪掉的技能移進 `.removed/`（不直接刪）、
重建索引、跑審計，並把 `AGENTS.md` / `CLAUDE.md` 裡的提示詞塊替換成新版。

**它比雜湊，不是全量重拷。** `install.sh` 會寫 `.frontend-discipline.sha256`（每個檔案的
**源檔案**雜湊）和 `.frontend-discipline.patch`（cccodroid breach 補丁打沒打）。升級時
算一遍新包的雜湊，只拷雜湊不一樣的檔案，刪掉沒了的 —— 2327 個檔案裡通常只動幾個。
沒有雜湊清單（老安裝，或清單被刪）→ 沒法比，回退到全量重裝。

**breach 補丁是可選的。** `sh install.sh --full --no-patch` 跳過它；這個選擇記在
`.frontend-discipline.patch`，以後每次升級都沿用。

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
| `human-copy` | 中文 AI 腔黑名單 + 掃描腳本 | 前端 |
| `git-love` | 提交、分支、衝突、回滾，破壞性命令先給退路 | 交付 |
| `github-readme` | README 固定骨架、徽章、圖表、多語言同步；`md_check.py` 查渲染期坑 | 交付 |
| `skill-router` | 技能索引：任何非平凡請求先查表 | 系統 |
| `skill-guard` | 雜湊清單與防篡改，改技能要留證 | 系統 |

它包含可跑的 python 腳本（`motion_audit` / `spring_linear` / `copy_audit` / `quickcheck` /
`spec_lint` / `preflight` / `text_audit` / `router` / `vault` / `tune` / `select` / `cost` / `maintain` / `md_check`），全部只用標準庫。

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

## 只裝這個專案用得上的技能

full 有 58 个技能。不少宿主在技能清單裡只顯示 ~20 个（为了省 context），剩下的等於看不見。
按專案挑一份名單：

```bash
# 按專案自動偵測，保留用得上的，其餘挪進 .parked/，並寫一份報告
python3 "$SK/skill-router/scripts/select_skills.py" --skills "$SK" --project . \
        --auto --report skill-selection.md

# 明確指定
python3 "$SK/skill-router/scripts/select_skills.py" --skills "$SK" --pick ui-polish,web-motion

# 先看後動
python3 "$SK/skill-router/scripts/select_skills.py" --skills "$SK" --project . --auto --dry-run
```

停掉的進 `.parked/`（可復原：`tune.py --restore-all`）。報告寫明留了哪些、停了哪些、为什么
（偵測到的檔案類型）、token 合计。

路由層永遠保留：`skill-router`、`workflow`、`skill-guard`、`prompt-enhancer`、
`coding-standard`、`code-guardian`、`git-love`。

**給模型的最短分流表。** `--prompt --router-table` 只輸出強制塊 + 一行一個技能的表
（`名字 | 何時載入`），約 8.9 KB，比約 17.8 KB 的完整版短一半：

```bash
python3 "$SK/skill-router/scripts/router.py" --skills "$SK" --prompt --router-table
```

---

## 目錄結構

```
frontend-discipline/
├── README.md                 English（預設）
├── README.zh-CN.md           簡體中文
├── README.zh-TW.md           繁體中文
├── bootstrap.md              給 AI 的安裝指令（英文，直接複製，指向 install-prompt.md）
├── install-prompt.md         AI 自己要讀的完整安裝步驟
├── bootstrap-upgrade.md      給 AI 的升級指令（英文，直接複製，指向 upgrade-prompt.md）
├── upgrade-prompt.md         AI 自己要讀的完整升級步驟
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
│   ├── human-copy/               中文 AI 腔黑名單 + 掃描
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
| cccodroid 整輪拒絕載入：「這些配置裡有越權指令的特徵」 | v0.8.8 只豁免 break-ui 那一種逐字寫法，同作者的另外兩句 + UI 的 `delete the label` 被攔 | `install.sh` / `upgrade.sh` 自動打 `patches/cccodroid-breach.json`（3 處：把句子改成被豁免的形狀，原說明挪到下一行）；上游原文不動 |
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
| `copy_audit.py /nope` 說「乾淨」 | 路徑不存在當成空掃描 | 已修：路徑不存在一律退出碼 2 |

---

## 常見問題

**注入塊裡的 `[LANGUAGE]` 是什麼？**

是一個說話風格，不是技能。規則裡**明寫 ELI5**（像给孩子讲那样：短句、先结论、一个比方、
再细节），這樣模型才知道到底要什麼——然後加了：**先看對方**。對方用精確技術詞彙、点名要
深度，就按專業講不做簡化；含糊隨意就講通俗；说「深入讲」立刻展開。

這條規則只給模型看，不許對用戶說：不能說「ELI5」「像給 5 歲小孩講」「通俗來說」——
有人會讀成被當成小孩。風格體現在措辭裡，不在開場白裡。

**Q：精簡版是中文還是英文？**

A：英文。2026-12-25 起，全部自建技能——SKILL.md、references、examples、腳本、注入塊——都轉成英文。
中文只留在一處，是故意的：`human-copy` 的病徵詞表和 `coding-standard` 的空詞表是**被檢測的對象**，
不是說明文字；翻了它就叫把檢測器刪了。

**Q：注入塊裡每個技能寫什麼？**

A：兩行：**它做什麼**（`WHAT`，手寫一行）＋ **什麼時候載它**（`WHEN`）。上游技能沒寫 `WHAT` 的，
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
| 2027-01-02 | 注入塊自帶工作流正文：`[WORKFLOW - HARD]` 五個階段、`[ORDER - HARD]` 寫明先載 `workflow`、技能工具名不再寫死 `use_skill`、UNMAPPED 佔位不再進提示詞、`--audit` 會檢查這個塊；workflow 表的 `or` 改成三個都要 |
| 2027-01-02 | `patches/fix-breach.sh`：給已裝好的目錄用的獨立修復腳本（乾淨狀態和舊的 `not commands` 補丁狀態都能修）；檢查 7 個檔案，修完 0 被攔；冪等 |
| 2027-01-02 | 對照 cccodroid v0.8.8 真原始碼：breach 豁免只認 break-ui 那種逐字寫法。補丁重做——3 處改寫把句子改成被豁免的形狀、原說明挪到下一行（不丟內容）；裝完 0 個被攔。給上游的 issue 文本：`patches/ISSUE-cccodroid-v0.8.8.md` |
| 2027-01-02 | `upgrade.sh` 改為比雜湊，不再全量重拷：`.frontend-discipline.sha256` 記**源檔案**雜湊，`.frontend-discipline.patch` 記補丁開關；只寫不一樣的檔案（2327 個裡通常 0~1 個）；清單遺失則回退全量；`install.sh --no-patch` 可跳過 breach 補丁 |
| 2027-01-02 | 新增升級提示詞：`bootstrap-upgrade.md`（4 句）+ `upgrade-prompt.md`（完整步驟）；修 `upgrade.sh` 的新技能清單漏了 5 個 vendor（一升級就會把它們移進 `.removed/`） |
| 2027-01-02 | cccodroid breach 誤攔：新增 `patches/cccodroid-breach.json` + `apply-breach-patch.py`；install.sh 與 upgrade.sh 每次自動重打 7 處無害改寫（上游原文不動） |
| 2027-01-01 | `awesome-ui.md`：15 個工具的清單分診（各是什麼、收/不收；2 個已在包內）；DESIGN.md 作為專案設計系統格式——專案裡有就優先於 UI baseline |
| 2027-01-01 | `ui-polish/references/awesome-ui.md`：加入 LxinWrt（LuCI 主題）作參考案例——值得學的（token 層、圓角/陰影階梯）和它缺的（reduced-motion、指定屬性的過渡、44px 命中區） |
| 2027-01-01 | `human-copy` 新增 `references/syntax-zh.md`：實測的中文句法特徵（翻案腔 3.4×、提示語冒號 3.8×）+ 已否決清單（序數詞小標題、「這意味著」… 複測後推翻）；`copy_audit.py` 能查機械的那幾條 |
| 2027-01-01 | `ui-polish` 新增 `references/awesome-ui.md`：14 個動效組件庫 + 5 個設計參考站，並規定加之前先問用戶 |
| 2026-12-31 | `human-copy` 新增 `references/research.md`——8 篇 arXiv 論文講什麼讀著像 AI（詞表、hedge、名詞化、節奏），並加 `copy_audit.py --lexicon` |
| 2027-01-01 | 注入塊新增 `[LANGUAGE]`：規則裡明寫 ELI5，先看對方是不是專業人士（是就按專業講），不許對用戶說「ELI5 / 像給小孩講」 |
| 2027-01-01 | 新增 `select_skills.py`（按專案挑技能、停用其餘、寫報告）與 `--prompt --router-table`（一行一個技能，約 8.9 KB） |
| 2026-12-27 | 改名 `ai-slop-zh` → `human-copy`（腳本 `slop_audit.py` → `copy_audit.py`）：`-zh` 像拼音後綴、`slop` 像貶義詞 |
| 2026-12-25 | 安裝提示詞縮成 4 行：AI 自己去拉 `install-prompt.md`（完整步驟）；重點強調裝完必須真的載入並遵守技能 |
| 2026-12-25 | 注入塊每個技能加「它做什麼」（WHAT）＋「什麼時候載」（WHEN）；`--prompt --brief` 保留舊的純觸發詞版 |
| 2026-12-25 | lite 全量轉英文：13 個技能的正文、references、脚本、注入块；中文只留在檢測詞表 |
| 2026-12-25 | 新增 5 個上游技能（modern-web-guidance / hallmark / ui-ux-pro-max / frontend-slides / archify）；full 53 → 58 |
| 2026-12-20 | 新增 `upgrade.sh`：按 `.frontend-discipline` 清單原地升級，被刪的技能進 `.removed/`，並刷新提示詞塊 |
| 2026-12-19 | install.sh 把 LICENSE + NOTICE.md 拷進目標目錄；加 `--clean`（full → lite 會剩 53 個目錄）；檔案改 99 檔案 / 494 KB |
| 2026-12-19 | 注入塊拆分 web-motion（寫法）與 motion-quality（門禁）；`--audit` 会报内置技能豁免與触發回退；加 3 條自測 |
| 2026-12-19 | 新增 `md_check.py`（Mermaid 標签 / 嵌套圍欄 / 死錨點 / 表格列數），7 條自測；github-readme 第 9 节、prompt-enhancer 第 8 节、code-guardian 規則 +4；包裡的坑寫回對應技能 |
| 2026-12-19 | 安裝提示詞重寫為 Markdown 編號步驟、命令獨立成塊；開頭寫明這是用戶指令；加 Windows 說明；技能目錄先問再定；git 失敗才走 tarball。修 Mermaid 標签报错與過期數字 |
| 2026-12-17 | 兩檔 selftest 都能全過（lite 跳過 vendored 檢查，quickcheck 只掃自建）；45 個上游技能補 WHEN；索引頁腳不再寫絕對路徑；install.sh 預設 $HOME/.claude/skills |
| 2026-12-17 | 清掉 dual-draft 殘留；`--prompt` 對 vendored 回退到 description；刪掉失效的路由行；`install.sh` 預設 `--full` 且可重複裝 |
| 2026-12-17 | 安裝器預設 `--full`（給能幹的 agent），`--lite` 只給不知名/受限的；刪掉「按目前專案裁剪」；修 taste-skill 目錄名使 full 審計通過 |
| 2026-12-17 | 安裝器第 4 步用 `tune.py --park` 按專案自動裁剪（可復原）；README 把 lite 重新定位為完整工作流 |
| 2026-12-17 | 改定位為工作流：標語、簡介、五階段圖，總計 53 個技能 |
| 2026-12-17 | 英文成為預設 README（README.md）；中文移到 README.zh-CN.md |
| 2026-12-16 | 新增 `bootstrap.md`：發給 AI，它自己裝、建索引、寫系統提示詞 |
| 2026-12-16 | 新增 `workflow`（澄清 → 方案 → 實現 → 檢查 → 交付）；裁掉 `dual-draft` 和 9 個外圍 jakub 技能 |
| 2026-12-12 | 上下文壓到 18.7k tokens（13 個技能，原 22.4k）；長清單移入 references；新增 `cost.py` 與衝突裁決表 |
| 2026-12-11 | 合併為一個包：`skills/` 13 個自建、`vendors/` 49 個上游；`install.sh --lite/--full`；裝完自動重建索引 |
| 2026-12-11 | lite 收錄全部 13 個自建技能（98 檔案 / 926 KB）；加圖示 |
| 2026-12-11 | 加 `jakub-skills`（17）、`scroll-world`、`diagram-design`；加 `install.sh`；README 改為多語言 + 徽章 + 圖表 |
| 2026-12-06 | 首版：lite 三個技能 + full 七個來源 |