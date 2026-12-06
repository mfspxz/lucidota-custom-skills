#!/usr/bin/env python3
"""Call OpenRouter chat completions via the vault custom.openrouter credential.
Usage: openrouter-call.py --model <id> --prompt <text> [--max-tokens N] [--system S]
Prints the assistant content. Never prints the credential.
Default model: nvidia/nemotron-3-ultra-550b-a55b:free (550B MoE, $0)."""
import argparse
import datetime
import json
import os
import sys
import time
import urllib.request
import urllib.error

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

DEFAULT_MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--system", default=None)
    a = ap.parse_args()

    msgs = []
    if a.system:
        msgs.append({"role": "system", "content": a.system})
    msgs.append({"role": "user", "content": a.prompt})
    body = json.dumps({"model": a.model, "messages": msgs,
                       "max_tokens": a.max_tokens}).encode()
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions", data=body,
        headers={"Content-Type": "application/json",
                 "HTTP-Referer": "https://cutecity.cc", "X-Title": "lucidota"})
    add_surrogate_to_request(req, "custom.openrouter", entry_name="acccess_token",
                             allowed_hosts=["openrouter.ai"])
    prompt_chars = sum(len(m.get("content") or "") for m in msgs)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            out = read_json_response(r)
            http = r.status
    except urllib.error.HTTPError as e:
        _log_call(a.model, None, "error", int((time.time() - t0) * 1000),
                  http=e.code, prompt_chars=prompt_chars,
                  max_tokens=a.max_tokens, error=f"HTTP {e.code}")
        print(f"OPENROUTER_HTTP_{e.code}: {e.read()[:200]}", file=sys.stderr)
        return 1
    except Exception as e:
        _log_call(a.model, None, "error", int((time.time() - t0) * 1000),
                  prompt_chars=prompt_chars, max_tokens=a.max_tokens,
                  error=type(e).__name__)
        raise
    _log_call(a.model, out.get("model"), "ok", int((time.time() - t0) * 1000),
              http=http, prompt_chars=prompt_chars, max_tokens=a.max_tokens,
              usage=out.get("usage"))
    print(out["choices"][0]["message"]["content"])


if __name__ == "__main__":
    sys.exit(main())
