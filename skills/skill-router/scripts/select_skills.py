#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pick the skills this project needs, install just those, and write a report.

Why: a full install is 58 skills. A host that lists only 20 skills in its affordance
(or that has a tight context budget) sees the wrong 20. The picker reduces the roster to
what this repo actually uses, and leaves a markdown report saying what was kept, parked
and why.

Modes:
    select_skills.py --skills ROOT --auto            detect from the files in --project
    select_skills.py --skills ROOT --pick a,b,c      explicit list
    select_skills.py --skills ROOT --auto --dry-run  print the plan, change nothing
    select_skills.py --skills ROOT --report FILE     write the report there

Skill selection is deterministic: a rule table keyed on file extensions and path names.
A skill that matches nothing is parked (moved to .parked/, reversible via tune.py).
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTER = os.path.join(HERE, "router.py")
TUNE = os.path.join(HERE, "tune.py")

# Always keep these: they are the routing layer itself.
ALWAYS = {
    "skill-router", "workflow", "skill-guard", "prompt-enhancer",
    "coding-standard", "code-guardian", "git-love",
}

# Rule table: (predicate, skill). A skill is kept if any rule matches.
# Predicates look at file extensions / directory names in the project tree.
EXT_UI = {".html", ".htm", ".css", ".scss", ".sass", ".less", ".jsx", ".tsx", ".vue",
          ".svelte", ".astro"}
EXT_JS = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx"}
EXT_PY = {".py"}
DIR_SKIP = {".git", "node_modules", "dist", "build", "__pycache__", ".venv", "venv",
            ".next", ".nuxt", "target", "vendor"}

RULES = [
    ("ui present (html / css / jsx / vue / astro)", EXT_UI,
     ["ui-polish", "ui-a11y-rules", "web-motion", "motion-quality"]),
    ("js / ts present", EXT_JS, []),  # no extra skill today; kept for the report line
    ("python present", EXT_PY, []),
    ("markdown docs", {".md", ".mdx"}, ["github-readme"]),
    ("chinese copy", {"__zh__"}, ["human-copy"]),
]


def scan_project(root):
    """Return (ext set, dir names) — cheap walk, skips vendor dirs."""
    exts = set()
    dirs = set()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in DIR_SKIP]
        dirs.add(os.path.basename(dirpath))
        for f in filenames:
            exts.add(os.path.splitext(f)[1].lower())
    return exts, dirs


def pick_for(exts, dirs):
    """Return (keep list, reasons list). Deterministic."""
    keep = set(ALWAYS)
    reasons = []
    for label, extset, skills in RULES:
        if label.startswith("chinese copy"):
            continue  # needs content inspection; not inferred
        if exts & extset:
            reasons.append((label, sorted(exts & extset)[:5]))
            keep.update(skills)
    return keep, reasons


def installed(root):
    if not os.path.isdir(root):
        return []
    return sorted(d for d in os.listdir(root)
                  if os.path.isfile(os.path.join(root, d, "SKILL.md")))


def parked(root):
    p = os.path.join(root, ".parked")
    if not os.path.isdir(p):
        return []
    return sorted(d for d in os.listdir(p)
                  if os.path.isfile(os.path.join(p, d, "SKILL.md")))


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).returncode


def write_report(path, root, kept, moved, back, reasons, tokens):
    lines = [
        "# skill selection report",
        "",
        "generated: %s" % time.strftime("%Y-%m-%d %H:%M:%S"),
        "skills root: `%s`" % root,
        "",
        "## kept (%d)" % len(kept),
        "",
    ]
    for k in kept:
        lines.append("- `%s`" % k)
    lines += ["", "## parked (%d)" % len(moved), ""]
    if moved:
        for m in moved:
            lines.append("- `%s`" % m)
    else:
        lines.append("(none)")
    if back:
        lines += ["", "## restored (%d)" % len(back), ""]
        for b in back:
            lines.append("- `%s`" % b)
    lines += ["", "## why", ""]
    if reasons:
        for label, files in reasons:
            lines.append("- %s — %s" % (label, ", ".join(files)))
    else:
        lines.append("- nothing detected; kept the always-on routing layer only")
    lines += ["", "## cost", "",
              "total tokens (skill bodies): **%d**" % tokens,
              "", "re-run with `python3 tune.py --skills <root> --restore-all` to undo.", ""]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def cost_total(root):
    rc = subprocess.run([sys.executable, os.path.join(HERE, "cost.py"),
                         "--skills", root, "--json"], capture_output=True, text=True)
    try:
        rows = json.loads(rc.stdout)
        return sum(r["tokens"] for r in rows)
    except Exception:
        return 0


def main():
    ap = argparse.ArgumentParser(description="pick skills for a project, install, report")
    ap.add_argument("--skills", required=True, help="skills root (where the skills live)")
    ap.add_argument("--project", default=".", help="project directory to inspect")
    ap.add_argument("--auto", action="store_true", help="detect from the project")
    ap.add_argument("--pick", default="", help="comma list of skills to keep")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", default="", help="write the report to this path")
    args = ap.parse_args()

    root = os.path.abspath(args.skills)
    have = installed(root)
    if not have:
        print("no skills under %s" % root, file=sys.stderr)
        return 2

    if args.pick:
        keep = set(x.strip() for x in args.pick.split(",") if x.strip())
        keep |= ALWAYS & set(have)
        reasons = [("explicit --pick", sorted(keep))]
    else:
        exts, dirs = scan_project(args.project)
        keep, reasons = pick_for(exts, dirs)
        keep = (keep & set(have)) | (ALWAYS & set(have))
    keep = sorted(keep)
    move = sorted(set(have) - set(keep))

    print("keep  : %d  %s" % (len(keep), " ".join(keep)))
    print("park  : %d  %s" % (len(move), " ".join(move) if move else "-"))
    for label, files in reasons:
        print("  why: %s — %s" % (label, ", ".join(files)))

    if args.dry_run:
        return 0

    back = []
    if move:
        rc = run([sys.executable, TUNE, "--skills", root, "--park", ",".join(move)])
        if rc != 0:
            print("tune --park failed", file=sys.stderr)
            return 1
    # 曾经被停掉、现在又选中的：恢复
    now_parked = set(parked(root))
    want_back = sorted((set(keep) & now_parked))
    if want_back:
        rc = run([sys.executable, TUNE, "--skills", root, "--restore", ",".join(want_back)])
        back = want_back

    kept = installed(root)
    tokens = cost_total(root)
    print("kept %d, parked %d%s" % (len(kept), len(parked(root)),
                                    ", restored %d" % len(back) if back else ""))
    print("tokens: %d" % tokens)

    if args.report:
        write_report(args.report, root, kept, parked(root), back, reasons, tokens)
        print("report: %s" % args.report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
