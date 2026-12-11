# motion

Purpose: implement pointer-driven motion as a pure function of pointer displacement, interruptible at any frame.
Excludes: no visual styling (see tokens), no delivery or caching (see backend).
Fallback: modules/audit.md
Execution-level: EXECUTED for code and static compliance; DELEGATED for hand-feel (needs a human in a browser)

## Phase model (implement in this order, as separate code paths)

| phase | rule |
| --- | --- |
| follow | transform equals the pointer delta. MUST NOT set any transition during drag. |
| sample | keep only positions from the last `velocity_window_ms` |
| release | velocity = delta / time; clamp to `max_frame_px` per frame |
| project | landing = y + velocity * `project_ms`; pick the nearest stop |
| overshoot | beyond the outer stop, damp by `rubber_band` |
| settle | integrate the spring; any new pointerdown cancels it immediately |

All four constants are read from `references/rules.json` -> `thresholds`. Numbers copy-pasted
into a module or a component are a defect.

## Spring integrator (per frame, dt clamped to 32ms)

```
v += (-k * (y - target) - c * v) * dt
y += v * dt
stop when abs(y - target) < spring_stop_px and abs(v) < spring_stop_velocity
```

With k=220, c=26 this settles in about 320ms with no overshoot. Higher k = faster and stiffer.

## MUST

- Pointer Events only: pointerdown, pointermove, pointerup, pointercancel.
- `setPointerCapture` on the drag handle, inside try/catch (some engines refuse the call).
- Draggable element carries `touch-action: none` (R4).
- Write only `transform` and `opacity`; drive transform from one CSS variable per element.
- `prefers-reduced-motion: reduce` sets the final position immediately: no spring, no projection (R3).
- Keyboard equivalence: ArrowUp/ArrowDown move one stop, Home/End jump to extremes, Escape closes.
- Every rAF loop has an exit condition; cancel on `visibilitychange` when hidden.
- Read layout once at pointerdown. Never call getBoundingClientRect inside a frame.

## MUST NOT

- `transition: all` (R1).
- Animate width, height, top, left, margin, padding, box-shadow (R2).
- Use ease, ease-in, ease-out, linear as the follow curve (R14).
- Interpolate during follow. Interpolation reads as lag, and lag is the defect users feel.

## Two-stage rule

Follow and settle are different code paths. A `transition: transform` on the container turns
follow into a chase that trails the finger. This is the most common defect in hand-written sheets.

## Acceptance split

Static: `analyze.py` reports zero blockers.
Dynamic: a human performs three checks and reports pass or fail - follow lag, release overshoot,
reverse interrupt. Without that, hand-feel stays DELEGATED.
