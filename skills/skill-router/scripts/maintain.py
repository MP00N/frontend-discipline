#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Post-change maintenance for the skills tree.

One command instead of the four or five typed by hand after every edit, in the right
order, stopping at the first failure so a broken step never gets sealed in.

Order matters:
    refresh  the generated index must match what is on disk
    audit    every skill is well-formed and every script is covered
    check    no static defects
    selftest every script still behaves
    seal     record the new state, and only now

Usage:
    python3 maintain.py                 # check everything, then seal
    python3 maintain.py --no-seal       # check only
    python3 maintain.py --quick         # skip the self-test (fast path)
"""
import argparse
import os
import subprocess
import sys

SKILLS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROUTER = os.path.join(SKILLS, "skill-router", "scripts", "router.py")
SELFTEST = os.path.join(SKILLS, "skill-router", "scripts", "selftest.py")
QUICKCHECK = os.path.join(SKILLS, "code-guardian", "scripts", "quickcheck.py")
VAULT = os.path.join(SKILLS, "skill-guard", "scripts", "vault.py")

TIMEOUT = 300


def owned_roots():
    """Only check the skills this pack owns.

    .vendored skills are upstream, copied verbatim - not ours to edit, and not ours to lint.
    Anything not in .frontend-discipline (user-installed bt-*, etc.) is out of scope too.
    """
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import router as _router
    managed = _router.managed_names(SKILLS)
    roots = []
    for name in sorted(os.listdir(SKILLS)):
        path = os.path.join(SKILLS, name)
        if not os.path.isdir(path):
            continue
        if not os.path.isfile(os.path.join(path, "SKILL.md")):
            continue
        if not _router.is_managed({"dir": name, "path": os.path.join(path, "SKILL.md")}, managed):
            continue
        roots.append(path)
    return roots or [SKILLS]


def build_steps(quick, seal):
    steps = [
        ("refresh index", [ROUTER, "--refresh"]),
        ("format audit", [ROUTER, "--audit"]),
        ("static check", [QUICKCHECK] + owned_roots()),
    ]
    if not quick:
        steps.append(("self-test", [SELFTEST]))
    if seal:
        steps.append(("seal", [VAULT, "seal"]))
    return steps


def main():
    ap = argparse.ArgumentParser(description="post-change maintenance for the skills tree")
    ap.add_argument("--no-seal", action="store_true", help="check only, do not seal")
    ap.add_argument("--quick", action="store_true", help="skip the self-test")
    args = ap.parse_args()

    missing = [p for p in (ROUTER, SELFTEST, QUICKCHECK, VAULT) if not os.path.isfile(p)]
    if missing:
        for path in missing:
            print("missing: %s" % path, file=sys.stderr)
        return 2

    steps = build_steps(args.quick, not args.no_seal)
    print("maintain: %d step(s)\n" % len(steps))

    for label, argv in steps:
        try:
            proc = subprocess.run(argv, capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            print("  FAIL  %-16s timed out after %ds" % (label, TIMEOUT))
            return 1

        output = (proc.stdout + proc.stderr).strip()
        tail = output.splitlines()[-1] if output else ""

        if proc.returncode != 0:
            print("  FAIL  %-16s exit %d" % (label, proc.returncode))
            for line in output.splitlines():
                print("        | %s" % line)
            print("\nstopped at '%s'. Nothing was sealed." % label)
            return 1

        print("  ok    %-16s %s" % (label, tail[:70]))

    print("\nall steps passed%s" % ("" if args.no_seal else " - state sealed"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
