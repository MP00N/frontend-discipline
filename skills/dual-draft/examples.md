# Worked Example: one full dual-draft run

## Gate

```
【Gate】in scope · single function, ~30 lines · ~3× cost · axis: Paradigm
```

Small, checkable, single deliverable → in scope.

## Frozen spec

> Write a Python function `parse_duration(s: str) -> int` that converts a duration string
> into total seconds.
>
> Accepted format: one or more `<number><unit>` pairs, units `s` / `m` / `h` / `d`,
> e.g. `1h30m`, `90s`, `2d3h`. Units may repeat and may appear in any order. Whitespace is
> ignored. Empty or malformed input raises `ValueError`. Standard library only. Single
> function, under 30 lines.

Both drafts answer **this text, verbatim**.

## Axis: Paradigm

A = regex · B = hand-written scanner.

---

## Draft A

```python
import re

_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400}
_PART = re.compile(r"(\d+)([smhd])")

def parse_duration(s: str) -> int:
    """Convert a duration string like '1h30m' into total seconds."""
    text = re.sub(r"\s+", "", s or "")
    if not text:
        raise ValueError("empty duration")
    parts = _PART.findall(text)
    if "".join(f"{n}{u}" for n, u in parts) != text:
        raise ValueError(f"malformed duration: {s!r}")
    return sum(int(n) * _UNIT_SECONDS[u] for n, u in parts)
```

## Draft B

```python
_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400}

def parse_duration(s: str) -> int:
    """Convert a duration string like '1h30m' into total seconds."""
    text = (s or "").replace(" ", "")
    if not text:
        raise ValueError("empty duration")

    total = 0
    digits = ""
    for ch in text:
        if ch.isdigit():
            digits += ch
            continue
        if ch not in _UNIT_SECONDS:
            raise ValueError(f"unknown unit {ch!r} in {s!r}")
        if not digits:
            raise ValueError(f"unit {ch!r} has no number in {s!r}")
        total += int(digits) * _UNIT_SECONDS[ch]
        digits = ""
    if digits:
        raise ValueError(f"trailing number {digits!r} has no unit in {s!r}")
    return total
```

---

## Judge — scored separately, A fully then B fully

```
correctness  A=5  B=5
  A: correct on every case in the spec — "sum(int(n) * _UNIT_SECONDS[u] for n, u in parts)"
  B: equally correct — "total += int(digits) * _UNIT_SECONDS[ch]"
constraints  A=5  B=5
  A: stdlib only, single function, 12 lines
  B: stdlib only, single function, 22 lines
edges        A=4  B=5
  A: catches malformed input but reports only "malformed duration" — no location
  B: three distinct failure classes, each with a specific message —
     "unknown unit {ch!r}", "unit {ch!r} has no number", "trailing number {digits!r}"
security     A=5  B=5
  A: no injection surface; regex is anchored by construction
  B: no injection surface
simplicity   A=5  B=3
  A: 12 lines, one compiled pattern, one pass
  B: 22 lines, manual accumulation, more state to reason about
readability  A=4  B=5
  A: the "".join(...) != text validity check is clever but needs a second read
  B: explicit loop; every branch is obvious without decoding
delivery     A=4  B=4
  A: no run steps or test cases shown
  B: same
```

Note that A scores first and completely, then B — the scores are never compared side by side
during scoring. The comparison happens only in the arithmetic.

---

## Score

```
$ python3 /skills/dual-draft/scripts/score.py --rubric code \
    --scores '{"correctness":[5,5],"constraints":[5,5],"edges":[4,5],"security":[5,5],"simplicity":[5,3],"readability":[4,5],"delivery":[4,4]}'

rubric: code   (weight 16, max raw 80, scale 0-5)

dimension      weight     A     B     A*w     B*w
--------------------------------------------------
correctness         3     5     5      15      15
constraints         3     5     5      15      15
edges               2     4     5       8      10
security            2     5     5      10      10
simplicity          2     5     3      10       6
readability         2     4     5       8      10
delivery            2     4     4       8       8
--------------------------------------------------
weighted           16                 74      74

                                  92.5    92.5
normalised to 0-100

verdict: TIE - merge both
(margin 0.0 < tie band 5.0 - do not break it by feel)

reminder: the deliverable is the MERGE, not the winner.
```

**This is the interesting outcome, and the one a holistic judge would have faked.** A is
leaner; B is more diagnostic. Neither dominates. Picking one by feel would have thrown away
the other's advantage.

---

## Output

```
【Winner】TIE — 74 / 74. A wins on economy, B wins on diagnosis. Merging both.
【Graft from A】the compiled regex core — 12 lines instead of 22, one pass, no accumulator
【Graft from B】per-failure-class error messages that say what broke and where
【Both missed】neither handles fractional values ("1.5h") or uppercase units ("1H").
  The spec didn't ask for either, but real input will contain both.
```

## Final — the merged deliverable

```python
import re

_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400}
_PART = re.compile(r"(\d+)([smhd])")

def parse_duration(s: str) -> int:
    """Convert a duration string like '1h30m' into total seconds.

    Units s/m/h/d may repeat and may appear in any order. Whitespace is ignored.
    Raises ValueError on empty or malformed input, naming the offending position.
    """
    text = re.sub(r"\s+", "", s or "")
    if not text:
        raise ValueError("empty duration")

    parts = _PART.findall(text)
    consumed = "".join(f"{count}{unit}" for count, unit in parts)

    for i, (got, want) in enumerate(zip(consumed, text)):
        if got != want:
            raise ValueError(f"malformed duration {s!r}: unexpected {want!r} at position {i}")
    if len(consumed) != len(text):
        raise ValueError(f"malformed duration {s!r}: trailing {text[len(consumed):]!r}")

    return sum(int(count) * _UNIT_SECONDS[unit] for count, unit in parts)
```

A's 12-line core, B's diagnostic messages. That is what the PK was for.

PERSISTENCE TEST LINE
