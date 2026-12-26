---
name: ui-a11y-rules
description: >-
  Front-end hard-rule checklist: semantics and ARIA, focus visibility, form attributes and
  error placement, keyboard operability, contrast, media alternatives, reduced motion, touch
  targets. Each item is a yes/no check; output is a compact table of file:line + rule + fix.
  Load when: **every UI goes through this before delivery** (not optional); a page was just
  written or edited; a pre-ship audit; "check this form"; "are there a11y issues"; making a
  UI basically usable and compliant. No aesthetic judgement.
  Trigger: accessibility audit, a11y review of UI code, focus states, form labels, keyboard
  traps, aria-live, contrast, alt text, reduced motion, tap targets, pre-ship checklist.
compatibility: Plain-text rules, no scripts, no network. grep helps locate, but conclusions
need a human eye.
---

# UI A11y Rules

A **yes/no** checklist. Every item is binary: compliant or not.
Aesthetics, style and brand tone are out of scope — `frontend-design` owns those, `ui-polish`
owns the craft details.

## How to audit

1. Set the scope first: `$ARGUMENTS` is a file, a directory or a diff. Only the changed part,
   unless the user asks for everything.
2. Walk the rules file by file, **record violations only**.
3. Output a table, **sacrificing grammar for density**:

| File:line | Rule | Fix |
| --- | --- | --- |
| `Login.tsx:88` | icon button has no `aria-label` | add `aria-label="Close"` |

4. Close with one line: `audited N files, X violations, Y items already compliant`.
5. Anything you cannot see without a browser or the DOM (contrast, focus order, screen
   reader output) is marked `unverified` — do not guess.

## 1. Semantics and ARIA

- Icon buttons must have `aria-label`.
- Form controls must have a `<label>` or `aria-label`.
- Images must have `alt`; purely decorative ones use `alt=""`.
- Decorative icons get `aria-hidden="true"`, or they get read out.
- Prefer semantic elements (`button` / `a` / `label` / `table`) over ARIA bolted onto a div.
- Actions use `<button>`, navigation uses `<a>` or `<Link>`. **`<div onClick>` is always a violation**.
- Async messages (toast, validation result) need `aria-live="polite"`.
- Heading levels never skip (h1 → h2, not straight to h4).
- A skip link before the content, or at least a landmark for the main region.
- Anchored headings get `scroll-margin-top` so a sticky header does not cover them.

## 2. Focus

- Every interactive element has a visible focus state: `focus-visible:ring-*` or equivalent.
- **`outline: none` with no replacement focus style is always a violation.**
- Use `:focus-visible`, not `:focus`, or a mouse click draws a ring.
- Composite controls use `:focus-within` to style the group.
- Sticky headers, bottom bars and overlays **must not cover the focused element**.
- Dialogs trap focus while open and return focus to the trigger on close.
- `Esc` closes every overlay; never leave an invisible but still focusable node behind.

## 3. Keyboard

- Every interactive element is reachable by Tab; custom controls handle `onKeyDown` / `onKeyUp`.
- No action depends on hover.
- Drag interactions have a keyboard or button alternative (at least move up / down).
- Never `preventDefault` on Tab inside a `keydown` handler.

## 4. Forms

- Every input has a `name` and a suitable `autocomplete`.
- Correct `type` (`email` / `tel` / `url` / `number`), plus `inputmode` on mobile.
- **Never block paste** (`onPaste` + `preventDefault` is a violation).
- Labels are clickable (`htmlFor` or wrap the control).
- Email, OTP and username fields turn off spellcheck (`spellCheck={false}`).
- Checkboxes and radios: label and control share one hit area, no dead zone.
- The submit button stays enabled until the request starts; while in flight show progress and
  disable it, to stop double submits.
- Error text sits next to its field; on submit, move focus to the first invalid field.
- Placeholders end with `…` and show an example format; never use a placeholder as the label.
- Non-login fields get `autocomplete="off"` so a password manager does not misfire.
- Warn before leaving with unsaved changes (`beforeunload` or a router guard).

## 5. Contrast, motion and touch

- Body contrast at least 4.5:1; large text (≥18.66px bold or ≥24px) at least 3:1.
- **Never colour alone** carries state (error, selected, required) — pair it with an icon or text.
- Honour `prefers-reduced-motion`: drop translation and scaling, keep opacity.
- No autoplaying loop longer than 5 seconds; if present, provide a pause control.
- Touch targets at least 44×44 CSS px on mobile, 40×40 minimum on desktop.
- Media has captions / transcript / description; player controls are keyboard operable.

## 6. Output discipline

- Do not write "consider". Write "violation + fix".
- Never delete a feature to pass the check; what cannot be fixed goes under "known, not fixed"
  with a reason.
- Do not refactor styles, swap component libraries or change the design along the way — that is
  a different task.
- Do not edit code after the audit unless the user explicitly says "fix it".

## Source

Rules adapted from Vercel Labs' *Web Interface Guidelines*
(github.com/vercel-labs/web-interface-guidelines, MIT), reorganised and with pass/fail
criteria added — not copied verbatim.
