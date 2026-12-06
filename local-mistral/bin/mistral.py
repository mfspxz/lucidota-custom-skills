#!/usr/bin/env python3
"""mistral.py — Mistral chat via the keyman-stored key. Never prints the key.

Usage:
  mistral.py "prompt" [--model ID] [--max-tokens N] [--system TEXT]

Default model ministral-14b-latest: the biggest model that works on the free
plan (verified 2026-10-10). mistral-small/medium/magistral are 429-gated.
"""
import json
import subprocess
import sys
import urllib.request
import urllib.error

API = "https://api.mistral.ai/v1/chat/completions"
DEFAULT_MODEL = "ministral-14b-latest"


def api_key():
    out = subprocess.run(
        ["/home/hatch/workspace/bin/keyman.py", "get", "MISTRAL_KEY"],
        capture_output=True, text=True, check=True,
    )
    return out.stdout.strip()


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__.strip())
    prompt, model, max_tokens, system = sys.argv[1], DEFAULT_MODEL, 300, None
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
    req = urllib.request.Request(
        API,
        data=json.dumps({"model": model, "messages": messages, "max_tokens": max_tokens}).encode(),
        method="POST",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key()}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            out = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"Mistral HTTP {e.code}: {e.read()[:300]}")
    try:
        print(out["choices"][0]["message"]["content"])
    except (KeyError, IndexError):
        print(json.dumps(out)[:500])
        sys.exit(1)


if __name__ == "__main__":
    main()
