#!/usr/bin/env python3
"""Stream one tarball, extract only the paths we want.

Why: through this proxy a single stream runs ~1 MB/s, but every separate
request costs ~0.6-1.0 s of TLS + RTT. 140 small files sequentially = minutes;
one tarball = seconds. So: one connection, filter on the fly, never write
the parts we do not need.

Usage:
  python3 fetch3.py <owner/repo> --out <dir> [--include a,b] [--exclude c]
"""
import io, os, sys, tarfile, time, urllib.request, socket

socket.setdefaulttimeout(90)


def fetch(repo, out, include, exclude, tries=3):
    branch = None
    err = None
    for attempt in range(tries):
        for br in ("main", "master"):
            url = "https://codeload.github.com/%s/tar.gz/refs/heads/%s" % (repo, br)
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                t0 = time.time()
                kept = 0
                total = 0
                with urllib.request.urlopen(req, timeout=90) as resp:
                    with tarfile.open(fileobj=resp, mode="r|gz") as tf:
                        for m in tf:
                            total += 1
                            rel = m.name.split("/", 1)[1] if "/" in m.name else ""
                            if not rel or not m.isfile():
                                continue
                            if include and not any(rel.startswith(p) for p in include):
                                continue
                            if exclude and any(p in rel for p in exclude):
                                continue
                            m.name = rel
                            tf.extract(m, out, filter="data")
                            kept += 1
                print("%s: kept %d / %d entries in %.1fs -> %s" % (repo, kept, total, time.time() - t0, out))
                return
            except Exception as e:
                err = e
                print("  retry %d (%s)" % (attempt + 1, type(e).__name__))
    raise SystemExit("failed: %s (%s)" % (repo, err))


def main(argv):
    repo = argv[1]
    out = "out"
    include, exclude = [], []
    a = argv[2:]
    while a:
        k = a.pop(0)
        if k == "--out":
            out = a.pop(0)
        elif k == "--include":
            include = [x for x in a.pop(0).split(",") if x]
        elif k == "--exclude":
            exclude = [x for x in a.pop(0).split(",") if x]
        else:
            raise SystemExit("unknown arg %s" % k)
    os.makedirs(out, exist_ok=True)
    fetch(repo, out, include, exclude)


if __name__ == "__main__":
    main(sys.argv)
