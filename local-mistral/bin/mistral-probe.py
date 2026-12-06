#!/usr/bin/env python3
"""Minimal Mistral inference probe: 1 short completion on mistral-small-latest.

Proves the stored custom.mistral credential can actually serve inference.
Prints only status, model id, and reply length -- never the credential.
"""
import json
import sys
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/templates/skill/bin")
from dynamic_credentials import (
    add_surrogate_to_request,
    read_json_response,
    DynamicCredentialError,
)

ALLOWED = ["api.mistral.ai"]

def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    payload = json.dumps({
        "model": "mistral-small-latest",
        "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
        "max_tokens": 8,
    }).encode()
    req = urllib.request.Request(
        "https://api.mistral.ai/v1/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        add_surrogate_to_request(req, "custom.mistral", allowed_hosts=ALLOWED)
    except DynamicCredentialError as exc:
        print(f"CREDENTIAL_ERROR: {exc}", file=sys.stderr)
        return 2
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            status = resp.status
            body = read_json_response(resp)
    except urllib.error.HTTPError as exc:
        print(f"HTTP {exc.code} on chat/completions", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"REQUEST_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    try:
        choice = body["choices"][0]["message"]["content"]
        usage = body.get("usage", {})
    except (KeyError, IndexError, TypeError):
        print(f"HTTP {status}; unexpected body shape", file=sys.stderr)
        return 1
    print(f"HTTP {status}; model={body.get('model')}; reply={choice!r}; "
          f"tokens={usage.get('total_tokens')}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
