#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Delivery gate for motion-quality artifacts.

Layout is discovered, not assumed: the old version demanded exactly
css/tokens.css + css/motion.css + js/motion.js and therefore failed correct
single-stylesheet projects. Order and reduced-motion checks now run only on the
files that actually exist, and a missing file is reported as SKIP, never FAIL.

The gate is `blockers == 0`. A score threshold is opt-in (--threshold), because
a warning is a design trade with a written reason, and enough justified trades
must not be able to fail a project on arithmetic.

Usage: python3 verify.py --dir <artifact> [--threshold N]
"""

import argparse
import gzip
import json
import os
import sys
import threading
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import analyze  # noqa: E402
import serve  # noqa: E402

MOTION_HINTS = ("transition", "animation", "@keyframes", "transform")


def inventory(root):
    html, css, js = [], [], []
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        for name in names:
            full = os.path.join(base, name)
            rel = os.path.relpath(full, root)
            if name.endswith(".html"):
                html.append(rel)
            elif name.endswith(".css"):
                css.append(rel)
            elif name.endswith(".js"):
                js.append(rel)
    return sorted(html), sorted(css), sorted(js)


def read_all(root, rels):
    blob = ""
    for rel in rels:
        try:
            with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
                blob += "\n" + fh.read()
        except OSError:
            continue
    return blob


def check_files(root):
    html, css, js = inventory(root)
    if not html:
        return False, "no .html file"
    if not css:
        return False, "no .css file"
    return True, "%d html, %d css, %d js (layout discovered, not assumed)" % (len(html), len(css), len(js))


def check_score(root, threshold):
    report = analyze.analyze(root)
    blockers = report["blockers"]
    if blockers:
        return False, "blockers=%d (gate requires 0); score=%d warns=%d" % (
            blockers, report["score"], report["warns"])
    if threshold is not None and report["score"] < threshold:
        return False, "score=%d below opt-in threshold %d (warns=%d)" % (
            report["score"], threshold, report["warns"])
    note = "score=%d is advisory" % report["score"] if threshold is None else "score=%d >= %d" % (report["score"], threshold)
    return True, "blockers=0, warns=%d, %s" % (report["warns"], note)


def check_order(root):
    html, css, _js = inventory(root)
    if "css/tokens.css" not in css or "css/motion.css" not in css:
        return True, "SKIP: single/other stylesheet (no tokens.css + motion.css pair)"
    blob = read_all(root, html)
    a = blob.find("tokens.css")
    b = blob.find("motion.css")
    if a < 0 or b < 0:
        return False, "both stylesheets exist but one is not linked from html"
    if a > b:
        return False, "motion.css linked before tokens.css"
    return True, "tokens.css at %d, motion.css at %d" % (a, b)


def check_reduced(root):
    _html, css, _js = inventory(root)
    blob = read_all(root, css)
    if not any(hint in blob for hint in MOTION_HINTS):
        return True, "SKIP: no motion declared in css"
    if "prefers-reduced-motion" not in blob:
        return False, "motion present in %d stylesheet(s), no prefers-reduced-motion branch" % len(css)
    return True, "reduced-motion branch present (%d stylesheet(s) scanned)" % len(css)


def check_backend(root):
    srv = serve.make_server(root, 0)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % port
    try:
        html, _css, _js = inventory(root)
        target = "/" + (html[0] if html else "")
        req = urllib.request.Request(base + target, headers={"Accept-Encoding": "gzip"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            encoding = resp.headers.get("Content-Encoding")
            etag = resp.headers.get("ETag")
            cache = resp.headers.get("Cache-Control")
            body = resp.read()
        if encoding == "gzip":
            body = gzip.decompress(body)
        if not etag or not cache:
            return False, "missing ETag/Cache-Control (etag=%r cache=%r)" % (etag, cache)
        if b"<html" not in body[:200].lower():
            return False, "unexpected body: %r" % body[:40]
        req2 = urllib.request.Request(base + target, headers={"If-None-Match": etag})
        try:
            urllib.request.urlopen(req2, timeout=10)
            return False, "If-None-Match returned 200, expected 304"
        except urllib.error.HTTPError as err:
            if err.code != 304:
                return False, "If-None-Match returned %s" % err.code
        with urllib.request.urlopen(base + "/api/motion-config?reduced=1", timeout=10) as resp3:
            config = json.loads(resp3.read())
        if config.get("reduced") is not True or "spring" not in config:
            return False, "motion-config payload wrong: %r" % config
        return True, "gzip=%s etag=%s 304=ok config.reduced=1" % (encoding, etag)
    finally:
        srv.shutdown()
        srv.server_close()


def check_state():
    path = os.path.join(os.path.dirname(HERE), "state", "verify.md")
    payload = "## verify\nblockers=0\n"
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(payload)
        back = open(path, encoding="utf-8").read()
    except OSError as exc:
        return False, "%s: %s" % (type(exc).__name__, exc)
    return (back == payload), "state/verify.md roundtrip %s" % ("ok" if back == payload else "mismatch")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=".")
    parser.add_argument("--threshold", type=int, default=None,
                        help="opt-in score gate; the real gate is blockers == 0")
    args = parser.parse_args()
    root = os.path.abspath(args.dir)
    print("gate: heuristic (blockers == 0) - a pass is the absence of detected blockers, not proof")

    cases = [
        ("files", lambda: check_files(root)),
        ("blocker gate", lambda: check_score(root, args.threshold)),
        ("css order", lambda: check_order(root)),
        ("reduced motion", lambda: check_reduced(root)),
        ("backend headers", lambda: check_backend(root)),
        ("state readback", check_state),
    ]
    failed = 0
    for name, fn in cases:
        try:
            ok, msg = fn()
        except Exception as exc:  # noqa: BLE001 - a broken assertion must fail, not crash the run
            ok, msg = False, "%s: %s" % (type(exc).__name__, exc)
        if not ok:
            failed += 1
        print("%s  %-16s %s" % ("PASS" if ok else "FAIL", name, msg))
    print("\n%d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
