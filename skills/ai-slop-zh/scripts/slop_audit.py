#!/usr/bin/env python3
"""中文 AI 腔扫描器。

    python3 slop_audit.py <文件或目录> [...] [--warn]

四类：复读当回应 / 比较当程度 / 姿态代替内容 / 小说腔陈词。
命中退出码 1；--warn 时退出码恒为 0。
"""

import os
import re
import sys

EXTS = {".md", ".txt", ".json", ".html", ".yaml", ".yml", ""}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".venv", "__pycache__"}
MAX_BYTES = 1024 * 1024

# (类别, 正则, 说明)
RULES = [
    # 一、复读当回应
    ("echo", r"这(句)?话[，,、\s]?(我)?[，,、\s]?(记下|记住|收下|留着)了", "复读当回应：删掉接收动作，直接给内容"),
    ("echo", r"这个我认|行[，,]?\s*我认", "复读当回应：说清认的是哪一条"),
    ("echo", r"这句(话)?接(住|得)了|这条我不接|没接你那句", "复读当回应：讨论不是接球"),
    ("echo", r"我(说|补)一句", "复读当回应：铺垫是废字，直接说你那句"),
    ("echo", r"^(破案了|懂了|明白了)[。！]?$", "复读当回应：给结论，不给反应"),

    # 二、拿比较当程度
    ("compare", r"比(刚才|之前|上次|以前|原来|想象中?)[^，。；\n]{0,4}(稳|轻|重|平|强|弱|冷|热|沉|快|慢)", "拿比较当程度：给出具体数字或基准"),
    ("compare", r"比[^，。；\n]{1,6}(都|更)(重|轻|强|弱|稳|好|差)", "拿比较当程度：说清和什么比、差多少"),
    ("compare", r"(快|慢|好|强|稳)(了)?(很多|不少|一截)", "拿比较当程度：换成倍数或绝对值"),

    # 三、姿态代替内容
    ("posture", r"你去[，,]\s*我跟", "姿态代替内容：谁去哪、跟什么"),
    ("posture", r"睡吧[，,]\s*我守着|我守着", "姿态代替内容：删掉动作，留它想说的那件事"),
    ("posture", r"慢点吃[，,]\s*没人和你抢", "姿态代替内容：这是小说腔，不是对话"),
    ("posture", r"这笔账[，,]?\s*先记着", "姿态代替内容：说清下一步做什么"),

    # 四、小说腔陈词滥调
    ("cliche", r"心跳漏了(一|半)拍", "小说腔：写具体行为与后果，不写情绪的名字"),
    ("cliche", r"理智的?弦(绷|断)", "小说腔：同上"),
    ("cliche", r"低吼(了)?一声", "小说腔：同上"),
    ("cliche", r"声音(没|没有)抖", "小说腔：假装克制的公式"),
    ("cliche", r"(拿了|抽了)一支烟[，,]?\s*没(抽|点)", "小说腔：没抽就没抽，不构成信息"),
]

COMPILED = [(cat, re.compile(pat), fix) for cat, pat, fix in RULES]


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
    if not args:
        print(__doc__.strip().splitlines()[0])
        print("usage: slop_audit.py <file-or-dir> [...] [--warn]")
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
        for lineno, line in enumerate(text.splitlines(), 1):
            for cat, rx, fix in COMPILED:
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
