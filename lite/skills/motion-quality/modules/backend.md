# backend

Purpose: serve the artifact without wasting bytes, and source motion parameters from the server.
Excludes: no business API, no auth, no persistence.
Fallback: modules/verify.md
Execution-level: EXECUTED (serve.py started; 200, 304 and config JSON were observed)

## Required behaviour

| item | spec | asserted by |
| --- | --- | --- |
| gzip | when body > 512B and the client accepts gzip; always send `Vary: Accept-Encoding` | verify: backend headers |
| ETag | `sha1(body)[:16]` quoted; `If-None-Match` match returns 304 with an empty body | verify: backend headers |
| cache split | hashed assets `public, max-age=31536000, immutable`; HTML `no-cache` | verify: backend headers |
| security | `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, CSP `default-src 'self'` | verify: backend headers |
| params | `GET /api/motion-config` returns duration, spring, reduced, version | verify: backend headers |

## Response contract

```
GET /api/motion-config
200 application/json
{"duration":{"standard":200,"enter":320},"spring":{"k":220,"c":26},"reduced":false,"version":"1"}

GET /api/motion-config?reduced=1
-> "reduced": true     (for SSR and first-paint decisions)
```

## Why parameters are served

Desktop spring values drop frames on low-end phones. Serving k, c and durations lets you retune
globally without shipping JS. A hardcoded duration in frontend code is a defect, and R13 will
eventually catch the repeated literal.

## MUST NOT

- `no-store` on everything: that abandons caching and is not a simplification.
- A body on a 304.
- Stack traces or exception text in error responses.
- A server banner revealing the Python version.
