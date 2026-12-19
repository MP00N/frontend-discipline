#!/usr/bin/env python3
"""算每个技能的上下文成本。

    python3 cost.py [--skills /skills] [--json]

token 是估算：中文按 1 字 ≈ 1.1 token，英文按 4 字符 ≈ 1 token，两者混排时按字符类别分别计。
数字不准，但相对大小是对的——用来决定"装哪些"，不用来报账。
"""

import argparse
import json
import os
import sys


def estimate(text):
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    other = len(text) - cjk
    return int(cjk * 1.1 + other / 4)


def skill_rows(root):
    rows = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name, "SKILL.md")
        if not os.path.isfile(path):
            continue
        try:
            text = open(path, encoding="utf-8").read()
        except OSError:
            continue
        refs = 0
        refdir = os.path.join(root, name, "references")
        if os.path.isdir(refdir):
            for entry in sorted(os.listdir(refdir)):
                p = os.path.join(refdir, entry)
                if os.path.isfile(p):
                    try:
                        refs += estimate(open(p, encoding="utf-8").read())
                    except OSError:
                        pass
        rows.append({
            "skill": name,
            "lines": text.count("\n") + 1,
            "bytes": len(text.encode("utf-8")),
            "tokens": estimate(text),
            "ref_tokens": refs,
        })
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description="per-skill context cost")
    ap.add_argument("--skills", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    rows = skill_rows(args.skills)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False))
        return 0

    total = sum(r["tokens"] for r in rows)
    refs = sum(r["ref_tokens"] for r in rows)
    print("%-20s %6s %6s %8s %8s" % ("skill", "lines", "bytes", "tokens", "refs"))
    for r in rows:
        print("%-20s %6d %6d %8d %8d" % (r["skill"], r["lines"], r["bytes"], r["tokens"], r["ref_tokens"]))
    print("-" * 52)
    print("%-20s %6s %6s %8d %8d" % ("total", "", "", total, refs))
    print()
    print("载入一个技能 ≈ 它的 tokens；references 只在被点名时才读。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
