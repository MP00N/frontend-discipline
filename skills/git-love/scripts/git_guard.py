#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only repository inspection with a verdict.

The point is not to describe git. It is to answer one question before any edit or commit:
is this working tree in a state where a mistake can still be undone?

    python3 git_guard.py [--dir PATH] [--commit-intent] [--json]

Verdicts:
    SAFE       clean, on a branch, nothing in progress
    CAUTION    usable but something is loose (dirty tree, detached, no upstream)
    BLOCKED    stop: an operation is in progress, or you are off-branch with uncommitted work
Exit 0 for SAFE/CAUTION, 1 for BLOCKED, 2 when git or the repo is missing.
"""

import argparse
import json
import os
import subprocess
import sys

SUSPECT = (".env", ".pem", ".key", "id_rsa", "id_ed25519", "credentials")
BIG = 5 * 1024 * 1024


def git(cwd, *args):
    return subprocess.run(["git"] + list(args), cwd=cwd, capture_output=True, text=True)


def inspect(path, commit_intent=False):
    out = {"dir": os.path.abspath(path), "checks": {}, "notes": [], "suggest": []}

    if not os.path.isdir(path):
        out["verdict"] = "NO_DIR"
        out["notes"].append("no such directory: %s" % path)
        return out, 2

    if subprocess.run(["sh", "-c", "command -v git"], capture_output=True).returncode != 0:
        out["verdict"] = "NO_GIT"
        out["notes"].append("git is not on PATH; report that instead of claiming any commit happened")
        return out, 2

    if git(path, "rev-parse", "--git-dir").returncode != 0:
        out["verdict"] = "NO_REPO"
        out["notes"].append("not a git repository; `git init` is a decision for the user, not for you")
        return out, 2

    branch = git(path, "branch", "--show-current").stdout.strip()
    dirty = [l for l in git(path, "status", "--porcelain").stdout.splitlines() if l.strip()]
    markers = []
    for name, label in (("MERGE_HEAD", "merge"), ("CHERRY_PICK_HEAD", "cherry-pick"),
                        ("rebase-merge", "rebase"), ("rebase-apply", "rebase"), ("BISECT_LOG", "bisect")):
        probe = git(path, "rev-parse", "--git-path", name).stdout.strip()
        if probe and os.path.exists(os.path.join(path, probe)):
            markers.append(label)

    upstream = None
    up = git(path, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    if up.returncode == 0:
        upstream = up.stdout.strip()
    ahead = behind = None
    if upstream:
        counts = git(path, "rev-list", "--left-right", "--count", "@{u}...HEAD")
        if counts.returncode == 0:
            parts = counts.stdout.split()
            if len(parts) == 2:
                behind, ahead = int(parts[0]), int(parts[1])

    stashes = len([l for l in git(path, "stash", "list").stdout.splitlines() if l.strip()])
    staged = [l for l in git(path, "diff", "--cached", "--name-only").stdout.splitlines() if l.strip()]
    big = [f for f in staged if os.path.isfile(os.path.join(path, f))
           and os.path.getsize(os.path.join(path, f)) > BIG]
    suspect = [f for f in staged if any(s in os.path.basename(f).lower() for s in SUSPECT)]

    out["checks"] = {
        "branch": branch or None,
        "detached": branch == "",
        "dirty_files": len(dirty),
        "in_progress": markers,
        "upstream": upstream,
        "ahead": ahead,
        "behind": behind,
        "stashes": stashes,
        "staged": staged,
        "staged_big": big,
        "staged_suspect": suspect,
    }

    if markers:
        out["verdict"] = "BLOCKED"
        out["notes"].append("operation in progress: %s" % ", ".join(sorted(set(markers))))
        out["suggest"].append("git %s --abort   # or finish it; do not start another change" % markers[0])
    elif branch == "" and dirty:
        out["verdict"] = "BLOCKED"
        out["notes"].append("detached HEAD with uncommitted work: a checkout loses it")
        out["suggest"].append("git switch -c rescue-$(date +%s)   # anchor before anything else")
    elif commit_intent and dirty:
        out["verdict"] = "CAUTION"
        out["notes"].append("%d file(s) dirty: unrelated work must not enter this commit" % len(dirty))
        out["suggest"].append("git stash -u   # or commit the unrelated part separately")
    elif branch == "":
        out["verdict"] = "CAUTION"
        out["notes"].append("detached HEAD; commits here belong to no branch")
    elif not upstream:
        out["verdict"] = "CAUTION"
        out["notes"].append("no upstream: @{u} checks fail, and 'pushed' cannot be asserted")
        out["suggest"].append("git push -u origin %s" % branch)
    else:
        out["verdict"] = "SAFE" if not dirty else "CAUTION"
        if dirty:
            out["notes"].append("%d file(s) dirty" % len(dirty))

    if big:
        out["notes"].append("staged file over 5MB: %s" % ", ".join(big))
    if suspect:
        out["notes"].append("staged file looks like a secret: %s" % ", ".join(suspect))
    if big or suspect:
        out["verdict"] = "BLOCKED"
        out["suggest"].append("git restore --staged <file>   # never commit secrets or large binaries")

    return out, (1 if out["verdict"] == "BLOCKED" else 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=".")
    parser.add_argument("--commit-intent", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    report, code = inspect(args.dir, args.commit_intent)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return code

    print("verdict %s  (inferred from repo state; not your team's policy)" % report["verdict"])
    for key, value in report["checks"].items():
        print("  %-15s %s" % (key, value))
    for note in report["notes"]:
        print("! %s" % note)
    for line in report["suggest"]:
        print("> %s" % line)
    return code


if __name__ == "__main__":
    sys.exit(main())
