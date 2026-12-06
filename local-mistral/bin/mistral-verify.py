#!/usr/bin/env python3
"""Verify the stored custom.mistral credential against Mistral's API.

GET /v1/models with the authd surrogate bearer credential. Prints only
status and model count -- never the credential value.
"""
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
    req = urllib.request.Request("https://api.mistral.ai/v1/models")
    try:
        add_surrogate_to_request(
            req, "custom.mistral", allowed_hosts=ALLOWED
        )
    except DynamicCredentialError as exc:
        print(f"CREDENTIAL_ERROR: {exc}", file=sys.stderr)
        return 2
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            status = resp.status
            body = read_json_response(resp)
    except Exception as exc:
        print(f"REQUEST_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    models = body.get("data", []) if isinstance(body, dict) else []
    names = [m.get("id", "?") for m in models[:8]]
    print(f"HTTP {status}; models listed: {len(models)}; sample: {', '.join(names)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
