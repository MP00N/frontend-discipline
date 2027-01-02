#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
skill-router index generator.

Scans the skills root for */SKILL.md, extracts each skill's name and description, and
regenerates the index block inside this skill's SKILL.md.

The index cannot invent a skill and cannot miss one - it is derived from what is actually
on disk. What it cannot derive is the one-line "load when" summary, which is hand-written
in WHEN below. A skill with no WHEN entry is reported as UNMAPPED rather than guessed at.

Commands:
    router.py --list       print the index without writing anything
    router.py --check      exit 1 if the index in SKILL.md is stale
    router.py --refresh    rewrite the index block in SKILL.md
"""
import argparse
import hashlib
import os
import re
import sys

DEFAULT_SKILLS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SELF = "skill-router"
BEGIN = "<!-- BEGIN INDEX -->"
END = "<!-- END INDEX -->"

# Hand-written one-line trigger for each skill. A skill without an entry is flagged
# UNMAPPED - the generator refuses to invent a trigger condition.
WHEN = {
    "prompt-enhancer": "The user's message is too short / vague / has typos / reads wrong / is bloated",
    "coding-standard": "Before writing code: vague requirement, empty words, touching 2+ files; the start of any multi-file task",
    "code-guardian": "After writing or editing code, building a page or UI — needs a self-check",
    "skill-guard": "Someone is about to edit / delete / audit a skill",
    "skill-router": "(this skill, already in context — do not load again)",
    "frontend-design": "Building a page / UI / front-end visual: needs aesthetic direction, type hierarchy, colour decisions",
    "canvas-design": "Wants a poster, static visual, image or PDF design token set",
    "theme-factory": "Needs a ready colour + type theme for a page / doc / slide deck",
    "git-love": "Committing, writing a commit message, branching, resolving conflicts, rolling back",
    "ui-polish": "**New or redesigned UI** — set the values first (radius / shadow / spacing / timing); or a page works but feels off; details only (no motion implementation)",
    "ui-a11y-rules": "**Every UI goes through this before delivery**; or a pre-ship accessibility audit",
    "web-motion": "**New or redesigned UI** (no motion = half done); entrance / transition / scroll-linked / drag inertia, or a page that moves like a slideshow",
    "better-accessibility": "Review and fix keyboard / focus / ARIA / forms / screen reader / zoom against WCAG 2.2",
    "better-colors": "Build a palette, name semantic tokens, convert colour formats, measure contrast",
    "better-interface": "A ranked review of one screen / flow / whole interface",
    "better-layout": "Grouping, alignment, reading order, responsive structure, room for translated text",
    "better-motion": "Decide what should animate, with exact duration / easing / scale / distance values",
    "better-typography": "Type scale, spacing, font features, wrapping, truncation, punctuation",
    "better-ui": "Exact values for radius, optical alignment, shadows, icon states",
    "better-writing": "Interface copy: labels, errors, empty states, confirmations",
    "scroll-world": "Scroll-driven (fly-through) landing page; needs Higgsfield for imagery",
    "diagram-design": "Architecture / flow / sequence / ER / Gantt / Sankey — 54 diagram types",
    "github-readme": "Writing or rewriting a GitHub README, adding badges / diagrams / languages, or auditing an existing README",
    "workflow": "Any task that changes code / docs / ships a product — run this table first, then load the stage's skill",
    "human-copy": "Text that reads like AI wrote it — full of echo-replies and clichés; or writing human-sounding copy",
    "motion-quality": "Writing or editing front-end motion, motion acceptance, drag / snap feel, CSS-JS quality review, static asset delivery",
    "animate": "Build an animation from scratch: whether to animate, which curve and duration, how it is interrupted",
    "animate-expo": "Animations in React Native / Expo (same decision order, Expo edition)",
    "animation-performance": "Animation janks / drops frames / stutters — find the cause and stay in the frame budget",
    "animation-vocabulary": "\"What is this effect called?\" — turn a vague description into the standard term",
    "anti-ui-slop": "Stop templated AI UI: set a design contract, cover required states, run a finish gate",
    "apple-design": "Build or review gesture-driven UI: springs, drag / swipe / sheets, interruptible transitions",
    "ask-emil": "Not sure which skill in the emil set to use (emil set only; does not replace skill-router)",
    "ask-sonner": "Sonner React toasts: wiring, promise / loading toasts, styling and placement",
    "break-ui": "Stress a UI with worst-case data: long names, unbreakable emails, missing fields, zero items, non-Latin, emoji",
    "choreograph": "Several elements moving together: what moves, in what order, how much overlap, what stays still",
    "design-taste-frontend": "Company site / landing page that needs a complete art direction and copy system",
    "emil-design-eng": "Interaction and polish of a UI component: press / hover, popovers, the invisible details",
    "find-animation-opportunities": "Find what should animate but does not (suggestions only, no code changes)",
    "fix-layout-shift": "Content jumps, font flash, missing image dimensions, width shifts when numbers change",
    "gestures": "Drag / swipe / sheet interactions: 1:1 tracking, interruptible",
    "image-to-ui": "Rebuild a screenshot / mockup 1:1, render and compare, then fix the differences",
    "impeccable": "Design / redesign / review / polish a front-end interface: landing pages, dashboards, forms, empty states",
    "improve-animations": "A prioritized audit and improvement plan for existing motion code (read-only)",
    "learn-taste": "Turn this session's design corrections into rules: DESIGN.md, a project skill or a lint",
    "make-interfaces-feel-better": "It works but feels wrong: radius, shadows, optical alignment, press states",
    "mobile-native": "A web page that should feel native on a phone: sticky hover, tap highlight, 100vh, input zoom",
    "pick-ui-library": "Pick a library for a front-end task: primitives, toasts, drawers, command menus, charts, drag, state",
    "prototype": "Several genuinely different versions side by side, then keep one",
    "remove-animations": "Find motion that should not be there and remove it (keyboard actions, high-frequency UI, decoration)",
    "review-animations": "Review motion code strictly — default to flagging, approval is earned",
    "ui-design": "Use real product screenshots for UI / UX design, layout, design systems and redesigns",
    "ui-radar": "Find real UI references: comparable apps, flows, layouts, components, interaction states",
    "uizze-ui": "UI/UX with Uizze's examples and resources: design systems, fonts, icons, interaction",
    "video-shotcraft": "Product videos: Remotion, real page capture, shot cards, beat sync and sound",
    "modern-web-guidance": "Before writing HTML/CSS/client JS, check modern web best practice (dialogs, container queries, view transitions, scroll animation, forms, performance, accessibility)",
    "hallmark": "A new page or site that must not look AI-generated: a hard floor plus a dealt design direction",
    "ui-ux-pro-max": "Pick a style / palette / font pairing / UX rules / icon / chart type, or look up UI by stack",
    "frontend-slides": "HTML presentations, or converting a PPT to the web",
    "archify": "Turn a requirement / Mermaid / code into architecture, flow, sequence, ERD, class, timeline diagrams",
    "write-swift": "Modern Swift: value types, Swift 6 data-race safety, protocols and generics, Swift Testing",
}


# Overrides used when generating the paste-ready injection prompt. The index row for
# skill-router says "do not load", which is right inside the index but wrong in the
# injection text, where loading it first is the entire point.
PROMPT_WHEN = {
    "skill-router": "Any non-trivial request - load this first; it gives the full index",
}

# Display order for the generated prompt: router first, then the rest.
# One-line "what it does" per authored skill. The inject block prints WHAT + WHEN so a model
# can pick by function, not only guess from a trigger phrase. Hand-written, like WHEN.
WHAT = {
    "skill-router": "the index and routing table: lists every installed skill, what it does and when to load it",
    "workflow": "the five-stage pipeline clarify → plan → build → check → deliver, with exit conditions",
    "prompt-enhancer": "scores and repairs the user's prompt: expands thin ones, fixes typos and garbled phrasing, compresses bloated ones",
    "coding-standard": "turns a vague request into a scope: empty words, referents, ask-vs-assume, honest report format",
    "code-guardian": "seven-dimension self-review + static checks (mutable defaults, bare excepts, secrets…) and a lesson ledger",
    "skill-guard": "hash manifest + tamper evidence for the skills directory; verifies on demand, never reseals drift",
    "ui-polish": "the value table for UI craft: radii, shadows, hit areas, timing, optical alignment, and which UI library to use",
    "ui-a11y-rules": "yes/no accessibility checklist: ARIA, focus, forms, keyboard, contrast, target size, reduced motion",
    "web-motion": "24 motion moves + timing grammar (curves, springs, stagger, holds) + an acceptance method",
    "motion-quality": "motion contract with machine-checkable gates: tokenised base, gesture maths, scanner, gate",
    "human-copy": "Chinese AI-voice blacklist and rewrite rules (echo replies, fake restraint, cliché metaphors) + scanner",
    "git-love": "git discipline: branch/status check, commit message format, conflict, rollback, safer alternatives",
    "github-readme": "fixed README skeleton: badges, language switcher, diagrams, verification, limitations, sync — plus md_check.py",
}

# How to talk to the user. ELI5 = explain it the way you would to a smart child; it is a
# style, not a thing to announce. Never say "I'll explain this simply" or "for a 5-year-old".
PLAIN_TALK = """[LANGUAGE] Default to ELI5: explain it the way you would to a bright child - short
sentences, plain words, the conclusion first, one analogy, then the detail. No jargon without a
one-line gloss.
Read the other person first. If they use precise technical vocabulary, name specifics, or ask
for depth - they are an expert; talk to them as one and drop the simplification. If they are
vague, casual, or asking "what is this", stay plain. When they ask to go deeper, go deeper at once.
This rule is for you, never for the user. Never say "ELI5", "like a 5-year-old", "in simple
terms" or "let me explain simply" - some people read that as being talked down to. Just do it."""

PROMPT_ORDER = [
    "skill-router", "workflow", "prompt-enhancer", "coding-standard",
    "code-guardian", "skill-guard",
]

# Hard floor for any UI work. Printed straight into the inject block so it does not
# depend on the model loading a skill - if it builds UI, these numbers are the floor.
UI_BASELINE = """[UI BASELINE - HARD] Every interface you build must satisfy every line below, whether or not any skill is loaded:
- Spacing: 4/8/12/16/24/32/48/64 only. Radius: 6/8/12/9999 only, one system. No 13px/17px.
- Type scale 12/14/16/20/25/31/39; weights 400/500/600 only; body >=14px; line-height 1.6-1.7
- Colour through semantic tokens (bg/surface/border/text/primary), never raw hex; body contrast >=4.5:1;
  never #000 on #fff (use #18181B on #FAFAFA)
- One filled primary button per screen; primary colour only on primary buttons / links / current selection / errors
- One soft shadow at most (0 4px 12px rgb(0 0 0/.08)); border OR shadow, never both
- Hit area >=44x44 on mobile; numbers use font-variant-numeric: tabular-nums
- Motion: feedback 100-150ms, popover 150-200ms, entrance 200-300ms, exit 70-80% of entrance;
  animate transform/opacity/filter only; entrance ease-out, exit ease-in (never ease);
  always honour prefers-reduced-motion; one hero motion per screen; must be interruptible
- Empty state = one fact + one action, never "No data"
- Forbidden: text-align: justify on CJK body, a full stop at the end of a heading, 3+ font sizes in one paragraph
- Generic components: look up the library before writing your own - toast (Sonner) / command menu (cmdk) /
  OTP input (input-otp) / number roll (NumberFlow) / carousel (Embla) / drag (dnd-kit) / calendar (DayPicker) /
  upload (Dropzone) / table (TanStack Table) / popover (Floating UI)
- Motion kits and design references: before picking a look, ask the user (2-3 candidates, or a
  link they gave you); the list is ui-polish/references/awesome-ui.md - never add one silently
- If the project has a DESIGN.md, read it first and follow its tokens - it outranks the values above
- When done, run ui-a11y-rules and code-guardian yourself. A page that merely runs is not a delivery."""

UI_CHAIN = """[UI CHAIN - MANDATORY] UI tasks load these in order, not capped by the "two skills" rule:
1. Direction: frontend-design (if installed)
2. Before writing: ui-polish (values) + web-motion (motion)
3. After writing: ui-a11y-rules + code-guardian
4. If there is motion: motion-quality gate

All four steps are part of the delivery. Writing after loading only ui-polish means the direction and the
motion were skipped: the page will be ugly and dead, and the task counts as unfinished.

[NO SKIPPING] Unless the user explicitly says "skip / just one step / leave that for now", all four steps
are required. "The user did not ask" is not permission to skip - the default is the full pass, not an option.
Skipping a step requires naming it in the delivery: which step, why, and whether the user asked for the skip.
Silently dropping a step = a failed delivery, not a shortcut."""

# The five-stage pipeline, printed into the inject block. Without this the block only says
# "run the full workflow" and the model never learns the stages exist (it would have to
# load the skill first, which is the thing we are trying to make it do).
WORKFLOW_BLOCK = """[WORKFLOW - HARD] Non-UI tasks run these five stages, in order, before anything else. Load the
stage's skill at that stage; do not skip a stage because the user did not mention it.
  0 clarify  -> coding-standard   goal / constraints / acceptance, each written down
  1 plan     -> (coding-standard) files to change (<=5) + what you will NOT do + how to verify
  2 build    -> write only what the plan says
  3 check    -> code-guardian     flag your own mistakes; every WARN has a reason
  4 deliver  -> git-love          report: what was done / not done / not verified
UI tasks: the UI CHAIN below replaces stages 2-3, the other stages still apply.
Leave the line only when the user explicitly says "skip", or it is a pure question (no file)."""

# Own-first ruling for the inject block (full also ships upstream skills on the same ground)
OWN_FIRST = """[OWN FIRST] When two skills cover the same ground, use the authored one; upstream supplies the numbers only:
ui-polish > better-ui / better-typography; web-motion > better-motion;
motion-quality > upstream animation skills; coding-standard > upstream process skills."""


# ---------------------------------------------------------------- parsing

def parse_frontmatter(text):
    """Minimal YAML frontmatter reader. Handles `key: value` and `key: >-` folded blocks."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}

    keys, cur, buf = {}, None, []
    for line in m.group(1).splitlines():
        if re.match(r"^[A-Za-z_][\w-]*:", line):
            if cur is not None:
                keys[cur] = _clean(buf)
            key, value = line.split(":", 1)
            cur, buf = key.strip(), [value.strip()]
        else:
            buf.append(line.strip())
    if cur is not None:
        keys[cur] = _clean(buf)
    return keys


def _clean(buf):
    parts = [p for p in buf if p]
    if parts and parts[0] in (">-", ">", "|", "|-"):
        parts = parts[1:]
    text = " ".join(parts).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        text = text[1:-1]
    return text


def scan_skills(root):
    skills = []
    if not os.path.isdir(root):
        return skills
    for entry in sorted(os.listdir(root)):
        path = os.path.join(root, entry, "SKILL.md")
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            continue
        fm = parse_frontmatter(text)
        skills.append({
            "dir": entry,
            "name": fm.get("name", entry),
            "description": fm.get("description", ""),
            "path": path,
        })
    return skills


def fingerprint(skills):
    lines = ["%s|%s" % (s["name"], s["description"]) for s in sorted(skills, key=lambda x: x["name"])]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------- rendering

def trigger_for(skill):
    """Hand-written trigger line; vendored upstream with no entry falls back to the first sentence of its description.

    2026-12-19: every shipped skill (13 authored + 40 vendored) now has a WHEN entry, so
    the vendored fallback below is unreachable for the current set. It stays as a safety
    net for a newly added upstream skill - if it ever starts firing, `--audit` reports it
    via audit_when_coverage() instead of silently showing a truncated description.
    """
    when = WHEN.get(skill["name"])
    if when:
        return when
    base = os.path.dirname(skill["path"])
    if os.path.isfile(os.path.join(base, ".vendored")):
        text = " ".join(skill["description"].split())
        return (text[:78] + "…") if len(text) > 78 else text
    return None


def audit_when_coverage(skills):
    """Skills that would fall back to a truncated description because they have no WHEN."""
    return sorted(s["name"] for s in skills
                  if WHEN.get(s["name"]) is None
                  and os.path.isfile(os.path.join(os.path.dirname(s["path"]), ".vendored")))


def render_index(skills, root):
    rows = []
    unmapped = []
    for s in sorted(skills, key=lambda x: x["name"]):
        when = trigger_for(s)
        if when is None:
            unmapped.append(s["name"])
            when = "**UNMAPPED — add a WHEN entry in router.py**"
        rows.append((s["name"], when))

    out = []
    out.append("| Skill | Load when |")
    out.append("| --- | --- |")
    for name, when in rows:
        out.append("| `%s` | %s |" % (name, when))
    out.append("")
    # No timestamp here on purpose. The fingerprint already identifies the content, and a
    # timestamp makes the index compare unequal to itself one minute later - a check that
    # always reports stale is a check that gets ignored.
    out.append("_%d skill(s) · fingerprint %s_"
               % (len(skills), fingerprint(skills)))
    if unmapped:
        out.append("")
        out.append("> **UNMAPPED:** %s — present in `%s` but has no trigger line."
                   % (", ".join("`%s`" % u for u in unmapped), root))
    return "\n".join(out)


def read_block(text):
    if BEGIN not in text or END not in text:
        return None
    start = text.index(BEGIN) + len(BEGIN)
    end = text.index(END)
    return text[start:end].strip()


# ---------------------------------------------------------------- commands

def cmd_list(args, skills):
    print(render_index(skills, args.skills))
    return 0


def cmd_check(args, skills):
    self_md = os.path.join(args.skills, SELF, "SKILL.md")
    if not os.path.isfile(self_md):
        print("could not find %s" % self_md, file=sys.stderr)
        return 2
    with open(self_md, encoding="utf-8") as fh:
        text = fh.read()

    current = read_block(text)
    if current is None:
        print("[STALE] no index block found in %s" % self_md)
        print("        run: router.py --refresh")
        return 1

    expected = render_index(skills, args.skills).strip()
    if current != expected:
        print("[STALE] the index does not match what is on disk under %s" % args.skills)
        print()
        print("--- in SKILL.md ---")
        print(current[:600])
        print()
        print("--- on disk ---")
        print(expected[:600])
        print()
        print("run: router.py --refresh")
        return 1

    print("[CURRENT] %d skill(s), fingerprint %s" % (len(skills), fingerprint(skills)))
    return 0


def cmd_refresh(args, skills):
    self_md = os.path.join(args.skills, SELF, "SKILL.md")
    if not os.path.isfile(self_md):
        print("could not find %s" % self_md, file=sys.stderr)
        return 2
    with open(self_md, encoding="utf-8") as fh:
        text = fh.read()

    if BEGIN not in text or END not in text:
        print("index markers missing from %s" % self_md, file=sys.stderr)
        print("expected both %s and %s" % (BEGIN, END), file=sys.stderr)
        return 2

    body = render_index(skills, args.skills)
    start = text.index(BEGIN) + len(BEGIN)
    end = text.index(END)
    new_text = text[:start] + "\n" + body + "\n" + text[end:]

    if new_text == text:
        print("[UNCHANGED] index already current (%d skill(s))" % len(skills))
        return 0

    try:
        with open(self_md, "w", encoding="utf-8") as fh:
            fh.write(new_text)
        # Read it back. A write that reports success is not evidence the bytes landed -
        # this directory has been rolled back by the host application before.
        with open(self_md, encoding="utf-8") as fh:
            actual = fh.read()
    except OSError as exc:
        print("could not write %s: %s" % (self_md, exc), file=sys.stderr)
        return 2

    if actual != new_text:
        print("the index did not land: wrote %d bytes, read %d"
              % (len(new_text), len(actual)), file=sys.stderr)
        print("something is rewriting this directory", file=sys.stderr)
        return 2

    print("refreshed index in %s  (read back and confirmed)" % self_md)
    print("%d skill(s) · fingerprint %s" % (len(skills), fingerprint(skills)))

    unmapped = [s["name"] for s in skills if trigger_for(s) is None]
    if unmapped:
        print()
        print("[UNMAPPED] %s" % ", ".join(unmapped))
        print("These skills exist but have no trigger line in WHEN (inside router.py).")
        print("Add one, then refresh again. The generator will not invent it.")
    return 0


def cmd_prompt(args, skills):
    """Emit a paste-ready instruction block, generated from what is actually installed."""
    brief = getattr(args, "brief", False)
    router_table = getattr(args, "router_table", False)
    names = [s["name"] for s in skills]
    ordered = [n for n in PROMPT_ORDER if n in names]
    ordered += sorted(n for n in names if n not in PROMPT_ORDER)

    print("[MANDATORY] Load rule: when a request matches any line below, you MUST load that skill "
          "(use your host's skill tool - use_skill / Skill / read the SKILL.md file) before acting - "
          "never write code first and load later. Only when nothing matches may you answer directly. "
          "'I did not feel like loading it' is not an option.")
    print("[ORDER - HARD] FIRST: on any task that changes code / docs / ships a product, load workflow "
          "before any other skill (it holds the five stages). Then: multi-file / code work -> "
          "coding-standard (preflight); motion work or acceptance -> motion-quality")
    print("[RULING] motion implementation belongs to motion-quality, ui-polish only handles detail "
          "feel; when both match, load motion-quality first.")
    print("[RULING] how to write motion -> web-motion (move library / timing grammar); the gate -> "
          "motion-quality (write first, verify after; never use the gate as the way to write). "
          "When both match, web-motion first, then motion-quality.")
    if any(n in names for n in ("better-ui", "better-typography", "better-motion",
                                "animate", "impeccable", "design-taste-frontend")):
        print(OWN_FIRST)
    print("[CAP] Non-UI tasks: at most two skills at once. UI tasks: the chain below must all run, no cap.")
    print()
    print(WORKFLOW_BLOCK)
    print()
    print(UI_BASELINE)
    print()
    print(UI_CHAIN)
    print()
    print("[GLOBAL] Unless the user explicitly says 'skip', run the five stages in [WORKFLOW - HARD] "
          "plus the UI chain above. A skipped step must be named in the delivery; unmentioned = not "
          "done, the delivery does not count.")
    print()
    print(PLAIN_TALK)
    width = max(len(n) for n in ordered) + 2
    by_name = {s["name"]: s for s in skills}
    if router_table:
        # 最短分流表：一行一个技能，触发词截到 ~60 字符。这个才是模型每次都要读的东西。
        print()
        print("[ROUTER TABLE] one line per skill: name -- when to load. First match wins.")
        for n in ordered:
            when = PROMPT_WHEN.get(n) or WHEN.get(n) or trigger_for(by_name[n]) or ""
            when = " ".join(when.split())
            if len(when) > 60:
                when = when[:57].rstrip() + "..."
            print("%s | %s" % (n, when))
        return 0
    for n in ordered:
        when = PROMPT_WHEN.get(n) or WHEN.get(n)
        if not when:
            # Never print an internal TODO into the system prompt: to a model that reads
            # "UNMAPPED - add a WHEN entry" as the trigger, i.e. "when unknown".
            when = trigger_for(by_name[n]) or (
                "read its SKILL.md description and load it when the description matches")
        what = WHAT.get(n) if not brief else None
        if what:
            print("- %s%s" % (n.ljust(width), what))
            print("  %s loaded when: %s" % (" " * (width - 2), when))
            continue
        if brief:
            print("- %s%s" % (n.ljust(width), when))
            continue
        # upstream skills: no hand-written WHAT. The WHEN line already encodes the trigger;
        # the description first sentence is the closest thing to "what it does" - keep it
        # on one line, truncated, without repeating the when-line (they overlap).
        desc = " ".join(by_name[n].get("description", "").split())
        first = desc.split(". ")[0]
        if first and len(first) < len(desc):
            if len(first) > 110:
                first = first[:107].rstrip() + "..."
            print("- %s%s" % (n.ljust(width), first))
            print("  %s loaded when: %s" % (" " * (width - 2), when))
        else:
            print("- %s%s" % (n.ljust(width), when))
    return 0


def managed_names(skills_root=None):
    """Names this pack owns: the .frontend-discipline manifest written by install.sh.

    Returns None when there is no manifest (a hand-assembled tree). In that case
    is_managed() falls back to: listed in WHEN, vendored, or a known built-in.
    """
    root = skills_root or DEFAULT_SKILLS
    man = os.path.join(root, ".frontend-discipline")
    if not os.path.isfile(man):
        return None
    names = set()
    for line in open(man, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("mode=") and not line.startswith("source="):
            names.add(line)
    return names


def is_managed(skill, managed):
    """Is this skill ours to police?

    Authored skills only. Upstream (.vendored) files are not ours to lint - they are
    copied verbatim - and third-party skills the user added (bt-*, their own) are not in
    the manifest and are skipped rather than failed.
    """
    if os.path.isfile(os.path.join(os.path.dirname(skill["path"]), ".vendored")):
        return False
    if managed is not None:
        return skill["dir"] in managed
    return skill["dir"] in WHEN or skill["dir"] in BUILTIN_MAYBE


def audit_frontmatter(skill, text, root=None):
    """Frontmatter conformance: parses, name matches, description present and in range."""
    problems = []
    fm = parse_frontmatter(text)
    if not fm:
        return ["frontmatter missing or unparseable"]

    if fm.get("name") != skill["dir"]:
        problems.append("name %r != directory %r" % (fm.get("name"), skill["dir"]))

    desc = fm.get("description", "")
    if not desc:
        problems.append("description missing")
    elif len(desc) > 1024:
        problems.append("description is %d chars (limit 1024)" % len(desc))
    elif len(desc) < 20:
        problems.append("description is %d chars (too short to route on)" % len(desc))

    # Only authored skills must have a WHEN. Vendored upstream and user-installed
    # skills (not in .frontend-discipline) are out of scope; a missing WHEN is a NOTE.
    if skill["dir"] not in WHEN and is_managed(skill, managed_names(root)):
        problems.append("no WHEN trigger line in router.py")
    return problems


def audit_links(skill, body):
    """Every linked file must exist, every referenced script must exist and be runnable."""
    problems = []
    base = os.path.dirname(skill["path"])
    links = re.findall(r"\]\(([^)]+)\)", body)

    for link in links:
        # Anchors and query strings are not paths; external links are out of scope
        target = link.split("#", 1)[0].split("?", 1)[0]
        if not target or "://" in link or link.startswith("mailto:"):
            continue
        if not os.path.exists(os.path.join(base, target)):
            problems.append("broken link: %s" % link)

    if os.path.isfile(os.path.join(base, ".vendored")):
        return problems  # upstream files are unmodified; their links are not ours to enforce
    for name in sorted(set(re.findall(r"scripts/[\w-]+\.py", body))):
        spath = os.path.join(base, name)
        if not os.path.exists(spath):
            problems.append("missing script: %s" % name)
        elif not os.access(spath, os.X_OK):
            problems.append("script not executable: %s" % name)
    return problems


def audit_reference_depth(skill, body):
    """References must not chain to other references - use_skill only follows SKILL.md."""
    problems = []
    base = os.path.dirname(skill["path"])
    # Vendored skills carry .vendored: their cross-links are untouched, rules apply to authored ones
    if os.path.isfile(os.path.join(base, ".vendored")):
        return problems

    for link in re.findall(r"\]\(([^)]+)\)", body):
        if not link.startswith("references/"):
            continue
        ref = os.path.join(base, link)
        if not os.path.isfile(ref):
            continue
        try:
            with open(ref, encoding="utf-8") as fh:
                ref_text = fh.read()
        except OSError:
            continue
        for nested in re.findall(r"\]\(([^)]+)\)", ref_text):
            if nested.endswith(".md"):
                problems.append("reference chains to another reference: %s -> %s"
                                % (link, nested))
    return problems


def audit_skill(skill, root=None):
    """Format conformance checks for one skill. Returns a list of problems."""
    try:
        with open(skill["path"], encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        return ["cannot read: %s" % exc]

    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    body = text[m.end():] if m else text

    return (audit_frontmatter(skill, text, root)
            + audit_links(skill, body)
            + audit_reference_depth(skill, body))


def audit_coverage(skills, selftest_name="selftest.py", root=None):
    """Every script should appear in the self-test.

    An untested script has no regression protection: the next edit to it is a guess.
    """
    harness_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), selftest_name)
    if not os.path.isfile(harness_path):
        return ["self-test harness not found: %s" % harness_path]

    with open(harness_path, encoding="utf-8") as fh:
        harness = fh.read()

    managed = managed_names(root)
    problems = []
    for s in skills:
        if not is_managed(s, managed):
            continue  # third-party skill: its scripts are not our test suite's business
        script_dir = os.path.join(os.path.dirname(s["path"]), "scripts")
        if not os.path.isdir(script_dir):
            continue
        for name in sorted(os.listdir(script_dir)):
            if not name.endswith(".py") or name == selftest_name:
                continue
            if name not in harness:
                problems.append("not covered by the self-test: %s/%s" % (s["dir"], name))
    return problems


# Built-in Anthropic skills that may be present in the host but are not shipped here.
BUILTIN_MAYBE = {"frontend-design", "canvas-design", "theme-factory"}


def builtin_absent(skills):
    """Built-in keys that are exempt from the dead-key check but are not installed here."""
    present = {s["name"] for s in skills}
    return sorted(k for k in BUILTIN_MAYBE if k not in present)


def vendored_names(skills_root):
    """Skill names that exist in a sibling vendors/ tree (repo layout), by frontmatter name."""
    vendors = os.path.join(os.path.dirname(os.path.abspath(skills_root)), "vendors")
    names = set()
    if not os.path.isdir(vendors):
        return None
    for dirpath, _, files in os.walk(vendors):
        if "SKILL.md" in files:
            try:
                fm = parse_frontmatter(open(os.path.join(dirpath, "SKILL.md"),
                                            encoding="utf-8").read())
            except OSError:
                continue
            names.add(fm.get("name") or os.path.basename(dirpath))
    return names


def audit_prompt_block(skills):
    """The inject block must carry the workflow itself, not just a reference to a skill.

    A model that has not loaded `workflow` cannot know the five stages exist. This checks
    that the generated block names all five, in order, and says workflow comes first.
    """
    import io
    import contextlib
    buf = io.StringIO()
    args = type("A", (), {"brief": False, "router_table": False})()
    with contextlib.redirect_stdout(buf):
        cmd_prompt(args, skills)
    text = buf.getvalue()
    problems = []
    for stage in ("0 clarify", "1 plan", "2 build", "3 check", "4 deliver"):
        if stage not in text:
            problems.append("inject block is missing stage %r" % stage)
    if "[WORKFLOW - HARD]" not in text:
        problems.append("inject block has no [WORKFLOW - HARD] section")
    if "load workflow before any other skill" not in text:
        problems.append("inject block does not say workflow loads first")
    if "UNMAPPED" in text:
        problems.append("inject block leaks an UNMAPPED placeholder into the prompt")
    return problems


def cmd_audit(args, skills):
    print("=== skill audit ===")
    print("root %s · %d skill(s)" % (args.skills, len(skills)))
    print()

    failed = 0
    by_name = {}
    for s in skills:
        by_name.setdefault(s["name"], []).append(s["dir"])
    dupes = {k: v for k, v in by_name.items() if len(v) > 1}
    if dupes:
        failed += 1
        print("[FAIL] duplicate skill names")
        for k, v in sorted(dupes.items()):
            print("   - %s: %s" % (k, ", ".join(v)))
        print()

    managed = managed_names(args.skills)
    for s in sorted(skills, key=lambda x: x["name"]):
        if not is_managed(s, managed):
            print("[SKIP] %-18s third-party skill, not policed by this pack" % s["name"])
            continue
        problems = audit_skill(s, args.skills)
        if problems:
            failed += 1
            print("[FAIL] %s" % s["name"])
            for p in problems:
                print("   - %s" % p)
        else:
            print("[OK]   %-18s description %d chars" % (s["name"], len(s["description"])))

    coverage = audit_coverage(skills, root=args.skills)
    if coverage:
        failed += 1
        print("[FAIL] coverage")
        for p in coverage:
            print("   - %s" % p)

    # A skill hitting the fallback has no WHEN: the routing table lags the disk.
    # Must be empty for the current set - count it as FAIL, not a hint.
    fallback = audit_when_coverage(skills)
    if fallback:
        failed += 1
        print()
        print("[FAIL] no WHEN entry, falling back to truncated description: %s"
              % ", ".join(fallback))

    # Exemptions must be visible: these are host built-ins, not shipped here
    absent = builtin_absent(skills)
    if absent:
        print()
        print("[NOTE] built-in skills not installed here (exempt from dead-key check): %s"
              % ", ".join(absent))

    # Dead-key check needs the repo layout (sibling vendors/); elsewhere it is skipped
    vnames = vendored_names(args.skills)
    if vnames is not None:
        known = {s["name"] for s in skills} | vnames
        dead = sorted(k for k in WHEN if k not in known and k not in BUILTIN_MAYBE)
        if dead:
            print()
            print("[FAIL] WHEN keys with no skill anywhere: %s" % ", ".join(dead))
            failed += 1

    # The inject block must state the workflow itself (see audit_prompt_block).
    pblock = audit_prompt_block(skills)
    if pblock:
        failed += 1
        print()
        print("[FAIL] inject block")
        for p in pblock:
            print("   - %s" % p)

    print()
    if failed:
        print("%d problem(s)" % failed)
        return 1
    print("all %d skill(s) pass format conformance, every script is covered"
          % len(skills))
    return 0


def main():
    ap = argparse.ArgumentParser(description="skill-router index generator")
    ap.add_argument("--skills", default=DEFAULT_SKILLS, help="skills root")
    ap.add_argument("--list", action="store_true", help="print the index")
    ap.add_argument("--check", action="store_true", help="exit 1 if stale")
    ap.add_argument("--refresh", action="store_true", help="rewrite the index block")
    ap.add_argument("--prompt", action="store_true",
                    help="print a paste-ready injection block")
    ap.add_argument("--brief", action="store_true",
                    help="with --prompt: one line per skill (trigger only), skip the what-it-does line")
    ap.add_argument("--router-table", action="store_true",
                    help="with --prompt: emit only the short router table (name + trigger), "
                         "no per-skill what/when blocks")
    ap.add_argument("--audit", action="store_true",
                    help="format conformance check across all skills")
    args = ap.parse_args()

    skills = scan_skills(args.skills)
    if not skills:
        print("no skills found under %s" % args.skills, file=sys.stderr)
        return 2

    chosen = [n for n in ("audit", "prompt", "refresh", "check", "list") if getattr(args, n)]
    if len(chosen) > 1:
        print("pick one command, got: %s" % ", ".join("--" + c for c in chosen), file=sys.stderr)
        return 2
    if args.audit:
        return cmd_audit(args, skills)
    if args.prompt:
        return cmd_prompt(args, skills)
    if args.refresh:
        return cmd_refresh(args, skills)
    if args.check:
        return cmd_check(args, skills)
    return cmd_list(args, skills)


if __name__ == "__main__":
    sys.exit(main())
