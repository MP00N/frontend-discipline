# Motion details

The main file gives the durations and three rules; this adds curves, interruption,
choreography and performance.

## 1. Curves

| Purpose | Curve | Why |
| --- | --- | --- |
| exit (element leaves) | `cubic-bezier(.4, 0, 1, 1)` | starts fast, lands crisp |
| entrance (element arrives) | `cubic-bezier(0, 0, .2, 1)` | starts slow, settles steadily |
| back and forth between two known states | `ease-in-out` or a custom symmetric curve | symmetry is what lets it come back |
| large travel (>200px) or drag inertia | a spring or a multi-stop `linear()` | one cubic-bezier reads stiff |

- Do not default to `ease`. It is soft at both ends — the main source of "cheap" feel.
- Springs are for **physically heavy** things: drag rebound, drawers, modals. A spring on a
  button feels like jelly.
- Match the curve to the distance: the same curve over 8px is invisible, over 400px the
  acceleration becomes audible.

## 2. Interruption

Users do not wait for an animation to finish. Every transition must be interruptible:

- Use a CSS transition, not `animation` + `forwards`. Transitions interrupt naturally; queued
  keyframes do not.
- With JS-driven motion, read the current computed value as the new start point — never replay
  from the declared initial value.
- Closing must not wait for opening to finish. `transitionend` must not be a precondition for
  the next state.
- Drag interactions: on release, take over from the **release position and velocity** — do not
  snap back to the origin and animate from there.

## 3. Choreography

- **One hero per screen.** On entrance, give the main block the motion; other areas get at
  most a 40–80ms stagger. Do not fly everything in one by one.
- A 30–60ms stagger is plenty; 8 cards × 100ms makes the last card wait 0.8s.
- Exit is faster than entrance: 0.7–0.8× the duration. The user is already looking elsewhere.
- State switches (tabs, accordions) animate only the changed region — not the whole page.
- On one screen, two motions within 50ms of each other read as "misaligned": either match them
  or separate them clearly.

## 4. Entrance and exit

- Entrance uses `opacity` + `transform` only (`translateY(4–8px)` or `scale(.96)`); never
  `height` / `top`.
- A popover keeps its layout slot while exiting so neighbours do not jump (`position: fixed`
  or reserved size).
- Never scale from 0 — it looks like the UI broke. Stay between 0.9 and 0.97.
- A little blur (`filter: blur(4px)` → 0) gives a focus-in feel, on one element only, never the
  whole page.
- List add/remove: use FLIP or `view-transition` to keep continuity; do not flash the block.

## 5. Performance

- Hand only `transform` / `opacity` / `filter` to the compositor. `box-shadow`,
  `border-radius`, `background` trigger layout or paint.
- Long lists do not get `transition: all` per row — it drops frames and hides the cause.
- Add `will-change` only **just before** the animation starts and remove it after. A permanent
  `will-change` holds GPU memory.
- `backdrop-filter` is expensive: one or two per screen at most, and not over a large area.
  Test on mobile first.
- If motion drops frames, first check whether the animation reads a layout property
  (`offsetHeight`) — forced synchronous layout is the worst offender.

## 6. Reduced motion

```css
@media (prefers-reduced-motion: reduce) {
  .thing { transition-property: opacity; }
  .thing[data-open="true"] { transform: none; }
}
```

- Keep the opacity change — dropping it makes state switches teleport, which is harder to read.
- Remove translation, scaling, parallax and autoplay.
- Do not use "reduced motion" as an excuse to remove state feedback as well.

## 7. Self-check

- [ ] at 10% speed, every transition is readable for what it expresses
- [ ] rapid repeated clicks: no queue, no skipped frames
- [ ] releasing mid-drag: no rebound to the wrong spot
- [ ] opening a popover: the rest of the page does not jump
- [ ] still usable with the OS "reduce motion" setting on
- [ ] mid-range Android, real device: no dropped frames (emulators do not count)

## Source

Adapted from Emil Kowalski's motion practice (github.com/emilkowalski/skills, MIT) and
Jakub Krehel's *make-interfaces-feel-better* (MIT), rewritten for this workflow.
