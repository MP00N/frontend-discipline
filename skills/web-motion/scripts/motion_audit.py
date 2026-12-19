#!/usr/bin/env python3
"""Static motion audit.

Finds structural problems in animation code before anyone argues about taste.
No browser, no network, stdlib only.

    python3 motion_audit.py <file-or-dir> [...]

Exit 1 if any ERROR is reported, 0 otherwise (warnings do not fail the run).
"""

import os
import re
import sys

EXTS = {".html", ".htm", ".css", ".scss", ".js", ".mjs", ".cjs", ".jsx",
        ".ts", ".tsx", ".vue", ".svelte", ".astro"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", "out", "vendor"}
MAX_BYTES = 2 * 1024 * 1024

LAYOUT_PROPS = r"(?:top|right|bottom|left|width|height|margin[\w-]*|padding[\w-]*)"

# (severity, regex, rule, message, fix)
LINE_RULES = [
    ("ERROR", re.compile(r"transition\s*:\s*all\b", re.I),
     "transition-all", "transition: all 会过渡一切属性，包括布局属性",
     "改成具体属性：transition: transform 160ms, opacity 160ms"),

    ("ERROR", re.compile(r"transition\s*:[^;{}]*\b" + LAYOUT_PROPS + r"\b", re.I),
     "layout-transition", "过渡布局属性会触发布局重排，必然掉帧",
     "改用 transform / opacity 表达同样的位移"),

    ("ERROR", re.compile(r"(?:transition|animation)[^;{}]*\ball\b\s*(?:\d|\d*\.?\d*\s*m?s)?\s*(?:,|;|$)", re.I),
     "shorthand-all", "过渡/动画简写里带了 all",
     "拆成两个声明，各写各的属性"),

    ("WARN", re.compile(r"animation[^;{}]*\binfinite\b", re.I),
     "infinite-motion", "无限循环动画需要可暂停入口，且必须尊重减动效",
     "加 :hover 暂停或暂停按钮，并在 reduce 媒体查询里停掉"),

    ("WARN", re.compile(r"transitionend|animationend|animationiteration", re.I),
     "timeline-chaining", "用动画结束事件串状态，动画被打断就会卡死",
     "状态由数据决定，动画只是表现；用 CSS 过渡自然接管"),

    ("WARN", re.compile(r"will-change\s*:", re.I),
     "will-change", "will-change 常驻会吃显存，且不被回收",
     "只在动画即将开始时加，结束（transitionend / 300ms 后）移除"),

    ("WARN", re.compile(r"setTimeout\s*\([^,]*,\s*(?:[1-9]\d?)\s*\)", re.I),
     "timeout-animation", "用 setTimeout 以毫秒级间隔驱动动画",
     "改用 CSS transition 或 requestAnimationFrame"),

    ("WARN", re.compile(r"blur\s*\(\s*(?:[89]|[1-9]\d+)(?:\.\d+)?px\s*\)", re.I),
     "heavy-blur", "大半径模糊参与动画时开销很高",
     "降到 4~6px，或改成一次性滤镜而非动画属性"),
]

DURATION_RE = re.compile(r"(?:transition|animation)(?:-duration)?\s*:[^;{}]*?(?:^|[\s,])"
                         r"(\d+(?:\.\d+)?)(m?s)\b", re.I)
REDUCED_RE = re.compile(r"prefers-reduced-motion", re.I)
MOTION_RE = re.compile(r"\b(?:transition|animation|@keyframes|\.animate\s*\()", re.I)


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read(MAX_BYTES)
    except OSError:
        return None


def iter_files(targets):
    for target in targets:
        if os.path.isfile(target):
            if os.path.splitext(target)[1].lower() in EXTS:
                yield target
            continue
        for root, dirs, files in os.walk(target):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in files:
                if os.path.splitext(name)[1].lower() in EXTS:
                    yield os.path.join(root, name)


def keyframe_blocks(text):
    """Yield (start_line, block_text) for each @keyframes body, via brace matching."""
    for m in re.finditer(r"@keyframes\s+[\w-]+\s*\{", text):
        i = text.index("{", m.end() - 1) + 1
        depth, start = 1, i
        while i < len(text) and depth:
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
            i += 1
        yield text[:start].count("\n") + 1, text[start:i - 1]


def audit(path):
    text = read(path)
    if text is None:
        return []
    found = []
    lines = text.splitlines()

    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//") or stripped.startswith("/*"):
            continue
        for severity, pattern, rule, message, fix in LINE_RULES:
            if pattern.search(line):
                found.append((severity, path, idx, rule, message, fix))

    # duration sanity: UI feedback should not creep past 300ms
    for m in DURATION_RE.finditer(text):
        value = float(m.group(1))
        ms = value * 1000 if m.group(2).lower() == "s" else value
        if ms > 300 and ms < 600:
            found.append(("WARN", path, text[:m.start()].count("\n") + 1, "slow-feedback",
                          "单次过渡 %dms，超过 300ms 的反馈会显黏" % ms,
                          "压到 100~200ms；确实需要慢的（面板、转场）在注释里写明理由"))
        elif ms >= 600:
            found.append(("WARN", path, text[:m.start()].count("\n") + 1, "long-transition",
                          "单次过渡 %dms，只有表演层才该这么长" % ms,
                          "确认它是表演层而非交互反馈，并配上 hold"))
    for line_no, block in keyframe_blocks(text):
        hit = re.search(r"(^|[;{\s])" + LAYOUT_PROPS + r"\s*:", block, re.I)
        if hit:
            found.append(("ERROR", path, line_no, "layout-keyframes",
                          "关键帧里改了布局属性（%s）" % hit.group(0).strip(" {;"),
                          "改成 transform: translate / scale，再确认不掉帧"))

    if MOTION_RE.search(text) and not REDUCED_RE.search(text):
        found.append(("ERROR", path, 0, "no-reduced-motion",
                      "文件里有动效，但没有 prefers-reduced-motion 降级",
                      "加 @media (prefers-reduced-motion: reduce) 段：保留透明度，去掉位移与缩放"))

    return found


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[0])
        print("usage: motion_audit.py <file-or-dir> [...]")
        return 2

    missing = [a for a in argv[1:] if not os.path.exists(a)]
    if missing:
        for a in missing:
            print("no such path: %s" % a, file=sys.stderr)
        return 2

    findings = []
    files = list(iter_files(argv[1:]))
    for path in files:
        findings.extend(audit(path))

    order = {"ERROR": 0, "WARN": 1}
    findings.sort(key=lambda f: (order[f[0]], f[1], f[2]))

    errors = sum(1 for f in findings if f[0] == "ERROR")
    warns = sum(1 for f in findings if f[0] == "WARN")

    print("=== motion audit ===")
    print("scanned %d file(s) · %d ERROR · %d WARN\n" % (len(files), errors, warns))
    for severity, path, line, rule, message, fix in findings:
        loc = "%s:%d" % (path, line) if line else path
        print("[%s] %s  (%s)" % (severity, loc, rule))
        print("   %s" % message)
        print("   -> %s" % fix)

    if not findings:
        print("no structural motion problems found.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
