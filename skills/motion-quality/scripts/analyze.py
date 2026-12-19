#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static quality scanner for motion-quality artifacts.

Rules, severities, fix text, thresholds and fixture expectations all come from
references/rules.json, so documentation and code cannot drift apart.

Parsing: comments, url() bodies and quoted strings are blanked out (length and
newlines preserved) before declarations are tokenised, so a semicolon inside a
data URI cannot shift the parse. Declarations are found anywhere in a file, so
compressed one-line CSS is scanned identically to hand-wrapped CSS.

Usage:
    python3 analyze.py --dir <artifact> [--json] [--fail-under N]
"""

import argparse
import json
import os
import re
import sys

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_PATH = os.path.join(SKILL_ROOT, "references", "rules.json")

FALLBACK = {
    "thresholds": {"score_pass": 85, "contrast_body": 4.5, "contrast_large": 3.0,
                   "max_colors": 6, "max_font_sizes": 4},
    "budget_bytes": {"tokens.css": 2560, "motion.css": 6144, "motion.js": 8192, "index.html": 8192},
    "rules": {},
}

LAYOUT_PROPS = {
    "width", "height", "top", "left", "right", "bottom", "inset",
    "margin", "margin-top", "margin-bottom", "margin-left", "margin-right",
    "padding", "padding-top", "padding-bottom", "padding-left", "padding-right",
    "box-shadow", "border-width", "font-size", "line-height",
}
EASE_WORDS = ("ease", "ease-in-out", "ease-in", "ease-out", "linear")
DIMENSION_PROPS = {"width", "min-width", "max-width", "flex-basis", "inline-size"}
SPACE_ONLY = re.compile(r"^var\(--(?:space|gap|pad|inset)[\w-]*\)$")
NOISE = (r"/\*.*?\*/", r"url\([^)]*\)", r'"(?:[^"\\]|\\.)*"', r"'(?:[^'\\]|\\.)*'")
SPACE_TOKEN = re.compile(r"--(space|gap|inset|margin|padding|pad|block|inline)")
COLOR_RE = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b|rgba?\([^)]*\)|hsla?\([^)]*\)")
DECL_RE = re.compile(r"([-\w]+)\s*:\s*([^;{}]+)")
VAR_RE = re.compile(r"(--[\w-]+)\s*:\s*([^;{}]+)")
CONTRAST_RE = re.compile(r"/\*\s*@contrast\s+(--[\w-]+)\s+(--[\w-]+)\s*\*/")
HEX_RE = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")
DIALOG_RE = re.compile(r"aria-modal|role\s*=\s*[\"']dialog")


def load_rules():
    try:
        with open(RULES_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
        if "rules" in data and "thresholds" in data:
            return data
    except (OSError, ValueError):
        pass
    return FALLBACK


RULES = load_rules()
TH = RULES.get("thresholds", FALLBACK["thresholds"])
META = RULES.get("rules", {})
BUDGET = RULES.get("budget_bytes", FALLBACK["budget_bytes"])


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def _blank(match):
    return re.sub(r"[^\n]", " ", match.group(0))


def blank_out(text):
    """Replace comments, url() bodies and quoted strings with spaces, keeping offsets."""
    for pattern in NOISE:
        text = re.sub(pattern, _blank, text, flags=re.S)
    return text


def collect(root):
    files = {"css": [], "js": [], "html": []}
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "state")]
        for name in names:
            ext = name.rsplit(".", 1)[-1].lower()
            if ext in files:
                files[ext].append(os.path.join(base, name))
    return files


def to_rgb(token):
    token = (token or "").strip().lower()
    match = HEX_RE.search(token)
    if match:
        raw = match.group(1)
        if len(raw) == 3:
            raw = "".join(ch * 2 for ch in raw)
        return tuple(int(raw[i:i + 2], 16) for i in (0, 2, 4))
    match = re.search(r"rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)", token)
    if match:
        return tuple(int(match.group(i)) for i in (1, 2, 3))
    return None


def luminance(rgb):
    out = []
    for value in rgb:
        channel = value / 255.0
        out.append(channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def has_ease(value):
    for word in EASE_WORDS:
        if re.search(r"\b%s\b" % re.escape(word), value):
            return word
    return None


def off_grid_px(value):
    hits = []
    for num in re.findall(r"(\d+)px", value):
        number = int(num)
        if number % 4 and number not in (1, 999):
            hits.append(number)
    return hits


def analyze(root):
    files = collect(root)
    findings = []
    sizes = {}
    will_change = []
    font_sizes = set()
    colors = set()
    px_counter = {}
    off_grid = []

    def add(code, where, message, severity=None):
        meta = META.get(code, {})
        findings.append({
            "code": code,
            "severity": severity or meta.get("severity", "warn"),
            "confidence": meta.get("confidence", "inferred"),
            "where": where,
            "message": message,
            "title": meta.get("title", ""),
            "fix": meta.get("fix", ""),
        })

    css_blob = ""
    var_map = {}
    for path in files["css"]:
        raw = read(path)
        text = blank_out(raw)
        css_blob += "\n" + text
        sizes[path] = len(raw.encode("utf-8"))
        var_map.update({m.group(1): m.group(2).strip() for m in VAR_RE.finditer(text)})
        rel = os.path.relpath(path, root)

        for match in DECL_RE.finditer(text):
            prop = match.group(1).lower()
            value = match.group(2).strip()
            where = "%s:%d" % (rel, line_of(text, match.start()))

            if prop in ("transition", "transition-property", "animation", "animation-name"):
                if prop.startswith("transition"):
                    props = [p.strip().split()[0] for p in value.split(",") if p.strip()]
                    if "all" in props:
                        add("R1", where, "transition lists all")
                    hit = [p for p in props if p in LAYOUT_PROPS]
                    if hit:
                        add("R2", where, "animates layout or shadow: %s" % ", ".join(hit))
                else:
                    hit = [p for p in LAYOUT_PROPS if re.search(r"\b%s\b" % p, value)]
                    if hit:
                        add("R2", where, "animation declares %s" % ", ".join(hit))
                word = has_ease(value)
                if word:
                    add("R14", where, "uses %s as a curve" % word)

            if "!important" in value:
                add("R10", where, "uses !important")
            if prop == "will-change":
                will_change.append(where)
            if prop == "font-size":
                font_sizes.add(value)
            if prop in DIMENSION_PROPS and SPACE_ONLY.match(value.strip()):
                add("R20", where, "spacing token used as a dimension: %s" % value)
            if prop.startswith(("margin", "padding")):
                for number in off_grid_px(value):
                    off_grid.append("%s %dpx" % (where, number))
            if prop.startswith("--") and SPACE_TOKEN.match(prop):
                for number in off_grid_px(value):
                    off_grid.append("%s %s:%dpx" % (where, prop, number))
            for num in re.findall(r"\b(\d{2,3})px\b", value):
                px_counter.setdefault(num, []).append(where)
            for raw_value in COLOR_RE.findall(value):
                rgb = to_rgb(raw_value)
                if rgb:
                    colors.add(rgb)

        for match in CONTRAST_RE.finditer(raw):
            fg_name, bg_name = match.group(1), match.group(2)
            fg, bg = to_rgb(var_map.get(fg_name, "")), to_rgb(var_map.get(bg_name, ""))
            where = "%s:%d" % (rel, line_of(raw, match.start()))
            if not fg or not bg:
                add("R9", where, "annotation references undefined %s/%s" % (fg_name, bg_name))
                continue
            ratio = contrast(fg, bg)
            if ratio < TH["contrast_large"]:
                add("R9", where, "%s on %s = %.2f:1 below %.1f" % (fg_name, bg_name, ratio, TH["contrast_large"]), "blocker")
            elif ratio < TH["contrast_body"]:
                add("R9", where, "%s on %s = %.2f:1 below %.1f" % (fg_name, bg_name, ratio, TH["contrast_body"]))

    if re.search(r"transition\s*:|animation\s*:|@keyframes", css_blob) and "prefers-reduced-motion" not in css_blob:
        add("R3", "css/*", "motion present without a reduced-motion branch")

    js_blob = ""
    for path in files["js"]:
        raw = read(path)
        js_blob += "\n" + raw
        sizes[path] = len(raw.encode("utf-8"))

    html_blob = ""
    for path in files["html"]:
        raw = read(path)
        html_blob += "\n" + raw
        sizes[path] = len(raw.encode("utf-8"))
        rel = os.path.relpath(path, root)
        for lineno, line in enumerate(raw.splitlines(), 1):
            if re.search(r"style\s*=\s*[\"']", blank_out(line)):
                add("R11", "%s:%d" % (rel, lineno), "inline style attribute")

    if "pointerdown" in js_blob and not re.search(r"touch-action\s*:\s*none", css_blob):
        add("R4", "css/*", "pointerdown without touch-action: none")
    legacy = re.findall(r"addEventListener\(\s*['\"](mousedown|touchstart|mousemove|touchmove)", js_blob)
    if legacy:
        add("R5", "js/*", "legacy events: %s" % ", ".join(sorted(set(legacy))))

    is_modal = bool(DIALOG_RE.search(html_blob))
    if is_modal and not re.search(r"aria-hidden|inert|toggleAttribute\(\s*[\"']hidden", js_blob):
        add("R16", "js/*", "dialog surface never toggles aria-hidden/inert when closed")
    if is_modal and ".focus(" in js_blob and "activeElement" not in js_blob:
        add("R17", "js/*", "moves focus into a modal, never captures activeElement to restore it")
    if "pointerdown" in js_blob and "pointerId" in js_blob:
        if not re.search(r"pointerId\s*[!=]==?|===?\s*(?:event|e)\.pointerId", js_blob):
            add("R18", "js/*", "pointerId stored but never compared before use")
    if re.search(r"\b\d+vh\b", css_blob) and not re.search(r"(?:d|s)vh", css_blob):
        add("R19", "css/*", "vh without a dvh/svh fallback")

    if len(colors) > TH["max_colors"]:
        add("R6", "css/*", "%d atomic colours, cap %d" % (len(colors), TH["max_colors"]))
    if len(font_sizes) > TH["max_font_sizes"]:
        add("R7", "css/*", "%d font steps, cap %d" % (len(font_sizes), TH["max_font_sizes"]))
    if off_grid:
        add("R8", off_grid[0].split(" ")[0], "off-grid spacing: " + ", ".join(off_grid[:5]))

    for path, size in sizes.items():
        limit = BUDGET.get(os.path.basename(path))
        if limit and size > limit:
            add("R12", os.path.relpath(path, root), "%d B over budget %d B" % (size, limit))

    for num, places in px_counter.items():
        if len(places) >= 8:
            add("R13", places[0], "%spx repeated %d times" % (num, len(places)))

    if len(will_change) > 3:
        add("R15", will_change[0], "will-change used %d times" % len(will_change))

    blockers = [f for f in findings if f["severity"] == "blocker"]
    warns = [f for f in findings if f["severity"] == "warn"]
    return {
        "root": os.path.abspath(root),
        "rules_version": RULES.get("version"),
        "score": max(0, 100 - 12 * len(blockers) - 3 * len(warns)),
        "blockers": len(blockers),
        "warns": len(warns),
        "bytes": sum(sizes.values()),
        "colors": len(colors),
        "font_sizes": len(font_sizes),
        "codes": sorted({f["code"] for f in findings}),
        "file_bytes": {os.path.relpath(k, root): v for k, v in sizes.items()},
        "findings": findings,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--fail-under", type=int, default=None)
    args = parser.parse_args()

    if not os.path.isdir(args.dir):
        print("no such directory: %s" % args.dir, file=sys.stderr)
        return 2

    report = analyze(args.dir)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("score=%d blockers=%d warns=%d bytes=%d colors=%d font-steps=%d rules=v%s" % (
            report["score"], report["blockers"], report["warns"], report["bytes"],
            report["colors"], report["font_sizes"], report["rules_version"]))
        for item in report["findings"]:
            print("%-24s %-4s %-8s %-9s %s" % (item["where"], item["code"], item["severity"],
                                                item["confidence"], item["message"]))
    if args.fail_under is not None and report["score"] < args.fail_under:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
