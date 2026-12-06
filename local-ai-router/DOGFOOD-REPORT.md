# DOGFOOD-REPORT.md — D3: ai-router skill CLI
**Date:** 2026-10-07 ~07:00 PDT (dogfood lead D3) · **Dir:** `~/workspace/custom-skills/local-ai-router/bin/`

## Exercise (real)
- `router-call.py --help` — proper argparse ✓
- `router-call.py GET /health` (vault surrogate `custom.ai-router`) — **HTTP 200**, router healthy, lane registry live
- `router-call.py POST /v1/chat/completions` real inference — **HTTP 200**, routed to pollinations lane (`gpt-oss-20b`), reply `"OK"`, usage reported
- `router-call.py GET /v1/models` — 404 (router has no such route; EXPECTED)

## Failures found / fixed / staged
- None. Surrogate auth attaches correctly; truncation at 4000 chars works; no credential leakage in output.

## Remains
- Keyed-lane inference waits on Zackary's provider keys (BLOCKED-USER).
