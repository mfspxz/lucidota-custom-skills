

# OpenRouter

## Purpose
OpenRouter unified inference API — 458 models behind one key, with a `:free`
suffixed free tier. Account: maroonedpilot@gmail.com (passwordless Clerk
magic-link sign-in; no password on the account).

## Tooling
`~/workspace/custom-skills/local-openrouter/bin/openrouter.py` (plus `openrouter-call.py`,
`openrouter-probe.py` from Oct 7 dogfooding):
- `openrouter.py models [--free-only]` — list model ids
- `openrouter.py "prompt" [--model ID] [--max-tokens N] [--system TEXT]`

The CLI reads the key from keyman (`OPENROUTER_KEY`) at call time. Never
print, log, or persist the raw key.

## Auth
Key named "lucidota" created 2026-10-10 via the authorized account-recovery
flow (Clerk email verification; Zackary expressly delegated). No expiration.
Stored in keyman as `OPENROUTER_KEY`. No password exists on the account
(magic-link sign-in). The `custom.openrouter` connector referenced by the
older revision of this doc was never connected — keyman is the auth path.

## Operating Rules
1. Use this skill when the user asks for OpenRouter or this provider's API.
2. Restrict authenticated requests to: openrouter.ai.
3. Free tier: **50 requests/day on `:free` models** (account holds $0 purchased
   credits; buying $10+ credits raises it to 1000/day). Pace accordingly and
   never burn the daily budget on retries — a 429 means stop for the day.
4. Send `HTTP-Referer` and `X-Title` headers (OpenRouter attribution policy).
5. Some `:free` models are reasoning models: prefer `message.content`, fall
   back to the reasoning field (the CLI already does this and strips
   `<think>` blocks).
6. Quirk (verified 2026-10-10): Clerk magic links expire fast (~10 min); relay
   a fresh link within a minute of requesting it or the sign-in lands on
   `?__clerk_status=expired`.
## Available connectors

Use `muse.connector_search` to find the current connector docs before following
recovered instructions.
