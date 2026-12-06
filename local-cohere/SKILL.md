

# Cohere

## Purpose
Call Cohere's API with the trial key stored in keyman (`COHERE_KEY`).

## Tooling
`bin/cohere.py` — chat completions via `https://api.cohere.com/v2/chat`.
Reads the key via `keyman.py get COHERE_KEY`; never prints it.

## Auth
Trial key for Zack@cutecity.cc, created 2026-10-10, named "lucidota".
Limits: 1,000 calls/month; ~20 req/min on trial. Key lives in
`~/workspace/keys/COHERE_KEY` (0600) via keyman. Never paste it in chat,
never commit it.

## Operating Rules
1. Use this skill when the user asks for Cohere or this provider's API.
2. Restrict authenticated requests to: api.cohere.com.
3. Do not print, log, or persist the raw key.
4. Pace within trial limits; the key is a free trial, not production.
## Available connectors

Use `muse.connector_search` to find the current connector docs before following
recovered instructions.
