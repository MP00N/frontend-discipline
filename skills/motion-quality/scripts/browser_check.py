#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Real-browser assertions for motion-quality artifacts.

Static analysis cannot see layout collapse, focus loss, or the click the browser
fires after a drag. This script drives Chromium through Playwright and asserts
behaviour instead of shape.

Suites are chosen by marker:
    [data-sheet]  bottom sheet: closed/open geometry, inert + aria-hidden, drag snap-vs-click
    [data-seg]    segmented control: aria-checked, drag selects the projected segment

Usage:
    python3 browser_check.py --dir <artifact> [--exe PATH] [--json]
Exit 0 all pass, 1 failure, 2 skipped (no browser available).
"""

import argparse
import json
import os
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import serve  # noqa: E402

CANDIDATES = [
    os.environ.get("MQ_CHROMIUM", ""),
    "/opt/pw/browsers/chromium-1140/chrome-linux/chrome",
    "/root/.cache/ms-playwright/chromium-1234/chrome-linux/chrome",
]


def find_browser(explicit):
    if explicit and os.path.isfile(explicit):
        return explicit
    for path in CANDIDATES:
        if path and os.path.isfile(path):
            return path
    return None


def ty(matrix):
    if not matrix or not matrix.startswith("matrix"):
        return 0.0
    return float(matrix.split(",")[5].strip(" )"))


def serve_dir(root):
    srv = serve.make_server(root, 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://127.0.0.1:%d" % srv.server_address[1]


class Run:
    def __init__(self):
        self.rows = []

    def check(self, name, ok, detail=""):
        self.rows.append({"name": name, "ok": bool(ok), "detail": detail})
        print("%s  %-38s %s" % ("PASS" if ok else "FAIL", name, detail))


def sheet_suite(page, run):
    h = page.evaluate("document.querySelector('[data-sheet]').offsetHeight")
    page.wait_for_timeout(250)
    y = ty(page.evaluate("getComputedStyle(document.querySelector('[data-sheet]')).transform"))
    run.check("sheet starts offscreen", abs(y - h) < 2, "y=%.1f h=%d" % (y, h))
    run.check("closed surface hidden", page.get_attribute("[data-sheet]", "aria-hidden") == "true")

    page.click("[data-open]")
    page.wait_for_timeout(700)
    y = ty(page.evaluate("getComputedStyle(document.querySelector('[data-sheet]')).transform"))
    run.check("opens to 0.06h", abs(y - 0.06 * h) < 14, "y=%.1f target=%.1f" % (y, 0.06 * h))
    run.check("open surface exposed", page.get_attribute("[data-sheet]", "aria-hidden") == "false")
    run.check("open surface not inert", not page.evaluate("document.querySelector('[data-sheet]').hasAttribute('inert')"))

    box = page.locator("[data-handle]").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(cx, cy)
    page.mouse.down()
    for i in range(1, 11):
        page.mouse.move(cx, cy + i * 28)
        page.wait_for_timeout(16)
    page.mouse.up()
    page.wait_for_timeout(800)
    y = ty(page.evaluate("getComputedStyle(document.querySelector('[data-sheet]')).transform"))
    run.check("drag down snaps closed", abs(y - h) < 10, "y=%.1f" % y)
    run.check("closed again hidden", page.get_attribute("[data-sheet]", "aria-hidden") == "true")
    run.check("closed again inert", page.evaluate("document.querySelector('[data-sheet]').hasAttribute('inert')"))

    page.click("[data-open]")
    page.wait_for_timeout(600)
    page.keyboard.press("Escape")
    page.wait_for_timeout(800)
    y = ty(page.evaluate("getComputedStyle(document.querySelector('[data-sheet]')).transform"))
    run.check("Escape closes", abs(y - h) < 10, "y=%.1f" % y)


def seg_suite(page, run):
    page.wait_for_timeout(250)
    states = page.evaluate("[...document.querySelectorAll('[data-i]')].map(b => b.getAttribute('aria-checked'))")
    run.check("one segment checked at load", states.count("true") == 1, str(states))

    box = page.locator("[data-thumb]").bounding_box()
    run.check("thumb has width", box["width"] > 8, "w=%.1f" % box["width"])
    if box["width"] <= 8:
        return
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(cx, cy)
    page.mouse.down()
    for i in range(1, 13):
        page.mouse.move(cx + i * box["width"] / 6, cy)
        page.wait_for_timeout(16)
    page.mouse.up()
    page.wait_for_timeout(400)
    states = page.evaluate("[...document.querySelectorAll('[data-i]')].map(b => b.getAttribute('aria-checked'))")
    run.check("drag selects projected segment", states[-1] == "true", "checked=%s" % states)

    page.focus('[data-i][aria-checked="true"]')   # keyboard path needs focus on the checked item
    page.keyboard.press("ArrowLeft")
    page.wait_for_timeout(350)
    states = page.evaluate("[...document.querySelectorAll('[data-i]')].map(b => b.getAttribute('aria-checked'))")
    run.check("ArrowLeft moves selection", states[-2] == "true", "checked=%s" % states)


def generic_suite(page, run):
    """Assertions that hold for any page: no collapse, no crush, reachable focus."""
    page.wait_for_timeout(250)
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    run.check("no horizontal overflow", overflow <= 2, "overflow=%dpx" % overflow)

    narrow = page.evaluate("""() => {
      const out = [];
      for (const el of document.querySelectorAll('p,h1,h2,h3,h4,h5,li,td,dd,blockquote,div,section,article')) {
        const cs = getComputedStyle(el);
        if (cs.display.startsWith('inline')) continue;      // inline boxes have no width of their own
        if (el.children.length > 0) continue;               // container: text is assembled from children
        const t = (el.textContent || '').trim();
        if (t.length < 13) continue;                        // short labels cannot be "crushed"
        const r = el.getBoundingClientRect();
        if (r.width > 0 && r.width < 120) out.push(el.tagName + ':' + Math.round(r.width));
      }
      return out;
    }""")
    run.check("no text crushed into a column", len(narrow) == 0, str(narrow[:3]))

    small = page.evaluate("""() => [...document.querySelectorAll('a,button,[role=button],[role=radio],[role=tab]')]
      .filter(el => { const r = el.getBoundingClientRect(); return r.width > 0 && (r.width < 24 || r.height < 24); })
      .map(el => el.tagName + ':' + Math.round(el.getBoundingClientRect().width))""")
    run.check("interactive targets >= 24px", len(small) == 0, str(small[:3]))

    page.keyboard.press("Tab")
    focused = page.evaluate("document.activeElement.tagName")
    run.check("Tab reaches a focusable element", focused not in ("BODY", "HTML"), focused)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=".")
    parser.add_argument("--exe", default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    exe = find_browser(args.exe)
    if not exe:
        print("SKIP  no chromium found (set --exe or MQ_CHROMIUM); behaviour is NOT verified")
        return 2
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("SKIP  playwright not importable; behaviour is NOT verified")
        return 2

    root = os.path.abspath(args.dir)
    run = Run()
    errors = []
    srv, base = serve_dir(root)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=exe, args=["--no-sandbox", "--disable-dev-shm-usage"])
            page = browser.new_page(viewport={"width": 430, "height": 820}, device_scale_factor=2)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(base, wait_until="load")
            generic_suite(page, run)
            if page.locator("[data-sheet]").count():
                sheet_suite(page, run)
            elif page.locator("[data-seg]").count():
                seg_suite(page, run)
            elif not page.locator("[data-seg]").count():
                run.check("generic suite only", True, "no sheet or seg marker; component assertions skipped")
            run.check("no page errors", not errors, str(errors[:2]))
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()

    passed = sum(1 for r in run.rows if r["ok"])
    if args.json:
        print(json.dumps({"passed": passed, "total": len(run.rows), "rows": run.rows}, ensure_ascii=False))
    print("\n%d/%d passed" % (passed, len(run.rows)))
    return 0 if passed == len(run.rows) else 1


if __name__ == "__main__":
    sys.exit(main())
