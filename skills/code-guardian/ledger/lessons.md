# Lessons Ledger

> Maintained by code-guardian. Appended after every self-review.
> **Effective rules** are hard constraints — read before writing any code.
> **History** is a record only; it is never re-read for decisions.

## Effective rules (hard constraints, max 20)

<!-- Format: - [category] rule — YYYY-MM-DD -->

**Python**

- Mutable defaults are `None`, assigned in the body; `open()` in a `with` block; compare
  to `None` with `is`; no bare `except` — catch the specific one and chain with
  `raise ... from exc` — seeded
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

- Always parameterised queries, never string concatenation. Floating point is not exact:
  compare with a tolerance (`abs(a - b) < 1e-9`), never `==`; a cache key must not transform
  the value it caches (rounding a float for lookup silently changes the result) — seeded / 2026-10-01

**Security**

- Secrets come from environment variables, never literals; user-controlled paths:
  `basename` first, then verify the prefix — blocks traversal — seeded

**Process**

- Verify, don't assume. Run a script after editing it — syntax checking is not execution;
  read a file back from another process — a tool reporting success is not proof the bytes
  landed. When a reference implementation exists, read it rather than reconstructing its
  constants from memory: formally equivalent formulas are not identical in floating point,
  and a flipped boundary decision is a different result, not a slightly different one — 2026-10-01
- Never reseal over unexplained drift. Resealing destroys the only evidence that existed,
  and the cost is permanent — 2026-10-01
- An assertion that receives a `Promise` must fail loudly. A truthy Promise turns a broken
  check into a silent pass, and a suite full of silent passes is worse than no suite — 2026-10-01
- Nothing committed may name a path on the machine that built it. A doc, an index footer or
  a script default that says `/workspace/...` or `/skills` breaks on every other clone; derive
  the root from `__file__`, default to `$HOME`, or write a relative link — 2026-12-19
- Removing a thing means grepping for its name. A pruned skill, a renamed section, a changed
  count leaves dead references behind: routing rows, examples, install lists, table cells.
  Grep the old name and the old number before calling the change done — 2026-12-19

**Tooling**

- A tool's output is only read if the signal survives it: suppress findings on legitimate
  names with an explicit marker, collapse repeats, downgrade content rules in prose. And an
  artefact a tool generates must not carry a value that changes on its own — a timestamp
  makes it compare unequal to itself a minute later; state the tool maintains must not be
  hashed alongside its own definitions, or every legitimate write reads as tampering — 2026-10-01

**Delivery**

- Ship no `TODO`, unimplemented stubs, or debug statements — seeded

- A check that only passes in one install shape is not a check. Gate each assertion on what
  is actually present (skip the vendored compile when `vendors/` is absent; scan authored
  skills only), so both tiers go green and a red result always means a real defect — 2026-12-19

**Docs / Markdown**

- A page is not done when the source looks right — it is done when the renderer accepts it.
  Mermaid node labels that start with `/` need quotes (`B["/a b"]`, not `B[/a b]`); a fence
  containing another fence must use more backticks than the inner one; anchors and table
  cell counts are checked against the actual headings and header row. A FAQ with `**Q:**`
  directly followed by `A:` (no blank line) is one paragraph in GFM, not a question and an
  answer. Run `md_check.py` before committing — 2026-12-19

**UI**

- Restraint: no emoji by default; at most one primary button per screen; spacing only in
  multiples of 4; the primary colour appears only in primary buttons, links, current
  selection, and errors. Before naming any identifier, check the banned-names list
  (data/temp/foo/bar...) in copy-and-naming — innocent words like `header-bar` trip the
  placeholder checker — seeded / 2026-12-06

### 2026-12-19 · frontend-discipline README (GitHub render)
- Mistake: three defects that only appeared after publishing. (1) a Mermaid label
  `B[/skills directory]` produced `Lexical error on line 11` and the whole diagram failed;
  (2) the installer prompt nested a ```bash fence inside a ``` fence, so the outer block
  ended early and the rest rendered as prose; (3) the index footer stored the build
  machine's absolute path, so every clone reported the index stale.
- Root cause: the page was verified by reading the source, not by rendering it; a path
  that is correct on one machine was written into a portable artefact.
- Rule: the Docs/Markdown rule above, plus `md_check.py` (mermaid label, nested fence,
  dead anchor, table columns) wired into the self-test.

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
