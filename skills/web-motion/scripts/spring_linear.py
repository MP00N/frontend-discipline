#!/usr/bin/env python3
"""Turn spring parameters into a CSS linear() easing.

    python3 spring_linear.py [stiffness] [damping] [mass] [duration_ms] [steps]

Defaults: 320 26 1 350 24

Prints the damping ratio, a suggested duration, and a paste-ready
`linear(...)` plus a transition snippet.
"""

import math
import sys

PRESETS = {
    "ui":   (400, 40, 1),
    "pop":  (320, 26, 1),
    "drag": (260, 22, 1),
    "wild": (200, 14, 1),
}


def progress(t, k, c, m):
    """Normalised 0..1 progress of a critically-underdamped spring released at rest."""
    omega = math.sqrt(k / m)
    zeta = c / (2 * math.sqrt(k * m))
    if zeta < 1:
        wd = omega * math.sqrt(1 - zeta * zeta)
        x = math.exp(-zeta * omega * t) * (math.cos(wd * t) + (zeta * omega / wd) * math.sin(wd * t))
    elif abs(zeta - 1) < 1e-9:
        x = math.exp(-omega * t) * (1 + omega * t)
    else:
        s = math.sqrt(zeta * zeta - 1)
        r1, r2 = -omega * (zeta - s), -omega * (zeta + s)
        x = (r2 * math.exp(r1 * t) - r1 * math.exp(r2 * t)) / (r2 - r1)
    return 1.0 - x


def settle_time(k, c, m, tol=0.002):
    omega = math.sqrt(k / m)
    zeta = c / (2 * math.sqrt(k * m))
    if zeta >= 1:
        return 6.0 / omega
    return -math.log(tol) / (zeta * omega)


def main(argv):
    args = argv[1:]
    if not args:
        k, c, m = PRESETS["pop"]
        rest = []
    elif args[0] in PRESETS:
        k, c, m = PRESETS[args[0]]
        rest = args[1:]
    else:
        try:
            nums = [float(a) for a in args[:3]]
        except ValueError:
            print("spring_linear: numbers expected, got %r" % " ".join(args[:3]), file=sys.stderr)
            return 2
        nums += [1.0] * (3 - len(nums))
        k, c, m = nums
        rest = args[3:]

    if k <= 0 or c < 0 or m <= 0:
        print("spring_linear: need stiffness > 0, damping >= 0, mass > 0 (got %g %g %g)"
              % (k, c, m), file=sys.stderr)
        return 2

    try:
        steps = int(rest[1]) if len(rest) > 1 else 24
        dur_ms = float(rest[0]) if rest else None
    except ValueError:
        print("spring_linear: duration/steps must be numbers, got %r" % " ".join(rest), file=sys.stderr)
        return 2
    if steps < 1 or steps > 1000:
        print("spring_linear: steps must be 1..1000 (got %d)" % steps, file=sys.stderr)
        return 2
    if dur_ms is not None and dur_ms <= 0:
        print("spring_linear: duration must be > 0 ms (got %g)" % dur_ms, file=sys.stderr)
        return 2
    dur_s = dur_ms / 1000 if dur_ms is not None else settle_time(k, c, m)

    zeta = c / (2 * math.sqrt(k * m))
    if zeta >= 1:
        kind = "no bounce (critical/over-damped) - good for large panels"
    elif zeta >= 0.7:
        kind = "slight overshoot - the feel most good UIs have"
    elif zeta >= 0.6:
        kind = "obvious rebound - drag and small elements"
    else:
        kind = "very bouncy, use with care - looks cheap on large areas"

    pts = []
    for i in range(steps + 1):
        p = progress(dur_s * i / steps, k, c, m)
        pts.append(round(p, 4))

    peak = max(pts)
    print("stiffness=%g  damping=%g  mass=%g" % (k, c, m))
    print("damping ratio zeta = %.3f  -> %s" % (zeta, kind))
    print("settle time ~ %.0f ms   using %.0f ms, %d stops" % (settle_time(k, c, m) * 1000, dur_s * 1000, steps))
    print("overshoot ~ %.1f%%" % ((peak - 1) * 100 if peak > 1 else 0.0))
    print()
    print("linear(%s)" % ", ".join("%g" % p for p in pts))
    print()
    print("transition: transform %.0fms linear(...);" % (dur_s * 1000))
    print("# or: animation-timing-function: linear(...);")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
