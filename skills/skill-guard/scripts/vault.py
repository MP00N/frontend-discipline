#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
skill-guard vault - tamper-evidence for the skills directory.

Hashes every file under the skills root and stores a manifest OUTSIDE that root.
Any later change is detectable. This is tamper-EVIDENT, not tamper-PROOF: a process
with write access to the filesystem can still change files. What it cannot do is
change them without the fingerprint changing.

Commands:
    vault.py seal              hash everything, write the manifest, write the content mirror
    vault.py verify            re-hash and compare; exit 1 on any drift
    vault.py restore [path...] copy files back from the mirror (default: everything)
    vault.py lock              drop write permission from every skill file and directory
    vault.py unlock            restore write permission
    vault.py status            one-line summary

Detection without recovery is only half a mechanism. `seal` therefore stores content as
well as hashes: the manifest says what should be there, the mirror holds a copy of it.

Exit codes: 0 ok, 1 drift or mismatch, 2 error.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time

DEFAULT_SKILLS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# The vault lives inside the skills root because that is the only path that survives.
#
# It was originally under /workspace, which turned out to be a bind mount keyed to a
# workspace UUID - switching workspaces in the host app swaps the whole directory out from
# under the vault. The container's /root is rebuilt on restart and /tmp is tmpfs. /skills
# is application data: it survived both.
#
# Putting it inside the protected directory is a real weakening - a coordinated rewrite can
# take both - which is exactly why the off-device fingerprint exists. It is excluded from
# the scan so the manifest cannot try to hash its own mirror.
DEFAULT_VAULT = os.path.join(DEFAULT_SKILLS, ".vault")
SKIP_DIRS = {"__pycache__", ".git", ".vault"}

# A skill contains two kinds of file.
#
#   DEFINITION - the instructions. Changing one of these is tampering.
#   STATE      - data the skill maintains while doing its job. Changing one of these
#                is normal operation.
#
# Hashing both indiscriminately makes the ledger fire on every legitimate write, and a
# detector that cries wolf gets ignored - which costs more than not having one.
# State files are still hashed and still reported; they just do not count as drift.
STATE_PATTERNS = [
    r"(^|/)ledger/",
    r"(^|/)state/",
    r"\.state\.json$",
]


def is_state(relpath):
    return any(re.search(p, relpath) for p in STATE_PATTERNS)


# ---------------------------------------------------------------- helpers

def find_skill_roots(root):
    """Directories directly under `root` that actually contain a SKILL.md."""
    roots = []
    try:
        entries = sorted(os.listdir(root))
    except OSError:
        return roots
    for name in entries:
        if name in SKIP_DIRS or name.startswith("."):
            continue
        path = os.path.join(root, name)
        if os.path.isdir(path) and os.path.isfile(os.path.join(path, "SKILL.md")):
            roots.append(path)
    return roots


def iter_files(root):
    """Yield (relpath, fullpath) for every file inside a skill.

    Scoped to directories that contain a SKILL.md, not everything that happens to live
    under the skills root. Something else on this machine writes backup tarballs into
    /skills - they are not changes to any skill, and reporting them as drift is how a
    reader learns to ignore drift.

    A deleted skill still shows up correctly: its directory stops being a skill root, so
    every file under it is reported as removed.
    """
    for skill_root in find_skill_roots(root):
        for dirpath, dirnames, filenames in os.walk(skill_root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for name in sorted(filenames):
                full = os.path.join(dirpath, name)
                yield os.path.relpath(full, root), full


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(root):
    files = {}
    for rel, full in iter_files(root):
        try:
            st = os.stat(full)
            digest = sha256_file(full)
        except OSError:
            continue
        files[rel] = {"sha256": digest, "size": st.st_size}
    return files


def fingerprint(files):
    """Fingerprint over the DEFINITIONS only.

    State files are deliberately excluded. They change during normal use, and an anchor
    that drifts on its own cannot anchor anything - the off-device copy would go stale
    every time a skill did its job.
    """
    lines = ["%s:%s" % (p, files[p]["sha256"])
             for p in sorted(files) if not is_state(p)]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:32]


def manifest_path(vault):
    return os.path.join(vault, "manifest.json")


def mirror_path(vault):
    return os.path.join(vault, "mirror")


def write_and_confirm(path, payload):
    """Write a text file, then read it back and compare.

    The ledger rule this exists for: a tool reporting success is not evidence the bytes
    reached the disk. This directory was once rolled back to a previous state by the host
    application while every write reported success.
    """
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(payload)
        with open(path, encoding="utf-8") as fh:
            actual = fh.read()
    except OSError as exc:
        return False, "i/o error: %s" % exc

    if actual != payload:
        return False, ("read-back differs: wrote %d bytes, read %d"
                       % (len(payload), len(actual)))
    return True, None


def write_mirror(vault, skills_root, files):
    """Copy the content of every tracked file into the mirror.

    The mirror is a derived artefact - it is produced by `seal` and never edited by hand.
    That is what keeps it from becoming a second source of truth that drifts.

    Returns (written, failures). A silently short mirror is worse than none: it is the
    thing you reach for in an emergency.
    """
    root = mirror_path(vault)
    if os.path.isdir(root):
        shutil.rmtree(root)
    written, failures = 0, []
    for rel in sorted(files):
        src = os.path.join(skills_root, rel)
        dst = os.path.join(root, rel)
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            written += 1
        except OSError as exc:
            failures.append("%s: %s" % (rel, exc))
    return written, failures


def check_mirror(vault, manifest):
    """Compare mirror content against the manifest hashes.

    Returns None when there is no mirror, otherwise a list of problems. A corrupted
    mirror is worse than no mirror, because it is the thing you reach for in an
    emergency - and you find out then.
    """
    root = mirror_path(vault)
    if not os.path.isdir(root):
        return None
    problems = []
    for rel, meta in sorted(manifest.get("files", {}).items()):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            problems.append("missing from mirror: %s" % rel)
            continue
        try:
            if sha256_file(path) != meta["sha256"]:
                problems.append("mirror content differs: %s" % rel)
        except OSError as exc:
            problems.append("unreadable in mirror: %s (%s)" % (rel, exc))
    return problems


def load_manifest(vault):
    path = manifest_path(vault)
    if not os.path.isfile(path):
        print("no manifest at %s - run `seal` first" % path, file=sys.stderr)
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print("could not read manifest: %s" % exc, file=sys.stderr)
        return None


# ---------------------------------------------------------------- commands

def cmd_seal(args):
    files = snapshot(args.skills)
    if not files:
        print("nothing to seal under %s" % args.skills, file=sys.stderr)
        return 2

    fp = fingerprint(files)
    manifest = {
        "sealed_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "skills_root": os.path.abspath(args.skills),
        "file_count": len(files),
        "fingerprint": fp,
        "files": files,
    }

    path = manifest_path(args.vault)
    payload = json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True)
    ok, why = write_and_confirm(path, payload)
    if not ok:
        print("the manifest did not land: %s" % why, file=sys.stderr)
        print("something is rewriting this directory - retry, or check the mount",
              file=sys.stderr)
        return 2

    mirrored, failures = write_mirror(args.vault, args.skills, files)
    if failures:
        print("the mirror is incomplete (%d of %d written):"
              % (mirrored, len(files)), file=sys.stderr)
        for line in failures[:5]:
            print("  %s" % line, file=sys.stderr)
        return 2

    # Read the mirror back and compare it against the manifest just written. Writing is
    # not the same as landing.
    problems = check_mirror(args.vault, manifest)
    if problems:
        print("the mirror did not land correctly:", file=sys.stderr)
        for line in problems[:5]:
            print("  %s" % line, file=sys.stderr)
        return 2

    state_count = sum(1 for p in files if is_state(p))
    print("sealed %d file(s)  (%d definition, %d state)"
          % (len(files), len(files) - state_count, state_count))
    print("manifest   %s  (read back and confirmed)" % path)
    print("mirror     %s  (%d file(s), verified against the manifest)"
          % (mirror_path(args.vault), mirrored))
    print()
    print("FINGERPRINT  %s" % fp)
    print()
    print("This covers definitions only. State files change during normal use, so")
    print("including them would make the fingerprint drift on its own.")
    print()
    print("Record it somewhere OFF this device. If the manifest is ever rewritten")
    print("along with the skills, this outside copy is what catches it.")
    return 0


def classify_changes(old, new):
    """Split file changes into definition drift and expected state churn."""
    modified = [p for p in old if p in new and old[p]["sha256"] != new[p]["sha256"]]
    removed = [p for p in old if p not in new]
    added = [p for p in new if p not in old]

    def split(paths):
        return (sorted(p for p in paths if not is_state(p)),
                sorted(p for p in paths if is_state(p)))

    mod_def, mod_state = split(modified)
    rm_def, rm_state = split(removed)
    add_def, add_state = split(added)

    return {
        "mod_def": mod_def, "mod_state": mod_state,
        "rm_def": rm_def, "rm_state": rm_state,
        "add_def": add_def, "add_state": add_state,
    }


def report_changes(changes):
    """Print the drift and state sections. Returns True when definitions drifted."""
    drift = False
    for key, label in (("mod_def", "MODIFIED"),
                       ("add_def", "ADDED"),
                       ("rm_def", "REMOVED")):
        rows = changes[key]
        if not rows:
            continue
        drift = True
        print("[%s] %d  (definition - this is drift)" % (label, len(rows)))
        for path in rows:
            print("  %s" % path)
        print()

    groups = ((changes["mod_state"], "modified"),
              (changes["add_state"], "added"),
              (changes["rm_state"], "removed"))
    total = sum(len(rows) for rows, _ in groups)
    if total:
        print("[STATE] %d  (expected churn - NOT drift)" % total)
        for rows, verb in groups:
            for path in rows:
                print("  %-9s %s" % (verb, path))
        print("  These are files the skills maintain while doing their job.")
        print("  They are hashed and reported, but they do not count as tampering.")
        print()
    return drift


def report_mirror(problems):
    """Print mirror status.

    A bad mirror is deliberately not treated as drift: the definitions are intact, so
    resealing is the fix rather than a cover-up.
    """
    if problems is None:
        print("[MIRROR] none - no recovery copy exists.")
        print("         Run `seal` to create one. Detection without recovery is half")
        print("         a mechanism: verify tells you what changed, not how to undo it.")
        print()
        return
    if problems:
        print("[MIRROR] %d problem(s) - the recovery copy is not trustworthy"
              % len(problems))
        for path in problems:
            print("  %s" % path)
        print("  Do not restore from it until this is resolved.")
        print()


def cmd_verify(args):
    manifest = load_manifest(args.vault)
    if manifest is None:
        return 2

    old = manifest.get("files", {})
    new = snapshot(args.skills)
    changes = classify_changes(old, new)

    current_fp = fingerprint(new)
    stored_fp = manifest.get("fingerprint")
    manifest_intact = (fingerprint(old) == stored_fp) if old else False

    print("=== skill-guard verify ===")
    print("manifest   %s" % manifest_path(args.vault))
    print("sealed at  %s  (%d file(s))" % (manifest.get("sealed_at", "?"), len(old)))
    print("scanned    %d file(s) now" % len(new))
    print()

    drift = report_changes(changes)

    if not manifest_intact:
        print("[WARNING] the manifest's own fingerprint does not match its contents.")
        print("          The manifest was edited directly, not produced by `seal`.")
        print()

    mirror_problems = check_mirror(args.vault, manifest)
    report_mirror(mirror_problems)

    if args.against:
        if current_fp == args.against:
            print("[FINGERPRINT] matches the expected value")
        else:
            print("[FINGERPRINT] MISMATCH")
            print("  expected  %s" % args.against)
            print("  current   %s" % current_fp)
            drift = True
        print()

    if not drift and manifest_intact and not mirror_problems:
        print("[CLEAN] no drift. fingerprint %s" % current_fp)
        return 0

    print("current fingerprint  %s" % current_fp)
    print("sealed  fingerprint  %s" % stored_fp)
    print()

    if drift or not manifest_intact:
        print("Do NOT reseal to make this go away. Report the drift first.")
    else:
        print("Definitions are clean - only the recovery mirror is bad.")
        print("Resealing is safe here and rebuilds it.")
    return 1


def cmd_restore(args):
    root = mirror_path(args.vault)
    if not os.path.isdir(root):
        print("no mirror at %s - run `seal` first" % root, file=sys.stderr)
        return 2

    manifest = load_manifest(args.vault)
    if manifest is None:
        return 2
    tracked = set(manifest.get("files", {}))

    wanted = args.paths or sorted(tracked)
    restored, failed = [], []
    base = os.path.abspath(args.skills)
    for rel in wanted:
        if rel not in tracked:
            failed.append((rel, "not in the manifest"))
            continue
        # A manifest entry is data, not a path you can trust. `../` in a tampered manifest
        # would write outside the skills root - the one place restore must never reach.
        dst = os.path.abspath(os.path.join(base, rel))
        if os.path.commonpath([base, dst]) != base or dst == base:
            failed.append((rel, "path escapes the skills root"))
            continue
        src = os.path.join(root, rel)
        if not os.path.isfile(src):
            failed.append((rel, "not in the mirror"))
            continue
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            restored.append(rel)
        except OSError as exc:
            failed.append((rel, "copy failed: %s" % exc))

    print("restored %d file(s) from %s" % (len(restored), root))
    for rel in restored:
        print("  %s" % rel)
    for rel, why in failed:
        print("  [FAILED] %s - %s" % (rel, why))
    if restored:
        print()
        print("Run `verify` next. Restoring is not the same as verifying - the mirror")
        print("could be wrong too, and you would not know until you checked.")
    return 1 if failed else 0


def set_writable(root, writable):
    """Set or clear write bits on every path under root. Returns paths touched."""
    targets = []
    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        targets.append(dirpath)
        targets.extend(os.path.join(dirpath, n) for n in filenames)
    targets.append(root)

    touched = 0
    for p in targets:
        try:
            mode = os.stat(p).st_mode
            os.chmod(p, (mode | 0o200) if writable else (mode & ~0o222))
            touched += 1
        except OSError:
            pass
    return touched


def probe_writable(root):
    """Empirically test whether clearing write bits actually blocks writes.

    Reading the mode back is NOT trustworthy. A syscall-interception layer (proot)
    can fake the mode within the calling process while the real file keeps its
    original permissions, and a root process bypasses permission bits entirely.

    The only honest test is to try the write.
    """
    probe = os.path.join(root, ".lock_probe")
    blocked = False
    try:
        with open(probe, "w") as fh:
            fh.write("probe")
        os.chmod(probe, 0o400)
        try:
            with open(probe, "a") as fh:
                fh.write("x")
        except OSError:
            blocked = True
    except OSError:
        blocked = True  # could not even create the probe; treat as blocked
    finally:
        try:
            os.chmod(probe, 0o600)
            os.remove(probe)
        except OSError:
            pass
    return blocked


def cmd_lock(args):
    if not probe_writable(args.skills):
        print("[UNSUPPORTED] Locking does not work here.")
        print()
        print("              A probe file was chmod'ed to 0400 and then written to")
        print("              successfully. Clearing write bits has no effect.")
        print()
        print("              Two reasons this happens, and they often combine:")
        print("                - a syscall-interception layer (proot) fakes the mode")
        print("                  change inside the calling process only")
        print("                - the process runs as root, and root bypasses")
        print("                  permission bits entirely")
        print()
        print("              Nothing was locked. Do not believe otherwise.")
        print("              The manifest layer still works - use `verify`.")
        return 0

    touched = set_writable(args.skills, False)
    print("locked %d path(s) under %s" % (touched, args.skills))
    print("Verified by write probe: a read-only file really did reject the write.")
    return 0


def cmd_unlock(args):
    touched = set_writable(args.skills, True)
    print("restored write bits on %d path(s)" % touched)
    print("Reseal with `seal` once the change is done.")
    return 0


def cmd_status(args):
    manifest = load_manifest(args.vault)
    if manifest is None:
        return 2
    new = snapshot(args.skills)
    old = manifest.get("files", {})

    changed = [p for p in old if p in new and old[p]["sha256"] != new[p]["sha256"]]
    changed += [p for p in old if p not in new]
    changed += [p for p in new if p not in old]

    defs = [p for p in changed if not is_state(p)]
    state = [p for p in changed if is_state(p)]

    if defs:
        verdict = "DRIFT (%d definition)" % len(defs)
    else:
        verdict = "CLEAN"

    line = "%s  %d file(s) sealed %s  fingerprint %s" % (
        verdict, len(old), manifest.get("sealed_at", "?"),
        manifest.get("fingerprint", "?"))
    if state:
        line += "  (+%d state change, expected)" % len(state)
    print(line)
    return 0 if not defs else 1


# ---------------------------------------------------------------- main

def build_parser():
    """Subparsers, not a single positional command.

    With one parser, `restore --vault X some/path` fails: argparse cannot interleave a
    `nargs="*"` positional with an optional that appears first. The user would have to
    remember to put paths before options - a landmine. Subparsers give each command its
    own namespace and the problem disappears.
    """
    ap = argparse.ArgumentParser(description="skill-guard vault")
    sub = ap.add_subparsers(dest="command", required=True)

    def common(parser):
        parser.add_argument("--skills", default=DEFAULT_SKILLS, help="skills root")
        parser.add_argument("--vault", default=DEFAULT_VAULT, help="where the vault lives")

    common(sub.add_parser("seal", help="hash everything; write the manifest and mirror"))

    p = sub.add_parser("verify", help="re-hash and compare; exit 1 on drift")
    common(p)
    p.add_argument("--against", default=None,
                   help="compare against a fingerprint recorded off-device")

    p = sub.add_parser("restore", help="copy files back from the mirror")
    common(p)
    p.add_argument("paths", nargs="*", help="relative paths (default: everything)")

    common(sub.add_parser("lock", help="try to drop write permission on skill files"))
    common(sub.add_parser("unlock", help="restore write permission"))
    common(sub.add_parser("status", help="one-line summary"))

    return ap


def main():
    args = build_parser().parse_args()

    handlers = {
        "seal": cmd_seal, "verify": cmd_verify, "restore": cmd_restore,
        "lock": cmd_lock, "unlock": cmd_unlock, "status": cmd_status,
    }
    try:
        return handlers[args.command](args)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
