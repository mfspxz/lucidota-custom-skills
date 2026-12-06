#!/usr/bin/env python3
"""Probe OpenRouter :free model candidates with the stored credential.

Takes model ids as argv. For each: POST /v1/chat/completions with a tiny
prompt. Prints model, HTTP status, latency, and reply snippet.
Never prints the credential.
"""
import datetime
import json
import os
import sys
import time
import urllib.request
import urllib.error

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import (
    add_surrogate_to_request,
    read_json_response,
    DynamicCredentialError,
)

ALLOWED = ["openrouter.ai"]

LOG_PATH = os.path.expanduser("~/workspace/openrouter-usage/calls.jsonl")


def _log_call(model, model_returned, status, latency_ms, http=None,
              prompt_chars=None, max_tokens=None, usage=None, error=None):
    """Append one receipt line (mirrors the NVIDIA calls.jsonl schema).
    Never logs keys or prompt text — counts only."""
    try:
        now = datetime.datetime.now(datetime.timezone.utc)
        rec = {
            "call_id": f"or-{now.strftime('%Y%m%dT%H%M%S')}-{now.microsecond:06d}",
            "model": model,
            "model_returned": model_returned,
            "status": status,
            "http": http,
            "prompt_chars": prompt_chars,
            "max_tokens_requested": max_tokens,
            "prompt_tokens": (usage or {}).get("prompt_tokens"),
            "completion_tokens": (usage or {}).get("completion_tokens"),
            "total_tokens": (usage or {}).get("total_tokens"),
            "latency_ms": latency_ms,
            "ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "tool": os.path.basename(__file__),
        }
        if error:
            rec["error"] = error
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception:
        pass  # a logging failure must never break the call path

def probe(model: str) -> dict:
    prompt_text = "Reply with exactly: OK"
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt_text}],
        "max_tokens": 8,
    }).encode()
    prompt_chars = len(prompt_text)
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "HTTP-Referer": "https://cutecity.cc",
            "X-Title": "CuteTentacleCloudCity",
        },
        method="POST",
    )
    # NOTE: the stored connector entry is literally named "acccess_token"
    # (triple-c typo in the connector spec). Pass it explicitly.
    add_surrogate_to_request(req, "custom.openrouter",
                             entry_name="acccess_token",
                             allowed_hosts=ALLOWED)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            body = read_json_response(resp)
            dt = time.time() - t0
            try:
                text = body["choices"][0]["message"]["content"] or "<no-text>"
            except (KeyError, IndexError, TypeError):
                text = "<no-text>"
            _log_call(model, body.get("model"), "ok", int(dt * 1000),
                      http=resp.status, prompt_chars=prompt_chars, max_tokens=8,
                      usage=body.get("usage"))
            return {"model": model, "http": resp.status,
                    "ms": int(dt * 1000), "reply": text[:60]}
    except urllib.error.HTTPError as exc:
        ms = int((time.time() - t0) * 1000)
        _log_call(model, None, "error", ms, http=exc.code,
                  prompt_chars=prompt_chars, max_tokens=8, error=f"HTTP {exc.code}")
        return {"model": model, "http": exc.code, "ms": ms, "reply": ""}
    except Exception as exc:
        ms = int((time.time() - t0) * 1000)
        _log_call(model, None, "error", ms, prompt_chars=prompt_chars, max_tokens=8,
                  error=type(exc).__name__)
        return {"model": model, "http": f"ERR:{type(exc).__name__}",
                "ms": ms, "reply": ""}

def main() -> int:
    models = sys.argv[1:] or ["openrouter/free"]
    try:
        # attach check: build one request to fail fast on credential errors
        req = urllib.request.Request("https://openrouter.ai/api/v1/models")
        add_surrogate_to_request(req, "custom.openrouter",
                                 entry_name="acccess_token",
                                 allowed_hosts=ALLOWED)
    except DynamicCredentialError as exc:
        print(f"CREDENTIAL_ERROR: {exc}", file=sys.stderr)
        return 2
    results = []
    for m in models:
        r = probe(m)
        results.append(r)
        print(f"{r['model']} -> HTTP {r['http']} in {r['ms']}ms reply={r['reply']!r}")
        time.sleep(2)  # stay under free-tier rate limits
    ok = [r for r in results if r["http"] == 200 and r["reply"]]
    print(f"WORKING: {len(ok)}/{len(results)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
