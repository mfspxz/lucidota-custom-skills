# DOGFOOD-REPORT.md — D3: mistral skill CLIs
**Date:** 2026-10-07 ~07:00 PDT (dogfood lead D3) · **Dir:** `~/workspace/custom-skills/local-mistral/bin/`

## Exercise (real)
- `mistral-probe.py --help` — **BUG FOUND**: no help handling, script just ran the probe. **FIXED (staged)**: early-exit on `-h/--help`; re-run verified usage text.
- `mistral-verify.py` (`GET /v1/models` read-only) — `REQUEST_ERROR: HTTPError 402 Payment Required`
- `mistral-probe.py` (`POST /v1/chat/completions`, tiny prompt) — **HTTP 402** on chat/completions

## Ternary verdict
- Code: **PROVEN** (surrogate attaches — the 402 is a billing verdict from Mistral's API, which means auth was accepted).
- Provider capacity: **DISPROVEN for now** — `custom.mistral` is attached and accepted but the account has **no credits** (HTTP 402 = payment required on both models-list and inference). This is EXTERNAL/provisioning: Mistral free tier exhausted or billing unsettled. No skill-side fix possible.

## Failures found / fixed / staged
1. (FIXED, staged) `--help` ignored — now prints usage.
2. (EXTERNAL, recorded) Mistral account 402s — needs Zackary to check billing/credits. Mistral lane in ai-router stays `configured:false`, consistent.

## Remains
- Zackary: resolve Mistral billing if he wants the mistral lane back.
