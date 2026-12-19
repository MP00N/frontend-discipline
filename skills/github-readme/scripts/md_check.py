#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown lint for the pitfalls that only show up when the page is rendered.

    python3 md_check.py <file-or-dir> [...]
    python3 md_check.py --json <path>

Checks:
    mermaid-label   unquoted Mermaid node label starting with `/` or `\\` (parse error)
    nested-fence    an outer fence uses the same number of backticks as a fence inside it
    dead-anchor     `](#slug)` points at a heading that does not exist
    table-cols      a table row has a different number of cells than its header

Exit code: 0 = clean, 1 = findings.
"""
import argparse
import json
import os
import re
import sys

EXTS = {".md", ".markdown"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "dist", "build"}

FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
LINK = re.compile(r"\]\(#([^)\s]+)\)")
MERMAID_LABEL = re.compile(r"(?<![\w-])([A-Za-z_][\w-]*)\[([^\]\n]*)\]")


def slugify(text):
    """GitHub heading anchor: lowercase, drop punctuation, spaces to hyphens."""
    text = re.sub(r"`([^`]*)`", r"\1", text).strip().lower()
    out = []
    for ch in text:
        if ch.isalnum() or ch in "-_":
            out.append(ch)
        elif ch.isspace():
            out.append("-")
    return "".join(out)


def scan(path):
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
    except OSError:
        return []

    findings = []
    anchors = set()
    in_fence = None  # (char, count, lang, start_line)

    # pass 1: collect headings (the TOC sits above the headings it points at)
    fence = None
    for line in lines:
        fm = FENCE.match(line)
        if fm:
            ticks, info = fm.group(2), fm.group(3).strip()
            if fence is None:
                fence = (ticks[0], len(ticks))
            elif ticks[0] == fence[0] and len(ticks) >= fence[1] and not info:
                fence = None
            continue
        if fence is None:
            hm = HEADING.match(line)
            if hm:
                anchors.add(slugify(hm.group(2)))

    for i, line in enumerate(lines, 1):
        m = FENCE.match(line)
        if m:
            indent, ticks, info = m.group(1), m.group(2), m.group(3).strip()
            if in_fence is None:
                in_fence = (ticks[0], len(ticks), info, i)
                continue
            ch, n, lang, start = in_fence
            if ticks[0] == ch and len(ticks) >= n and not info:
                # closing fence
                in_fence = None
                continue
            # a fence marker while already inside one: nested or too-short closer
            if ticks[0] == ch and len(ticks) >= n and info:
                findings.append(("nested-fence", i,
                                 "fence inside a %d-backtick block; make the outer fence longer" % n))
                continue
            continue

        if in_fence is not None:
            ch, n, lang, start = in_fence
            if lang.split()[0:1] == ["mermaid"]:
                for mm in MERMAID_LABEL.finditer(line):
                    label = mm.group(2).strip()
                    if label[:1] in ("/", "\\"):
                        findings.append(("mermaid-label", i,
                                         "%s[%s] — label starts with %r; quote it: %s[\"%s\"]"
                                         % (mm.group(1), label, label[:1],
                                            mm.group(1), label)))
            continue

        if HEADING.match(line):
            continue

        for lm in LINK.finditer(line):
            if lm.group(1) not in anchors and lm.group(1) not in ("",):
                findings.append(("dead-anchor", i,
                                 "](#%s) — no such heading" % lm.group(1)))

    findings.extend(check_tables(lines))
    return findings


def check_tables(lines):
    """Every row of a table must have the same cell count as its header."""
    out = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header = cells(line)
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                row = cells(lines[j].strip())
                if len(row) != len(header):
                    out.append(("table-cols", j + 1,
                                "row has %d cells, header has %d" % (len(row), len(header))))
                j += 1
            i = j
        else:
            i += 1
    return out


def cells(line):
    return [c for c in line.strip().strip("|").split("|")]


def iter_files(targets):
    for t in targets:
        if os.path.isfile(t):
            yield t
        elif os.path.isdir(t):
            for root, dirs, files in os.walk(t):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for f in sorted(files):
                    if os.path.splitext(f)[1].lower() in EXTS:
                        yield os.path.join(root, f)


def main():
    ap = argparse.ArgumentParser(description="markdown render-time lint")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    all_findings = []
    scanned = 0
    for path in iter_files(args.paths):
        scanned += 1
        for kind, line, msg in scan(path):
            all_findings.append({"id": kind, "file": path, "line": line, "msg": msg})

    if args.json:
        print(json.dumps({"counts": len(all_findings), "findings": all_findings},
                         ensure_ascii=False, indent=2))
    else:
        for f in all_findings:
            print("[%s] %s:%d  %s" % (f["id"], f["file"], f["line"], f["msg"]))
        print("scanned %d file(s) · %d finding(s)" % (scanned, len(all_findings)))
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main())
