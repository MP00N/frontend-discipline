#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ecosystem map: what other skills exist right now, and what they are for.

No skill names are hardcoded. Every installed SKILL.md is read, its description is matched
against the capability vocabulary in references/ecosystem.json, and a role is inferred. A
skill nobody anticipated shows up as `unknown` instead of silently disappearing.

Two modes:
    solo    (default) this skill's own verdicts are final
    linked  peer verdicts take precedence; enable with MQ_LINKED=1 or --linked

Usage:
    python3 peers.py                 # human table
    python3 peers.py --json          # machine
    python3 peers.py --handoff       # the block the next skill reads
    python3 peers.py --missing       # roles the current set cannot fill
Exit 0 always: this reports, it does not gate.
"""

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ECOSYSTEM = os.path.join(ROOT, "references", "ecosystem.json")
NAME_RE = re.compile(r"^name:\s*(.+)$", re.M)
DESC_RE = re.compile(r"^description:\s*(.*)$", re.M)
NEXT_KEY_RE = re.compile(r"^[a-z_-]+:\s", re.M)


def load_roles():
    try:
        with open(ECOSYSTEM, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {"self": "motion-quality", "roles": {}}


def frontmatter(text):
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    head = parts[1] if len(parts) > 2 else ""
    out = {}
    name = NAME_RE.search(head)
    if name:
        out["name"] = name.group(1).strip().strip("\"'")
    desc = DESC_RE.search(head)
    if desc:
        tail = head[desc.end():].split("\n")
        while tail and not tail[0].strip():     # the folded block starts with an empty line
            tail.pop(0)
        chunk = [desc.group(1).strip().lstrip(">-").strip()]
        for line in tail:
            if NEXT_KEY_RE.match(line.strip()) or not line.strip():
                break
            chunk.append(line.strip())
        out["description"] = " ".join(x for x in chunk if x).strip()
    return out


def skill_dirs(skills_dir):
    try:
        names = sorted(os.listdir(skills_dir))
    except OSError:
        return []
    return [n for n in names if os.path.isfile(os.path.join(skills_dir, n, "SKILL.md"))]


def _hit(keyword, text):
    kw = keyword.lower()
    if all(ord(ch) < 128 for ch in kw):
        return re.search(r"\b%s\b" % re.escape(kw), text) is not None
    return kw in text


def classify(desc, roles):
    """Rank by declared priority, then by how many keywords matched.

    Counting alone loses: a router whose description also mentions requirement decomposition
    would be filed as a requirements tool. Priority is declared in ecosystem.json, so a wrong
    call is a one-line data fix, not a code change.
    """
    text = (desc or "").lower()
    best, best_key, best_hits = "unknown", (-1, -1), []
    for role, spec in roles.items():
        hits = [kw for kw in spec.get("match", []) if _hit(kw, text)]
        if not hits:
            continue
        key = (spec.get("priority", 1), len(hits))
        if key > best_key:
            best, best_key, best_hits = role, key, hits
    return best, best_hits


def scan(skills_dir, cfg):
    self_name = cfg.get("self", "motion-quality")
    roles = cfg.get("roles", {})
    rows = []
    for name in skill_dirs(skills_dir):
        base = os.path.join(skills_dir, name)
        text = open(os.path.join(base, "SKILL.md"), encoding="utf-8", errors="replace").read()
        meta = frontmatter(text)
        role, hits = classify(meta.get("description", ""), roles)
        if name == self_name:
            role, hits = "self", []
        scripts = os.path.isdir(os.path.join(base, "scripts"))
        rows.append({
            "skill": name,
            "role": role,
            "use": ("self: this package" if role == "self"
                    else roles.get(role, {}).get("use", "unclassified: read it before relying on it")),
            "evidence": hits,
            "confidence": "inferred",
            "scripts": scripts,
            "lines": text.count("\n") + 1,
            "description_chars": len(meta.get("description", "")),
        })
    return rows


def mode_from(args):
    if getattr(args, "solo", False):
        return "solo"
    if getattr(args, "linked", False):
        return "linked"
    raw = (os.environ.get("MQ_LINKED") or "").strip().lower()
    return "linked" if raw in ("1", "true", "yes", "on") else "solo"


def by_role(rows, *roles):
    return [r["skill"] for r in rows if r["role"] in roles]


def handoff(rows, mode, artifact="<artifact>", scan_line="score=0 blockers=0"):
    up = by_role(rows, "guard", "router", "requirements")
    peer = by_role(rows, "a11y", "feel", "motion")
    down = by_role(rows, "review", "vcs")
    unknown = by_role(rows, "unknown")
    if mode == "solo":
        nxt = "next: verify -> browser (solo: no peer handoff claimed)"
        note = "note: solo mode - this skill's own verdicts are final, nothing is delegated."
    else:
        nxt = "next: %s" % " -> ".join((peer + down) or ["verify", "browser"])
        note = "note: verdicts belong to the peers named above; this skill only pre-checks them."
    lines = [
        "## HANDOFF",
        "from: motion-quality",
        "mode: %s" % mode,
        "artifact: %s" % artifact,
        "scan: %s" % scan_line,
        "gate_exit: 0",
        "delegated: hand-feel, visual quality, real-device fps",
        "upstream: %s" % (", ".join(up) or "none detected"),
        "peers: %s" % (", ".join(peer) or "none detected"),
        "downstream: %s" % (", ".join(down) or "none detected"),
        nxt,
        note,
    ]
    if unknown:
        lines.append("unclassified (read before relying on it): %s" % ", ".join(unknown))
    return "\n".join(lines)


def plan(rows, mode, cfg):
    """Turn the map into an ordered route: who goes first, who decides, who signs off."""
    roles = cfg.get("roles", {})
    order = {role: spec.get("order", 99) for role, spec in roles.items()}
    present = [r for r in rows if r["role"] not in ("unknown", "self")]
    present.sort(key=lambda r: (order.get(r["role"], 99), r["skill"]))
    steps = []
    for row in rows:
        if row["role"] == "self":
            steps.append({"order": 30, "role": "self", "skill": row["skill"],
                          "do": "run selftest, then verify + browser on the artifact"})
    for row in present:
        steps.append({"order": order.get(row["role"], 99), "role": row["role"], "skill": row["skill"],
                      "do": row["use"]})
    steps.sort(key=lambda s: (s["order"], s["role"]))

    absent = [role for role in roles if role not in {r["role"] for r in rows} and role != "motion"]
    notes = []
    if "a11y" in absent:
        notes.append("no a11y peer: R16/R17 are the only accessibility signal, say so in the report")
    if "review" in absent:
        notes.append("no review peer: read the diff yourself before claiming done")
    if "vcs" in absent:
        notes.append("no vcs peer: hand the commit commands to the user, never claim a commit")
    if mode == "solo":
        notes.append("solo mode: peers inform the order, this skill still decides")
    else:
        notes.append("linked mode: the peers named below own their verdicts")
    unknown = [r["skill"] for r in rows if r["role"] == "unknown"]
    if unknown:
        notes.append("unclassified, read before citing: %s" % ", ".join(unknown))
    return {"mode": mode, "steps": steps, "absent_roles": absent, "notes": notes}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skills-dir", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--handoff", action="store_true")
    parser.add_argument("--missing", action="store_true")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--linked", action="store_true")
    parser.add_argument("--solo", action="store_true")
    args = parser.parse_args()

    if not os.path.isdir(args.skills_dir):
        print("no such skills directory: %s" % args.skills_dir, file=sys.stderr)
        return 2

    cfg = load_roles()
    mode = mode_from(args)
    rows = scan(args.skills_dir, cfg)

    if args.json and not args.plan:
        print(json.dumps({"mode": mode, "self": cfg.get("self"), "skills": rows}, ensure_ascii=False, indent=2))
        return 0
    if args.handoff:
        print(handoff(rows, mode))
        return 0
    if args.plan:
        route = plan(rows, mode, cfg)
        if args.json:
            print(json.dumps(route, ensure_ascii=False, indent=2))
            return 0
        print("PLAN  mode=%s  %d step(s)" % (route["mode"], len(route["steps"])))
        for i, step in enumerate(route["steps"], 1):
            print("%2d. %-13s %-16s %s" % (i, step["role"], step["skill"], step["do"]))
        for note in route["notes"]:
            print("! %s" % note)
        return 0
    if args.missing:
        have = {r["role"] for r in rows}
        gaps = [role for role in cfg.get("roles", {}) if role not in have and role != "motion"]
        print("present: %s" % ", ".join(sorted(have)))
        print("missing: %s" % (", ".join(gaps) if gaps else "none"))
        return 0

    print("mode %s   %d skill(s) under %s" % (mode, len(rows), args.skills_dir))
    print("role inference is inferred, not measured: read a peer before depending on it")
    print("%-16s %-13s %-11s %-6s %s" % ("skill", "role", "confidence", "script", "use"))
    for row in rows:
        print("%-16s %-13s %-11s %-6s %s" % (row["skill"], row["role"], row["confidence"],
                                            "yes" if row["scripts"] else "-", row["use"]))
    unknown = by_role(rows, "unknown")
    if unknown:
        print("\nunclassified: %s  (no keyword matched; read them before citing them)" % ", ".join(unknown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
