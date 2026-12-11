# Chaining and Conflict Resolution

## Why order matters

Skills are not independent filters you can stack. Some produce input for others, some
constrain the same decision, and some are useless if loaded at the wrong moment.

Loading `code-guardian` before writing code does nothing — there is nothing to review yet.
Loading `coding-standard` after writing does nothing — the requirement was already
misread.

---

## The canonical chains

### Vague coding request
```
coding-standard  →  (write the code)  →  code-guardian
```
`coding-standard` resolves the referents and freezes the spec. Only then is there something
concrete to build. `code-guardian` reviews the result.

### Prompt with typos or garbled phrasing
```
prompt-enhancer  →  (whatever the corrected prompt asks)
```
Correct the prompt first, then act on what it actually said. Acting on a misread prompt and
then correcting it produces work that has to be thrown away.

### Small, high-stakes deliverable
```
coding-standard  →  dual-draft
```
`coding-standard` freezes the spec — which `dual-draft` requires as its input. `dual-draft`
without a frozen spec compares two different questions.

### Building a page or UI
```
coding-standard  →  (build)  →  code-guardian
```

### Front-end motion work (implementation, acceptance, or "it feels wrong")
```
coding-standard  →  motion-quality  →  ui-a11y-rules  →  ui-polish  →  code-guardian
```
`motion-quality` owns the motion implementation and its executable gate. `ui-polish` owns
radii, shadows, press states and hit areas - **not** the motion maths. When a request hits both,
load `motion-quality` first; loading `ui-polish` alone leaves the gate unrun and the gesture
math unchecked. For a one-line change or an audit of existing code, start at `motion-quality`
and skip the upstream links.
`code-guardian` carries the design system (type scale, 8pt grid, no-emoji rule), so it
belongs after the build, not before.

### About to touch `/skills`
```
skill-guard  →  (everything else)
```
`skill-guard` gates the modification itself. It comes first because it may stop the work
entirely.

---

## Conflict resolution

### The user named a skill
**The user wins.** Load exactly that one. The router's job is to cover the cases the user
didn't spell out, not to override them.

### Two skills both match and neither produces input for the other
Load the more specific one. If genuinely ambiguous, load the one whose condition is
narrower — a narrow match is more likely to be the real intent.

### A skill says not to use it here
Follow the skill. `dual-draft`'s gate exists to stop it from taxing every request;
`prompt-enhancer`'s short-circuit list exists to stop it from "enhancing" a vent.

### A skill's instruction conflicts with another's
The one loaded later does not automatically win. Resolve by scope:

| Conflict | Resolution |
| --- | --- |
| Both constrain the same decision | The more specific skill wins |
| One is about process, one about output | Both apply — process first |
| One says load, the other says don't | The gate wins. Gates exist to be obeyed. |

### The user's instruction conflicts with a skill
**The user wins**, always. Skills are defaults. Say what you're skipping and why, once.

---

## Anti-patterns

| Anti-pattern | Why it fails |
| --- | --- |
| Loading everything that might apply | Noise; the disciplines contradict at the edges |
| Loading after starting to answer | The skill arrives too late to change anything |
| Announcing the router's decision | The user doesn't need the plumbing |
| Skipping the gate because the task "looks small" | The gate is the point |
| Loading `skill-router` again | You are already inside it |
| Refreshing the index silently | The user should know the map changed |

---

## What a correct chain looks like

**Request:** `帮我做个用户管理模块，支持数据同步`

```
1. use_skill(name="coding-standard")
   → "用户管理模块" and "数据同步" are empty words. Two unknowns.
   → Ask one question about the sync direction.

2. (user answers) → freeze the spec → write the code

3. use_skill(name="code-guardian")
   → seven-dimension review, quickcheck, ledger update
```

**Request:** `这俩写法哪个好` + two code snippets

```
1. use_skill(name="dual-draft")
   → its gate says: in scope (small, single file) ✓
   → but dual-draft needs a frozen spec, and the user already provided two drafts
   → so: judge the two given drafts, skip the generation phase
```

Note that step 1 requires *reading* `dual-draft` to know it can skip its own generation
phase. That's why the rule is "load, read, then decide" — not "load everything upfront".
