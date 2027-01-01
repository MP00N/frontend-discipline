#!/usr/bin/env python3
"""Chinese AI-voice scanner.

    python3 copy_audit.py <file-or-dir> [...] [--warn]

Four categories: echo-as-answer / comparison-as-magnitude / posture-for-content / novelistic cliche.
Exit 1 on hits; `--warn` always exits 0.
"""

import os
import re
import sys

EXTS = {".md", ".txt", ".json", ".html", ".yaml", ".yml", ""}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".venv", "__pycache__"}
MAX_BYTES = 1024 * 1024

# (category, regex, fix)
RULES = [
    # 1. echo as answer
    ("echo", r"这(句)?话[，,、\s]?(我)?[，,、\s]?(记下|记住|收下|留着)了", "echo as answer: drop the reception, give the content"),
    ("echo", r"这个我认|行[，,]?\s*我认", "echo as answer: say which item you accept"),
    ("echo", r"这句(话)?接(住|得)了|这条我不接|没接你那句", "echo as answer: a discussion is not catching a ball"),
    ("echo", r"我(说|补)一句", "echo as answer: the preamble is filler, say your line"),
    ("echo", r"^(破案了|懂了|明白了)[。！]?$", "echo as answer: give the verdict, not a reaction"),

    # 2. comparison as magnitude
    ("compare", r"比(刚才|之前|上次|以前|原来|想象中?)[^，。；\n]{0,4}(稳|轻|重|平|强|弱|冷|热|沉|快|慢)", "comparison as magnitude: give a number or a baseline"),
    ("compare", r"比[^，。；\n]{1,6}(都|更)(重|轻|强|弱|稳|好|差)", "comparison as magnitude: say against what, and by how much"),
    ("compare", r"(快|慢|好|强|稳)(了)?(很多|不少|一截)", "comparison as magnitude: use a ratio or an absolute value"),

    # 3. posture instead of content
    ("posture", r"你去[，,]\s*我跟", "posture for content: say who goes where, and what follows"),
    ("posture", r"睡吧[，,]\s*我守着|我守着", "posture for content: drop the gesture, keep the one thing it meant"),
    ("posture", r"慢点吃[，,]\s*没人和你抢", "posture for content: that is fiction, not dialogue"),
    ("posture", r"这笔账[，,]?\s*先记着", "posture for content: state the next step"),

    # 3b. syntax layer (see references/syntax-zh.md)
    ("syntax", r"不(是|只)[^，。；\n]{1,20}(，)?\s*而是", "翻案腔: state the positive claim directly"),
    ("syntax", r"并非[^，。；\n]{1,20}而是", "翻案腔: state the positive claim directly"),
    ("syntax", r"(表面|看似)[^，。；\n]{1,15}(实际|实则)", "翻案腔: say what it actually is"),
    ("syntax", r"你以为[^，。；\n]{1,20}(其实|但)", "翻案腔: do not invent a misconception first"),
    ("syntax", r"^(一句话总结|核心是|关键在于|原因如下|总结一下)[：:]", "提示语冒号: delete the lead-in, write the claim"),
    ("syntax", r"^(说白了|说穿了|先说结论)[，,]?", "起手式: delete, give the judgement"),
    ("syntax", r"^(然而|因此|此外)[，,]", "句首路标: move after the subject or use 不过/其实"),
    ("syntax", r"对于[^，。；\n]{1,15}来说[，,]", "话题壳: delete the frame"),
    ("syntax", r"就[^，。；\n]{1,15}而言[，,]", "话题壳: delete the frame"),
    ("syntax", r"当[^，。；\n]{1,20}时[，,]", "「当…时」: drop 当/时 if the time relation survives"),

    # 4. novelistic cliche
    ("cliche", r"心跳漏了(一|半)拍", "cliche: write the behaviour and consequence, not the emotion's name"),
    ("cliche", r"理智的?弦(绷|断)", "cliche: same"),
    ("cliche", r"低吼(了)?一声", "cliche: same"),
    ("cliche", r"声音(没|没有)抖", "cliche: the formula for faked restraint"),
    ("cliche", r"(拿了|抽了)一支烟[，,]?\s*没(抽|点)", "cliche: not smoking is not information"),
]

COMPILED = [(cat, re.compile(pat), fix) for cat, pat, fix in RULES]

# English AI lexicon (arXiv 2412.11385, 2605.25358). Off by default: these words are
# ordinary English and fire on legitimate prose too. Enable with --lexicon.
LEXICON = [
    ("lexicon", r"\b(delve|delves|delving|intricate|underscore|underscores|pivotal|meticulous|"
                r"showcase|showcases|tapestry|realm|seamless|robust|leverage|leverages|"
                r"comprehensive|crucial|vital|paramount)\b",
     "AI lexicon word: use the plain word, or cut it"),
]


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read(MAX_BYTES)
    except OSError:
        return None


def iter_files(targets):
    for target in targets:
        if os.path.isfile(target):
            yield target
            continue
        for root, dirs, files in os.walk(target):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in files:
                if os.path.splitext(name)[1].lower() in EXTS:
                    yield os.path.join(root, name)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    warn_only = "--warn" in argv
    use_lexicon = "--lexicon" in argv
    if not args:
        print(__doc__.strip().splitlines()[0])
        print("usage: copy_audit.py <file-or-dir> [...] [--warn]")
        return 2

    missing = [a for a in args if not os.path.exists(a)]
    if missing:
        for a in missing:
            print("no such path: %s" % a, file=sys.stderr)
        return 2

    hits = []
    files = list(iter_files(args))
    for path in files:
        text = read(path)
        if text is None:
            continue
        rules = COMPILED + ([(c, re.compile(p), f) for c, p, f in LEXICON] if use_lexicon else [])
        for lineno, line in enumerate(text.splitlines(), 1):
            for cat, rx, fix in rules:
                m = rx.search(line)
                if m:
                    hits.append((cat, path, lineno, m.group(0), fix))

    print("=== slop audit ===")
    print("scanned %d file(s) · %d hit(s)\n" % (len(files), len(hits)))
    for cat, path, lineno, phrase, fix in hits:
        print("[%s] %s:%d  %s" % (cat, path, lineno, phrase))
        print("   %s" % fix)

    if not hits:
        print("no cliché patterns found.")
    return 0 if (warn_only or not hits) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
