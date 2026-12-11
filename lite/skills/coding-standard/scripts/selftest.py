#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self test for coding-standard's preflight linter.

Usage: python3 selftest.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "preflight.py")

GOOD = """## BRIEF
Build a motion gate for a page, so broken layout can be detected.
Done means the gate exits 1 on a crushed column.

## ASSUMPTIONS
- Static site, no build step.
- Browser may be absent; skip must be reported.

## QUESTIONS
1. Single stylesheet or three-file split? A=single, B=split?

## PLAN
1. Write the scanner. Run selftest.py.
2. Run the gate on a known-bad fixture.

## BUDGET
2 rounds, 12 lines per reply, checks are mechanical.
"""

TOO_MANY = GOOD.replace("1. Single stylesheet", "1. Q1?\n2. Q2?\n3. Q3?\n4. Q4?\n5. Old: Single stylesheet")
NO_QMARK = GOOD.replace("1. Single stylesheet or three-file split? A=single, B=split?",
                        "1. Pick the structure. A=single, B=split.")
UNNUMBERED = GOOD.replace("1. Single stylesheet or three-file split? A=single, B=split?",
                          "Which stylesheet structure do you want?")
MISSING = GOOD.replace("## BUDGET\n2 rounds, 12 lines per reply, checks are mechanical.\n", "")


def run(text):
    return subprocess.run([sys.executable, SCRIPT, "--stdin"], input=text,
                          capture_output=True, text=True, timeout=60)


def case(name, text, expect_code, needle=""):
    out = run(text)
    ok = out.returncode == expect_code and (not needle or needle in out.stdout)
    print("%s  %-24s rc=%d %s" % ("PASS" if ok else "FAIL", name, out.returncode,
                                  "" if ok else out.stdout.strip().splitlines()[-1]))
    return ok


CASES = [
    case("valid preflight", GOOD, 0, "PASS"),
    case("over question cap", TOO_MANY, 1, "cap 3"),
    case("unanswerable question", NO_QMARK, 1, "answerable"),
    case("unnumbered question", UNNUMBERED, 1, "must be numbered"),
    case("missing block", MISSING, 1, "missing block: BUDGET"),
    case("shape note printed", GOOD, 0, "inferred"),
]

if __name__ == "__main__":
    passed = sum(1 for c in CASES if c)
    print("\n%d/%d passed" % (passed, len(CASES)))
    sys.exit(0 if passed == len(CASES) else 1)
