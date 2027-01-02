#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hash-based sync between the pack and an installed skills directory.

Why: `upgrade.sh` used to re-copy every file on every run (2346 files, 62 MB). Most of
them did not change. This compares sha256 per file and only writes what differs.

It also answers "what would change?" without touching anything (--dry-run), and keeps the
record so the next run can compare again.

The mapping (which pack directory becomes which installed directory) lives here, in one
place. `install.sh` does the first install; this script does the incremental sync and
writes the hash manifest.

Usage:
    python3 upgrade-sync.py --source <pack> --dest <skills-dir> --tier full|lite [--dry-run]
    python3 upgrade-sync.py --source <pack> --dest <skills-dir> --tier full --write-manifest
    python3 upgrade-sync.py --source <pack> --tier full --list

The manifest records the **source** hash of every file (what the pack shipped, before the
breach patch). That way the comparison works whether or not the patch was applied: the
patch flag is stored separately in <dest>/.frontend-discipline.patch ("1" or "0").

Manifest: <dest>/.frontend-discipline.sha256  (one line per file: "<sha256>  <relpath>")
Patch flag: <dest>/.frontend-discipline.patch
If the manifest is missing (an old install, or it was deleted), the caller falls back to a
full install - there is nothing to compare against.
"""
import argparse
import hashlib
import json
import os
import sys

MANIFEST = ".frontend-discipline.sha256"
# The router index is rewritten by `router.py --refresh` after install, so its hash on
# disk will never match the pack's copy. Never treat it as "changed".
SKIP = {"skill-router/SKILL.md"}
CHUNK = 1 << 20
PATCH_RULES = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "patches", "cccodroid-breach.json")

# (pack-relative source dir, installed dir name). Mirrors install.sh.
LITE = [
    ("skills", "*"),  # every subdir of skills/ -> its own name
]
FULL_EXTRA = [
    ("vendors/scroll-world", "scroll-world"),
    ("vendors/diagram-design", "diagram-design"),
    ("vendors/video-shotcraft", "video-shotcraft"),
    ("vendors/taste-skill/skills/design-taste-frontend", "design-taste-frontend"),
    ("vendors/make-interfaces-feel-better/skills/make-interfaces-feel-better",
     "make-interfaces-feel-better"),
    ("vendors/impeccable/.agent/skills/impeccable", "impeccable"),
    ("vendors/modern-web-guidance/skills/modern-web-guidance", "modern-web-guidance"),
    ("vendors/hallmark/skills/hallmark", "hallmark"),
    ("vendors/ui-ux-pro-max/skills/ui-ux-pro-max", "ui-ux-pro-max"),
    ("vendors/frontend-slides", "frontend-slides"),
    ("vendors/archify", "archify"),
]
GLOB_VENDORS = [
    ("vendors/jakub-skills", 1),
    ("vendors/emil-skills/skills", 1),
    ("vendors/uizze/skills", 1),
]


PATCH_FLAG = ".frontend-discipline.patch"


def patch_enabled(dest):
    """True if the installed tree has the breach patch applied (default: yes)."""
    p = os.path.join(dest, PATCH_FLAG)
    if not os.path.isfile(p):
        return True
    try:
        with open(p, encoding="utf-8") as fh:
            return fh.read().strip() != "0"
    except OSError:
        return True


def write_patch_flag(dest, on):
    with open(os.path.join(dest, PATCH_FLAG), "w", encoding="utf-8") as fh:
        fh.write("1\n" if on else "0\n")


def load_patch():
    """{installed_relpath: [(old, new), ...]} from the breach patch, if present."""
    if not os.path.isfile(PATCH_RULES):
        return {}
    try:
        with open(PATCH_RULES, encoding="utf-8") as fh:
            rules = json.load(fh)
    except Exception:
        return {}
    out = {}
    for r in rules:
        out.setdefault(r["file"], []).append((r["old"], r["new"]))
    return out


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def expected_hash(path, rel, patch):
    """Source hash (what the pack shipped, before any patch)."""
    return sha256_file(path)


def collect(src, tier):
    """Return {installed_relpath: source_abs_path} for the tier."""
    out = {}
    skills_dir = os.path.join(src, "skills")
    if os.path.isdir(skills_dir):
        for name in sorted(os.listdir(skills_dir)):
            d = os.path.join(skills_dir, name)
            if os.path.isdir(d):
                add_tree(d, name, out)
    if tier == "full":
        for rel, name in FULL_EXTRA:
            d = os.path.join(src, rel)
            if os.path.isdir(d):
                add_tree(d, name, out)
        for rel, depth in GLOB_VENDORS:
            base = os.path.join(src, rel)
            if not os.path.isdir(base):
                continue
            for name in sorted(os.listdir(base)):
                d = os.path.join(base, name)
                if os.path.isdir(d):
                    add_tree(d, name, out)
    return out


def add_tree(src_dir, installed_name, out):
    for root, _dirs, files in os.walk(src_dir):
        for f in files:
            if f == MANIFEST:
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, src_dir)
            key = os.path.join(installed_name, rel)
            if key in SKIP:
                continue
            out[key] = p


def read_manifest(dest):
    path = os.path.join(dest, MANIFEST)
    if not os.path.isfile(path):
        return None
    m = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("  ", 1)
            if len(parts) == 2:
                m[parts[1]] = parts[0]
    return m


def write_manifest(dest, mapping):
    path = os.path.join(dest, MANIFEST)
    lines = ["%s  %s" % (h, rel) for rel, h in sorted(mapping.items())]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def diff(src, dest, tier):
    """Return (to_copy, same, to_remove) with sha256 computed on both sides."""
    want = collect(src, tier)
    old = read_manifest(dest) or {}
    patch = load_patch() if patch_enabled(dest) else {}
    to_copy, same = [], []
    new_hash = {}
    for rel, sp in want.items():
        h = sha256_file(sp)          # source hash: what the pack shipped
        new_hash[rel] = h
        dp = os.path.join(dest, rel)
        if not os.path.isfile(dp):
            to_copy.append(rel)
            continue
        # The manifest says what source version is installed; that is the comparison.
        if old.get(rel) == h:
            same.append(rel)
        else:
            to_copy.append(rel)
    to_remove = sorted(set(old) - set(new_hash))
    return want, new_hash, to_copy, same, to_remove


def main():
    ap = argparse.ArgumentParser(description="hash-based sync for the installed skills")
    ap.add_argument("--source", required=True, help="pack root")
    ap.add_argument("--dest", help="installed skills directory")
    ap.add_argument("--tier", default="full", choices=["full", "lite"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-patch", action="store_true",
                    help="do not apply the cccodroid breach patch (recorded in the patch flag)")
    ap.add_argument("--patch", action="store_true",
                    help="apply the cccodroid breach patch (default when installing fresh)")
    ap.add_argument("--write-manifest", action="store_true",
                    help="only (re)write the hash manifest, copy nothing")
    ap.add_argument("--list", action="store_true", help="print the file list and exit")
    args = ap.parse_args()

    src = os.path.abspath(args.source)
    if not os.path.isdir(src):
        print("no such pack root: %s" % src, file=sys.stderr)
        return 2

    want = collect(src, args.tier)
    if args.list:
        for rel in sorted(want):
            print(rel)
        print("%d file(s), tier=%s" % (len(want), args.tier), file=sys.stderr)
        return 0

    if not args.dest:
        ap.error("--dest is required unless --list is used")
    dest = os.path.abspath(args.dest)
    if not os.path.isdir(dest):
        print("no such installed dir: %s" % dest, file=sys.stderr)
        return 2

    if args.no_patch and args.patch:
        ap.error("--patch and --no-patch are mutually exclusive")
    if args.no_patch:
        write_patch_flag(dest, False)
    elif args.patch:
        write_patch_flag(dest, True)

    if args.write_manifest:
        hashes = {rel: sha256_file(p) for rel, p in want.items()}
        write_manifest(dest, hashes)
        print("wrote %s (%d files)" % (MANIFEST, len(hashes)))
        return 0

    want, new_hash, to_copy, same, to_remove = diff(src, dest, args.tier)

    if args.dry_run:
        print("upgrade-sync (dry run): %d to copy, %d unchanged, %d to remove"
              % (len(to_copy), len(same), len(to_remove)))
        for rel in to_copy[:20]:
            print("  copy   %s" % rel)
        if len(to_copy) > 20:
            print("  ... %d more" % (len(to_copy) - 20))
        for rel in to_remove[:10]:
            print("  remove %s" % rel)
        return 0

    patch = load_patch() if patch_enabled(dest) else {}
    for rel in to_copy:
        dp = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(dp), exist_ok=True)
        rules = patch.get(rel)
        if rules:
            with open(want[rel], encoding="utf-8") as fh:
                text = fh.read()
            for old, new in rules:
                text = text.replace(old, new)
            with open(dp, "w", encoding="utf-8") as fh:
                fh.write(text)
        else:
            with open(want[rel], "rb") as a, open(dp, "wb") as b:
                while True:
                    chunk = a.read(CHUNK)
                    if not chunk:
                        break
                    b.write(chunk)
    for rel in to_remove:
        dp = os.path.join(dest, rel)
        try:
            os.remove(dp)
        except OSError:
            pass

    write_manifest(dest, new_hash)
    print("upgrade-sync: %d copied, %d unchanged, %d removed"
          % (len(to_copy), len(same), len(to_remove)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
