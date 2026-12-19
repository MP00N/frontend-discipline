#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity test for the motion-quality package itself (not for artifacts).

Checks: registry grammar, default chain, frontmatter, module contract keys,
rules.json coverage, fixture recall, token budget, peer seams, scripts, state.

Usage: python3 selftest.py
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True  # never leave .pyc inside the skills tree

CONTRACT = ("Purpose: ", "Excludes: ", "Fallback: ", "Execution-level: ")
CAPS = {"FILE_READ", "FILE_WRITE", "EXEC", "NET", "SUBAGENT"}
RULE_COUNT = 20


def rules():
    return json.load(open(os.path.join(ROOT, "references", "rules.json"), encoding="utf-8"))


def registry_rows():
    rows = []
    path = os.path.join(ROOT, "references", "registry.md")
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line.startswith("|") or line.count("|") < 6:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0].startswith("---") or cells[0] in ("module", "模块名"):
            continue
        rows.append(cells)
    return rows


def modules_dir():
    return os.path.join(ROOT, "modules")


def case_registry_grammar():
    rows = registry_rows()
    if not rows:
        return False, "no data rows"
    names = {r[0] for r in rows}
    problems = []
    for cells in rows:
        if len(cells) != 5:
            problems.append("%s: %d columns" % (cells[0], len(cells)))
            continue
        name, _when, requires, _cost, fallback = cells
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
            problems.append("%s: bad module name" % name)
        if not os.path.isfile(os.path.join(modules_dir(), name + ".md")):
            problems.append("%s: missing module file" % name)
        unknown = {c.strip() for c in requires.split(",") if c.strip()} - CAPS
        if unknown:
            problems.append("%s: unknown capability %s" % (name, ", ".join(sorted(unknown))))
        if fallback != "none" and fallback not in names:
            problems.append("%s: fallback %s not in table" % (name, fallback))
    return (not problems), ("%d rows valid" % len(rows) if not problems else "; ".join(problems))


def case_default_chain():
    for line in open(os.path.join(ROOT, "references", "registry.md"), encoding="utf-8"):
        if line.strip().startswith("default_chain:"):
            chain = re.findall(r"[a-z][a-z0-9-]+", line.split(":", 1)[1])
            missing = [n for n in chain if not os.path.isfile(os.path.join(modules_dir(), n + ".md"))]
            if len(chain) < 3:
                return False, "chain too short: %r" % chain
            if missing:
                return False, "missing modules: %s" % ", ".join(missing)
            return True, "chain %s" % " -> ".join(chain)
    return False, "no default_chain line"


def case_frontmatter():
    text = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read()
    head = text.split("---")[1] if text.startswith("---") else ""
    tier = re.search(r"runtime-tier:\s*(\d)", head)
    if "name: motion-quality" not in head or not tier or "language: en" not in head:
        return False, "name, language or runtime-tier missing"
    return True, "name ok, language=en, tier=%s" % tier.group(1)


def case_module_contract():
    problems = []
    for name in sorted(os.listdir(modules_dir())):
        if not name.endswith(".md"):
            continue
        body = [l.strip() for l in open(os.path.join(modules_dir(), name), encoding="utf-8").read().splitlines()
                if l.strip() and not l.strip().startswith("#")]
        if len(body) < 4:
            problems.append(name + ": shorter than 4 lines")
            continue
        for idx, key in enumerate(CONTRACT):
            if not body[idx].startswith(key):
                problems.append("%s: line %d must start with %r" % (name, idx + 1, key))
    return (not problems), ("contract ok" if not problems else "; ".join(problems))


def case_rules_coverage():
    defined = set(rules()["rules"])
    expected = {"R%d" % i for i in range(1, RULE_COUNT + 1)}
    missing = expected - defined
    if missing:
        return False, "rules.json missing %s" % ", ".join(sorted(missing, key=lambda s: int(s[1:])))
    source = open(os.path.join(HERE, "analyze.py"), encoding="utf-8").read()
    emitted = set(re.findall(r'add\("(R\d+)"', source))
    orphans = emitted - defined
    if orphans:
        return False, "scanner emits undefined rules: %s" % ", ".join(sorted(orphans))
    unused = defined - emitted
    note = (" (defined, never emitted: %s)" % ", ".join(sorted(unused))) if unused else ""
    return True, "R1-R%d defined, %d emitted%s" % (RULE_COUNT, len(emitted), note)


def case_fixture_recall():
    import analyze
    expectations = rules().get("fixture_expectations", {})
    if not expectations:
        return False, "no fixture_expectations in rules.json"
    misses = []
    for name, spec in expectations.items():
        must = spec.get("must", [])
        must_not = spec.get("must_not", [])
        path = os.path.join(ROOT, "fixtures", name)
        if not os.path.isdir(path):
            misses.append("%s: fixture dir missing" % name)
            continue
        got = set(analyze.analyze(path)["codes"])
        lost = set(must) - got
        if lost:
            misses.append("%s: not detected %s" % (name, ", ".join(sorted(lost))))
        noisy = set(must_not) & got
        if noisy:
            misses.append("%s: false positive %s" % (name, ", ".join(sorted(noisy))))
    if misses:
        return False, "; ".join(misses)
    return True, "%d fixtures, must and must-not both honoured" % len(expectations)


def case_token_budget():
    cap = rules()["thresholds"].get("token_budget", 0)
    files = ["SKILL.md", "references/registry.md"] + [
        "modules/%s.md" % n for n in ("budget", "tokens", "motion", "backend", "audit", "verify", "browser", "safety", "handoff")]
    total = 0.0
    for rel in files:
        text = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        wide = sum(1 for ch in text if ord(ch) > 127)
        total += (len(text) - wide) / 4.0 + wide
    return (total <= cap), "chain ~%d tokens, cap %d" % (total, cap)


def data_self(payload):
    return payload.get("self") or "motion-quality"


def case_confidence():
    """Every rule and every inferred role must carry a label from the fixed vocabulary."""
    data = rules()
    policy = data.get("confidence_policy", {})
    vocab = {k for k in policy if k != "rule"}
    if len(vocab) < 3:
        return False, "confidence_policy must define measured / inferred / assumed"
    bad = [c for c, m in data["rules"].items() if m.get("confidence") not in vocab]
    if bad:
        return False, "rules without a valid label: %s" % ", ".join(bad)

    eco = json.load(open(os.path.join(ROOT, "references", "ecosystem.json"), encoding="utf-8"))
    bad_roles = [r for r, m in eco.get("roles", {}).items() if m.get("confidence") not in vocab]
    if bad_roles:
        return False, "roles without a label: %s" % ", ".join(bad_roles)

    import analyze
    report = analyze.analyze(os.path.join(ROOT, "fixtures", "f01-motion"))
    if not all("confidence" in f for f in report["findings"]):
        return False, "findings carry no confidence label"
    return True, "%d rules + %d roles labelled, findings tagged" % (
        len(data["rules"]), len(eco.get("roles", {})))


def case_linkage_modes():
    import subprocess

    script = os.path.join(HERE, "peers.py")
    base = dict(os.environ)
    base.pop("MQ_LINKED", None)

    def run(flag):
        done = subprocess.run([sys.executable, script, "--json", flag],
                              capture_output=True, text=True, env=base, timeout=90)
        return json.loads(done.stdout)

    solo, linked = run("--solo"), run("--linked")
    if solo["mode"] != "solo" or linked["mode"] != "linked":
        return False, "mode not honoured: %r / %r" % (solo["mode"], linked["mode"])
    roles = {row["skill"]: row["role"] for row in linked["skills"]}
    if not roles:
        return False, "map is empty"
    if roles.get(data_self(linked)) != "self":
        return False, "self not identified in the map"
    return True, "solo+linked selectable, %d skills mapped" % len(roles)


def case_ecosystem():
    """The map must cover every installed skill and infer roles from text, not from names."""
    import subprocess

    done = subprocess.run([sys.executable, os.path.join(HERE, "peers.py"), "--json"],
                          capture_output=True, text=True, timeout=120)
    data = json.loads(done.stdout)
    seen = {row["skill"]: row["role"] for row in data["skills"]}
    _R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    installed = [d for d in os.listdir(_R)
                 if os.path.isfile(os.path.join(_R, d, "SKILL.md"))]
    missing = [d for d in installed if d not in seen]
    if missing:
        return False, "not in the map: %s" % ", ".join(missing)
    expect = {"skill-router": "router", "ui-a11y-rules": "a11y", "ui-polish": "feel",
              "git-love": "vcs", "skill-guard": "guard"}
    wrong = ["%s=%s (want %s)" % (k, seen.get(k), v) for k, v in expect.items()
             if k in seen and seen[k] != v]
    if wrong:
        return False, "; ".join(wrong)
    unknown = [k for k, v in seen.items() if v == "unknown"]
    note = (" unclassified: %s" % ", ".join(unknown)) if unknown else ""
    return True, "%d skills mapped, roles inferred by keyword%s" % (len(seen), note)


def case_plan():
    """The route must be ordered, include self, and name the gaps on a bare machine."""
    import shutil
    import subprocess
    import tempfile

    script = os.path.join(HERE, "peers.py")
    done = subprocess.run([sys.executable, script, "--plan", "--json"],
                          capture_output=True, text=True, timeout=120)
    data = json.loads(done.stdout)
    steps = data.get("steps", [])
    if len(steps) < 5:
        return False, "only %d step(s) in the plan" % len(steps)
    orders = [s["order"] for s in steps]
    if orders != sorted(orders):
        return False, "steps are not ordered: %s" % orders
    if not any(s["role"] == "self" for s in steps):
        return False, "self is missing from its own plan"

    tmp = tempfile.mkdtemp(prefix="mq-bare-")
    os.makedirs(os.path.join(tmp, "motion-quality"))
    with open(os.path.join(tmp, "motion-quality", "SKILL.md"), "w", encoding="utf-8") as fh:
        fh.write("---\nname: motion-quality\ndescription: a motion contract used only for the test\n---\n# x\n")
    bare = subprocess.run([sys.executable, script, "--plan", "--json", "--skills-dir", tmp],
                          capture_output=True, text=True, timeout=120)
    payload = json.loads(bare.stdout)
    shutil.rmtree(tmp, ignore_errors=True)
    if "a11y" not in payload.get("absent_roles", []):
        return False, "missing a11y peer was not reported"
    if not any("R16" in note for note in payload.get("notes", [])):
        return False, "no note about falling back to R16/R17"
    return True, "%d ordered steps; gaps named on a bare machine" % len(steps)


def case_browser_fixtures():
    """A pass fixture and a fail fixture: the generic suite must not cry wolf, and must still bite."""
    import subprocess

    import browser_check

    exe = browser_check.find_browser(None)
    if not exe:
        return True, "skipped: no chromium here, behaviour fixtures not asserted"
    script = os.path.join(HERE, "browser_check.py")
    good = os.path.join(ROOT, "fixtures", "browser", "pass-inline-labels")
    bad = os.path.join(ROOT, "fixtures", "browser", "fail-crushed-column")

    ok_run = subprocess.run([sys.executable, script, "--dir", good],
                            capture_output=True, text=True, timeout=180)
    if ok_run.returncode != 0:
        fails = [l for l in ok_run.stdout.splitlines() if l.startswith("FAIL")]
        return False, "false positive on inline labels: %s" % (fails[:2] or "unknown")

    bad_run = subprocess.run([sys.executable, script, "--dir", bad],
                             capture_output=True, text=True, timeout=180)
    if bad_run.returncode == 0:
        return False, "crushed-column fixture passed; the check no longer bites"
    if "crushed" not in bad_run.stdout:
        return False, "crushed-column fixture failed for the wrong reason"
    return True, "no false positive, crushed column still detected"


def case_scripts():
    import analyze
    import verify  # noqa: F401
    return True, "imports ok, rules v%s, %d rules" % (analyze.RULES.get("version"), len(analyze.META))


def case_state():
    path = os.path.join(ROOT, "state", "_selftest.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("x")
    ok = open(path, encoding="utf-8").read() == "x"
    os.remove(path)
    return ok, "roundtrip %s" % ("ok" if ok else "mismatch")


CASES = [
    ("registry grammar", case_registry_grammar),
    ("default chain", case_default_chain),
    ("frontmatter", case_frontmatter),
    ("module contract", case_module_contract),
    ("rules coverage", case_rules_coverage),
    ("certainty labels", case_confidence),
    ("fixture recall", case_fixture_recall),
    ("token budget", case_token_budget),
    ("browser fixtures", case_browser_fixtures),
    ("linkage modes", case_linkage_modes),
    ("ecosystem map", case_ecosystem),
    ("load plan", case_plan),
    ("scripts", case_scripts),
    ("state", case_state),
]

if __name__ == "__main__":
    failed = 0
    for name, fn in CASES:
        try:
            ok, msg = fn()
        except Exception as exc:  # noqa: BLE001 - a broken check must fail, not crash
            ok, msg = False, "%s: %s" % (type(exc).__name__, exc)
        failed += 0 if ok else 1
        print("%s  %-18s %s" % ("PASS" if ok else "FAIL", name, msg))
    print("\n%d/%d passed" % (len(CASES) - failed, len(CASES)))
    sys.exit(1 if failed else 0)
