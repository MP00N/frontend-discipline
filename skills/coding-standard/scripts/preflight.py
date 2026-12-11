#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shape linter for the preflight block.

It checks caps and order only. It cannot judge whether the brief is true, whether an
assumption is wise, or whether a question was worth asking - those are inferred, and this
script deliberately says so.

    python3 preflight.py spec.md
    cat spec.md | python3 preflight.py --stdin

Exit 0 ok, 1 shape violation, 2 bad input.
"""

import argparse
import re
import sys

BLOCKS = ("BRIEF", "ASSUMPTIONS", "QUESTIONS", "PLAN", "BUDGET")
CAPS = {"BRIEF": 3, "ASSUMPTIONS": 5, "QUESTIONS": 3, "PLAN": 5, "BUDGET": 3}
HEAD = re.compile(r"^##\s+([A-Z]+)\s*$", re.M)
QUESTION = re.compile(r"\?|？")


def lint(text):
    problems = []
    lines = text.replace("\r\n", "\n").split("\n")
    headings = [(m.group(1), m.start()) for m in HEAD.finditer(text)]
    names = [n for n, _pos in headings]

    for name in BLOCKS:
        if name not in names:
            problems.append("missing block: %s" % name)
    if problems:
        return problems

    if names[:len(BLOCKS)] != list(BLOCKS):
        problems.append("block order must be %s, got %s" % (" -> ".join(BLOCKS), " -> ".join(names[:5])))

    # slice each block by line numbers
    start_line = {}
    for name, pos in headings:
        start_line[name] = text.count("\n", 0, pos) + 1
    for i, name in enumerate(BLOCKS):
        if name not in start_line:
            continue
        first = start_line[name]
        nexts = [start_line[n] for n in BLOCKS[i + 1:] if n in start_line]
        last = min(nexts) if nexts else len(lines) + 1
        body = [l.strip() for l in lines[first:last - 1] if l.strip()]
        if len(body) > CAPS[name]:
            problems.append("%s: %d lines, cap %d" % (name, len(body), CAPS[name]))
        if name == "QUESTIONS":
            numbered = [l for l in body if re.match(r"^\d+[.):]", l)]
            if len(numbered) > CAPS["QUESTIONS"]:
                problems.append("QUESTIONS: %d numbered items, cap %d" % (len(numbered), CAPS["QUESTIONS"]))
            if len(body) > 0 and not numbered:
                problems.append("QUESTIONS must be numbered: 1. ... 2. ...")
            for line in numbered:
                if "?" not in line and "？" not in line:
                    problems.append("question must be answerable: %r" % line[:50])
            if len(numbered) != len(body):
                problems.append("QUESTIONS: every line must be a numbered question, no prose")
        if name == "PLAN":
            for line in body:
                if not re.match(r"^\d+[.):]", line):
                    problems.append("PLAN step must be numbered: %r" % line[:50])
    return problems


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?")
    parser.add_argument("--stdin", action="store_true")
    args = parser.parse_args()

    if args.stdin:
        text = sys.stdin.read()
    elif args.file:
        with open(args.file, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    else:
        print("usage: preflight.py <file> | --stdin", file=sys.stderr)
        return 2

    print("note: shape only - truth, wisdom and relevance are inferred judgements, not checked here")
    problems = lint(text)
    if not problems:
        print("PASS  preflight shape within caps")
        return 0
    for item in problems:
        print("FAIL  %s" % item)
    return 1


if __name__ == "__main__":
    sys.exit(main())
