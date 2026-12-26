---
name: web-motion
description: >-
  The hands of web motion: turn "it would be nice if it moved" into a runnable timeline.
  Contains 24 copyable moves, timing grammar (easing / springs / stagger / breathing),
  video camera moves converted to the web, and an acceptance method that works without a browser.
  Load when: **building or redesigning any UI** (a page with no motion is half done); wants
  motion but does not know where to start; the result looks stiff like a slideshow; an
  AI-generated page "has taste but does not move"; entrance / transition / scroll-linked /
  drag inertia / number roll / chart draw; "add some motion", "make it feel alive",
  "the transition is too harsh". No art direction, no detail audit (that is ui-polish).
  Trigger: write motion, animate a page, entrance or transition, scroll-linked animation,
  stagger, spring, drag inertia, count-up, chart draw, "make it feel alive", "feels like PPT".
compatibility: Plain-text rules + python3 scripts (static audit, spring curve generator).
  No browser, no network.
---

# Web Motion

`frontend-design` decides **what it looks like**; `ui-polish` checks **what feels wrong**.
This skill owns the layer between: **how it moves, and whether the rhythm is right.**

The test in one line: **motion is typography on a timeline.** A layout misalignment is visible;
a timing misalignment only shows up when you ask "where did it come from, where does it go,
on what grounds does it stop".

## 1. Can video techniques go to the web?

Yes, with conversion. Video is **pre-rendered per-frame pixels**; the web is **composited every
frame live**. The same intent lands differently:

| Video technique | Web equivalent | Conversion cost |
| --- | --- | --- |
| camera push in / out | `transform: scale()` or change viewport scroll | lossless, preferred |
| pan / dolly | `translate` or `scroll-linked` displacement | lossless |
| motion blur | directional `filter: blur()` or a WebGL shader | CSS blur is omnidirectional; fast moves turn into mush. WHAM-level needs canvas |
| sub-frame stacking (40 layers per frame) | almost never | 40 extra composite layers per frame; mobile drops frames |
| cuts / jump cuts | route change, `view-transition` | the web assumes one document; a hard cut loses state |
| one-take | a scroll-driven continuous sequence | the most rewarding, and the easiest to turn into a crowd of competing shots |
| overshoot / spring back | spring easing / `linear()` | lossless |
| beat sync | a fixed ms timeline | the web has no BPM; write the beats down |
| grain / film noise | `feTurbulence` or a tiled PNG | a permanent filter is expensive — turn it off when still |

**Conclusion**: the language of composition and camera moves is 100% transferable; per-frame
compositing (motion blur, sub-frames, grading) needs a performance-acceptable substitute.
People who say "HTML cannot do this" usually mean the latter.

## 2. The protocol: four steps, none skipped

### 1 · Find a reference first

Do not "add some motion" out of thin air. Find the thing that looks right (a site, a clip, an
existing component) and decompose it into a **move list**: what moves, how far, how long,
which curve, when it stops.

If you cannot decompose it, you have not understood it yet — do not write code.

### 2 · Write a beat sheet, not a feeling

Put milliseconds on a timeline, including holds:

```
0    - 120   card A rises 12px, opacity 0→1
80   - 200   card B same (80ms stagger)
200  - 700   hold (let the title be read)
700  - 1000  chart line draws
1000 - 1600  hold (let the number be read)
```

**Motion without a hold never stops talking.** Once the key information lands, give it still
time — that is the first principle of rhythm.

### 3 · Pick from the move library, do not invent

24 moves in [references/moves.md](references/moves.md), grouped as entrance / text / camera /
interaction / transition / data & ambient. Each comes with runnable code and a parameter range.
**One move may be the hero once per page**; everything else is support.

### 4 · Accept it, not "I think it feels smooth"

See [references/verify.md](references/verify.md). Three layers:

1. **Static**: `python3 scripts/motion_audit.py <path>` for anti-patterns (layout-property
   animation, `transition: all`, missing reduced-motion, duration out of range, endless
   decorative animation).
2. **Time sampling**: check the start / end of every keyframe, the distance, interruptibility —
   with numbers.
3. **Real device**: look at it on a phone, mid-range Android, battery saver on. An emulator
   does not count.

Layers 2 and 3 not done → mark it "unverified".

## 3. Five iron rules

1. **Acceleration creates speed; constant speed does not.** Over the same distance, `ease-in`
   reads faster than `linear`; constant speed reads like a loading bar.
2. **Breathe after it lands.** Leave at least 300–500ms of stillness after any information
   appears, or nobody reads it.
3. **One technique, one hero slot.** The third "fade up from the bottom" on the page is noise.
4. **The endpoint is the real slot.** A flying element must land where the layout would have
   put it — not hover, then jump.
5. **Must be interruptible.** Users do not wait for animations. Any queue,
   `animation-fill-mode: forwards` wait, or `transitionend` chain is a bug in waiting.

## 4. The three motion budgets

| Layer | Who uses it | Allowed complexity | Example |
| --- | --- | --- | --- |
| feedback | every click / hover | 100–150ms, one property | press `scale(.97)`, focus ring fade |
| structure | entering a page / switching views | 200–400ms, 2–3 elements | list stagger, panel expand, tab switch |
| performance | once per first screen | 600ms–2s, choreography allowed | wordmark assembly, chart draw, one continuous camera |

**95% of the motion on a page belongs to the first two layers.** One performance piece per
screen, at most — more than one and they fight.

## 5. Delivery format

```
motion list
| element | move (name from the library) | start-end ms | curve | note |
| --- | --- | --- | --- | --- |

not done: ...
unverified: ... (real device / reduced motion / low-end phone)
```

Leave a comment next to each motion in the code saying where it sits in the beat sheet —
otherwise nobody dares to change it later.

## 6. Boundaries

- No palette or layout (`frontend-design`), no per-pixel radius and shadow work (`ui-polish`).
- Do not reach for an animation library to "solve it": CSS + WAAPI do 90%; consider one only
  for gesture inertia.
- No permanent filters, no sub-frame stacking, never let motion block readability.
- When the user has "reduce motion" on, degrade to opacity or drop it — do not play it anyway.

## Sources

The timing grammar and move library are original to this skill, informed by two lines of
thinking: *video-shotcraft* (github.com/Vincentwei1021/video-shotcraft, Apache-2.0) for shot
recipes and rhythm, and *onetake* (github.com/feitangyuan/onetake, PolyForm Noncommercial) for
the continuous-shot principle. Only the method is used; no text or code is copied.

- How to write motion belongs here, the gate belongs to `motion-quality`; duration values
  follow `ui-polish`. Conflicts: `skill-router/references/precedence.md`.
