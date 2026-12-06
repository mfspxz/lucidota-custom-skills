#!/usr/bin/env python3
"""openrouter.py — OpenRouter chat via the keyman-stored key. Never prints the key.

Usage:
  openrouter.py models [--free-only]     # list model ids
  openrouter.py "prompt" [--model ID] [--max-tokens N] [--system TEXT]

Default model is a free-tier model. Free tier: 50 req/day on :free models
(account has $0 purchased credits; 1000/day needs $10+ credits).
Some free models are reasoning models: the CLI prefers message.content and
falls back to the reasoning text when content is null.
"""
import datetime
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import urllib.error

API = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "liquid/lfm-3-1.7b:free"

LOG_PATH = os.path.expanduser("~/workspace/openrouter-usage/calls.jsonl")


def _log_call(model, model_returned, status, latency_ms, http=None,
              prompt_chars=None, max_tokens=None, usage=None, error=None,
              endpoint=None):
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
        if endpoint:
            rec["endpoint"] = endpoint
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception:
        pass  # a logging failure must never break the call path
HEADERS = {
    "Content-Type": "application/json",
    "HTTP-Referer": "https://cutecity.cc",
    "X-Title": "lucidota",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
}


def api_key():
    out = subprocess.run(
        ["/home/hatch/workspace/bin/keyman.py", "get", "OPENROUTER_KEY"],
        capture_output=True, text=True, check=True,
    )
    return out.stdout.strip()


def call(method, path, payload=None):
    req = urllib.request.Request(
        API + path,
        data=json.dumps(payload).encode() if payload is not None else None,
        method=method,
        headers={**HEADERS, "Authorization": f"Bearer {api_key()}"},
    )
    model = (payload or {}).get("model")
    prompt_chars = None
    if payload and payload.get("messages"):
        prompt_chars = sum(len(m.get("content") or "")
                           for m in payload["messages"])
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            out = json.loads(resp.read())
            http = resp.status
    except urllib.error.HTTPError as e:
        _log_call(model, None, "error", int((time.time() - t0) * 1000),
                  http=e.code, prompt_chars=prompt_chars,
                  max_tokens=(payload or {}).get("max_tokens"),
                  error=f"HTTP {e.code}", endpoint=path)
        sys.exit(f"OpenRouter HTTP {e.code}: {e.read()[:300]}")
    except Exception as e:
        _log_call(model, None, "error", int((time.time() - t0) * 1000),
                  prompt_chars=prompt_chars,
                  max_tokens=(payload or {}).get("max_tokens"),
                  error=type(e).__name__, endpoint=path)
        raise
    _log_call(model, out.get("model") if isinstance(out, dict) else None,
              "ok", int((time.time() - t0) * 1000), http=http,
              prompt_chars=prompt_chars,
              max_tokens=(payload or {}).get("max_tokens"),
              usage=out.get("usage") if isinstance(out, dict) else None,
              endpoint=path)
    return out


def cmd_models(free_only):
    out = call("GET", "/models")
    for m in sorted(out.get("data", []), key=lambda x: x.get("id", "")):
        mid = m["id"]
        if free_only and ":free" not in mid:
            continue
        print(mid)


def strip_think(text):
    if not text:
        return ""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__.strip())
    if sys.argv[1] == "models":
        cmd_models("--free-only" in sys.argv[2:])
        return
    prompt, model, max_tokens, system = sys.argv[1], DEFAULT_MODEL, 512, None
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--model" and i + 1 < len(sys.argv):
            model = sys.argv[i + 1]; i += 2
        elif sys.argv[i] == "--max-tokens" and i + 1 < len(sys.argv):
            max_tokens = int(sys.argv[i + 1]); i += 2
        elif sys.argv[i] == "--system" and i + 1 < len(sys.argv):
            system = sys.argv[i + 1]; i += 2
        else:
            i += 1
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    out = call("POST", "/chat/completions", {
        "model": model, "messages": messages, "max_tokens": max_tokens,
    })
    try:
        msg = out["choices"][0]["message"]
        text = msg.get("content") or msg.get("reasoning") or ""
        print(strip_think(text))
    except (KeyError, IndexError):
        print(json.dumps(out)[:500])
        sys.exit(1)


if __name__ == "__main__":
    main()
