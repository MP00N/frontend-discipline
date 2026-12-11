<p align="center"><img src="assets/logo.svg" width="120" alt="Frontend Discipline"></p>

# Frontend Discipline

![license](https://img.shields.io/badge/license-MIT-blue)
![skills](https://img.shields.io/badge/skills-4%20lite%20%2F%2049%20full-green)
![size](https://img.shields.io/badge/size-101%20KB%20%2F%2013%20MB-lightgrey)
![lang](https://img.shields.io/badge/lang-zh%20%7C%20zh--TW%20%7C%20en-informational)

**給 AI 編碼代理裝一套前端規範：讓它不只「能寫」，還寫得像人做的。**

[简体中文](README.md) | 繁體中文 | [English](README.en.md)

---

## 這是什麼

AI 寫前端不缺能力，缺三樣東西：**動效、手感、可判定的底線**。
這個倉庫把這三樣做成可載入的技能，分兩個檔位：能在任何環境跑的精簡版，和上游原檔案全收的完整版。

不解決的事：**審美方向**（要不要大膽、要不要極簡）不歸這裡管，那是 `frontend-design` 那類技能的活。

```mermaid
flowchart LR
    A[AI 產物看著像 AI] --> B{缺哪一層}
    B -->|會不會動| M[web-motion<br/>better-motion]
    B -->|細不細| P[ui-polish<br/>better-ui / better-typography]
    B -->|有沒有硬傷| A11Y[ui-a11y-rules<br/>better-accessibility]
    B -->|方向對不對| F[frontend-design<br/>不由本倉庫提供]
```

---

## 目錄

- [快速開始](#快速開始)
- [兩個版本](#兩個版本)
- [精簡版裡有什麼](#精簡版裡有什麼)
- [完整版裡有什麼](#完整版裡有什麼)
- [我要做 X，用哪個](#我要做-x用哪個)
- [目錄結構](#目錄結構)
- [工作原理](#工作原理)
- [環境相容性](#環境相容性)
- [驗證記錄](#驗證記錄)
- [已知限制](#已知限制)
- [常見問題](#常見問題)
- [許可](#許可)

---

## 快速開始

```bash
git clone https://github.com/MP00N/frontend-discipline.git
cd frontend-discipline

# 精簡版：9 個檔案，零依賴
cp -r lite/skills/* /skills/

# 完整版：49 個技能，必須用腳本裝（各倉庫佈局不同）
sh full/install.sh /skills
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
| 體積 | 101 KB | 約 13 MB |
| 檔案數 | 11 | 780+ |
| 技能數 | 4 | 49 |
| 語言 | 中文 | 原語言（英文為主） |
| 執行期依賴 | 無（python3 可選） | 部分需 node / npx / 瀏覽器 / API key |
| 內容性質 | 重寫的規則 + 可執行腳本 | 上游原檔案，一字未改 |
| 適合 | 手機端、受限沙盒、只要結論 | 完整環境、要高保真、要查配方 |
| 短板 | 細節密度不如上游 | 一半技能在受限環境跑不動 |

兩者可以同時裝，目錄名不衝突。**選不出來就先裝 lite。**

---

## 精簡版裡有什麼

四個技能，共 11 個檔案。每個回答一個具體問題，不做審美判斷。

| 技能 | 回答什麼問題 | 形態 |
| --- | --- | --- |
| `ui-polish` | 為什麼這個介面「差一口氣」 | 可逐條打勾的清單：同心圓角、陰影疊層、命中區、時長表 |
| `ui-a11y-rules` | 無障礙過不過 | 二值判斷 + `檔案:行 / 規則 / 改法` 表格 |
| `web-motion` | 有審美但寫不出動效 | 24 個動作 + 時序語法 + 兩個可跑腳本 |
| `ai-slop-zh` | 文字一眼是 AI 寫的 | 四類病灶 + 黑名單 + 可跑的掃描腳本 |

### `web-motion` 的兩個腳本

```console
$ python3 spring_linear.py 320 26 1
stiffness=320  damping=26  mass=1
damping ratio zeta = 0.727  -> 輕微過衝，最像好用 UI 的手感
settle time ~ 478 ms   using 478 ms, 24 stops
overshoot ~ 3.6%
transition: transform 478ms linear(...);
```

| 腳本 | 作用 | 查什麼 |
| --- | --- | --- |
| `motion_audit.py` | 靜態審計 | `transition: all`、動畫佈局屬性、缺減動效、無限動畫、`transitionend` 串狀態、重模糊等 10 類 |
| `spring_linear.py` | 彈簧 → CSS `linear()` | 阻尼比、過衝百分比、穩定時間，四個預設 `ui` / `pop` / `drag` / `wild` |

兩者都不依賴瀏覽器，不連網。

### 動效的五條硬規則

1. 加速度製造速度感，等速不會。
2. 資訊落定後留 300~500ms 靜默，否則讀不到。
3. 一種手法全頁只當一次主角。
4. 元素飛入必須落在佈局裡的真實槽位。
5. 必須可打斷：不用 `animation-fill-mode: forwards` 排隊。

---

## 完整版裡有什麼

十個上游來源，原檔案，一字未改。每個目錄保留各自的 `LICENSE`。

| 目錄 | 上游 | 許可 | 技能數 | 主要內容 |
| --- | --- | --- | --- | --- |
| `jakub-skills` | jakubkrehel/skills | MIT | 17 | motion / typography / colors / layout / accessibility / ui / writing / review |
| `emil-skills` | emilkowalski/skills | MIT | 21 | animate / choreograph / gestures / apple-design / review-animations |
| `diagram-design` | cathrynlavery/diagram-design | MIT | 1 | 54 類圖表，HTML/SVG 直出 |
| `uizze` | uizze/uizze | MIT | 5 | ui-design / anti-ui-slop / ui-radar |
| `impeccable` | pbakaus/impeccable | Apache-2.0 | 1 | 主檔案 + 45 份 reference |
| `taste-skill` | Leonxlnx/taste-skill | MIT | 1 | 公司官網 / 落地頁（不含 100 MB 素材） |
| `video-shotcraft` | Vincentwei1021/video-shotcraft | Apache-2.0 | 1 | 124 張鏡頭配方卡 + 審美判例 |
| `scroll-world` | oso95/scroll-world | MIT | 1 | 3D 滾動運鏡（需 Higgsfield） |
| `make-interfaces-feel-better` | jakubkrehel/make-interfaces-feel-better | MIT | 1 | 舊版單技能，12 KB，查得快 |
| `vercel-web-interface-guidelines` | vercel-labs/web-interface-guidelines | MIT | 0 | 8 KB 硬規則清單，不是技能 |

三個值得單獨說：

**`jakub-skills` 最值得裝。** 17 個技能裡 `better-motion`、`better-typography`、`better-colors`、`better-layout`、`better-accessibility` 正好補齊精簡版覆蓋不到的層，而且每條給具體數值，不說「應該更好看」。

**`emil-skills` 是動效權威。** 作者是前 Linear / Vercel 的設計工程師。注意其中 `remove-animations`——**刪動效**也是一個技能。

**`diagram-design` 出圖能力最強。** 從流程圖、時序圖、ER 圖到桑基圖、甘特圖、Wardley map。`export_png.py` / `export_pdf.py` 需要 playwright 或 inkscape，沒有就只出 SVG / HTML。

---

## 我要做 X，用哪個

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
| 只審這個 PR 引入的問題 | `interface-review` | full |
| 手機到桌面逐寬度審 | `viewport-audit` | full |
| 按 Figma 還原 | `build-design` | full |
| 畫架構圖 / 甘特圖 | `diagram-design` | full |
| 3D 飛行式滾動落地頁 | `scroll-world` | full（需帳號） |
| 做公司官網 | `taste-skill` | full |

---

## 目錄結構

```
frontend-discipline/
├── README.md                 簡體中文（主檔案）
├── README.zh-TW.md           繁體中文
├── README.en.md              English
├── LICENSE                   本倉庫自己的文字（MIT）
│
├── lite/                     精簡版：101 KB / 11 檔案
│   ├── README.md
│   └── skills/
│       ├── ui-polish/        手感：圓角、陰影、命中區、時長
│       │   ├── SKILL.md
│       │   └── references/motion.md
│       ├── ui-a11y-rules/    無障礙與互動硬規則
│       │   └── SKILL.md
│       ├── web-motion/       動效：動作庫 + 時序 + 兩個腳本
│       │   ├── SKILL.md
│       │   ├── references/{grammar,moves,verify}.md
│       │   └── scripts/{motion_audit,spring_linear}.py
│       └── ai-slop-zh/       中文 AI 腔黑名單 + 掃描腳本
│           ├── SKILL.md
│           └── scripts/slop_audit.py
│
├── full/                     完整版：13 MB / 780+ 檔案
│   ├── install.sh            各倉庫佈局不同，必須用它裝
│   ├── NOTICE.md             來源與許可
│   └── vendors/              10 個上游來源，原樣
│       ├── jakub-skills/         17 個技能
│       ├── emil-skills/          21 個技能
│       ├── uizze/                5 個技能
│       ├── diagram-design/       54 類圖表
│       ├── impeccable/           主檔案 + 45 份 reference
│       ├── taste-skill/          落地頁規則（無素材）
│       ├── video-shotcraft/      124 張鏡頭卡
│       ├── scroll-world/         3D 滾動
│       ├── make-interfaces-feel-better/
│       └── vercel-web-interface-guidelines/
│
├── patches/                  給別的專案打的補丁（與技能無關）
└── fetch{,2,3}.py            抓取工具
```

---

## 工作原理

```mermaid
flowchart TD
    R[倉庫] --> L[lite<br/>9 檔案 零依賴]
    R --> F[full<br/>10 個上游 原樣]
    L --> S1[ui-polish]
    L --> S2[ui-a11y-rules]
    L --> S3[web-motion<br/>+ 兩個 python 腳本]
    F --> V1[jakub-skills 17]
    F --> V2[emil-skills 21]
    F --> V3[diagram-design 1]
    S3 --> A[掃描 src/<br/>退出碼 0/1]
    S1 --> B[/skills 目錄]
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
| 兩個 python 腳本 | python3 | 正常（stdlib，無第三方依賴） |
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
| `install.sh` 裝到空目錄 | ✅ 已驗證 | 得到 49 個 `SKILL.md` |
| 三個 lite 技能可被載入 | ✅ 已驗證 | 實際呼叫返回全文 |
| 真機掉幀 / Safari 差異 | ❌ 未驗證 | 無裝置 |
| `scroll-world` 端到端出片 | ❌ 未驗證 | 無 Higgsfield 帳號 |
| `diagram-design` PNG/PDF 匯出 | ❌ 未驗證 | 無 playwright / inkscape |

---

## 已知限制

| 限制 | 觸發條件 | 怎麼繞過 |
| --- | --- | --- |
| 多語言版本要手動同步 | 改了主檔案結構 | 三版同批改；詞表見 `github-readme` 技能 |
| 完整版不能整體拷貝 | 直接用 `cp -r full/vendors/*` | 用 `install.sh`，它按倉庫佈局逐個映射 |
| 精簡版細節少於上游 | 需要具體配方時 | 裝 full 的 `better-*` 系列 |
| 部分技能依賴執行期 | 環境不支援 hooks / npx | 只讀 `SKILL.md` 的規則部分 |

---

## 常見問題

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

- 本倉庫自己的文字（`lite/`、各 README、NOTICE）：MIT，見 [LICENSE](LICENSE)。
- `full/vendors/` 下每個目錄保留上游 `LICENSE`，以各自許可為準。
- 這是 curation，不是原創作品集。原作者署名見 [full/NOTICE.md](full/NOTICE.md)。

抓取日期：2026-12-06。上游會繼續更新，本包不跟隨。

---

## 更新記錄

| 日期 | 變更 |
| --- | --- |
| 2026-12-11 | 精簡版加入 `ai-slop-zh`（4 個技能 / 11 檔案）；加圖示 |
| 2026-12-11 | 加 `jakub-skills`（17）、`scroll-world`、`diagram-design`；補 `install.sh`；README 改為多語言 + 徽章 + 圖表格式 |
| 2026-12-06 | 首版：精簡版三個技能 + 完整版七個來源 |