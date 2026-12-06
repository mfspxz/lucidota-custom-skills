

# Mistral

## Purpose
Call Mistral's La Plateforme API with the key stored in keyman (`MISTRAL_KEY`).

## Tooling
`bin/mistral.py` — chat completions via `https://api.mistral.ai/v1/chat/completions`.
Reads the key via `keyman.py get MISTRAL_KEY`; never prints it.

`bin/mistral_router.py` — free-model cycling router built on the same
keyman path. Per-model token-bucket limiters (limits ONLY from
`router-config.json`, headroom factor default 0.95), least-loaded cycling
across all enabled free models, 429 → park-until-reset + transparent
failover, usage state persisted in `router-state.json` across restarts.
OpenAI-compatible surface: `serve` (POST /v1/chat/completions, model
"auto" = router picks; GET /v1/models, /stats, /health) or one-shot
`chat` / `stats` / `models` CLI. Design + load-test evidence:
~/workspace/factory-takeover-2026-11-24/mistral-router.md.

## Auth
Key "lucidota" for Zack@cutecity.cc, created 2026-10-10 (Studio key, never
expires). Key lives in `~/workspace/keys/MISTRAL_KEY` (0600) via keyman.
Account password in keyman as `MISTRAL_PASSWORD`. Never paste either in chat,
never commit them. (No `custom.mistral` connector exists; keyman is the store.)

## Operating Rules
1. Use this skill when the user asks for Mistral or this provider's API.
2. Restrict authenticated requests to: api.mistral.ai.
3. Do not print, log, or persist the raw key.
4. Free-tier model matrix (probed 2026-10-10, one call each, 12s spacing):
   WORKS — `ministral-14b-latest` (default, biggest working), `ministral-8b-latest`,
   `codestral-latest` (code specialist), `ministral-3b-latest`.
   429-GATED — `mistral-small-latest`, `mistral-medium-latest`,
   `magistral-small-latest`. Treat any 429 as the plan limit, not a key problem.
   Pace calls (free tier is tight); never retry into a 429.
## Available connectors

Use `muse.connector_search` to find the current connector docs before following
recovered instructions.
