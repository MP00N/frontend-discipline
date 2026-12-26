#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch a repo subtree over ONE connection, with pacing and resume.

Measured on this link: one tarball stream runs ~220 KB/s, but each separate
raw.githubusercontent.com request costs 4-6 s of TLS before the first byte. For a skill
made of 500 small files, per-file fetching is ~1 KB/s effective; the tarball is 200x
faster. Parallelism does not help here — it just splits the same bandwidth and starves
whatever else the machine is doing.

So this fetcher:
  * streams one tarball (codeload) and filters members on the fly, never writing the
    parts we do not need
  * paces itself only on request: --rate N caps total throughput at N KB/s (default 0 =
    no cap). One stream is already polite — TCP shares the link fairly — the cap is for
    when something else needs the bandwidth at the same time
  * is resumable: files already on disk with the same size are kept and their bytes are
    still counted, so a re-run after a drop skips them
  * writes through a .part file and renames, so an interrupted run leaves no half file

Usage:
  python3 fetch4.py <owner/repo> --out <dir> [--include a,b] [--exclude c]
                     [--rate 150] [--force]

Same --include / --exclude prefix semantics as fetch3.py.
"""
import json
import os
import sys
import tarfile
import time
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}


def log(msg):
    print(msg, flush=True)


class Pace:
    """Token bucket: total bytes/s never exceeds `rate_kb` KB/s.

    The bucket holds at most one second of tokens, so a burst cannot borrow more than
    a second of budget. sleep() is called before returning, so the caller is throttled
    on the wall clock rather than on a counter that can drift.
    """

    def __init__(self, rate_kb):
        self.rate = float(rate_kb) * 1024.0
        self.tokens = self.rate
        self.stamp = time.monotonic()

    def take(self, n):
        if self.rate <= 0 or n <= 0:
            return
        now = time.monotonic()
        self.tokens = min(self.rate, self.tokens + (now - self.stamp) * self.rate)
        self.stamp = now
        while self.tokens < n:
            # 不够就睡到够为止；一次最多睡 1 秒，避免长时间阻塞看不到进度
            need = (n - self.tokens) / self.rate
            time.sleep(min(need, 1.0))
            now = time.monotonic()
            self.tokens = min(self.rate, self.tokens + (now - self.stamp) * self.rate)
            self.stamp = now
        self.tokens -= n


class PacedReader:
    """File-like wrapper so tarfile reads go through the bucket."""

    def __init__(self, raw, pace):
        self.raw = raw
        self.pace = pace

    def read(self, n=-1):
        b = self.raw.read(n if n and n > 0 else 65536)
        if b:
            self.pace.take(len(b))
        return b

    def __getattr__(self, name):
        return getattr(self.raw, name)


def wanted(rel, include, exclude):
    if include and not any(rel.startswith(i) for i in include):
        return False
    if exclude and any(e in rel for e in exclude):
        return False
    return True


def manifest_path(out):
    return os.path.join(out, ".fetch-manifest.json")


def load_manifest(out):
    p = manifest_path(out)
    if not os.path.isfile(p):
        return None
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return None


def save_manifest(out, repo, branch, include, exclude, files):
    with open(manifest_path(out), "w", encoding="utf-8") as fh:
        json.dump({"repo": repo, "branch": branch, "include": include,
                   "exclude": exclude, "files": files}, fh, ensure_ascii=False, indent=1)


def fetch(repo, out, include, exclude, rate_kb, force):
    man = load_manifest(out)
    if (not force and man and man.get("repo") == repo
            and man.get("include") == include and man.get("exclude") == exclude):
        files = man.get("files", {})
        if files and all(os.path.isfile(os.path.join(out, rel))
                         and os.path.getsize(os.path.join(out, rel)) == size
                         for rel, size in files.items()):
            log("%s: manifest says all %d file(s) are on disk — nothing to do"
                % (repo, len(files)))
            return 0

    branch = None
    for br in ("main", "master"):
        url = "https://codeload.github.com/%s/tar.gz/refs/heads/%s" % (repo, br)
        try:
            req = urllib.request.Request(url, headers=UA)
            resp = urllib.request.urlopen(req, timeout=60)
            branch = br
            break
        except Exception:
            continue
    if branch is None:
        raise SystemExit("cannot reach %s on main or master" % repo)

    pace = Pace(rate_kb)
    reader = PacedReader(resp, pace)
    t0 = time.time()
    kept = skipped = total = 0
    got = 0
    files = {}
    seen_prefix = False

    with tarfile.open(fileobj=reader, mode="r|gz") as tf:
        for m in tf:
            total += 1
            if not m.isfile():
                continue
            rel = m.name.split("/", 1)[1] if "/" in m.name else ""
            if not rel:
                continue
            # 归档是按路径排序的：一旦见过 include 前缀的文件，之后又出现不在前缀里的
            # 文件，说明已经越过去了，后面再没有我们要的。不 break 就得把整个仓库
            # （archify 有 2 GB 的 docs/）读完。
            in_prefix = bool(include) and any(rel.startswith(i) for i in include)
            if include and not in_prefix:
                if seen_prefix:
                    break
                continue
            if in_prefix:
                seen_prefix = True
            if not wanted(rel, include, exclude):
                continue
            files[rel] = m.size
            dest = os.path.join(out, rel)
            if not force and os.path.isfile(dest) and os.path.getsize(dest) == m.size:
                skipped += 1
                got += m.size
                continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            data = tf.extractfile(m).read()
            tmp = dest + ".part"
            with open(tmp, "wb") as fh:
                fh.write(data)
            os.replace(tmp, dest)
            kept += 1
            got += len(data)

    save_manifest(out, repo, branch, include, exclude, files)
    el = max(0.001, time.time() - t0)
    log("%s @%s: kept %d, skipped %d, %.1f KB in %.1fs (%.0f KB/s)"
        % (repo, branch, kept, skipped, got / 1024, el, got / 1024 / el))
    return 0


def main(argv):
    repo = argv[1]
    out, include, exclude = "out", [], []
    rate_kb, force = 0.0, False
    a = argv[2:]
    while a:
        k = a.pop(0)
        if k == "--out":
            out = a.pop(0)
        elif k == "--include":
            include = [x for x in a.pop(0).split(",") if x]
        elif k == "--exclude":
            exclude = [x for x in a.pop(0).split(",") if x]
        elif k == "--rate":
            rate_kb = float(a.pop(0))
        elif k == "--force":
            force = True
        else:
            raise SystemExit("unknown arg %s" % k)
    os.makedirs(out, exist_ok=True)
    return fetch(repo, out, include, exclude, rate_kb, force)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
