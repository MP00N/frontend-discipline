#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Park or restore skills without deleting them.

Parking moves <root>/<skill>/ to <root>/.parked/<skill>/. The router only scans
directories that hold a SKILL.md directly under the root, so a parked skill
disappears from the index (and from the prompt block) but is one command away.

Usage:
    tune.py --skills ROOT --list
    tune.py --skills ROOT --park ui-polish,web-motion
    tune.py --skills ROOT --restore ui-polish
    tune.py --skills ROOT --restore-all

After a change the router index is rebuilt automatically.
Exit code: 0 ok, 1 nothing to do / error.
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTER = os.path.join(HERE, "router.py")
PARKED = ".parked"


def parked_dir(root):
    return os.path.join(root, PARKED)


def list_skills(root):
    return sorted(
        d for d in os.listdir(root)
        if os.path.isfile(os.path.join(root, d, "SKILL.md"))
    )


def list_parked(root):
    p = parked_dir(root)
    if not os.path.isdir(p):
        return []
    return sorted(
        d for d in os.listdir(p)
        if os.path.isfile(os.path.join(p, d, "SKILL.md"))
    )


def park(root, names):
    os.makedirs(parked_dir(root), exist_ok=True)
    done, skipped = [], []
    for n in names:
        src = os.path.join(root, n)
        dst = os.path.join(parked_dir(root), n)
        if not os.path.isfile(os.path.join(src, "SKILL.md")):
            skipped.append(n)
            continue
        if os.path.exists(dst):
            skipped.append(n + " (already parked a copy exists)")
            continue
        os.rename(src, dst)
        done.append(n)
    return done, skipped


def restore(root, names):
    done, skipped = [], []
    for n in names:
        src = os.path.join(parked_dir(root), n)
        dst = os.path.join(root, n)
        if not os.path.isfile(os.path.join(src, "SKILL.md")):
            skipped.append(n)
            continue
        if os.path.exists(dst):
            skipped.append(n + " (target exists)")
            continue
        os.rename(src, dst)
        done.append(n)
    return done, skipped


def refresh(root):
    md = os.path.join(root, "skill-router", "SKILL.md")
    if not os.path.isfile(md):
        return True  # bare skills root without the router: nothing to rebuild
    with open(md, encoding="utf-8", errors="ignore") as fh:
        if "<!-- BEGIN INDEX -->" not in fh.read():
            return True  # router file without an index block: nothing to rebuild
    rc = subprocess.call(
        [sys.executable, ROUTER, "--skills", root, "--refresh"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return rc == 0


def parse_names(argv):
    out = []
    for chunk in argv:
        out.extend(x.strip() for x in chunk.split(",") if x.strip())
    return out


def main():
    ap = argparse.ArgumentParser(description="park / restore skills")
    ap.add_argument("--skills", default=os.environ.get("SKILLS_DIR", os.path.expanduser("~/.claude/skills")))
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--park", nargs="+", metavar="NAME")
    ap.add_argument("--restore", nargs="+", metavar="NAME")
    ap.add_argument("--restore-all", action="store_true")
    args = ap.parse_args()

    root = os.path.abspath(args.skills)
    if not os.path.isdir(root):
        print("no such skills root: %s" % root)
        return 1

    if args.list:
        print("active (%d): %s" % (len(list_skills(root)), ", ".join(list_skills(root))))
        p = list_parked(root)
        print("parked (%d): %s" % (len(p), ", ".join(p) if p else "-"))
        return 0

    changed = False
    if args.park:
        done, skipped = park(root, parse_names(args.park))
        if done:
            print("parked: " + ", ".join(done))
            changed = True
        if skipped:
            print("skipped: " + ", ".join(skipped))

    if args.restore:
        done, skipped = restore(root, parse_names(args.restore))
        if done:
            print("restored: " + ", ".join(done))
            changed = True
        if skipped:
            print("skipped: " + ", ".join(skipped))

    if args.restore_all:
        p = list_parked(root)
        done, skipped = restore(root, p)
        if done:
            print("restored: " + ", ".join(done))
            changed = True
        if skipped:
            print("skipped: " + ", ".join(skipped))

    if not changed:
        print("nothing changed")
        return 1

    if refresh(root):
        n = len(list_skills(root))
        print("index refreshed · %d skill(s) active" % n)
    else:
        print("index refresh failed - run router.py --refresh by hand")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
