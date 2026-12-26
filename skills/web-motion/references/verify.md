# Acceptance

Motion is the easiest thing to fool with "I think it feels smooth". Three layers of
acceptance — do what you can, and mark what you could not.

## Layer 1 · Static (always possible)

```
python3 scripts/motion_audit.py src/
```

It looks for **structural** problems, not taste:

- `transition: all`
- animating layout properties (`top` / `left` / `width` / `height` / `margin`)
- missing `prefers-reduced-motion`
- UI feedback longer than 300ms
- `animation ... infinite` with no pause affordance
- `setTimeout` / `transitionend` chaining
- a permanent `will-change`
- large-radius `blur()` inside an animation

ERROR must be fixed; WARN is judged case by case and the reason for keeping it goes in the report.

## Layer 2 · Time sampling (no eyes needed)

Write down every number from the beat sheet and compare it with the code:

| Check | Method |
| --- | --- |
| total duration | single duration + stagger × (n-1); compare with the design |
| start / end | `console.log(performance.now())` at `transitionend`; is it in the expected window |
| interruptible | trigger again mid-animation; does it take over from the current value (no flash back to start) |
| distance | read the `transform` matrix via `getComputedStyle`; does the travel match |
| hierarchy | are hero / secondary / background durations actually different |
| breathing | is there a ≥300ms hold inside the performance segment |

A number that does not match is a defect — no need to look. **This layer catches half the problems.**

## Layer 3 · Real device (when available)

- Look at it on a phone, especially iOS Safari and mid-range Android.
- DevTools → Animations at 10% speed, walk every state: default / hover / focus / active /
  loading / empty / error.
- Record 3s in the Performance panel: dropped frames? purple Layout bars?
- Turn on the OS "reduce motion" setting; is it still usable and does nothing teleport?
- Run once in battery saver (throttling amplifies dropped frames).

## How to write the report

```
motion list: 6 moves (3 feedback / 2 structure / 1 performance)
static audit: 0 ERROR, 2 WARN (line 41 blur 8px inside animation, reduced to 4px; line 88 infinite, pause added)
time sampling: stagger 40ms x 6 = 200ms, total 420ms, expected 400-450, pass
real device: unverified (no device)
```

## The five "feels like a slideshow" diseases

| Symptom | Cause | Cure |
| --- | --- | --- |
| everything fades in together | no stagger, no hierarchy | 40ms stagger, hero stretched to 400ms |
| no room to breathe, straight to the next beat | no hold | 300–500ms of stillness after each beat lands |
| constant speed, looks flat | `linear` or `ease` | switch to `ease-out`, give larger travel more acceleration |
| everything is moving | too much decoration | keep one hero, the rest still |
| click does nothing, then moves later | waiting on data / `transitionend` | optimistic feedback immediately, correct when data arrives |
