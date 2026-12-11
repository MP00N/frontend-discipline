#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
text_audit - objective checks for Chinese text.

Only does what needs NO semantic understanding: rare characters, repeated punctuation,
missing spaces between CJK and Latin, full-width alphanumerics, leading/trailing whitespace.

"is this word a typo" requires reading for meaning - that is the model's job. This script
does not guess.

Usage:
    python3 text_audit.py "text"
    python3 text_audit.py -f input.txt
    echo "text" | python3 text_audit.py
    python3 text_audit.py --only rare,space "text"
"""
import argparse
import re
import sys
import unicodedata

REPEAT_PUNCT = re.compile(r"([，。！？、；：,.!?;:])\1{1,}")
FULLWIDTH_ALNUM = re.compile(r"[Ａ-Ｚａ-ｚ０-９]")
NO_SPACE_BEFORE = re.compile(r"[\u4e00-\u9fff][A-Za-z0-9]")
NO_SPACE_AFTER = re.compile(r"[A-Za-z0-9][\u4e00-\u9fff]")


def is_han(c):
    o = ord(c)
    return 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or 0x20000 <= o <= 0x3FFFF


def gb2312_ok(c):
    try:
        c.encode("gb2312")
        return True
    except UnicodeEncodeError:
        return False


def check_rare(text):
    """Rare character. Criterion: not encodable in GB2312 => not a common character."""
    hits = []
    for i, c in enumerate(text):
        if is_han(c) and not gb2312_ok(c):
            hits.append({
                "kind": "rare-char", "pos": i, "char": c,
                "detail": "U+%04X  %s" % (ord(c), unicodedata.name(c, "UNKNOWN")),
            })
    return hits


def check_repeat_punct(text):
    hits = []
    for m in REPEAT_PUNCT.finditer(text):
        hits.append({
            "kind": "repeat-punct", "pos": m.start(), "char": m.group(0),
            "detail": "repeated punctuation; keep one",
        })
    return hits


def check_fullwidth(text):
    hits = []
    for i, c in enumerate(text):
        if FULLWIDTH_ALNUM.match(c):
            hits.append({
                "kind": "fullwidth", "pos": i, "char": c,
                "detail": "full-width letter/digit; use half-width",
            })
    return hits


def check_spacing(text):
    hits = []
    for rx in (NO_SPACE_BEFORE, NO_SPACE_AFTER):
        for m in rx.finditer(text):
            hits.append({
                "kind": "cjk-latin-space", "pos": m.start(), "char": m.group(0),
                "detail": "add one half-width space between CJK and Latin/digit",
            })
    return hits


CHECKS = {
    "rare": check_rare,
    "punct": check_repeat_punct,
    "fullwidth": check_fullwidth,
    "space": check_spacing,
}


def main():
    ap = argparse.ArgumentParser(description="text_audit - objective Chinese text checks")
    ap.add_argument("text", nargs="*", help="text to check")
    ap.add_argument("-f", "--file", help="read from file")
    ap.add_argument("--only", default=None,
                    help="comma-separated: rare,punct,fullwidth,space")
    args = ap.parse_args()

    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as exc:
            print("cannot read %s: %s" % (args.file, exc), file=sys.stderr)
            return 2
    elif args.text:
        text = " ".join(args.text)
    else:
        text = sys.stdin.read()

    only = set(args.only.split(",")) if args.only else None

    hits = []
    for key, fn in CHECKS.items():
        if only and key not in only:
            continue
        hits += fn(text)

    # A single trailing newline is how files end; it is not a defect. Anything else
    # around the content is.
    normalized = text[:-1] if text.endswith("\n") else text
    if normalized != normalized.strip():
        hits.append({"kind": "whitespace", "pos": 0, "char": "",
                     "detail": "leading or trailing whitespace"})

    if not hits:
        print("[OK] No objective issues found (rare chars / punct / width / spacing).")
        print("     Typos and ambiguity need semantic judgement - the model decides, not this script.")
        return 0

    hits.sort(key=lambda h: h["pos"])
    print("[!] %d objective issue(s):\n" % len(hits))
    print("%5s  %-16s  %-10s  %s" % ("POS", "KIND", "FRAGMENT", "NOTE"))
    print("-" * 76)
    for h in hits:
        print("%5d  %-16s  %-10s  %s" % (h["pos"], h["kind"], h["char"], h["detail"]))
    print()
    print("Note: these are only the issues that need NO judgement. Typos, confusable")
    print("      words and ambiguity require reading for meaning - that part is yours.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
