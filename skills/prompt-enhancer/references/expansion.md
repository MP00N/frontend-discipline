# Domain Expansion Library

**How to use:** match a domain → read its **Must-answer** list first (those are the gaps that
force guessing) → then sweep the **Dimensions** for anything else missing.

No domain matches → use the generic five: intent · object · constraints · context · format.

**Density target:** the expansion examples below show how thick a filled prompt should be.
Write like the user would talk — concrete values, no filler.

---

## 1. Programming / Dev
**Triggers** — zh: 代码, 函数, 脚本, bug, 报错, 爬虫, 接口, 部署, 优化, 写个 / en: code, function, script, API, debug, deploy, refactor

**Must-answer**
1. Language + version / framework
2. Runtime environment (OS, browser, hardware)
3. What goes in, what comes out
4. Delivery shape: single file / project tree / approach only

**Dimensions** — scope boundaries (what *not* to do) · error handling · dependency limits (stdlib only?) · code style & comments · performance constraints · tests

**Example**
- Raw: `写个爬虫`
- Expanded: `Use Python 3.12 to write a crawler that scrapes titles and links from <target> listing pages, outputs CSV (columns: title, link, timestamp). Use requests + BeautifulSoup, 3 retries with a random UA, respect robots.txt. If rate-limited, sleep 1–2s between requests. Single file, with a __main__ entry point.`

---

## 2. Copywriting
**Triggers** — zh: 文案, 标题, 推文, 小红书, 公众号, 口播, 广告 / en: copy, headline, post, caption, ad, script

**Must-answer**
1. Where it's published (platform decides length and register)
2. Who reads it (age / role / pain point)
3. What the reader should do (CTA)
4. Selling points or keywords that must appear

**Dimensions** — tone (professional / warm / sharp / humorous) · length (words / count) · structure (hook / body / close) · banned words · taboos

**Example**
- Raw: `写个咖啡文案`
- Expanded: `Write 3 Xiaohongshu-style posts promoting coffee. Audience: 25–35 white-collar workers in tier-1 cities. Tone: casual, first person, lightly self-deprecating. 80–120 characters each, open with a hook, close with 3–5 hashtags. Highlight three selling points: cold brew, low acidity, zero sugar. No exaggerated health claims.`

---

## 3. Data Analysis
**Triggers** — zh: 分析, 数据, 报表, 图表, 趋势, 指标, Excel, SQL, 看板 / en: analyze, dataset, report, chart, metric, dashboard

**Must-answer**
1. Where the data comes from; what the fields mean
2. Goal: describe / diagnose / predict / decide
3. Metric definitions and time range
4. The KPIs that matter

**Dimensions** — group-by dimensions and filters · visualisation form · output (conclusions / charts / code) · outlier handling · statistical significance needed?

**Example**
- Raw: `分析下销售数据`
- Expanded: `Analyze full-year 2024 sales from <table>. Goal: find the cause of the YoY decline. Break down by month, region, and category; core metrics are GMV, order count, AOV, return rate. Give 5 key conclusions first, then a table of the top-5 segments by decline contribution, then 2 actionable recommendations. Scope: paid orders only.`

---

## 4. Academic Research
**Triggers** — zh: 论文, 综述, 文献, 研究, 假设, 实验, 引用 / en: paper, literature review, hypothesis, experiment, citation

**Must-answer**
1. Discipline / field
2. Research question or hypothesis
3. Method: qualitative / quantitative / mixed
4. Citation style and language

**Dimensions** — theoretical framework · sample and data · length and structure (IMRaD) · ethics · target journal or venue

**Example**
- Raw: `写个研究计划`
- Expanded: `Write a research proposal on "short-video usage duration and attention in university students", social-science track. Include: research question and hypothesis, theoretical framework (cognitive load theory), method (quantitative survey, n≈300), variables and measurement, sampling plan, ethical considerations, timeline. Follow IMRaD, write in Chinese, cite in GB/T 7714, about 1500 words.`

---

## 5. Marketing / Growth
**Triggers** — zh: 方案, 策划, 活动, 增长, 转化, 投放, 品牌, 运营, 私域 / en: campaign, growth, conversion, funnel, brand, launch

**Must-answer**
1. Objective: acquisition / retention / conversion / brand
2. Target audience
3. Budget and duration
4. Channels

**Dimensions** — core message and differentiation · success metrics · competitor reference · asset list · post-mortem plan

**Example**
- Raw: `做个活动方案`
- Expanded: `Design a 4-week acquisition campaign for <tea brand>. Audience: students and young professionals, 18–28. Budget ¥50k. Channels: Xiaohongshu plus campus activations. Include: theme, mechanics, asset list, channel schedule, conversion funnel, ROI projection, and review metrics. Output as a document with tables.`

---

## 6. Design / Creative
**Triggers** — zh: 设计, logo, 海报, UI, 配色, 排版, 插画, 封面, 落地页 / en: design, logo, poster, UI, palette, layout, landing page

**Must-answer**
1. Type and purpose (logo / poster / UI / cover)
2. Size and platform
3. Style direction
4. Required elements or copy

**Dimensions** — palette and typeface direction · target emotion · reference work · delivery form (rationale / image-gen prompt / code)

**Example**
- Raw: `设计个logo`
- Expanded: `Design a logo for a small-batch pour-over coffee shop. Style: minimal, hand-drawn feel, warm. Palette: brown and off-white. Elements may include a coffee bean / water drop / pour-over silhouette. Must work as a round avatar and a horizontal signboard. Give 3 directions, each with a rationale, palette HEX, and an English prompt usable in an image model.`

---

## 7. Teaching / Learning
**Triggers** — zh: 讲解, 解释, 学习, 教程, 复习, 出题, 入门 / en: explain, tutorial, learn, quiz, curriculum

**Must-answer**
1. Learner level (zero-base / intermediate)
2. Goal: understand / memorise / apply / pass an exam
3. Depth
4. Exercises and answers needed?

**Dimensions** — analogies and examples · length or duration · common misconceptions to call out · diagram descriptions needed?

**Example**
- Raw: `讲讲区块链`
- Expanded: `Explain "what is a blockchain" to an adult with zero background. Goal: they can explain it in their own words and understand how it differs from a normal database. Depth: no cryptography. Use a life analogy (e.g. "the whole class keeping one shared ledger"), give one concrete mini-example, and close with 3 self-check questions and answers. About 600 words, Chinese.`

---

## 8. Life Advice
**Triggers** — zh: 推荐, 建议, 怎么, 怎么办, 规划, 选, 帮我看看 / en: recommend, advice, how to, which, plan

**Must-answer**
1. Concrete situation and constraints
2. Budget / time
3. Options already on the table
4. Concerns or deal-breakers

**Dimensions** — output form (list / comparison table / steps) · decision weights (what matters most) · tolerance for downside

**Example**
- Raw: `推荐个相机`
- Expanded: `Recommend a camera. Use: travel + everyday portraits. Budget: under ¥5000. Beginner; values light weight and good straight-out-of-camera JPEGs (no editing). Used gear is fine. Give a 3-option comparison table (price / weight / colour rendition / drawbacks), then one final recommendation with reasoning.`

---

## 9. Translation
**Triggers** — zh: 翻译, 译成, 中译英, 英译中, 润色英文, 术语 / en: translate, localize, glossary, subtitle

**Must-answer**
1. Source → target language
2. Text purpose (email / paper / subtitle / contract / speech)
3. Register (formal / casual / academic / marketing)
4. Keep the original? Glossary?

**Dimensions** — terminology consistency · localisation vs literal · length or duration limits · multiple versions (literal + idiomatic)?

**Example**
- Raw: `翻译这段话`
- Expanded: `Translate the following Chinese into English for a business email to an overseas client. Register: formal but not stiff. Keep the paragraph structure. Use the attached glossary for technical terms. Give two versions — a literal one and a more idiomatic one — and mark what the idiomatic version changed.`

---

## 10. Résumé / Job Search
**Triggers** — zh: 简历, 求职, 面试, 自我介绍, cover letter, 跳槽 / en: resume, CV, interview, cover letter

**Must-answer**
1. Target role and industry
2. Existing experience (years, role, outcomes)
3. Application channel (portal / referral / recruiter)
4. Language (zh / en / bilingual)

**Dimensions** — length (1 page / 2 pages) · quantifying outcomes · STAR structure? · keyword targeting against the JD · cover letter needed?

**Example**
- Raw: `改下我的简历`
- Expanded: `Improve my résumé for a product-manager role at a large tech company (3 years experience, currently B2B SaaS). Requirements: compress to one page; rewrite each role as "what I did + quantified outcome", adding at least 3 quantifiable numbers; inject keywords from the target JD (below); Chinese résumé, plus an English summary. Annotate the reasoning for each change.`

---

## 11. Product Requirements / PRD
**Triggers** — zh: 需求, PRD, 原型, 功能, 迭代, 用户故事, 验收 / en: PRD, spec, user story, acceptance criteria, feature

**Must-answer**
1. The user problem being solved
2. Target users and usage scenario
3. Core scope (what's in — and explicitly what's out)
4. Success metric

**Dimensions** — user stories and acceptance criteria · edge and error flows · analytics events · dependencies and risks · rollout plan

**Example**
- Raw: `写个需求文档`
- Expanded: `Write a PRD for in-app search. Background: users report they can't find past orders. Goal: reach the target page within 3 taps of searching. Include: user stories, scope (explicitly excluding ranked recommendations), interaction flow, error states (no results / offline), acceptance criteria, analytics event table, dependencies and risks. Output as Markdown with a flow description.`

---

## 12. Legal Documents
**Triggers** — zh: 合同, 协议, 条款, 起诉, 劳动仲裁, 隐私政策 / en: contract, agreement, terms, NDA, privacy policy

**Must-answer**
1. Document type and purpose
2. Parties and their relationship
3. Jurisdiction / governing law
4. Key commercial terms

**Dimensions** — risk callouts · dispute resolution · term and termination · confidentiality and IP · plain-language explanation needed?

**Example**
- Raw: `写个合同`
- Expanded: `Draft a freelance designer agreement. Party A is an individual studio, Party B a freelance designer. Governing law: mainland China. Include: scope and delivery standard, fees and payment milestones, IP ownership (transfers to Party A on delivery), confidentiality, termination conditions, breach and dispute resolution (arbitration venue specified). Chinese text, with a plain-language note after each clause.`

> Note: for actual legal advice, expansion only sharpens the question. It does not replace a lawyer.
