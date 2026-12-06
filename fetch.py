#!/usr/bin/env python3
"""Download repo tarballs from codeload.github.com and extract them.

github.com:443 is blocked here; codeload.github.com works.
Usage: python3 fetch.py owner/repo [owner/repo ...]
"""
import os, sys, tarfile, io, urllib.request, socket

DEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_src")
socket.setdefaulttimeout(60)


def fetch(repo):
    safe = repo.replace("/", "__")
    out = os.path.join(DEST, safe)
    if os.path.isdir(out) and os.listdir(out):
        print("skip", repo)
        return out
    os.makedirs(DEST, exist_ok=True)
    last = None
    for branch in ("main", "master"):
        url = "https://codeload.github.com/%s/tar.gz/refs/heads/%s" % (repo, branch)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req) as resp:
                data = resp.read()
            with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
                members = []
                for m in tf.getmembers():
                    parts = m.name.split("/", 1)
                    if len(parts) == 1:
                        continue
                    m.name = parts[1]
                    if not m.name:
                        continue
                    members.append(m)
                tf.extractall(out, members=members)
            print("ok  ", repo, branch, len(data) // 1024, "KB")
            return out
        except Exception as e:
            last = e
            print("fail", repo, branch, type(e).__name__)
    raise SystemExit("could not fetch %s (%s)" % (repo, last))


if __name__ == "__main__":
    for r in sys.argv[1:]:
        fetch(r)
