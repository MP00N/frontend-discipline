#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dual-draft score calculator.

Applies a weighted rubric to per-dimension scores for draft A and draft B,
and reports the winner - or a tie when the margin falls inside the tie band.

The judge supplies scores. This script does the arithmetic, so the judge cannot
quietly rationalise a total toward a preferred draft.

Usage:
    python3 score.py --rubric code --scores '{"correctness":[5,4],"edges":[4,5]}'
    echo '{"correctness":[5,4]}' | python3 score.py --rubric code
    python3 score.py --list-rubrics
    python3 score.py --rubric code --scores '{...}' --json

Exit code: 0 = complete judgement; 1 = missing dimensions or bad input.
"""
import argparse
import json
import sys

TIE_BAND = 5.0  # percent of the normalised 0-100 scale
MAX_PER_DIM = 5

RUBRICS = {
    "code": [
        ("correctness", 3, "does it do exactly what the spec asked"),
        ("constraints", 3, "honours every stated constraint"),
        ("edges", 2, "empty / null / boundary / malformed input"),
        ("security", 2, "injection, traversal, secrets, unsafe deserialisation"),
        ("simplicity", 2, "least machinery that solves the problem"),
        ("readability", 2, "names, structure, comment quality"),
        ("delivery", 2, "runs as-is; deps and run steps included"),
    ],
    "prose": [
        ("requirement", 3, "answers the actual ask"),
        ("constraints", 3, "length, tone, format, banned items"),
        ("structure", 2, "order and hierarchy serve the reader"),
        ("specificity", 2, "concrete over abstract"),
        ("accuracy", 2, "no invented facts"),
        ("voice", 2, "register matches the brief"),
        ("delivery", 2, "usable as-is"),
    ],
}


def compute(rubric_name, scores):
    rubric = RUBRICS[rubric_name]
    total_weight = sum(w for _, w, _ in rubric)
    max_raw = total_weight * MAX_PER_DIM

    missing = [name for name, _, _ in rubric if name not in scores]
    unknown = [k for k in scores if k not in {n for n, _, _ in rubric}]

    rows = []
    a_raw = b_raw = 0
    for name, weight, _ in rubric:
        pair = scores.get(name)
        if pair is None:
            rows.append({"dim": name, "weight": weight, "a": None, "b": None,
                         "a_w": None, "b_w": None})
            continue
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                or not all(isinstance(x, (int, float)) for x in pair)):
            raise SystemExit("bad score for %s: expected [a, b], got %r" % (name, pair))
        a, b = pair
        for label, val in (("A", a), ("B", b)):
            if not 0 <= val <= MAX_PER_DIM:
                raise SystemExit("%s score for %s is out of range 0-%d: %r"
                                 % (label, name, MAX_PER_DIM, val))
        a_w, b_w = a * weight, b * weight
        a_raw += a_w
        b_raw += b_w
        rows.append({"dim": name, "weight": weight, "a": a, "b": b,
                     "a_w": a_w, "b_w": b_w})

    complete = not missing
    a_pct = (a_raw / max_raw * 100) if complete else None
    b_pct = (b_raw / max_raw * 100) if complete else None

    verdict, margin = None, None
    if complete:
        margin = abs(a_pct - b_pct)
        if margin < TIE_BAND:
            verdict = "TIE - merge both"
        elif a_pct > b_pct:
            verdict = "A wins by %.1f" % margin
        else:
            verdict = "B wins by %.1f" % margin

    return {
        "rubric": rubric_name,
        "rows": rows,
        "total_weight": total_weight,
        "max_raw": max_raw,
        "a_raw": a_raw, "b_raw": b_raw,
        "a_pct": a_pct, "b_pct": b_pct,
        "margin": margin,
        "verdict": verdict,
        "missing": missing,
        "unknown": unknown,
        "tie_band": TIE_BAND,
        "complete": complete,
    }


def render(res):
    out = []
    out.append("rubric: %s   (weight %d, max raw %d, scale 0-%d)"
               % (res["rubric"], res["total_weight"], res["max_raw"], MAX_PER_DIM))
    out.append("")
    out.append("%-14s %6s %5s %5s %7s %7s" % ("dimension", "weight", "A", "B", "A*w", "B*w"))
    out.append("-" * 50)
    for r in res["rows"]:
        if r["a"] is None:
            out.append("%-14s %6d %5s %5s %7s %7s"
                       % (r["dim"], r["weight"], "-", "-", "-", "-"))
        else:
            out.append("%-14s %6d %5d %5d %7d %7d"
                       % (r["dim"], r["weight"], r["a"], r["b"], r["a_w"], r["b_w"]))
    out.append("-" * 50)
    out.append("%-14s %6d %5s %5s %7d %7d"
               % ("weighted", res["total_weight"], "", "", res["a_raw"], res["b_raw"]))

    if res["unknown"]:
        out.append("")
        out.append("warning: unknown dimension(s) ignored: %s" % ", ".join(res["unknown"]))

    if not res["complete"]:
        out.append("")
        out.append("INCOMPLETE - missing dimension(s): %s" % ", ".join(res["missing"]))
        out.append("score every dimension before deciding a winner.")
        return "\n".join(out), 1

    out.append("")
    out.append("%-14s %6s %5s %5s" % ("", "", "%.1f" % res["a_pct"], "%.1f" % res["b_pct"]))
    out.append("normalised to 0-100")
    out.append("")
    out.append("verdict: %s" % res["verdict"])
    if res["verdict"].startswith("TIE"):
        out.append("(margin %.1f < tie band %.1f - do not break it by feel)"
                   % (res["margin"], res["tie_band"]))
    out.append("")
    out.append("reminder: the deliverable is the MERGE, not the winner.")
    return "\n".join(out), 0


def main():
    ap = argparse.ArgumentParser(description="dual-draft score calculator")
    ap.add_argument("--rubric", default="code", choices=sorted(RUBRICS.keys()))
    ap.add_argument("--scores", default=None,
                    help='JSON, e.g. {"correctness":[5,4],"edges":[4,5]}')
    ap.add_argument("--list-rubrics", action="store_true",
                    help="print available rubrics and weights")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    if args.list_rubrics:
        for name, dims in sorted(RUBRICS.items()):
            print("%s  (total weight %d)" % (name, sum(w for _, w, _ in dims)))
            for dim, weight, desc in dims:
                print("  %-14s %2d   %s" % (dim, weight, desc))
            print()
        return 0

    if args.scores is not None:
        raw = args.scores
    else:
        raw = sys.stdin.read()

    try:
        scores = json.loads(raw)
    except json.JSONDecodeError as exc:
        print("could not parse scores JSON: %s" % exc, file=sys.stderr)
        return 1

    if not isinstance(scores, dict):
        print("scores must be a JSON object mapping dimension -> [a, b]", file=sys.stderr)
        return 1

    res = compute(args.rubric, scores)

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["complete"] else 1

    text, code = render(res)
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
