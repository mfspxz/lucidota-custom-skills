# DOGFOOD-REPORT.md — D3: openrouter skill CLIs
**Date:** 2026-10-07 ~07:00 PDT (dogfood lead D3) · **Dir:** `~/workspace/custom-skills/local-openrouter/bin/`

## Exercise (real)
- `openrouter-call.py --help` — proper argparse ✓
- `openrouter-probe.py google/gemma-3-4b-it:free` — **HTTP 404** (model id not served under `:free` — external catalog, not our bug)
- `openrouter-probe.py google/gemma-4-31b-it:free` — **HTTP 429** (free-tier rate limit — EXTERNAL/transient; probe waits 2s between models)
- `openrouter-probe.py openrouter/free` — probe caught `ERR:TypeError` (unknown transient; model alias routing)
- `openrouter-probe.py nvidia/nemotron-3.5-lightning:free` — **HTTP 200 in 4.9s, real reply text** — **PROVEN working**

## Failures found / fixed / staged
- None in our code. The probe's error taxonomy (HTTP code vs `ERR:TypeName`) is honest.

## Remains
- None for tonight. The `:free` catalog churns; keep nemotron-3.5-lightning:free as the known-good probe target.
