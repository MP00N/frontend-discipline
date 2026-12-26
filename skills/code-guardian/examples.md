# Worked Example: one full self-review

## Draft

```python
import os, json, time

TOKEN = "ghp_9f3a2b1c8d7e6f5a4b3c2d1e0f9a8b7c6d5e"  # quickcheck:ignore — illustrative

def fetch_all(ids, cache={}):
    out = []
    for i in ids:
        if i in cache:
            out.append(cache[i])
        else:
            r = requests.get(f"https://api.example.com/item/{i}",
                             headers={"Authorization": TOKEN})
            try:
                d = r.json()
            except:
                d = None
            cache[i] = d
            out.append(d)
    return out

def save(path, data):
    f = open(path, "w")
    f.write(json.dumps(data))
    return True
```

## Step 2 — walk the checklist

| Dimension | Finding |
| --- | --- |
| Correctness | On network failure `d = None` is still cached — later calls hit the cache and keep returning `None` instead of retrying |
| Edges | `r.json()` failure is swallowed; no distinction between "not JSON" and "connection dropped" |
| Security | Token hardcoded; `path` unvalidated, traversal possible |
| Performance | One request per iteration, sequential — N+1 |
| Readability | `f`, `d`, `i` are single letters; `os` / `time` imported but unused |
| Delivery | No `requests` dependency declared; `return True` carries no meaning |

## Step 3 — run the checker

```
[ERROR] 2
  fetch.py:3   secret           possible hardcoded secret; use an env var or config
  fetch.py:10  placeholder      placeholder content left in            "api.example.com"

[WARN] 4
  fetch.py:14  bare_except      bare except swallows everything
  fetch.py:12  open_no_with     open() without a with block
  fetch.py:1   unused_import    unused import: os
  fetch.py:1   unused_import    unused import: time

[INFO] 1
  fetch.py:6   mutable_default mutable default (fetch_all) shared across calls

Summary: ERROR 2 | WARN 4 | INFO 1
```

## Step 4 — corrected

```python
import json
import os
from concurrent.futures import ThreadPoolExecutor

API_BASE = os.environ["API_BASE"]
API_TOKEN = os.environ["API_TOKEN"]          # missing => fail at startup, no silent default
MAX_WORKERS = 8


def fetch_item(item_id, cache):
    """Fetch one item. Cache hit returns immediately; failures are not cached, so they retry."""
    if item_id in cache:
        return cache[item_id]

    resp = requests.get(
        f"{API_BASE}/item/{item_id}",
        headers={"Authorization": API_TOKEN},
        timeout=10,
    )
    resp.raise_for_status()
    try:
        item = resp.json()
    except json.JSONDecodeError as exc:
        raise ApiError(f"item {item_id} returned invalid JSON") from exc

    cache[item_id] = item
    return item


def fetch_all(item_ids, max_workers=MAX_WORKERS):
    """Fetch many items concurrently. Returns results in the same order as the input."""
    cache = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(lambda i: fetch_item(i, cache), item_ids))


def save_json(path, data):
    """Write a JSON file. The path is confined to DATA_DIR to block traversal."""
    safe_name = os.path.basename(path)
    target = os.path.realpath(os.path.join(DATA_DIR, safe_name))
    if not target.startswith(os.path.realpath(DATA_DIR) + os.sep):
        raise ValueError(f"illegal path: {path}")

    with open(target, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
```

### What changed

| Original issue | Fix |
| --- | --- |
| Hardcoded token | Read from env; fail fast when absent |
| Bare `except` | Catch `JSONDecodeError`; `raise ... from exc` keeps the chain |
| Failed results cached | Cache only on success |
| Sequential N+1 requests | `ThreadPoolExecutor`, with `timeout` |
| `open` without `with` | `with`, plus explicit `encoding="utf-8"` |
| Traversable path | `basename` + `realpath` prefix check |
| Single-letter names | `item_id` / `item` / `resp` / `fh` |
| Unused `os` / `time` | Removed |
| Meaningless `return True` | Returns nothing, or raises |

## Step 6 — ledger

Three new rules distilled from this run (illustrative):

- [Python] A failed request result must not enter the cache, or it returns empty forever — 2026-10-01
- [Python] `json.loads` catches only `JSONDecodeError`; network errors are handled separately — 2026-10-01
- [Delivery] A function returning bare `True` / `False` with no meaning should return data or raise — 2026-10-01

Written back into **Effective rules** in `ledger/lessons.md`, so the next piece of request
logic routes around them from the first line.
