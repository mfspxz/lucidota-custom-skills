

# Gemini Enterprise

## Purpose
Zackary holds a 31-day Gemini Enterprise Plus trial (Google's enterprise AI front door:
per-seat app + Agent Platform developer surface, A2A + MCP open standards, Vertex AI
absorbed into Agent Platform). This skill is the connector.

## Tooling
`bin/ge` — CLI. Python, uses the skill-local venv (`.venv`, has `google-auth` + `requests`).

```
ge auth-probe            # check which credentials are present and what they can reach
ge models                # list models visible to the credential
ge chat "prompt"         # Gemini generateContent (API key or service account)
ge search "query"        # Discovery Engine enterprise search (service account only)
ge agents list           # Agent Registry: registered agents (service account only)
```

## Auth (two tiers)
1. **Service account (full surface).** Preferred. JSON key at
   `~/workspace/keys/gemini-enterprise-sa.json` (mode 600, user-placed — never in
   chat, never committed). Enables: Gemini API, Discovery Engine, Agent Registry /
   Runtime, BigQuery/GCS if the SA is granted those roles.
   Or set `GOOGLE_APPLICATION_CREDENTIALS` to the key path; the CLI honors it.
2. **API key (Gemini API only).** Falls back to `~/workspace/keys/GEMINI_KEY`.
   Note (verified 2026-10-11): that key lists models but returns 402 on generation —
   its prepayment credits are depleted. It is a fallback, not the primary path.

Never ask the user to paste a raw key or service-account JSON in chat. If the SA key
is missing, hand back the setup steps under "First-time setup" and stop.

## Operating Rules
1. Use this skill when the user asks for Gemini Enterprise, Agent Platform, or Google's enterprise AI.
2. Trial quotas (Plus, verified Oct 2026): ~200 assistant queries/day, 10 Deep Research/day,
   10 agent creations/day, 75 GiB pooled storage, quotas reset midnight PT. Stay inside them;
   the trial is 30 days — burn on value, not volume.
3. Authenticated requests go only to: `generativelanguage.googleapis.com`,
   `discoveryengine.googleapis.com`, `agentregistry.googleapis.com`,
   `{region}-aiplatform.googleapis.com`.
4. Do not print, log, or persist raw credentials. A 401/403 is a question about the
   request first: check the credential was attached and the API is enabled in the GCP
   project before blaming the key.
5. Registering an external agent into the GE app requires OAuth 2.0 + an agent card at
   `/.well-known/agent.json` — API keys don't work there. That's phase 2, not v1.

## First-time setup (hand these to Zackary verbatim)
1. Open console.cloud.google.com → select the project holding the Gemini Enterprise trial.
2. Enable APIs: `discoveryengine.googleapis.com`, `agentregistry.googleapis.com`, `aiplatform.googleapis.com`.
3. IAM → Service Accounts → Create: name `lucidota-connector`. Grant roles:
   `Discovery Engine Viewer` (+ `Editor` if agents should index), `Vertex AI User`.
4. On the SA → Keys → Add key → JSON. Save the file, get it to the VM as
   `~/workspace/keys/gemini-enterprise-sa.json` (chmod 600).
5. Run `ge auth-probe` — it should report the service account live.
## Available connectors

Use `muse.connector_search` to find the current connector docs before following
recovered instructions.
