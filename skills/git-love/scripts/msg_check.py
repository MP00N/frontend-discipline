#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check a commit message against the format this skill actually enforces.

    python3 msg_check.py --file .git/COMMIT_EDITMSG
    python3 msg_check.py --message "fix(sheet): stop Escape from re-adding inert"
    git log -1 --format=%B | python3 msg_check.py --stdin

Rules are the ones in SKILL.md, nothing more: type(scope): imperative subject <= 50 chars,
no trailing period, blank line, then a body that states why, wrapped at 72.
Exit 0 pass, 1 fail, 2 bad input.
"""

import argparse
import re
import sys

TYPES = ("feat", "fix", "docs", "style", "refactor", "perf", "test",
         "build", "ci", "chore", "revert")
HEAD = re.compile(r"^(%s)(\([\w./-]+\))?: (.+)$" % "|".join(TYPES))
PAST = re.compile(r"^(added|fixed|updated|changed|removed|implemented|refactored|improved|"
                  r"deleted|created|moved|renamed)\b", re.I)
HOLLOW = {"update", "update code", "fix", "fix bug", "changes", "wip", "修改", "优化", "更新"}


def check(text):
    problems = []
    lines = text.replace("\r\n", "\n").rstrip("\n").split("\n")
    if not lines or not lines[0].strip():
        return ["empty message"]

    subject = lines[0]
    body = lines[1:]
    match = HEAD.match(subject)
    if not match:
        problems.append("subject must be `type(scope): summary` with type in %s" % "/".join(TYPES))
    else:
        summary = match.group(3).strip()
        if len(subject) > 50:
            problems.append("subject is %d chars, limit 50" % len(subject))
        if subject.endswith("."):
            problems.append("subject ends with a period")
        if PAST.match(summary):
            problems.append("subject uses past tense (%r); use imperative" % summary.split()[0])
        if summary.lower() in HOLLOW or len(summary.split()) < 2:
            problems.append("subject says nothing: %r" % summary)

    # blank line between subject and body
    if len(body) >= 1 and body[0].strip() != "":
        problems.append("missing blank line after the subject")
    stripped = [l for l in body if l.strip()]
    if not stripped:
        problems.append("no body: the subject states what, the body must state why")
    else:
        for line in stripped:
            if len(line) > 72:
                problems.append("body line is %d chars, wrap at 72" % len(line))
                break
        if len(stripped) > 8:
            problems.append("%d body lines: more than one motive, split the commit" % len(stripped))

    return problems


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file")
    group.add_argument("--message")
    group.add_argument("--stdin", action="store_true")
    args = parser.parse_args()

    if args.file:
        try:
            with open(args.file, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as exc:
            print("cannot read %s: %s" % (args.file, exc), file=sys.stderr)
            return 2
    elif args.message:
        text = args.message
    else:
        text = sys.stdin.read()

    # ignore comment lines git puts in COMMIT_EDITMSG
    text = "\n".join(l for l in text.splitlines() if not l.startswith("#"))

    problems = check(text)
    print("note: this checks an assumed convention (Conventional Commits shape); your team may differ")
    if not problems:
        print("PASS  commit message follows the format")
        return 0
    for item in problems:
        print("FAIL  %s" % item)
    return 1


if __name__ == "__main__":
    sys.exit(main())
