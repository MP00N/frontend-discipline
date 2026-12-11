#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self test for git-love.

Every case builds a throwaway repository under /tmp. It never touches the user's repo.
A failing case means this skill must stop claiming that verdict, not that the test is strict.

Usage: python3 selftest.py [--verbose]
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VERBOSE = "--verbose" in sys.argv
RESULTS = []


def sh(cwd, *args):
    return subprocess.run(list(args), cwd=cwd, capture_output=True, text=True)


def git_repo():
    root = tempfile.mkdtemp(prefix="gl-")
    sh(root, "git", "init", "-q")
    sh(root, "git", "config", "user.email", "t@example.invalid")
    sh(root, "git", "config", "user.name", "t")
    with open(os.path.join(root, "a.txt"), "w") as fh:
        fh.write("one\n")
    sh(root, "git", "add", "a.txt")
    sh(root, "git", "commit", "-qm", "feat(seed): add the first file\n\nbecause tests need a base")
    return root


def guard(path, *args):
    done = subprocess.run([sys.executable, os.path.join(HERE, "git_guard.py"), "--dir", path, "--json"] + list(args),
                          capture_output=True, text=True, timeout=120)
    payload = json.loads(done.stdout) if done.stdout.strip().startswith("{") else {}
    return done.returncode, payload


def msg(text):
    done = subprocess.run([sys.executable, os.path.join(HERE, "msg_check.py"), "--message", text],
                          capture_output=True, text=True, timeout=60)
    return done.returncode, done.stdout


def case(name, fn):
    try:
        ok, detail = fn()
    except Exception as exc:  # noqa: BLE001
        ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
    RESULTS.append((name, ok, detail))
    print("%s  %-26s %s" % ("PASS" if ok else "FAIL", name, detail if (VERBOSE or not ok) else ""))


def c_no_repo():
    path = tempfile.mkdtemp(prefix="gl-norepo-")
    code, payload = guard(path)
    shutil.rmtree(path, ignore_errors=True)
    return (code == 2 and payload.get("verdict") == "NO_REPO"), "code=%s verdict=%s" % (code, payload.get("verdict"))


def c_no_upstream():
    root = git_repo()
    code, payload = guard(root)
    shutil.rmtree(root, ignore_errors=True)
    return (code == 0 and payload.get("verdict") == "CAUTION"
            and payload.get("checks", {}).get("upstream") is None), \
        "verdict=%s (no upstream must be CAUTION, not SAFE)" % payload.get("verdict")


def c_clean_with_upstream():
    root = git_repo()
    branch = sh(root, "git", "branch", "--show-current").stdout.strip()
    # A real `git push` to a local bare repo fails with "bad pack" under proot here,
    # so the upstream is configured directly. The thing under test is the reading, not the push.
    sh(root, "git", "remote", "add", "origin", "/tmp/git-love-nonexistent")
    sh(root, "git", "config", "branch.%s.remote" % branch, "origin")
    sh(root, "git", "config", "branch.%s.merge" % branch, "refs/heads/%s" % branch)
    sh(root, "git", "update-ref", "refs/remotes/origin/%s" % branch, "HEAD")
    code, payload = guard(root)
    shutil.rmtree(root, ignore_errors=True)
    return (code == 0 and payload.get("verdict") == "SAFE"), "verdict=%s upstream=%s" % (
        payload.get("verdict"), payload.get("checks", {}).get("upstream"))


def c_dirty_commit_intent():
    root = git_repo()
    with open(os.path.join(root, "b.txt"), "w") as fh:
        fh.write("two\n")
    code, payload = guard(root, "--commit-intent")
    suggest = " ".join(payload.get("suggest", []))
    shutil.rmtree(root, ignore_errors=True)
    return (code == 0 and payload.get("checks", {}).get("dirty_files") == 1 and "stash" in suggest), \
        "dirty=%s suggest=%r" % (payload.get("checks", {}).get("dirty_files"), suggest[:40])


def c_secret_blocked():
    root = git_repo()
    with open(os.path.join(root, ".env"), "w") as fh:
        fh.write("TOKEN=1\n")
    sh(root, "git", "add", ".env")
    code, payload = guard(root)
    shutil.rmtree(root, ignore_errors=True)
    return (code == 1 and payload.get("verdict") == "BLOCKED"), "verdict=%s" % payload.get("verdict")


def c_merge_in_progress():
    root = git_repo()
    head = sh(root, "git", "rev-parse", "HEAD").stdout.strip()
    with open(os.path.join(root, ".git", "MERGE_HEAD"), "w") as fh:
        fh.write(head + "\n")
    code, payload = guard(root)
    shutil.rmtree(root, ignore_errors=True)
    return (code == 1 and "merge" in payload.get("checks", {}).get("in_progress", [])), \
        "in_progress=%s" % payload.get("checks", {}).get("in_progress")


def c_detached_dirty():
    root = git_repo()
    head = sh(root, "git", "rev-parse", "HEAD").stdout.strip()
    sh(root, "git", "checkout", "-q", head)
    with open(os.path.join(root, "c.txt"), "w") as fh:
        fh.write("three\n")
    code, payload = guard(root)
    shutil.rmtree(root, ignore_errors=True)
    return (code == 1 and payload.get("verdict") == "BLOCKED"), "verdict=%s" % payload.get("verdict")


def c_msg_pass():
    code, out = msg("fix(sheet): stop Escape from re-adding inert\n\n"
                    "The flag was re-applied on the first frame, so focus was lost.")
    return code == 0, out.strip().splitlines()[0]


def c_msg_too_long():
    code, out = msg("feat(a): " + "x" * 60 + "\n\nbody")
    return code == 1 and "limit 50" in out, out.strip().splitlines()[0]


def c_msg_past_tense():
    code, out = msg("fix(a): added the missing guard\n\nbody line")
    return code == 1 and "past tense" in out, out.strip().splitlines()[0]


def c_msg_no_body():
    code, out = msg("chore(deps): bump the linter\n")
    return code == 1 and "no body" in out, out.strip().splitlines()[0]


def c_msg_trailing_period():
    code, out = msg("docs(readme): fix the install line.\n\nbecause it was wrong")
    return code == 1 and "period" in out, out.strip().splitlines()[0]


CASES = [
    ("no repo -> NO_REPO", c_no_repo),
    ("no upstream -> CAUTION", c_no_upstream),
    ("pushed repo -> SAFE", c_clean_with_upstream),
    ("dirty + intent -> stash", c_dirty_commit_intent),
    ("staged secret -> BLOCKED", c_secret_blocked),
    ("merge in progress", c_merge_in_progress),
    ("detached + dirty", c_detached_dirty),
    ("message: good", c_msg_pass),
    ("message: subject too long", c_msg_too_long),
    ("message: past tense", c_msg_past_tense),
    ("message: no body", c_msg_no_body),
    ("message: trailing period", c_msg_trailing_period),
]

if __name__ == "__main__":
    if sh(".", "sh", "-c", "command -v git").returncode != 0:
        print("SKIP  git is not on PATH; nothing asserted")
        sys.exit(0)
    for name, fn in CASES:
        case(name, fn)
    failed = sum(1 for _n, ok, _d in RESULTS if not ok)
    print("\n%d/%d passed" % (len(RESULTS) - failed, len(RESULTS)))
    sys.exit(1 if failed else 0)
