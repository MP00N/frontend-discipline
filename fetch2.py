#!/usr/bin/env python3
"""Selective, parallel fetcher.

api.github.com lists files; raw.githubusercontent.com delivers them.
github.com:443 is reachable but slow and tarballs are huge, so we only
pull the paths we actually need, 8 at a time.

Usage:
  python3 fetch2.py <owner/repo> <subpath> [<subpath> ...] --out <dir> [--exclude a,b]

A subpath ending in "/" is walked recursively; a plain path is a single file.
--exclude drops any path containing one of the comma-separated fragments.
"""
import os, sys, json, urllib.request, urllib.error, socket
from concurrent.futures import ThreadPoolExecutor

API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com"
socket.setdefaulttimeout(45)
TOKEN = ""
_tokfile = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".gh_token")
if os.path.isfile(_tokfile):
    TOKEN = open(_tokfile).read().strip()


def auth(extra=None):
    h = {"User-Agent": "Mozilla/5.0"}
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    if extra:
        h.update(extra)
    return h


def api(url):
    req = urllib.request.Request(url, headers=auth({"Accept": "application/vnd.github+json"}))
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def get_raw(repo, branch, path, dest):
    url = "%s/%s/%s/%s" % (RAW, repo, branch, path)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as r:
        data = r.read()
    out = os.path.join(dest, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(data)
    return len(data)


def walk(repo, branch, path):
    """Recursively list blob paths under a directory via the contents API."""
    items = api("%s/repos/%s/contents/%s?ref=%s" % (API, repo, path, branch))
    out = []
    for it in items:
        if it["type"] == "dir":
            out.extend(walk(repo, branch, it["path"]))
        elif it["type"] == "file":
            out.append(it["path"])
    return out


def main(argv):
    args = [a for a in argv[1:]]
    out = "out"
    exclude = []
    repo = args.pop(0)
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    if "--exclude" in args:
        i = args.index("--exclude")
        exclude = [x for x in args[i + 1].split(",") if x]
        del args[i:i + 2]

    branch = api("%s/repos/%s" % (API, repo))["default_branch"]
    paths = []
    for sub in args:
        if sub.endswith("/"):
            paths.extend(walk(repo, branch, sub.rstrip("/")))
        else:
            paths.append(sub)
    paths = sorted({p for p in paths if not any(x in p for x in exclude)})

    done = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(get_raw, repo, branch, p, out): p for p in paths}
        for f in futs:
            try:
                done += f.result()
            except Exception as e:
                print("  ! %s %s" % (futs[f], type(e).__name__))
    print("%s: %d file(s), %.1f KB -> %s" % (repo, len(paths), done / 1024, out))


if __name__ == "__main__":
    main(sys.argv)
