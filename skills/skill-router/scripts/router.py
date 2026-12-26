#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
skill-router index generator.

Scans the skills root for */SKILL.md, extracts each skill's name and description, and
regenerates the index block inside this skill's SKILL.md.

The index cannot invent a skill and cannot miss one - it is derived from what is actually
on disk. What it cannot derive is the one-line "load when" summary, which is hand-written
in WHEN below. A skill with no WHEN entry is reported as UNMAPPED rather than guessed at.

Commands:
    router.py --list       print the index without writing anything
    router.py --check      exit 1 if the index in SKILL.md is stale
    router.py --refresh    rewrite the index block in SKILL.md
"""
import argparse
import hashlib
import os
import re
import sys

DEFAULT_SKILLS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SELF = "skill-router"
BEGIN = "<!-- BEGIN INDEX -->"
END = "<!-- END INDEX -->"

# Hand-written one-line trigger for each skill. A skill without an entry is flagged
# UNMAPPED - the generator refuses to invent a trigger condition.
WHEN = {
    "prompt-enhancer": "用户的话太短 / 太模糊 / 有错别字 / 句子读不通 / 需求啰嗦",
    "coding-standard": "写代码前先理清需求：需求含糊、空词、要动两个以上文件；任何多文件任务的起点",
    "code-guardian": "写完或改完代码、做页面或 UI，需要自检",
    "skill-guard": "有人要改 / 删 / 审计 skill",
    "skill-router": "（本 skill，已在上下文中 —— 不需要再加载）",
    "frontend-design": "做页面 / UI / 前端视觉，需要审美方向、字体层级与配色决策",
    "canvas-design": "要海报、静态视觉、图片或 PDF 设计稿",
    "theme-factory": "要给页面 / 文档 / 幻灯片套一套现成配色与字体主题",
    "git-love": "写代码要提交、写 commit message、开分支、解冲突、回滚 / 撤销",
    "ui-polish": "**新建或重做界面**时先取值（圆角/阴影/间距/时长）；或页面能用但说不出哪里别扭；只调细节手感（不写动效实现）",
    "ui-a11y-rules": "**任何界面交付前必须过一遍**无障碍与交互硬规则；或上线前审查",
    "web-motion": "**新建或重做界面**（没动效 = 只做一半）；要写动效 / 入场 / 转场 / 滚动联动 / 拖拽惯性，或页面动起来像 PPT",
    "better-accessibility": "审并修键盘 / 焦点 / ARIA / 表单 / 读屏 / 缩放，对齐 WCAG 2.2",
    "better-colors": "生成调色板、命名语义 token、格式转换、核算对比度",
    "better-interface": "对一个屏幕 / 流程 / 整站做综合评审，出一份排序报告",
    "better-layout": "分组、对齐、阅读顺序、响应式与译文字符留白",
    "better-motion": "决定该不该动，并给时长 / 缓动 / 缩放 / 距离的具体值",
    "better-typography": "字阶、间距、字体特性、换行截断与标点",
    "better-ui": "圆角、光学对齐、阴影、图标状态的具体取值",
    "better-writing": "界面文案：标签、报错、空状态、确认语",
    "scroll-world": "做滚动运镜（飞行穿越式）落地页，需要 Higgsfield 出图",
    "diagram-design": "出架构 / 流程 / 时序 / ER / 甘特 / Sankey 等 54 类图表",
    "github-readme": "写或重写 GitHub README、加徽章 / 架构图 / 多语言、或审现有 README 结构",
    "workflow": "任何要动代码 / 改文档 / 交付产品的任务——先走这张表，再按阶段加载别的技能",
    "ai-slop-zh": "文字一眼是 AI 写的、满篇「我记住了 / 比刚才稳 / 心跳漏了一拍」，或要写人话文案",
    "motion-quality": "写或改前端动效实现、动效验收、拖拽/吸附手感问题、CSS-JS 质量体检、静态资源交付策略",
    "animate": "从零写一个动画，决定要不要动 / 用哪条曲线和时长 / 怎么被打断",
    "animate-expo": "在 React Native / Expo 里做动画（同一套决策顺序，Expo 版）",
    "animation-performance": "动画卡顿 / 掉帧 / 抖动，要查清原因并留在帧预算内",
    "animation-vocabulary": "问「这个动效叫什么」：把模糊描述换成标准术语",
    "anti-ui-slop": "要防住模板化 AI 界面：定设计契约、补状态、跑收尾门禁",
    "apple-design": "做或审手势驱动界面：弹簧、拖拽 / 滑动 / 底部弹层、可中断转场",
    "ask-emil": "在 emil 那组技能里不知道用哪个时（只限 emil 组，不替代 skill-router）",
    "ask-sonner": "用 Sonner 的 React toast：安装接线、promise / loading toast、样式与定位",
    "break-ui": "用最坏数据压测界面：超长名字、不可断邮箱、缺字段、零条、非拉丁文、emoji",
    "choreograph": "多个元素一起动：谁先谁后、重叠多少、什么不动",
    "design-taste-frontend": "做公司官网 / 落地页，要一套完整审美与文案体系",
    "emil-design-eng": "UI 组件的交互与打磨：按压 / hover、弹层、细节手感",
    "find-animation-opportunities": "找哪些地方该动而没动（只提建议，不改代码）",
    "fix-layout-shift": "内容跳动、字体加载闪、图片占位缺失、数字变化挤宽度",
    "gestures": "做拖拽 / 滑动 / 弹层手势：1:1 跟手、可中断",
    "image-to-ui": "照着截图 / 设计稿 1:1 还原成界面，渲染对比再修",
    "impeccable": "设计 / 重做 / 评审 / 打磨一个前端界面：落地页、仪表盘、表单、空状态",
    "improve-animations": "把现有动效代码做一次有优先级的审计与改进计划（只读）",
    "learn-taste": "把这次设计上的纠正沉淀成规则：DESIGN.md、项目技能或 lint",
    "make-interfaces-feel-better": "界面能用但手感不对：圆角、阴影、光学对齐、按压态",
    "mobile-native": "网页在手机上要像原生应用：粘滞 hover、点击高亮、100vh、输入缩放",
    "pick-ui-library": "给前端任务挑库：组件原语、toast、抽屉、命令面板、图表、拖拽、状态",
    "prototype": "要几个真正不同的版本并排对比，挑一个留下来",
    "remove-animations": "找出不该有的动效并删掉（键盘操作、高频界面、纯装饰）",
    "review-animations": "审动画代码够不够好，默认挑刺，不轻易放行",
    "ui-design": "用真实产品截图做 UI / UX 设计、布局、设计系统与改版",
    "ui-radar": "找真实 UI 参考：同类应用、流程、布局、组件、交互状态",
    "uizze-ui": "用 Uizze 的案例与资源做 UI/UX：设计系统、字体、图标、交互",
    "video-shotcraft": "做产品视频：Remotion、真实页面录制、分镜卡、节拍与音效",
    "modern-web-guidance": "写 HTML/CSS/客户端 JS 前先查现代 Web 最佳实践（弹窗、容器查询、视图过渡、滚动动画、表单、性能、可访问性）",
    "hallmark": "要做一个看起来不像 AI 生成的网站 / 新页面：硬性底线 + 明确的设计方向",
    "ui-ux-pro-max": "要选设计风格 / 配色 / 字体搭配 / UX 规则 / 图标 / 图表类型，或按技术栈查 UI 实现",
    "frontend-slides": "做 HTML 演示文稿，或把 PPT 转成网页",
    "archify": "把需求 / Mermaid / 代码画成架构图、流程图、时序图、ERD、类图、甘特图",
    "write-swift": "写现代 Swift：值类型、Swift 6 并发安全、协议与泛型、Swift Testing",
}

# Overrides used when generating the paste-ready injection prompt. The index row for
# skill-router says "do not load", which is right inside the index but wrong in the
# injection text, where loading it first is the entire point.
PROMPT_WHEN = {
    "skill-router": "任何非平凡请求 —— 先加载它，它会给出完整索引",
}

# Display order for the generated prompt: router first, then the rest.
PROMPT_ORDER = [
    "skill-router", "workflow", "prompt-enhancer", "coding-standard",
    "code-guardian", "skill-guard",
]

# 做界面时必须遵守的硬基线。直接印在注入块里，不依赖模型去加载某个技能 ——
# 只要它要写 UI，这些数字就是地板，加载了技能只会更严，不会更松。
UI_BASELINE = """【硬性】UI 基线。做任何界面都必须逐条满足，不加载任何技能也必须满足：
- 间距只用 4/8/12/16/24/32/48/64；圆角只用 6/8/12/9999 一套；不要 13px/17px 这种数
- 字号 12/14/16/20/25/31/39；字重只用 400/500/600；正文 >=14px，行高 1.6~1.7
- 颜色走语义 token（bg/surface/border/text/primary），不写裸 hex；正文对比度 >=4.5:1；
  不用 #000 配 #fff（用 #18181B 配 #FAFAFA）
- 一屏最多一个主按钮（实心）；主色只出现在主按钮/链接/当前选中/错误
- 阴影最多一层柔和（0 4px 12px rgb(0 0 0/.08)）；边框与阴影二选一，不叠加
- 命中区 >=44x44（移动端）；数字用 font-variant-numeric: tabular-nums
- 动效：反馈 100~150ms、弹层 150~200ms、入场 200~300ms、出场为入场的 70~80%；
  只动 transform/opacity/filter；入场 ease-out、出场 ease-in（别用 ease）；
  必带 prefers-reduced-motion；一屏只一个主角动效；必须可中断
- 空状态写"一句事实 + 一个动作"，不写 "No data"
- 禁止：中文正文 text-align: justify、标题末尾句号、同段三种以上字号
- 通用组件先查库再手写：toast(Sonner)/命令面板(cmdk)/验证码(input-otp)/数字滚动(NumberFlow)/
  轮播(Embla)/拖拽(dnd-kit)/日历(DayPicker)/上传(Dropzone)/表格(TanStack)/浮层(Floating UI)
- 写完后自己过一遍 ui-a11y-rules 与 code-guardian，不要只交一个能跑的页面"""

UI_CHAIN = """【强制】UI 任务的技能链。按序执行，不受"最多两个"限制：
1. 定方向：frontend-design（装了就用）
2. 写之前：ui-polish（取值）+ web-motion（动效）
3. 写之后：ui-a11y-rules + code-guardian
4. 有动效：motion-quality 门禁

四条全部走完才算交付完成。只加载 ui-polish 一个就开写 = 漏了方向与动效，产出必然又丑又死，视为未完成。

【不得省略】用户没有明确说出"跳过/只做一步/先别管这些"时，以上四步一步都不能少。
"用户没提要求"不等于"可以不做"。默认是全趟，不是选项。
跳过任一步，必须在交付里逐条写明：跳了哪一步、为什么、用户是否明确要求跳过。
用户没明说而漏步 = 违规交付，不是省事。"""

# 注入块里补一条自建优先的裁决（full 档同时装了 better-* 等上游同功能技能）
OWN_FIRST = """【自建优先】同一个功能有两份技能时，用自建的那份，上游只取具体数值与配方：
ui-polish > better-ui / better-typography；web-motion > better-motion；
motion-quality > 上游动画技能；coding-standard > 上游流程类技能。"""


# ---------------------------------------------------------------- parsing

def parse_frontmatter(text):
    """Minimal YAML frontmatter reader. Handles `key: value` and `key: >-` folded blocks."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}

    keys, cur, buf = {}, None, []
    for line in m.group(1).splitlines():
        if re.match(r"^[A-Za-z_][\w-]*:", line):
            if cur is not None:
                keys[cur] = _clean(buf)
            key, value = line.split(":", 1)
            cur, buf = key.strip(), [value.strip()]
        else:
            buf.append(line.strip())
    if cur is not None:
        keys[cur] = _clean(buf)
    return keys


def _clean(buf):
    parts = [p for p in buf if p]
    if parts and parts[0] in (">-", ">", "|", "|-"):
        parts = parts[1:]
    text = " ".join(parts).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        text = text[1:-1]
    return text


def scan_skills(root):
    skills = []
    if not os.path.isdir(root):
        return skills
    for entry in sorted(os.listdir(root)):
        path = os.path.join(root, entry, "SKILL.md")
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            continue
        fm = parse_frontmatter(text)
        skills.append({
            "dir": entry,
            "name": fm.get("name", entry),
            "description": fm.get("description", ""),
            "path": path,
        })
    return skills


def fingerprint(skills):
    lines = ["%s|%s" % (s["name"], s["description"]) for s in sorted(skills, key=lambda x: x["name"])]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------- rendering

def trigger_for(skill):
    """手写的触发行；上游技能没写时退回它的 description 首句（只对 .vendored 放宽）。

    2026-12-19: every shipped skill (13 authored + 40 vendored) now has a WHEN entry, so
    the vendored fallback below is unreachable for the current set. It stays as a safety
    net for a newly added upstream skill - if it ever starts firing, `--audit` reports it
    via audit_when_coverage() instead of silently showing a truncated description.
    """
    when = WHEN.get(skill["name"])
    if when:
        return when
    base = os.path.dirname(skill["path"])
    if os.path.isfile(os.path.join(base, ".vendored")):
        text = " ".join(skill["description"].split())
        return (text[:78] + "…") if len(text) > 78 else text
    return None


def audit_when_coverage(skills):
    """Skills that would fall back to a truncated description because they have no WHEN."""
    return sorted(s["name"] for s in skills
                  if WHEN.get(s["name"]) is None
                  and os.path.isfile(os.path.join(os.path.dirname(s["path"]), ".vendored")))


def render_index(skills, root):
    rows = []
    unmapped = []
    for s in sorted(skills, key=lambda x: x["name"]):
        when = trigger_for(s)
        if when is None:
            unmapped.append(s["name"])
            when = "**UNMAPPED — add a WHEN entry in router.py**"
        rows.append((s["name"], when))

    out = []
    out.append("| Skill | Load when |")
    out.append("| --- | --- |")
    for name, when in rows:
        out.append("| `%s` | %s |" % (name, when))
    out.append("")
    # No timestamp here on purpose. The fingerprint already identifies the content, and a
    # timestamp makes the index compare unequal to itself one minute later - a check that
    # always reports stale is a check that gets ignored.
    out.append("_%d skill(s) · fingerprint %s_"
               % (len(skills), fingerprint(skills)))
    if unmapped:
        out.append("")
        out.append("> **UNMAPPED:** %s — present in `%s` but has no trigger line."
                   % (", ".join("`%s`" % u for u in unmapped), root))
    return "\n".join(out)


def read_block(text):
    if BEGIN not in text or END not in text:
        return None
    start = text.index(BEGIN) + len(BEGIN)
    end = text.index(END)
    return text[start:end].strip()


# ---------------------------------------------------------------- commands

def cmd_list(args, skills):
    print(render_index(skills, args.skills))
    return 0


def cmd_check(args, skills):
    self_md = os.path.join(args.skills, SELF, "SKILL.md")
    if not os.path.isfile(self_md):
        print("could not find %s" % self_md, file=sys.stderr)
        return 2
    with open(self_md, encoding="utf-8") as fh:
        text = fh.read()

    current = read_block(text)
    if current is None:
        print("[STALE] no index block found in %s" % self_md)
        print("        run: router.py --refresh")
        return 1

    expected = render_index(skills, args.skills).strip()
    if current != expected:
        print("[STALE] the index does not match what is on disk under %s" % args.skills)
        print()
        print("--- in SKILL.md ---")
        print(current[:600])
        print()
        print("--- on disk ---")
        print(expected[:600])
        print()
        print("run: router.py --refresh")
        return 1

    print("[CURRENT] %d skill(s), fingerprint %s" % (len(skills), fingerprint(skills)))
    return 0


def cmd_refresh(args, skills):
    self_md = os.path.join(args.skills, SELF, "SKILL.md")
    if not os.path.isfile(self_md):
        print("could not find %s" % self_md, file=sys.stderr)
        return 2
    with open(self_md, encoding="utf-8") as fh:
        text = fh.read()

    if BEGIN not in text or END not in text:
        print("index markers missing from %s" % self_md, file=sys.stderr)
        print("expected both %s and %s" % (BEGIN, END), file=sys.stderr)
        return 2

    body = render_index(skills, args.skills)
    start = text.index(BEGIN) + len(BEGIN)
    end = text.index(END)
    new_text = text[:start] + "\n" + body + "\n" + text[end:]

    if new_text == text:
        print("[UNCHANGED] index already current (%d skill(s))" % len(skills))
        return 0

    try:
        with open(self_md, "w", encoding="utf-8") as fh:
            fh.write(new_text)
        # Read it back. A write that reports success is not evidence the bytes landed -
        # this directory has been rolled back by the host application before.
        with open(self_md, encoding="utf-8") as fh:
            actual = fh.read()
    except OSError as exc:
        print("could not write %s: %s" % (self_md, exc), file=sys.stderr)
        return 2

    if actual != new_text:
        print("the index did not land: wrote %d bytes, read %d"
              % (len(new_text), len(actual)), file=sys.stderr)
        print("something is rewriting this directory", file=sys.stderr)
        return 2

    print("refreshed index in %s  (read back and confirmed)" % self_md)
    print("%d skill(s) · fingerprint %s" % (len(skills), fingerprint(skills)))

    unmapped = [s["name"] for s in skills if trigger_for(s) is None]
    if unmapped:
        print()
        print("[UNMAPPED] %s" % ", ".join(unmapped))
        print("These skills exist but have no trigger line in WHEN (inside router.py).")
        print("Add one, then refresh again. The generator will not invent it.")
    return 0


def cmd_prompt(args, skills):
    """Emit a paste-ready instruction block, generated from what is actually installed."""
    names = [s["name"] for s in skills]
    ordered = [n for n in PROMPT_ORDER if n in names]
    ordered += sorted(n for n in names if n not in PROMPT_ORDER)

    print("【强制】调用规则。请求命中下列任一条件时，必须先 use_skill 载入对应技能再动手，"
          "不得先写代码再补加载。都不命中才可以直接回答。没有「懒得载」这个选项。")
    print("【强制】顺序：多文件/写代码 → 先 coding-standard（preflight）；涉及动效实现或验收 → motion-quality")
    print("【裁决】动效实现归 motion-quality，ui-polish 只做细节手感；两者都命中时先加载 motion-quality。")
    print("【裁决】写法归 web-motion（动作库 / 时序语法），门禁归 motion-quality（先写后验，不许拿门禁当写法）；两者都命中时先 web-motion 再 motion-quality。")
    if any(n in names for n in ("better-ui", "better-typography", "better-motion",
                                "animate", "impeccable", "design-taste-frontend")):
        print(OWN_FIRST)
    print("【上限】非 UI 任务一次最多两个；UI 任务走下面的强制链，必须全部走完，不受此限。")
    print()
    print(UI_BASELINE)
    print()
    print(UI_CHAIN)
    print()
    print("【总规则】用户没有明确说「跳过」，就必须按 workflow 五阶段 + 上面的 UI 链跑全趟。"
          "少跑一步必须在交付里点名；不点名就当成没做，交付不成立。")
    width = max(len(n) for n in ordered) + 2
    by_name = {s["name"]: s for s in skills}
    for n in ordered:
        when = PROMPT_WHEN.get(n) or WHEN.get(n)
        if not when:
            when = trigger_for(by_name[n]) or "**UNMAPPED — add a WHEN entry**"
        print("- %s%s" % (n.ljust(width), when))
    return 0


def managed_names(skills_root=None):
    """Names this pack owns: the .frontend-discipline manifest written by install.sh.

    Returns None when there is no manifest (a hand-assembled tree). In that case
    is_managed() falls back to: listed in WHEN, vendored, or a known built-in.
    """
    root = skills_root or DEFAULT_SKILLS
    man = os.path.join(root, ".frontend-discipline")
    if not os.path.isfile(man):
        return None
    names = set()
    for line in open(man, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("mode=") and not line.startswith("source="):
            names.add(line)
    return names


def is_managed(skill, managed):
    """Is this skill ours to police?

    Authored skills only. Upstream (.vendored) files are not ours to lint - they are
    copied verbatim - and third-party skills the user added (bt-*, their own) are not in
    the manifest and are skipped rather than failed.
    """
    if os.path.isfile(os.path.join(os.path.dirname(skill["path"]), ".vendored")):
        return False
    if managed is not None:
        return skill["dir"] in managed
    return skill["dir"] in WHEN or skill["dir"] in BUILTIN_MAYBE


def audit_frontmatter(skill, text, root=None):
    """Frontmatter conformance: parses, name matches, description present and in range."""
    problems = []
    fm = parse_frontmatter(text)
    if not fm:
        return ["frontmatter missing or unparseable"]

    if fm.get("name") != skill["dir"]:
        problems.append("name %r != directory %r" % (fm.get("name"), skill["dir"]))

    desc = fm.get("description", "")
    if not desc:
        problems.append("description missing")
    elif len(desc) > 1024:
        problems.append("description is %d chars (limit 1024)" % len(desc))
    elif len(desc) < 20:
        problems.append("description is %d chars (too short to route on)" % len(desc))

    # 只有本包自己的技能强制要有 WHEN。上游搬运的（.vendored）和用户自己装的
    # （不在 .frontend-discipline 清单里）不归本包管，缺 WHEN 只是 NOTE。
    if skill["dir"] not in WHEN and is_managed(skill, managed_names(root)):
        problems.append("no WHEN trigger line in router.py")
    return problems


def audit_links(skill, body):
    """Every linked file must exist, every referenced script must exist and be runnable."""
    problems = []
    base = os.path.dirname(skill["path"])
    links = re.findall(r"\]\(([^)]+)\)", body)

    for link in links:
        # 锚点与查询串不是路径；外链不归这里管（上游技能大量用 file.md#anchor）
        target = link.split("#", 1)[0].split("?", 1)[0]
        if not target or "://" in link or link.startswith("mailto:"):
            continue
        if not os.path.exists(os.path.join(base, target)):
            problems.append("broken link: %s" % link)

    if os.path.isfile(os.path.join(base, ".vendored")):
        return problems  # upstream files are unmodified; their links are not ours to enforce
    for name in sorted(set(re.findall(r"scripts/[\w-]+\.py", body))):
        spath = os.path.join(base, name)
        if not os.path.exists(spath):
            problems.append("missing script: %s" % name)
        elif not os.access(spath, os.X_OK):
            problems.append("script not executable: %s" % name)
    return problems


def audit_reference_depth(skill, body):
    """References must not chain to other references - use_skill only follows SKILL.md."""
    problems = []
    base = os.path.dirname(skill["path"])
    # 上游原样搬运的技能带 .vendored：参考文件内部的互链不改，规则只约束本机自己写的
    if os.path.isfile(os.path.join(base, ".vendored")):
        return problems

    for link in re.findall(r"\]\(([^)]+)\)", body):
        if not link.startswith("references/"):
            continue
        ref = os.path.join(base, link)
        if not os.path.isfile(ref):
            continue
        try:
            with open(ref, encoding="utf-8") as fh:
                ref_text = fh.read()
        except OSError:
            continue
        for nested in re.findall(r"\]\(([^)]+)\)", ref_text):
            if nested.endswith(".md"):
                problems.append("reference chains to another reference: %s -> %s"
                                % (link, nested))
    return problems


def audit_skill(skill, root=None):
    """Format conformance checks for one skill. Returns a list of problems."""
    try:
        with open(skill["path"], encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        return ["cannot read: %s" % exc]

    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    body = text[m.end():] if m else text

    return (audit_frontmatter(skill, text, root)
            + audit_links(skill, body)
            + audit_reference_depth(skill, body))


def audit_coverage(skills, selftest_name="selftest.py", root=None):
    """Every script should appear in the self-test.

    An untested script has no regression protection: the next edit to it is a guess.
    """
    harness_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), selftest_name)
    if not os.path.isfile(harness_path):
        return ["self-test harness not found: %s" % harness_path]

    with open(harness_path, encoding="utf-8") as fh:
        harness = fh.read()

    managed = managed_names(root)
    problems = []
    for s in skills:
        if not is_managed(s, managed):
            continue  # third-party skill: its scripts are not our test suite's business
        script_dir = os.path.join(os.path.dirname(s["path"]), "scripts")
        if not os.path.isdir(script_dir):
            continue
        for name in sorted(os.listdir(script_dir)):
            if not name.endswith(".py") or name == selftest_name:
                continue
            if name not in harness:
                problems.append("not covered by the self-test: %s/%s" % (s["dir"], name))
    return problems


# Built-in Anthropic skills that may be present in the host but are not shipped here.
BUILTIN_MAYBE = {"frontend-design", "canvas-design", "theme-factory"}


def builtin_absent(skills):
    """Built-in keys that are exempt from the dead-key check but are not installed here."""
    present = {s["name"] for s in skills}
    return sorted(k for k in BUILTIN_MAYBE if k not in present)


def vendored_names(skills_root):
    """Skill names that exist in a sibling vendors/ tree (repo layout), by frontmatter name."""
    vendors = os.path.join(os.path.dirname(os.path.abspath(skills_root)), "vendors")
    names = set()
    if not os.path.isdir(vendors):
        return None
    for dirpath, _, files in os.walk(vendors):
        if "SKILL.md" in files:
            try:
                fm = parse_frontmatter(open(os.path.join(dirpath, "SKILL.md"),
                                            encoding="utf-8").read())
            except OSError:
                continue
            names.add(fm.get("name") or os.path.basename(dirpath))
    return names


def cmd_audit(args, skills):
    print("=== skill audit ===")
    print("root %s · %d skill(s)" % (args.skills, len(skills)))
    print()

    failed = 0
    by_name = {}
    for s in skills:
        by_name.setdefault(s["name"], []).append(s["dir"])
    dupes = {k: v for k, v in by_name.items() if len(v) > 1}
    if dupes:
        failed += 1
        print("[FAIL] duplicate skill names")
        for k, v in sorted(dupes.items()):
            print("   - %s: %s" % (k, ", ".join(v)))
        print()

    managed = managed_names(args.skills)
    for s in sorted(skills, key=lambda x: x["name"]):
        if not is_managed(s, managed):
            print("[SKIP] %-18s third-party skill, not policed by this pack" % s["name"])
            continue
        problems = audit_skill(s, args.skills)
        if problems:
            failed += 1
            print("[FAIL] %s" % s["name"])
            for p in problems:
                print("   - %s" % p)
        else:
            print("[OK]   %-18s description %d chars" % (s["name"], len(s["description"])))

    coverage = audit_coverage(skills, root=args.skills)
    if coverage:
        failed += 1
        print("[FAIL] coverage")
        for p in coverage:
            print("   - %s" % p)

    # 兜底分支被触发的技能：加了一个上游技能却没写 WHEN。当前集合应为空，
    # 非空就说明路由表落后于磁盘，按 FAIL 处理而不是只打一条提示。
    fallback = audit_when_coverage(skills)
    if fallback:
        failed += 1
        print()
        print("[FAIL] no WHEN entry, falling back to truncated description: %s"
              % ", ".join(fallback))

    # 豁免也要看得见：这三条是宿主内置技能，不在本包内；没装就明说，不要静默跳过。
    absent = builtin_absent(skills)
    if absent:
        print()
        print("[NOTE] built-in skills not installed here (exempt from dead-key check): %s"
              % ", ".join(absent))

    # 死键只在仓库布局里查得到（有同级 vendors/）。装在别处的树不知道上游有哪些，跳过。
    vnames = vendored_names(args.skills)
    if vnames is not None:
        known = {s["name"] for s in skills} | vnames
        dead = sorted(k for k in WHEN if k not in known and k not in BUILTIN_MAYBE)
        if dead:
            print()
            print("[FAIL] WHEN keys with no skill anywhere: %s" % ", ".join(dead))
            failed += 1

    print()
    if failed:
        print("%d problem(s)" % failed)
        return 1
    print("all %d skill(s) pass format conformance, every script is covered"
          % len(skills))
    return 0


def main():
    ap = argparse.ArgumentParser(description="skill-router index generator")
    ap.add_argument("--skills", default=DEFAULT_SKILLS, help="skills root")
    ap.add_argument("--list", action="store_true", help="print the index")
    ap.add_argument("--check", action="store_true", help="exit 1 if stale")
    ap.add_argument("--refresh", action="store_true", help="rewrite the index block")
    ap.add_argument("--prompt", action="store_true",
                    help="print a paste-ready injection block")
    ap.add_argument("--audit", action="store_true",
                    help="format conformance check across all skills")
    args = ap.parse_args()

    skills = scan_skills(args.skills)
    if not skills:
        print("no skills found under %s" % args.skills, file=sys.stderr)
        return 2

    chosen = [n for n in ("audit", "prompt", "refresh", "check", "list") if getattr(args, n)]
    if len(chosen) > 1:
        print("pick one command, got: %s" % ", ".join("--" + c for c in chosen), file=sys.stderr)
        return 2
    if args.audit:
        return cmd_audit(args, skills)
    if args.prompt:
        return cmd_prompt(args, skills)
    if args.refresh:
        return cmd_refresh(args, skills)
    if args.check:
        return cmd_check(args, skills)
    return cmd_list(args, skills)


if __name__ == "__main__":
    sys.exit(main())
