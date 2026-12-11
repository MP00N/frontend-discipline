#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Snapshot, compare and roll back an artifact.

The rules in this package are hypotheses measured on one project. This script makes
"did my change make it worse" answerable, and makes undo a file copy instead of a memory.

    python3 baseline.py --dir P --label before      # snapshot + backup
    python3 baseline.py --dir P --compare ID        # exit 1 on regressions
    python3 baseline.py --dir P --restore ID        # copy files back
    python3 baseline.py --dir P --list
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import analyze  # noqa: E402

# Snapshots and backups MUST live outside the skills tree: other tools scan that tree,
# and a backup containing test markup trips their placeholder checks.
STATE = os.environ.get("MQ_STATE_DIR") or os.path.expanduser("~/.cache/motion-quality")
SHOTS = os.path.join(STATE, "baselines")
BACKUPS = os.path.join(STATE, "backups")
EXTS = (".html", ".css", ".js", ".json", ".svg")


def artifact_files(root):
    out = {}
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        for name in names:
            if name.endswith(EXTS):
                full = os.path.join(base, name)
                rel = os.path.relpath(full, root)
                with open(full, "rb") as fh:
                    out[rel] = hashlib.sha256(fh.read()).hexdigest()
    return out


def run_browser(root):
    script = os.path.join(HERE, "browser_check.py")
    try:
        done = subprocess.run([sys.executable, script, "--dir", root],
                              capture_output=True, text=True, timeout=180)
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "reason": "%s: %s" % (type(exc).__name__, exc), "rows": []}
    rows = []
    for line in (done.stdout or "").splitlines():
        match = re.match(r"^(PASS|FAIL)\s+(\S.*?)\s{2,}(.*)$", line)
        if match:
            rows.append({"state": match.group(1), "name": match.group(2).strip(), "detail": match.group(3).strip()})
    if not rows:
        return {"available": False, "reason": "no browser assertions ran", "rows": []}
    return {"available": True, "rows": rows, "exit": done.returncode}


def snapshot(root, label):
    report = analyze.analyze(root)
    data = {
        "ts": int(time.time()),
        "label": label,
        "dir": os.path.abspath(root),
        "files": artifact_files(root),
        "scan": {
            "score": report["score"],
            "blockers": report["blockers"],
            "warns": report["warns"],
            "codes": sorted(report["codes"]),
        },
        "browser": run_browser(root),
    }
    os.makedirs(SHOTS, exist_ok=True)
    ident = "%s-%s" % (time.strftime("%H%M%S"), re.sub(r"\W+", "-", label)[:20])
    with open(os.path.join(SHOTS, ident + ".json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)

    dest = os.path.join(BACKUPS, ident)
    for rel in data["files"]:
        target = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(os.path.join(root, rel), target)
    print("snapshot %s  scan=%d/%dw  files=%d  browser=%s" % (
        ident, data["scan"]["blockers"], data["scan"]["warns"], len(data["files"]),
        "yes" if data["browser"]["available"] else "skipped"))
    print("backup   %s" % dest)
    return ident


def load(ident):
    path = os.path.join(SHOTS, ident + ".json")
    if not os.path.isfile(path):
        candidates = [f[:-5] for f in os.listdir(SHOTS) if f.endswith(".json") and ident in f]
        if len(candidates) != 1:
            raise SystemExit("no single snapshot matching %r (found %d)" % (ident, len(candidates)))
        path = os.path.join(SHOTS, candidates[0] + ".json")
        ident = candidates[0]
    with open(path, encoding="utf-8") as fh:
        return ident, json.load(fh)


def compare(root, ident):
    ident, base = load(ident)
    report = analyze.analyze(root)
    now = {"scan": {"score": report["score"], "blockers": report["blockers"],
                    "warns": report["warns"], "codes": sorted(report["codes"])},
           "files": artifact_files(root), "browser": run_browser(root)}

    problems = []
    if now["scan"]["blockers"] > base["scan"]["blockers"]:
        problems.append("blockers %d -> %d" % (base["scan"]["blockers"], now["scan"]["blockers"]))
    new_codes = sorted(set(now["scan"]["codes"]) - set(base["scan"]["codes"]))
    if base["browser"].get("available") and now["browser"].get("available"):
        before = {r["name"]: r["state"] for r in base["browser"]["rows"]}
        after = {r["name"]: r["state"] for r in now["browser"]["rows"]}
        for name, state in before.items():
            if state == "PASS" and after.get(name) == "FAIL":
                problems.append("browser regression: %s" % name)
    changed = sorted(k for k, v in now["files"].items() if base["files"].get(k) != v and k in base["files"])
    removed = sorted(set(base["files"]) - set(now["files"]))
    added = sorted(set(now["files"]) - set(base["files"]))

    print("baseline  %s  (%s)" % (ident, base["label"]))
    print("score     %d -> %d   blockers %d -> %d   warns %d -> %d" % (
        base["scan"]["score"], now["scan"]["score"],
        base["scan"]["blockers"], now["scan"]["blockers"],
        base["scan"]["warns"], now["scan"]["warns"]))
    print("changed   %s" % (", ".join(changed) if changed else "none"))
    if added:
        print("added     %s" % ", ".join(added))
    if removed:
        print("removed   %s" % ", ".join(removed))
    if new_codes:
        print("new warns %s  (each needs one sentence of justification)" % ", ".join(new_codes))
    if problems:
        print("\nREGRESSION")
        for item in problems:
            print("  - %s" % item)
        print("\nrollback: python3 scripts/baseline.py --dir %s --restore %s" % (root, ident))
        return 1
    print("\nno regression")
    return 0


def restore(root, ident):
    ident, base = load(ident)
    src = os.path.join(BACKUPS, ident)
    if not os.path.isdir(src):
        raise SystemExit("backup missing for %s; refusing to regenerate from memory" % ident)
    restored = []
    for rel in base["files"]:
        target = os.path.join(root, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(os.path.join(src, rel), target)
        restored.append(rel)
    now = set(artifact_files(root))
    extra = sorted(now - set(base["files"]))
    print("restored %d file(s) from %s" % (len(restored), src))
    if extra:
        print("left in place (created after the baseline, not deleted): %s" % ", ".join(extra))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=".")
    parser.add_argument("--label", default="snapshot")
    parser.add_argument("--compare")
    parser.add_argument("--restore")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()

    if args.list:
        for name in sorted(os.listdir(SHOTS)) if os.path.isdir(SHOTS) else []:
            print(name[:-5])
        return 0
    if args.compare:
        return compare(args.dir, args.compare)
    if args.restore:
        return restore(args.dir, args.restore)
    snapshot(args.dir, args.label)
    return 0


if __name__ == "__main__":
    sys.exit(main())
