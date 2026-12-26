#!/usr/bin/env python3
"""Context cost per skill.

    python3 cost.py [--skills /skills] [--json]

Token counts are estimates: CJK at ~1.1 tokens per char, Latin at ~1 token per 4 chars,
counted separately for mixed text. The absolute number is rough but the relative size is
right - use it to decide what to install, not to report a bill.
"""

import argparse
import json
import os
import sys


def estimate(text):
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    other = len(text) - cjk
    return int(cjk * 1.1 + other / 4)


ONDEMAND_DIRS = ("references", "ledger", "modules", "fixtures", "probe")
SKIP_DIRS = {"scripts", "__pycache__", "state", ".vault"}


def skill_rows(root):
    if not os.path.isdir(root):
        return None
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
        # every on-demand file in the skill, not just references/: ledger, modules,
        # fixtures and probe all load when the skill asks for them
        for dirpath, dirnames, filenames in os.walk(os.path.join(root, name)):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                p = os.path.join(dirpath, fn)
                if p == path or not fn.endswith((".md", ".json", ".txt")):
                    continue
                try:
                    refs += estimate(open(p, encoding="utf-8", errors="ignore").read())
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
    if rows is None:
        print("no such skills directory: %s" % args.skills, file=sys.stderr)
        return 2
    if not rows:
        print("no skills found under %s" % args.skills, file=sys.stderr)
        return 2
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
    print("loading a skill ≈ its token count; references are read only when named.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
