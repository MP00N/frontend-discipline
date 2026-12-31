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
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "dist", "build", ".vault"}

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
        with open(path, encoding="utf-8", errors="ignore") as fh:
            lines = fh.read().split("\n")
    except OSError:
        return []

    findings = []
    anchors = set()
    in_fence = None  # (char, count, lang, start_line)

    # pass 1: collect headings (the TOC sits above the headings it points at).
    # GitHub numbers duplicate headings: same, same-1, same-2 ...
    fence = None
    seen = {}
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
                base = slugify(hm.group(2))
                n = seen.get(base, 0)
                anchors.add(base if n == 0 else "%s-%d" % (base, n))
                seen[base] = n + 1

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

        # inline code is not a link: strip `...` before scanning
        scan_line = re.sub(r"`[^`]*`", "", line)
        for lm in LINK.finditer(scan_line):
            if lm.group(1) not in anchors and lm.group(1) not in ("",):
                findings.append(("dead-anchor", i,
                                 "](#%s) — no such heading" % lm.group(1)))

    findings.extend(check_tables(lines))
    findings.extend(check_qa_blocks(lines))
    return findings


def check_qa_blocks(lines):
    """A **Q:** line followed directly by the answer (no blank line) renders as one paragraph.

    GFM joins adjacent lines in a paragraph. A FAQ written as
      **Q: ...**
      A: ...
    shows up as one run-on sentence. There must be a blank line between them.
    """
    out = []
    for i, line in enumerate(lines):
        s = line.strip()
        if not s.startswith("**"):
            continue
        if not (s.startswith("**Q:") or s.startswith("**Q：") or re.match(r"^\*\*[A-Z].*\?\*\*$", s)):
            continue
        if i + 1 < len(lines) and lines[i + 1].strip():
            nxt = lines[i + 1].strip()
            if nxt.startswith("A:") or nxt.startswith("A：") or not nxt.startswith(("**", "|", "-", "#")):
                out.append(("qa-same-block", i + 1,
                            "Q line is directly followed by its answer; add a blank line or it renders as one paragraph"))
    return out


def strip_fences(lines):
    """Blank out fenced blocks so a table example inside code is not linted."""
    out, fence = [], None
    for line in lines:
        fm = FENCE.match(line)
        if fm:
            ticks, info = fm.group(2), fm.group(3).strip()
            if fence is None:
                fence = (ticks[0], len(ticks))
                out.append("")
                continue
            if ticks[0] == fence[0] and len(ticks) >= fence[1] and not info:
                fence = None
                out.append("")
                continue
        out.append("" if fence else line)
    return out


DELIM = re.compile(r"^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)+\|?\s*$")


def is_table_row(line):
    return "|" in line and line.strip() != ""


def check_tables(lines):
    """Every row of a table must have the same cell count as its header.

    GFM does not require a leading pipe: `a | b` is a table too. A table is a row,
    then a delimiter row, then zero or more rows.
    """
    lines = strip_fences(lines)
    out = []
    i = 0
    while i < len(lines):
        if (is_table_row(lines[i]) and i + 1 < len(lines) and DELIM.match(lines[i + 1])
                and "|" in lines[i + 1]):
            header = cells(lines[i])
            j = i + 2
            while j < len(lines) and is_table_row(lines[j]) and not DELIM.match(lines[j]):
                row = cells(lines[j])
                if len(row) != len(header):
                    out.append(("table-cols", j + 1,
                                "row has %d cells, header has %d" % (len(row), len(header))))
                j += 1
            i = j
        else:
            i += 1
    return out


def cells(line):
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    # an escaped pipe (\|) is a literal character, not a column separator
    body = body.replace("\\|", "\x00")
    # a pipe inside inline code (`a | b`) is not a column separator either
    body = re.sub(r"`[^`]*`", lambda m: m.group(0).replace("|", "\x00"), body)
    return [c.replace("\x00", "|") for c in body.split("|")]


def iter_files(targets):
    for t in targets:
        if os.path.isfile(t):
            yield t
        elif os.path.isdir(t):
            for root, dirs, files in os.walk(t):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                if os.path.isfile(os.path.join(root, ".vendored")):
                    continue
                for f in sorted(files):
                    if os.path.splitext(f)[1].lower() in EXTS:
                        yield os.path.join(root, f)


def main():
    ap = argparse.ArgumentParser(description="markdown render-time lint")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    missing = [p for p in args.paths if not os.path.exists(p)]
    if missing:
        for p in missing:
            print("no such path: %s" % p, file=sys.stderr)
        return 2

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
