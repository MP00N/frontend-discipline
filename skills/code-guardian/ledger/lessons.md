# Lessons Ledger

> Maintained by code-guardian. Appended after every self-review.
> **Effective rules** are hard constraints — read before writing any code.
> **History** is a record only; it is never re-read for decisions.

## Effective rules (hard constraints, max 20)

<!-- Format: - [category] rule — YYYY-MM-DD -->

**Python**

- Mutable default arguments must be `None`, assigned inside the body — seeded
- No bare `except`; catch specific exceptions and preserve context (`raise ... from exc`) — seeded
- `open()` always in a `with` block — seeded
- Compare to `None` with `is` / `is not` — seeded
- A name used as a module must be imported. `ast.parse` accepts `re.search(...)` without the
  import; the `NameError` fires only at runtime — 2026-10-01

**JS / TS**

- Always `===` / `!==`, never `==` / `!=` — seeded
- Time and effects in the view layer: pass time as UTC milliseconds and convert to local only
  when rendering; side effects (`useEffect` etc.) must handle races with a cleanup function
  or `AbortController` — seeded
- Before merging data into a host object, know whether it is a dictionary or an indexed
  collection. `Object.assign(element.style, 'color: red')` spreads the string's characters
  into indices 0,1,2… and throws; strings need whole-value assignment — 2026-10-01

**Data**

- Always parameterised queries, never string concatenation — seeded
- Floating point is not exact. Compare with a tolerance (`abs(a - b) < 1e-9`), never `==` —
  and a cache key must not transform the value it caches: rounding a float parameter for
  lookup (`Math.round(tone * 1000) / 1000`) silently changes the result, and the loss stays
  invisible until something compares against a reference — 2026-10-01

**Security**

- Secrets come from environment variables; no literals in source — seeded
- User-controlled paths: `basename` first, then verify the prefix — blocks traversal — seeded

**Process**

- Verify, don't assume. Run a script after editing it and before deploying it — syntax
  checking is not execution. Read a file back from a different process after writing it —
  a tool reporting success is not evidence the bytes reached the disk — 2026-10-01
- When a reference implementation exists, read it instead of reconstructing its constants
  from memory. Formally equivalent formulas are not identical in floating point: operation
  order and grouping must match literally, or a boundary decision flips and the output is a
  different result rather than a slightly different one — 2026-10-01
- Never reseal over unexplained drift. Resealing destroys the only evidence that existed,
  and the cost is permanent — 2026-10-01
- An assertion that receives a `Promise` must fail loudly. A truthy Promise turns a broken
  check into a silent pass, and a suite full of silent passes is worse than no suite — 2026-10-01

**Tooling**

- A tool's output is only read if the signal survives it. Suppress findings that fire on
  legitimate names with an explicit marker; collapse repeats; downgrade content rules in
  prose. Noise that buries the signal means the tool gets ignored — 2026-10-01
- An artefact a tool generates must not carry a value that changes on its own — a timestamp
  makes it compare unequal to itself a minute later. Likewise, data the tool maintains
  during normal use must not be hashed alongside its own definitions, or every legitimate
  write reads as tampering — 2026-10-01

**Delivery**

- Ship no `TODO`, unimplemented stubs, or debug statements — seeded

**UI**

- Restraint: no emoji by default; at most one primary button per screen; spacing only in
  multiples of 4; the primary colour appears only in primary buttons, links, current
  selection, and errors — seeded
- Before naming any identifier, check the banned-names list (data/temp/foo/bar...) in copy-and-naming; innocent words like `header-bar` trip the placeholder checker — 2026-12-06

## History (newest first)

<!-- Format:
### YYYY-MM-DD · context
- Mistake: ...
- Root cause: ...
- Rule: ... (promoted to Effective rules)
-->

### 2026-10-01 · building md3-forum (MD3 dynamic colour engine)

- Mistake: five defects, four of them found only by running the code, and one found only
  because a reference implementation was finally downloaded.
  (1) `Object.assign(element.style, 'width:36px')` threw on index 0 — the whole page
  rendered blank. Found by opening it in a real browser, not by reading it;
  (2) the tonal palette cached on `Math.round(tone * 1000) / 1000`, which shifted one
  channel of one colour and only surfaced in a 12096-instance diff against upstream;
  (3) the inverse CAM16 chain used `p2 + 0.305` and the forward chain used `u + 0.305`,
  which are not the same quantity — 10% of random triples solved to a different colour;
  (4) the polygon gamut fallback called the forward transform's cone compression, which
  already folds in `fl`, so every out-of-gamut hue was wrong;
  (5) the API test passed `Promise` objects to `check()`, so six security assertions
  reported "ok" without ever being evaluated.
- Root cause: writing the maths from memory instead of reading the reference; treating
  formally equivalent formulas as interchangeable; testing a helper by reading it rather
  than by rendering with it; a truthy value accepted where a boolean was required.
- Rule: four promoted to Effective rules above (merge, float cache keys, read the
  reference, Promise assertions). The `long_line`/`placeholder` false positives on the
  MD3 component name "app bar" were suppressed with the marker rather than renamed away —
  the component has a name and it is not this checker's to change.

### 2026-10-01 · building skill-guard and skill-router
- Mistake: four defects, three self-inflicted, all found only by running the code:
  (1) `vault.py` used `re` without importing it — passed `ast.parse`, died at runtime;
  (2) the ledger showed as tamper drift on every legitimate write;
  (3) the router index embedded a timestamp, so it reported stale one minute after every
  refresh;
  (4) drift was reported and then resealed anyway, destroying the evidence.
- Root cause: syntax checking was mistaken for testing; detection and state were hashed
  together; a generated artefact carried a value that changes on its own; a rule was
  acknowledged and then not followed.
- Rule: six promoted to Effective rules above. The `undefined_name` AST check was added to
  `quickcheck.py` so defect (1) cannot ship again.

### 2026-10-01 · silent rollback of /skills
- Mistake: three edits reported success and never reached the disk. The directory had
  reverted to its previously sealed state; the only trace was that file mtimes predated
  the edits.
- Root cause: something outside this process rewrote the directory - most likely the host
  application flushing its own cached copy back over the mount. The tool's success report
  described the write it attempted, not the bytes that survived.
- Rule: "Verify, don't assume" above. Re-apply, then read back from a separate process and
  wait before trusting it.

### Seed · initialisation
- Mistake: none. The seeded rules cover six recurring failure surfaces: Python, JS, SQL,
  security, delivery, and UI.
- Root cause: common engineering mistakes should be blocked before the first occurrence,
  not after.
- Rule: promoted to Effective rules. Real mistakes append in the same format, merging into
  an existing rule when the class is the same.
