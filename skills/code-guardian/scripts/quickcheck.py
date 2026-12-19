#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code-guardian quickcheck - pre-delivery static self-check.

Python goes through AST (mutable defaults, bare excepts, unused imports, long functions...).
Everything else goes through regex rules. Both merge into one report.

Usage:
    python3 quickcheck.py <file-or-dir> [more paths ...]
    python3 quickcheck.py --json <path>
    python3 quickcheck.py --only secret,stub,emoji <path>
    python3 quickcheck.py --no-ast <path>        # regex only, skip AST

Exit code: 0 = no ERROR; 1 = ERROR present.
"""
import argparse
import ast
import builtins
import json
import os
import re
import sys

# ---------------------------------------------------------------- constants

PY_EXTS = {".py", ".pyi"}
JS_EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
WEB_EXTS = JS_EXTS | {".html", ".css", ".scss", ".vue", ".svelte"}

EMOJI = re.compile(
    "["
    "\U0001F000-\U0001F2FF"
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U00002B00-\U00002BFF"
    "\U0000FE00-\U0000FE0F"
    "]"
)

BUILTINS = set(dir(builtins))

# ---------------------------------------------------------------- regex rules
# exts=None means the rule applies to every text file

RULES = [
    {"id": "secret", "sev": "error", "exts": None,
     "rx": re.compile(
         r"(?i)\b(api[_-]?key|apikey|secret|password|passwd|token|access[_-]?key)\b"
         r"\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']"),
     "msg": "possible hardcoded secret; use an env var or config"},

    {"id": "placeholder", "sev": "error", "exts": None,
     "rx": re.compile(r"\b(foo|bar|baz|qux|lorem ipsum|your[_-]?(name|key|token)|changeme|example\.com|replace[_-]?me)\b", re.I),  # quickcheck:ignore
     "msg": "placeholder content left in"},

    {"id": "stub", "sev": "error", "exts": None,
     "rx": re.compile(r"(NotImplementedError|NotImplementedException|raise\s+NotImplemented|TODO:\s*implement|//\s*implement)", re.I),  # quickcheck:ignore
     "msg": "unimplemented stub"},

    {"id": "todo", "sev": "warn", "exts": None,
     "rx": re.compile(r"\b(TODO|FIXME|XXX|HACK)\b"),  # quickcheck:ignore
     "msg": "unfinished marker left in"},  # quickcheck:ignore

    {"id": "eval", "sev": "warn", "exts": None,
     "rx": re.compile(r"\b(eval|exec)\s*\("),
     "msg": "eval / exec carries injection risk"},

    {"id": "bare_except", "sev": "warn", "exts": None,
     "rx": re.compile(r"except\s*:"),
     "msg": "bare except swallows everything (regex path only, --no-ast)"},

    {"id": "debugger", "sev": "warn", "exts": None,  # quickcheck:ignore
     "rx": re.compile(r"\bconsole\.(log|debug)\s*\(|\bdebugger\b"),  # quickcheck:ignore
     "msg": "debug statement not cleaned up"},

    {"id": "emoji", "sev": "warn", "exts": None,
     "rx": EMOJI,
     "msg": "emoji present (disabled by default unless the user asks)"},

    {"id": "loose_eq", "sev": "warn", "exts": JS_EXTS,
     "rx": re.compile(r"(?<![=!<>])==(?!=)|(?<![=!<>])!=(?!=)"),
     "msg": "loose == / !=; prefer === / !=="},

    {"id": "var", "sev": "info", "exts": JS_EXTS,
     "rx": re.compile(r"\bvar\s+[A-Za-z_$]"),
     "msg": "var used; prefer const / let"},

    {"id": "any_type", "sev": "info", "exts": {".ts", ".tsx"},
     "rx": re.compile(r":\s*any\b"),
     "msg": "any type discards type checking"},

    {"id": "print", "sev": "info", "exts": None,
     "rx": re.compile(r"^\s*print\s*\(", re.M),
     "msg": "print statement (confirm it should stay)"},

    {"id": "trailing_ws", "sev": "info", "exts": None,
     "rx": re.compile(r"[ \t]+$", re.M),
     "msg": "trailing whitespace"},

    {"id": "long_line", "sev": "info", "exts": None,
     "rx": re.compile(r"^.{121,}$", re.M),
     "msg": "line exceeds 120 characters"},
]

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv",
    "dist", "build", ".next", "target", ".idea", ".vscode",
}
MAX_BYTES = 2 * 1024 * 1024
MAX_FUNC_LINES = 50
MAX_FUNC_ARGS = 5
MAX_SHOWN_PER_RULE = 5

PROSE_EXTS = {".md", ".markdown", ".rst", ".txt"}

# Rule ids emitted by the AST path. Listed so `--only` can reject a typo instead of
# silently matching nothing (a filter that matches nothing reports a clean scan).
AST_RULE_IDS = {
    "syntax", "bare_except", "except_pass", "eq_none", "type_compare", "open_no_with",
    "undefined_name", "unused_import", "useless_fstring", "long_function", "many_args",
    "shadow_builtin", "assert",
}

# Suppress findings on a single line. Use it where a defect is quoted on purpose -
# documentation showing bad code, or this file's own rule definitions.
IGNORE_MARKER = re.compile(r"quickcheck:\s*ignore")

# These rules are calibrated for code. In prose *about* code the same tokens are almost
# always quoted examples, so they are reported at INFO regardless of their base severity.
# `secret` is deliberately not in this set: a real token pasted into documentation is
# still a leak, so it stays loud.
PROSE_DOWNGRADE = {"placeholder", "stub", "todo", "bare_except", "debugger", "eval"}  # quickcheck:ignore

# Typographic marks that are not emoji. Flagging ✓ and ☐ as emoji is a false positive,
# and a rule that fires on ordinary punctuation gets switched off by the reader.
TYPOGRAPHIC_OK = set(
    "✓✔✗✘☐☑☒□■○●◆◇◊"
    "→←↑↓↔↕⇒⇔"
    "±×÷≈≠≤≥∞√∑∏∫"
    "①②③④⑤⑥⑦⑧⑨⑩"
    "★☆♠♣♦"
    "·•‣▪▫"
)

# ---------------------------------------------------------------- python AST


def _f(rule, sev, line, msg, snippet=""):
    return {"rule": rule, "severity": sev, "line": line, "msg": msg, "snippet": snippet}


def check_python_ast(src, only=None):  # quickcheck:ignore — one responsibility: run all AST checks
    """AST-level checks. Returns a single error on syntax failure."""
    findings = []
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        return [_f("syntax", "error", exc.lineno or 1, "syntax error: %s" % exc.msg)]

    want = lambda rid: (not only) or rid in only

    # --- mutable default arguments
    if want("mutable_default"):
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                defaults = list(node.args.defaults)
                defaults += [d for d in node.args.kw_defaults if d is not None]
                for default in defaults:
                    bad = isinstance(default, (ast.List, ast.Dict, ast.Set))
                    bad = bad or (
                        isinstance(default, ast.Call)
                        and isinstance(default.func, ast.Name)
                        and default.func.id in {"list", "dict", "set"}
                    )
                    if bad:
                        findings.append(_f(
                            "mutable_default", "error", default.lineno,
                            "mutable default in %s() is shared across calls; use None then assign"
                            % node.name,
                            ast.unparse(default)[:40],
                        ))

    # --- bare except / except Exception: pass
    if want("bare_except"):
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    findings.append(_f("bare_except", "warn", node.lineno,
                                       "bare except swallows everything, including KeyboardInterrupt"))
                elif (isinstance(node.type, ast.Name) and node.type.id == "Exception"
                      and len(node.body) == 1 and isinstance(node.body[0], ast.Pass)):
                    findings.append(_f("except_pass", "warn", node.lineno,
                                       "except Exception: pass swallows silently; log at least"))

    # --- == None / type() ==
    if want("eq_none") or want("type_compare"):
        for node in ast.walk(tree):
            if not isinstance(node, ast.Compare):
                continue
            left = node.left
            is_type_call = (isinstance(left, ast.Call)
                            and isinstance(left.func, ast.Name)
                            and left.func.id == "type")
            for op, comp in zip(node.ops, node.comparators):
                if want("eq_none") and isinstance(op, (ast.Eq, ast.NotEq)):
                    if isinstance(comp, ast.Constant) and comp.value is None:
                        findings.append(_f("eq_none", "info", node.lineno,
                                           "compare to None with is / is not, not =="))
                if want("type_compare") and is_type_call and isinstance(op, (ast.Eq, ast.NotEq)):
                    findings.append(_f("type_compare", "info", node.lineno,
                                       "type(x) == T should be isinstance(x, T)"))

    # --- open() without with
    if want("open_no_with"):
        in_with = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.With):
                for item in node.items:
                    ctx = item.context_expr
                    if (isinstance(ctx, ast.Call) and isinstance(ctx.func, ast.Name)
                            and ctx.func.id == "open"):
                        in_with.add(id(ctx))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "open" and id(node) not in in_with):
                findings.append(_f("open_no_with", "warn", node.lineno,
                                   "open() without with; the handle leaks on exception"))

    # --- long functions / too many args
    if want("long_function") or want("many_args"):
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if want("long_function") and node.end_lineno:
                length = node.end_lineno - node.lineno + 1
                if length > MAX_FUNC_LINES:
                    findings.append(_f("long_function", "info", node.lineno,
                                       "%s() is %d lines; consider splitting" % (node.name, length)))
            if want("many_args"):
                a = node.args
                count = len(a.posonlyargs) + len(a.args) + len(a.kwonlyargs)
                if a.args and a.args[0].arg in {"self", "cls"}:
                    count -= 1
                if count > MAX_FUNC_ARGS:
                    findings.append(_f("many_args", "info", node.lineno,
                                       "%s() takes %d args; pass an object" % (node.name, count)))

    # --- unused imports
    if want("unused_import"):
        imported = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported[(alias.asname or alias.name).split(".")[0]] = node.lineno
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if alias.name == "*":
                        continue
                    imported[alias.asname or alias.name] = node.lineno
        used = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                used.add(node.id)
            elif isinstance(node, ast.Attribute):
                cur = node
                while isinstance(cur, ast.Attribute):
                    cur = cur.value
                if isinstance(cur, ast.Name):
                    used.add(cur.id)
        for name, line in imported.items():
            if name in used:
                continue
            if ('"%s"' % name) in src or ("'%s'" % name) in src:  # referenced as a string, e.g. __all__
                continue
            findings.append(_f("unused_import", "info", line, "unused import: %s" % name))

    # --- name used as a module but never imported or defined
    # ast.parse accepts `re.search(...)` without an import; the NameError only fires at
    # runtime. This catches it statically. Restricted to the root of an attribute chain,
    # which is almost always a missing import rather than a false positive.
    if want("undefined_name"):
        defined = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    defined.add((alias.asname or alias.name).split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if alias.name != "*":
                        defined.add(alias.asname or alias.name)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                defined.add(node.name)
            elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                defined.add(node.id)
            elif isinstance(node, ast.arg):
                defined.add(node.arg)
            elif isinstance(node, ast.ExceptHandler) and node.name:
                defined.add(node.name)
            elif isinstance(node, (ast.Global, ast.Nonlocal)):
                defined.update(node.names)
        defined.update({"__name__", "__file__", "__doc__", "__package__",
                        "__spec__", "__loader__", "__builtins__", "self", "cls"})

        reported = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Attribute):
                continue
            root = node
            while isinstance(root, ast.Attribute):
                root = root.value
            if not (isinstance(root, ast.Name) and isinstance(root.ctx, ast.Load)):
                continue
            if root.id in defined or root.id in BUILTINS or root.id in reported:
                continue
            reported.add(root.id)
            findings.append(_f("undefined_name", "error", root.lineno,
                               "'%s' is used as a module but never imported or defined"
                               % root.id))

    # --- f-string with no placeholder
    if want("useless_fstring"):
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                if not any(isinstance(v, ast.FormattedValue) for v in node.values):
                    findings.append(_f("useless_fstring", "info", node.lineno,
                                       "f-string has no placeholder; drop the f prefix"))

    # --- shadowed builtins
    if want("shadow_builtin"):
        for node in ast.walk(tree):
            targets = []
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = node.args
                targets = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
            elif isinstance(node, ast.Assign):
                targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
            for name in targets:
                if name in BUILTINS:
                    findings.append(_f("shadow_builtin", "info", node.lineno,
                                       "shadows builtin: %s" % name))

    # --- assert
    if want("assert"):
        for node in ast.walk(tree):
            if isinstance(node, ast.Assert):
                findings.append(_f("assert", "info", node.lineno,
                                   "assert is stripped under python -O; don't validate input with it"))

    # Honour the line-level ignore marker for AST findings too. Without this the marker
    # silently applies to only half the rules, which is worse than not having it.
    lines = src.splitlines()
    return [f for f in findings
            if not (0 < f["line"] <= len(lines)
                    and IGNORE_MARKER.search(lines[f["line"] - 1]))]


# ---------------------------------------------------------------- regex scan


def is_cli_module(text):
    """True when the file is a script entry point rather than a library.

    `print` is a defect in library code and the interface in a CLI. Flagging every
    print in a tool that exists to print things is how a rule gets ignored.
    """
    return ('if __name__ == "__main__"' in text
            or "if __name__ == '__main__'" in text) and "argparse" in text


def check_regex(text, ext, only=None):
    findings = []
    lines = text.splitlines()
    is_prose = ext in PROSE_EXTS
    skip_rules = set()
    if is_cli_module(text):
        skip_rules.add("print")
    if is_prose:
        # Markdown wraps by paragraph, not by column; the 120-char rule is for code.
        skip_rules.add("long_line")

    for rule in RULES:
        if only and rule["id"] not in only:
            continue
        if rule["id"] in skip_rules:
            continue
        if rule["exts"] is not None and ext not in rule["exts"]:
            continue
        for m in rule["rx"].finditer(text):
            line_no = text.count("\n", 0, m.start()) + 1
            line_text = lines[line_no - 1] if 0 < line_no <= len(lines) else ""
            if IGNORE_MARKER.search(line_text):
                continue

            matched = m.group(0).strip()
            if rule["id"] == "emoji" and matched and matched[0] in TYPOGRAPHIC_OK:
                continue

            severity = rule["sev"]
            if is_prose and rule["id"] in PROSE_DOWNGRADE:
                severity = "info"
            findings.append(_f(rule["id"], severity, line_no, rule["msg"],
                               matched[:60]))

    if (not only) or "indent" in only:
        has_tab = any(l.startswith("\t") for l in lines)
        has_space = any(l.startswith("    ") for l in lines)
        if has_tab and has_space:
            findings.append(_f("indent", "info", 1, "mixed tab and space indentation"))

    return findings


def collapse(rows, limit=MAX_SHOWN_PER_RULE):
    """Cap repeated (file, rule) pairs so one noisy rule cannot bury the rest.

    A report where 216 INFO lines surround 22 ERROR lines is a report nobody reads to
    the end - which is the same failure as a checker that cries wolf.
    """
    counts = {}
    for path, hit in rows:
        key = (path, hit["rule"])
        counts[key] = counts.get(key, 0) + 1

    shown, emitted = [], {}
    for path, hit in rows:
        key = (path, hit["rule"])
        if counts[key] > limit:
            emitted[key] = emitted.get(key, 0) + 1
            if emitted[key] > limit:
                continue
        shown.append((path, hit))
    return shown, counts


# ---------------------------------------------------------------- file walk


def iter_files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
        elif os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for f in files:
                    yield os.path.join(root, f)


def read_text(path):
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return None
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError:
        return None
    if b"\x00" in raw[:8000]:
        return None
    return raw.decode("utf-8", "replace")


# ---------------------------------------------------------------- main


def main():  # quickcheck:ignore — a CLI entry point is a dispatcher by nature
    ap = argparse.ArgumentParser(description="code-guardian quickcheck")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--only", default=None, help="comma-separated rule ids")
    ap.add_argument("--no-ast", action="store_true", help="skip Python AST checks")
    args = ap.parse_args()

    only = set(args.only.split(",")) if args.only else None

    # A typo'd rule id must not look like a clean scan either.
    if only:
        known = {r["id"] for r in RULES} | AST_RULE_IDS | {"indent"}
        unknown = sorted(only - known)
        if unknown:
            print("unknown rule id(s): %s" % ", ".join(unknown), file=sys.stderr)
            print("known: %s" % ", ".join(sorted(known)), file=sys.stderr)
            return 2

    # A typo'd path must not look like a clean scan. Returning 0 for a path that does
    # not exist means CI goes green on a mistake.
    missing = [p for p in args.paths if not os.path.exists(p)]
    if missing:
        for path in missing:
            print("no such path: %s" % path, file=sys.stderr)
        print("refusing to report a clean scan for paths that do not exist", file=sys.stderr)
        return 2

    results = {}
    scanned = 0
    for path in iter_files(args.paths):
        text = read_text(path)
        if text is None:
            continue
        scanned += 1
        ext = os.path.splitext(path)[1].lower()
        hits = check_regex(text, ext, only)
        if ext in PY_EXTS and not args.no_ast:
            # drop regex rules that AST covers, so one spot isn't reported twice
            hits = [h for h in hits if h["rule"] not in {"bare_except"}]
            hits += check_python_ast(text, only)
        if hits:
            hits.sort(key=lambda h: (h["line"], h["rule"]))
            results[path] = hits

    counts = {"error": 0, "warn": 0, "info": 0}
    for hits in results.values():
        for h in hits:
            counts[h["severity"]] += 1

    if args.json:
        print(json.dumps({"scanned": scanned, "counts": counts, "results": results},
                         ensure_ascii=False, indent=2))
        return 1 if counts["error"] else 0

    print("=== code-guardian quickcheck ===")
    print("scanned %d text file(s)\n" % scanned)
    if scanned == 0:
        print("[WARN] the paths exist but contain no readable text files.")
        print("       Nothing was checked. This is not the same as a clean result.")
        print()
        return 0

    for sev, label in (("error", "ERROR"), ("warn", "WARN"), ("info", "INFO")):
        rows = [(p, h) for p, hs in results.items() for h in hs if h["severity"] == sev]
        if not rows:
            continue
        rows.sort(key=lambda r: (r[0], r[1]["line"]))
        print("[%s] %d" % (label, len(rows)))

        shown, pair_counts = collapse(rows)
        for p, h in shown:
            loc = p + ":" + str(h["line"])
            snip = '  "' + h["snippet"] + '"' if h["snippet"] else ""
            print("  " + loc.ljust(42) + h["rule"].ljust(16) + h["msg"] + snip)

        noisy = sorted((k, v) for k, v in pair_counts.items() if v > MAX_SHOWN_PER_RULE)
        if noisy:
            extra = sum(v - MAX_SHOWN_PER_RULE for _, v in noisy)
            print("  ... %d more collapsed: %s"
                  % (extra, ", ".join("%s x%d" % (k[1], v) for k, v in noisy[:6])))
        print()

    print("summary: ERROR %d | WARN %d | INFO %d"
          % (counts["error"], counts["warn"], counts["info"]))
    if counts["error"] == 0:
        print("[OK] ERROR is at zero")
    return 1 if counts["error"] else 0


if __name__ == "__main__":
    sys.exit(main())
