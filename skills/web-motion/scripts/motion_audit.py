#!/usr/bin/env python3
"""Static motion audit.

Finds structural problems in animation code before anyone argues about taste.
No browser, no network, stdlib only.

    python3 motion_audit.py <file-or-dir> [...]

Exit 1 if any ERROR is reported, 0 otherwise (warnings do not fail the run).
"""

import os
import re
import sys

EXTS = {".html", ".htm", ".css", ".scss", ".js", ".mjs", ".cjs", ".jsx",
        ".ts", ".tsx", ".vue", ".svelte", ".astro"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", "out", "vendor"}
MAX_BYTES = 2 * 1024 * 1024

LAYOUT_PROPS = r"(?:top|right|bottom|left|width|height|margin[\w-]*|padding[\w-]*)"

# (severity, regex, rule, message, fix)
LINE_RULES = [
    ("ERROR", re.compile(r"transition\s*:\s*all\b", re.I),
     "transition-all", "transition: all animates every property, including layout",
     "list the properties: transition: transform 160ms, opacity 160ms"),

    ("ERROR", re.compile(r"transition\s*:[^;{}]*\b" + LAYOUT_PROPS + r"\b", re.I),
     "layout-transition", "transitioning a layout property triggers reflow and drops frames",
     "express the same movement with transform / opacity"),

    ("ERROR", re.compile(r"(?:transition|animation)[^;{}]*\ball\b\s*(?:\d|\d*\.?\d*\s*m?s)?\s*(?:,|;|$)", re.I),
     "shorthand-all", "shorthand contains all",
     "split into two declarations, one property each"),

    ("WARN", re.compile(r"animation[^;{}]*\binfinite\b", re.I),
     "infinite-motion", "an endless loop needs a pause affordance and must honour reduced motion",
     "add :hover pause or a pause button, and stop it in the reduce media query"),

    ("WARN", re.compile(r"transitionend|animationend|animationiteration", re.I),
     "timeline-chaining", "chaining state on animation end events deadlocks when interrupted",
     "state comes from data, motion only expresses it; let a CSS transition take over"),

    ("WARN", re.compile(r"will-change\s*:", re.I),
     "will-change", "a permanent will-change holds GPU memory and is never released",
     "add it only just before the animation, remove it after (transitionend / 300ms)"),

    ("WARN", re.compile(r"setTimeout\s*\([^,]*,\s*(?:[1-9]\d?)\s*\)", re.I),
     "timeout-animation", "driving an animation with a millisecond setTimeout",
     "use a CSS transition or requestAnimationFrame"),

    ("WARN", re.compile(r"blur\s*\(\s*(?:[89]|[1-9]\d+)(?:\.\d+)?px\s*\)", re.I),
     "heavy-blur", "a large-radius blur inside an animation is expensive",
     "drop to 4-6px, or make it a one-shot filter instead of an animated property"),
]

DURATION_RE = re.compile(r"(?:transition|animation)(?:-duration)?\s*:[^;{}]*?(?:^|[\s,])"
                         r"(\d+(?:\.\d+)?)(m?s)\b", re.I)
REDUCED_RE = re.compile(r"prefers-reduced-motion", re.I)
MOTION_RE = re.compile(r"\b(?:transition|animation|@keyframes|\.animate\s*\()", re.I)


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read(MAX_BYTES)
    except OSError:
        return None


def iter_files(targets):
    for target in targets:
        if os.path.isfile(target):
            if os.path.splitext(target)[1].lower() in EXTS:
                yield target
            continue
        for root, dirs, files in os.walk(target):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in files:
                if os.path.splitext(name)[1].lower() in EXTS:
                    yield os.path.join(root, name)


def keyframe_blocks(text):
    """Yield (start_line, block_text) for each @keyframes body, via brace matching."""
    for m in re.finditer(r"@keyframes\s+[\w-]+\s*\{", text):
        i = text.index("{", m.end() - 1) + 1
        depth, start = 1, i
        while i < len(text) and depth:
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
            i += 1
        yield text[:start].count("\n") + 1, text[start:i - 1]


def audit(path):
    text = read(path)
    if text is None:
        return []
    found = []
    lines = text.splitlines()

    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//") or stripped.startswith("/*"):
            continue
        for severity, pattern, rule, message, fix in LINE_RULES:
            if pattern.search(line):
                found.append((severity, path, idx, rule, message, fix))

    # duration sanity: UI feedback should not creep past 300ms
    for m in DURATION_RE.finditer(text):
        value = float(m.group(1))
        ms = value * 1000 if m.group(2).lower() == "s" else value
        if ms > 300 and ms < 600:
            found.append(("WARN", path, text[:m.start()].count("\n") + 1, "slow-feedback",
                          "single transition %dms - feedback past 300ms feels sticky" % ms,
                          "press to 100-200ms; if it must be slow (panels, transitions) state why in a comment"))
        elif ms >= 600:
            found.append(("WARN", path, text[:m.start()].count("\n") + 1, "long-transition",
                          "single transition %dms - only a performance layer should be that long" % ms,
                          "confirm it is a performance layer, not interaction feedback, and pair it with a hold"))
    for line_no, block in keyframe_blocks(text):
        hit = re.search(r"(^|[;{\s])" + LAYOUT_PROPS + r"\s*:", block, re.I)
        if hit:
            found.append(("ERROR", path, line_no, "layout-keyframes",
                          "keyframes animate a layout property (%s)" % hit.group(0).strip(" {;"),
                          "use transform: translate / scale, then confirm no dropped frames"))

    if MOTION_RE.search(text) and not REDUCED_RE.search(text):
        found.append(("ERROR", path, 0, "no-reduced-motion",
                      "file has motion but no prefers-reduced-motion fallback",
                      "add @media (prefers-reduced-motion: reduce): keep opacity, drop translate and scale"))

    return found


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[0])
        print("usage: motion_audit.py <file-or-dir> [...]")
        return 2

    missing = [a for a in argv[1:] if not os.path.exists(a)]
    if missing:
        for a in missing:
            print("no such path: %s" % a, file=sys.stderr)
        return 2

    findings = []
    files = list(iter_files(argv[1:]))
    for path in files:
        findings.extend(audit(path))

    order = {"ERROR": 0, "WARN": 1}
    findings.sort(key=lambda f: (order[f[0]], f[1], f[2]))

    errors = sum(1 for f in findings if f[0] == "ERROR")
    warns = sum(1 for f in findings if f[0] == "WARN")

    print("=== motion audit ===")
    print("scanned %d file(s) · %d ERROR · %d WARN\n" % (len(files), errors, warns))
    for severity, path, line, rule, message, fix in findings:
        loc = "%s:%d" % (path, line) if line else path
        print("[%s] %s  (%s)" % (severity, loc, rule))
        print("   %s" % message)
        print("   -> %s" % fix)

    if not findings:
        print("no structural motion problems found.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
