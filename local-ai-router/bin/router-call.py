#!/usr/bin/env python3
"""Authenticated call to the ai-router worker via the vault credential.

Usage: router-call.py <METHOD> <PATH> [--data @file|--data '{...}'] [--header 'K: V']...
Prints: HTTP status, then the response body.
"""
import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import (
    add_surrogate_to_request,
    read_response_body,
    DynamicCredentialError,
)

BASE = "https://ai-router.cutecity.workers.dev"

# Key lookup order: keyman store -> legacy local file -> vault surrogate.
# The vault entry went stale once and took the lane monitor down with it;
# a file we control is the honest fix. Vault remains as last-resort fallback.
KEYMAN_FILE = os.path.expanduser("~/workspace/keys/ROUTER_KEY")
LOCAL_KEY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".router_key")


def local_bearer():
    for p in (KEYMAN_FILE, LOCAL_KEY_FILE):
        try:
            with open(p) as f:
                k = f.read().strip()
            if k:
                return k
        except OSError:
            continue
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("method")
    ap.add_argument("path")
    ap.add_argument("--data", default=None)
    ap.add_argument("--header", action="append", default=[])
    ap.add_argument("--full", action="store_true",
                    help="print the full response body (default truncates at 4000 chars)")
    args = ap.parse_args()

    data = None
    if args.data:
        raw = args.data[1:] if args.data.startswith("@") else None
        data = open(raw, "rb").read() if raw else args.data.encode("utf-8")

    req = urllib.request.Request(BASE + args.path, data=data, method=args.method.upper())
    req.add_header("User-Agent", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36")
    for h in args.header:
        k, _, v = h.partition(":")
        req.add_header(k.strip(), v.strip())
    if data:
        req.add_header("Content-Type", "application/json")
    key = local_bearer()
    if key:
        req.add_header("Authorization", "Bearer " + key)
    else:
        try:
            add_surrogate_to_request(
                req,
                "custom.ai-router",
                entry_name="access_token",
                allowed_hosts=["ai-router.cutecity.workers.dev"],
            )
        except DynamicCredentialError as e:
            print(f"CREDENTIAL_ERROR: {e}", file=sys.stderr)
            return 2

    t0, c0 = time.perf_counter(), time.process_time()
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = read_response_body(resp)
            print(f"HTTP {resp.status}")
            text = body.decode("utf-8", errors="replace")
            print(text if args.full else text[:4000])
            _emit_router(args, body, "verified", t0, c0, resp.status)
            return 0
    except urllib.error.HTTPError as e:
        try:
            eb = e.read().decode("utf-8", errors="replace")[:2000]
        except Exception:
            eb = "<unreadable>"
        print(f"HTTP {e.code}\n{eb}", file=sys.stderr)
        _emit_router(args, None, "failed", t0, c0, e.code)
        return 1
    except Exception as e:
        print(f"REQUEST_ERROR: {e}", file=sys.stderr)
        _emit_router(args, None, "failed", t0, c0, None)
        return 1


_INSTRUMENT = None


def _emit_router(args, body, outcome, t0, c0, http_status):
    """One P1-schema cost event per router call (Abolish Lane B).

    Emitter is the canonical abolish-bureaucracy/instrumentation/
    instrument.py; guarded — a telemetry failure is a stderr note and
    never breaks the call. Tokens come from the response's own `usage`
    block when the worker returns one; otherwise null (never estimated).
    """
    global _INSTRUMENT
    try:
        if _INSTRUMENT is None:
            sys.path.insert(0, os.path.expanduser(
                "~/workspace/abolish-bureaucracy/instrumentation"))
            from instrument import Instrument
            _INSTRUMENT = Instrument(
                task_id=os.environ.get("ABOLISH_TASK_ID", "ai-router-call"),
                entry_point="custom-skills/local-ai-router/bin/router-call.py",
                tier="L5")
        usage = {}
        if body:
            try:
                usage = json.loads(body).get("usage") or {}
            except Exception:
                usage = {}
        _INSTRUMENT.emit(
            "api_call", kind="event", outcome=outcome, api_calls=1,
            tokens_in=usage.get("prompt_tokens"),
            tokens_out=usage.get("completion_tokens"),
            wall_s=round(time.perf_counter() - t0, 6),
            cpu_s=round(time.process_time() - c0, 6),
            provider="ai-router", method=args.method.upper(),
            path=args.path, http_status=http_status)
    except Exception as ex:
        print(f"router telemetry emit failed: {ex}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
