#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
coding-standard spec lint.

Checks a written spec / brief before coding starts. Flags the things that make a spec
un-actionable: empty words, vague quantifiers, unresolved placeholders, and missing
structural sections.

It does not judge the spec. It surfaces words that carry no information so they can be
resolved or moved to the Unknowns list.

Usage:
    python3 spec_lint.py spec.md
    python3 spec_lint.py "帮我做个用户管理模块，支持数据同步"
    cat spec.md | python3 spec_lint.py
    python3 spec_lint.py --only empty,vague spec.md

Exit code: 0 = clean, 1 = findings.
"""
import argparse
import re
import sys

# Empty words: carry no information, must be resolved before coding.
EMPTY_WORDS = [
    # Chinese
    "数据", "系统", "模块", "功能", "信息", "内容",
    "处理", "优化", "同步", "管理", "支持", "对接",
    "接入", "重构", "完善", "梳理",
    # English
    "data", "system", "module", "feature", "info", "information",
    "content", "process", "optimize", "optimise", "sync", "manage",
    "support", "integrate", "refactor", "improve",
]

# What each empty word should become, shown as a hint.
HINTS = {
    "数据": "which fields, from where, in what shape", "data": "which fields, from where",
    "系统": "which component, which boundary", "system": "which component",
    "模块": "a named file / class / function", "module": "a named file / class / function",
    "功能": "a trigger and an observable result", "feature": "trigger and result",
    "信息": "which specific attributes", "info": "which attributes",
    "information": "which attributes",
    "内容": "which type, from where, in what format", "content": "type and source",
    "处理": "input -> named transform -> output", "process": "input -> transform -> output",
    "优化": "which metric, from what value to what value",
    "optimize": "metric, from -> to", "optimise": "metric, from -> to",
    "同步": "direction, frequency, conflict rule", "sync": "direction, frequency, conflict",
    "管理": "which operations, by whom", "manage": "which operations, by whom",
    "支持": "to what degree, under what conditions", "support": "degree and conditions",
    "对接": "which API, which auth, which direction",
    "integrate": "which API, which auth",
    "接入": "which API, which auth", "重构": "which file, toward what",
    "refactor": "which file, toward what",
    "完善": "which specific gap", "梳理": "which artefact, to what end",
    "improve": "which measurable property",
}

# Vague quantifiers: no measurable target.
VAGUE = [
    "一些", "很多", "少量", "几个", "大量", "部分", "尽快", "大概", "差不多",
    "尽量", "适当", "合理", "较好", "比较快", "有点", "稍微",
    "some", "several", "a few", "many", "lots of", "soon", "roughly",
    "approximately", "asap", "reasonable", "appropriate", "properly", "nice",
]

# Unresolved placeholders.
PLACEHOLDER = re.compile(r"(<[^>\n]{1,40}>|\bTODO\b|\bTBD\b|\bFIXME\b|\?\?\?|\bXXX\b)", re.I)

# Sections a complete spec should contain (matched loosely, zh or en).
SECTIONS = {
    "deliverables": r"(deliverable|输出物|交付物|产出)",
    "behaviours": r"(behaviour|behavior|功能点|行为|要求)",
    "constraints": r"(constraint|约束|限制|环境)",
    "non-goals": r"(non[- ]?goal|非目标|不做|不在范围|out of scope)",
    "unknowns": r"(unknown|未知|待确认|开放问题|open question)",
}


PATH_SUFFIXES = (".md", ".markdown", ".txt", ".rst", ".spec")


def looks_like_a_path(arg):
    """Distinguish a mistyped filename from inline spec text.

    Inline text rarely ends in `.md` or contains a slash; a filename almost always does.
    """
    return arg.endswith(PATH_SUFFIXES) or "/" in arg


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def scan_empty(text):
    hits = []
    for word in EMPTY_WORDS:
        for m in re.finditer(re.escape(word), text, re.I):
            hits.append({
                "kind": "EMPTY WORD", "line": line_of(text, m.start()),
                "frag": m.group(0),
                "note": HINTS.get(word, "carries no information"),
            })
    return hits


def scan_vague(text):
    hits = []
    for word in VAGUE:
        pattern = r"\b%s\b" % re.escape(word) if word.isascii() else re.escape(word)
        for m in re.finditer(pattern, text, re.I):
            hits.append({
                "kind": "VAGUE", "line": line_of(text, m.start()),
                "frag": m.group(0), "note": "no measurable target",
            })
    return hits


def scan_placeholder(text):
    hits = []
    for m in PLACEHOLDER.finditer(text):
        hits.append({
            "kind": "PLACEHOLDER", "line": line_of(text, m.start()),
            "frag": m.group(0)[:40], "note": "unresolved",
        })
    return hits


def scan_sections(text):
    missing = []
    for name, pattern in SECTIONS.items():
        if not re.search(pattern, text, re.I):
            missing.append(name)
    return missing


CHECKS = {
    "empty": scan_empty,
    "vague": scan_vague,
    "placeholder": scan_placeholder,
}


def main():  # quickcheck:ignore — a CLI entry point is a dispatcher by nature
    ap = argparse.ArgumentParser(description="coding-standard spec lint")
    ap.add_argument("source", nargs="*", help="spec file, or inline text")
    ap.add_argument("--only", default=None, help="comma-separated: empty,vague,placeholder")
    ap.add_argument("--no-sections", action="store_true", help="skip the section check")
    args = ap.parse_args()

    if args.source and not args.source[0].startswith("-"):
        import os
        single = len(args.source) == 1
        if single and os.path.isfile(args.source[0]):
            try:
                with open(args.source[0], encoding="utf-8") as fh:
                    text = fh.read()
            except OSError as exc:
                print("cannot read %s: %s" % (args.source[0], exc), file=sys.stderr)
                return 2
        elif single and looks_like_a_path(args.source[0]):
            # Passing a filename that does not exist is a mistake, not inline text.
            print("no such file: %s" % args.source[0], file=sys.stderr)
            return 2
        else:
            text = " ".join(args.source)
    else:
        text = sys.stdin.read()

    only = set(args.only.split(",")) if args.only else None

    hits = []
    for key, fn in CHECKS.items():
        if only and key not in only:
            continue
        hits += fn(text)

    missing = [] if args.no_sections else scan_sections(text)

    print("=== coding-standard spec lint ===")
    print("scanned %d char(s)\n" % len(text))

    if not hits and not missing:
        print("[OK] No empty words, vague quantifiers, or placeholders found.")
        return 0

    hits.sort(key=lambda h: (h["line"], h["kind"]))
    for kind in ("EMPTY WORD", "VAGUE", "PLACEHOLDER"):
        rows = [h for h in hits if h["kind"] == kind]
        if not rows:
            continue
        print("[%s] %d" % (kind, len(rows)))
        for h in rows:
            print("  line %-4d %-12s  %s" % (h["line"], h["frag"], h["note"]))
        print()

    if missing:
        print("[SECTION] missing from the spec")
        for name in missing:
            print("  - %s" % name)
        print()

    print("reminder: this lint surfaces words, it does not judge them. A word that is")
    print("          already resolved in context is fine - but you have to be able to")
    print("          state what it resolves to.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
