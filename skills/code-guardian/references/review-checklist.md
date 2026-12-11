# Code Review Checklist (with bad → good)

Walk every item. For each one ask: "does this code, right here, satisfy it?" If not, fix it.

---

## 1. Correctness

- [ ] Logic matches the requirement; every requirement maps to a specific block
- [ ] Scoping is correct; no accidental shadowing
- [ ] Loop bounds are right (off-by-one): `range(len(x))` or `range(len(x) - 1)`?
- [ ] Return type matches caller expectation — `None` or raise? empty list or `None`?
- [ ] No async race: two concurrent writes — which lands first?

```python
# bad — float equality
if total == 0.1 + 0.2: ...

# good
if abs(total - 0.3) < 1e-9: ...
```

```python
# bad — unstable return type; every caller needs an if
def find_user(uid):
    if not uid: return None
    ...
    return {"id": uid}

# good — explicit contract, stated in the signature
def find_user(uid: int) -> User | None:
    """Return None when not found."""
```

---

## 2. Edges and exceptions

- [ ] Empty input / empty list / `None` / `undefined`
- [ ] `0`, negatives, very large values
- [ ] Single element, duplicate elements
- [ ] Network failure, timeout, malformed response
- [ ] Missing file, insufficient permissions, full disk
- [ ] Division by zero, integer overflow
- [ ] Exceptions handled with a readable message, not swallowed silently

```python
# bad — bare except swallows everything; a bug becomes invisible
try:
    data = json.loads(resp.text)
except:
    pass

# good — catch only the expected failure, keep the context
try:
    data = json.loads(resp.text)
except json.JSONDecodeError as exc:
    raise ApiError(f"response was not valid JSON: {resp.text[:200]!r}") from exc
```

```python
# bad — mutable default shared across every call
def add_item(item, bucket=[]):
    bucket.append(item)
    return bucket

# good
def add_item(item, bucket: list | None = None):
    bucket = bucket if bucket is not None else []
    bucket.append(item)
    return bucket
```

---

## 3. Security

- [ ] No hardcoded secrets / passwords / tokens — use env vars or config
- [ ] All external input validated or escaped
- [ ] SQL parameterised, never string-concatenated
- [ ] No `eval` / `exec` / deserialising untrusted data
- [ ] Path joins guard against traversal
- [ ] Dependency versions pinned; no known-high-severity CVEs
- [ ] Logs don't print sensitive data

```python
# bad — SQL injection
cur.execute(f"SELECT * FROM users WHERE name = '{name}'")

# good
cur.execute("SELECT * FROM users WHERE name = %s", (name,))
```

```python
# bad — traversal: name could be "../../etc/passwd"
path = os.path.join(UPLOAD_DIR, name)

# good
safe = os.path.basename(name)
path = os.path.realpath(os.path.join(UPLOAD_DIR, safe))
if not path.startswith(os.path.realpath(UPLOAD_DIR) + os.sep):
    raise ValueError("illegal path")
```

```python
# bad
TOKEN = "sk-live-9f3a..."  # quickcheck:ignore — illustrative

# good — fail fast at startup rather than silently using a default
TOKEN = os.environ["API_TOKEN"]
```

---

## 4. Performance

- [ ] Nothing hoistable inside a loop (IO, queries, regex compilation, repeated computation)
- [ ] No N+1 queries
- [ ] Large collections use `set` / `dict` for lookup, not `list` scans
- [ ] Large data paginated or streamed
- [ ] Resources released (files, connections, listeners)

```python
# bad — recompiles the regex and hits the DB every iteration
for row in rows:
    if re.match(r"^\d{4}-\d{2}$", row["date"]):
        user = db.query(User).get(row["uid"])

# good
DATE_RE = re.compile(r"^\d{4}-\d{2}$")
uids = {row["uid"] for row in rows}
users = {u.id: u for u in db.query(User).filter(User.id.in_(uids))}
for row in rows:
    if DATE_RE.match(row["date"]):
        user = users.get(row["uid"])
```

```python
# bad — O(n) membership test each time
if uid in user_list:

# good
if uid in user_id_set:
```

---

## 5. Readability and structure

- [ ] Names are full words (no `a`, `b`, `x`, `tmp`, `data`, `info`)
- [ ] Functions do one thing; under 50 lines
- [ ] At most 5 parameters (beyond that, pass an object)
- [ ] No copy-pasted blocks
- [ ] Comments explain **why**, not **what**
- [ ] No dead code, no commented-out old code
- [ ] Nesting at most 3 levels (beyond that, early-return)

```python
# bad — four levels deep
def process(order):
    if order:
        if order.items:
            for item in order.items:
                if item.valid:
                    if item.stock > 0:
                        ship(item)

# good — early return, flat
def process(order):
    if not order or not order.items:
        return
    for item in order.items:
        if not item.valid or item.stock <= 0:
            continue
        ship(item)
```

```python
# bad — comment restates the code
i += 1  # increment i

# good — explains why
i += 1  # skip the header row
```

---

## 6. Delivery completeness

- [ ] No `TODO` / `FIXME` / placeholders / `foo` / `bar`
- [ ] No unimplemented stubs (`pass`, `NotImplementedError`, `...`)
- [ ] No leftover debug statements (`print` / `console.log` / `debugger`)
- [ ] Dependencies listed, with install command
- [ ] Run / build instructions included
- [ ] The single file actually runs — no hidden missing helper

---

## 7. Platform fit

- [ ] Every API / command used exists on the target platform (macOS / Linux / Android)
- [ ] No assumption that a Windows-only tool is present
- [ ] Paths via `pathlib` / `os.path`, never hardcoded `/`
- [ ] Line endings and encoding (UTF-8) handled
- [ ] Anything needing root / admin says so
