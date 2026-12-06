#!/usr/bin/env python3
"""mistral_router.py — free-model cycling router for Mistral La Plateforme.

Extends bin/mistral.py (same keyman auth path, same stdlib-only footprint)
into a quota-riding router over ALL free models named in its config:

  * per-model token-bucket limiters riding at the configured limits,
    scaled by a configurable headroom factor (default 0.95);
  * least-loaded cycling across every enabled model (ties: round-robin);
  * on HTTP 429 the model is parked until its reset (Retry-After /
    ratelimit reset headers honoured; the measured Mistral free-tier 429
    carries neither, so the default strategy parks to the next minute
    boundary) and the request fails over to the next model transparently;
    on a 200 whose ratelimit-remaining header reads 0 the model's bucket
    is drained to match the server's stated window (server truth wins
    over config) instead of parking — remaining==0 after a success is
    the normal state at the edge;
  * usage state (per-model counters, token totals, park deadlines) is
    persisted to a JSON state file after every request, so a restart
    never double-spends the edge or un-parks a model early.

Limits come ONLY from the config file — nothing is hardcoded here.
Default config: ../router-config.json (override with --config).

Usage:
  mistral_router.py serve [--config PATH] [--host H] [--port N] [--pidfile P]
  mistral_router.py chat "prompt" [--model ID|auto] [--max-tokens N]
                          [--system TEXT] [--config PATH]
  mistral_router.py stats [--config PATH]
  mistral_router.py models [--config PATH]

HTTP surface (OpenAI-compatible):
  POST /v1/chat/completions   model "auto"/absent = router picks; a named
                              configured model is pinned (limiter applies)
  GET  /v1/models             configured models + live status
  GET  /stats                 counters, bucket levels, park deadlines
  GET  /health                {"ok": true, ...}

The API key is fetched via keyman (MISTRAL_KEY) exactly like mistral.py,
held in process memory only, never printed or logged, and the
Authorization header is sent ONLY to api.mistral.ai (a per-model base_url
override, e.g. a test stub, never receives the key).
"""
import email.utils
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CONFIG = os.path.normpath(os.path.join(HERE, "..", "router-config.json"))
KEYMAN = "/home/hatch/workspace/bin/keyman.py"
KEY_NAME = "MISTRAL_KEY"
API_HOST = "api.mistral.ai"
DEFAULT_BASE = "https://api.mistral.ai/v1"


# ---------------------------------------------------------------- key auth

_key_cache = None
_key_lock = threading.Lock()


def api_key():
    global _key_cache
    with _key_lock:
        if _key_cache is None:
            out = subprocess.run(
                [KEYMAN, "get", KEY_NAME],
                capture_output=True, text=True, check=True,
            )
            _key_cache = out.stdout.strip()
    return _key_cache


# ---------------------------------------------------------------- buckets

class Bucket:
    """Continuous-refill token bucket. capacity/refill already headroom-scaled."""

    def __init__(self, capacity, refill_per_sec):
        self.capacity = max(float(capacity), 0.0)
        self.rate = max(float(refill_per_sec), 0.0)
        self.tokens = self.capacity
        self.updated = time.monotonic()

    def refill(self):
        now = time.monotonic()
        if self.rate > 0:
            self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
        self.updated = now

    def level(self):
        self.refill()
        return self.tokens

    def time_until(self, n=1.0):
        self.refill()
        if self.tokens >= n:
            return 0.0
        if self.rate <= 0:
            return float("inf")
        return (n - self.tokens) / self.rate

    def take(self, n=1.0):
        self.refill()
        if self.tokens >= n:
            self.tokens -= n
            return True
        return False


# ---------------------------------------------------------------- model

class Model:
    def __init__(self, cfg):
        self.id = cfg["id"]
        self.enabled = bool(cfg.get("enabled", True))
        self.rpm = float(cfg.get("rpm", 0))
        self.tpm = cfg.get("tpm")  # None = token bucket disabled
        self.base_url = cfg.get("base_url", DEFAULT_BASE).rstrip("/")
        self.note = cfg.get("note", "")
        self.req_bucket = None
        self.tok_bucket = None
        self.window = []  # epoch timestamps of attempts, pruned to 60 s
        self.header_drains = 0  # in-memory: bucket syncs to server-stated 0
        # persisted counters
        self.requests = 0
        self.served = 0
        self.http429 = 0
        self.failovers_in = 0
        self.tokens_total = 0
        self.parked_until = 0.0
        self.last_status = None

    def arm_buckets(self, headroom):
        eff_rpm = self.rpm * headroom
        self.req_bucket = Bucket(eff_rpm, eff_rpm / 60.0)
        if self.tpm:
            eff_tpm = float(self.tpm) * headroom
            self.tok_bucket = Bucket(eff_tpm, eff_tpm / 60.0)

    def parked(self, now=None):
        return self.parked_until > (now or time.time())

    def load_ratio(self, now):
        self.window = [t for t in self.window if now - t < 60.0]
        eff = self.rpm or 1.0
        return len(self.window) / eff


# ---------------------------------------------------------------- state

class State:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.totals = {"requests": 0, "served": 0, "failovers": 0, "http429": 0}
        self.models = {}
        self.write_errors = 0
        self.last_write_error = None

    def load(self):
        try:
            with open(self.path) as f:
                data = json.load(f)
        except (OSError, ValueError):
            return
        self.totals.update(data.get("totals", {}))
        self.models = data.get("models", {})

    def apply_to(self, models):
        for m in models:
            s = self.models.get(m.id)
            if not s:
                continue
            m.requests = s.get("requests", 0)
            m.served = s.get("served", 0)
            m.http429 = s.get("http429", 0)
            m.failovers_in = s.get("failovers_in", 0)
            m.tokens_total = s.get("tokens_total", 0)
            m.parked_until = s.get("parked_until", 0.0)
            m.last_status = s.get("last_status")

    def snapshot_from(self, models, totals):
        with self.lock:
            self.totals = dict(totals)
            self.models = {
                m.id: {
                    "requests": m.requests,
                    "served": m.served,
                    "http429": m.http429,
                    "failovers_in": m.failovers_in,
                    "tokens_total": m.tokens_total,
                    "parked_until": m.parked_until,
                    "last_status": m.last_status,
                }
                for m in models
            }
            data = {
                "version": 1,
                "updated_at": time.time(),
                "totals": self.totals,
                "models": self.models,
                "persist_write_errors": self.write_errors,
                "persist_last_write_error": self.last_write_error,
            }
            if self.path:
                try:
                    tmp = self.path + ".tmp"
                    with open(tmp, "w") as f:
                        json.dump(data, f, indent=1, sort_keys=True)
                    os.replace(tmp, self.path)
                except OSError as e:
                    # A state-write failure must never fail a chat request:
                    # counters stay live in memory, the error is counted and
                    # surfaced via /stats, and the next request retries.
                    self.write_errors += 1
                    self.last_write_error = str(e)
                    data["persist_write_errors"] = self.write_errors
                    data["persist_last_write_error"] = self.last_write_error
            return data


# ---------------------------------------------------------------- router

class RouterBusy(Exception):
    def __init__(self, retry_after):
        self.retry_after = retry_after


class Router:
    def __init__(self, config_path):
        with open(config_path) as f:
            cfg = json.load(f)
        self.config_path = config_path
        self.headroom = float(cfg.get("headroom", 0.95))
        self.park_strategy = cfg.get("park_strategy", "minute_boundary")
        self.park_default = float(cfg.get("park_seconds_default", 60))
        self.park_max = float(cfg.get("park_seconds_max", 3600))
        self.max_wait = float(cfg.get("max_wait_seconds", 65))
        self.timeout = float(cfg.get("upstream_timeout_seconds", 120))
        state_path = cfg.get("state_file") or os.path.join(HERE, "..", "router-state.json")
        self.state = State(os.path.normpath(os.path.expanduser(state_path)))
        self.state.load()
        self.models = [Model(mc) for mc in cfg.get("models", [])]
        for m in self.models:
            m.arm_buckets(self.headroom)
        self.state.apply_to(self.models)
        self.by_id = {m.id: m for m in self.models}
        self.lock = threading.Lock()
        self.rr = 0  # round-robin tiebreak cursor
        self.totals = dict(self.state.totals)
        self.started_at = time.time()

    # -- persistence ----------------------------------------------------
    def persist(self):
        self.state.snapshot_from(self.models, self.totals)

    # -- selection --------------------------------------------------------
    def _candidates(self, exclude, now):
        return [
            m for m in self.models
            if m.enabled and m.id not in exclude and not m.parked(now)
        ]

    def _select(self, exclude, now):
        cands = self._candidates(exclude, now)
        if not cands:
            return None
        with_tokens = [m for m in cands if m.req_bucket.level() >= 1.0]
        pool = with_tokens or cands
        best = min(m.load_ratio(now) for m in pool)
        tied = [m for m in pool if abs(m.load_ratio(now) - best) < 1e-9]
        if len(tied) == 1:
            return tied[0]
        pick = tied[self.rr % len(tied)]
        self.rr += 1
        return pick

    def _acquire(self, model, est_tokens):
        """Wait (bounded by max_wait) for bucket capacity, then charge it."""
        deadline = time.monotonic() + self.max_wait
        while True:
            with self.lock:
                wait_req = model.req_bucket.time_until(1.0)
                wait_tok = 0.0
                if model.tok_bucket is not None:
                    wait_tok = model.tok_bucket.time_until(est_tokens)
                wait = max(wait_req, wait_tok)
                if wait <= 0:
                    model.req_bucket.take(1.0)
                    if model.tok_bucket is not None:
                        model.tok_bucket.take(est_tokens)
                    return
            if time.monotonic() + wait > deadline:
                raise RouterBusy(max(wait, 1.0))
            time.sleep(min(wait, 0.25))

    def _earliest_unpark(self, exclude, pinned=None):
        now = time.time()
        pool = [pinned] if pinned is not None else self.models
        waits = [
            m.parked_until - now
            for m in pool
            if m is not None and m.enabled and m.id not in exclude and m.parked_until > now
        ]
        return min(waits) if waits else None

    # -- parking ----------------------------------------------------------
    def _park_seconds(self, headers):
        ra = headers.get("retry-after") or headers.get("Retry-After")
        if ra:
            try:
                return min(float(ra), self.park_max)
            except (TypeError, ValueError):
                try:
                    dt = email.utils.parsedate_to_datetime(ra)
                    return min(max(dt.timestamp() - time.time(), 1.0), self.park_max)
                except Exception:
                    pass
        for name, val in headers.items():
            ln = name.lower()
            if "ratelimit" in ln and "reset" in ln:
                try:
                    secs = float(val)
                except (TypeError, ValueError):
                    continue
                # reset may be epoch seconds or a duration; treat >now as epoch
                if secs > time.time():
                    secs = secs - time.time()
                return min(max(secs, 1.0), self.park_max)
        if self.park_strategy == "minute_boundary":
            # Measured Mistral free-tier shape (probe 2026-11-24): 429 code
            # 1300 with NO Retry-After; the request window resets at the
            # next minute boundary. Park until just past it.
            now = time.time()
            return min((60.0 - (now % 60.0)) + 1.0, self.park_max)
        return self.park_default

    def _sync_buckets(self, model, headers):
        """Sync a model's buckets to the server's stated remaining allowance
        after a 200. Measured Mistral shape: x-ratelimit-remaining-req-minute
        hits 0 on the 2nd successful call of a minute — that is the normal
        state at the edge, NOT a park signal. Server truth wins over config:
        drain the matching bucket to 0 and let its refill schedule pace the
        next call. (Parking is reserved for actual 429 responses.)"""
        for name, val in headers.items():
            ln = name.lower()
            if "ratelimit" not in ln or "remaining" not in ln:
                continue
            try:
                fval = float(val)
            except (TypeError, ValueError):
                continue
            if fval > 0:
                continue
            if "req" in ln:
                model.req_bucket.tokens = 0.0
                model.req_bucket.updated = time.monotonic()
                model.header_drains += 1
            elif "token" in ln and model.tok_bucket is not None:
                model.tok_bucket.tokens = 0.0
                model.tok_bucket.updated = time.monotonic()
                model.header_drains += 1

    # -- upstream -----------------------------------------------------------
    def _upstream(self, model, payload):
        body = dict(payload)
        body["model"] = model.id
        url = model.base_url + "/chat/completions"
        headers = {"Content-Type": "application/json"}
        if urlparse(url).hostname == API_HOST:
            headers["Authorization"] = f"Bearer {api_key()}"
        req = urllib.request.Request(
            url, data=json.dumps(body).encode(), method="POST", headers=headers
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return resp.status, dict(resp.headers.items()), resp.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers.items()) if e.headers else {}, e.read()
        except Exception as e:  # transport error -> failover-able, status 0
            return 0, {}, json.dumps({"error": {"message": f"transport: {e}"}}).encode()

    # -- main entry ---------------------------------------------------------
    def handle_chat(self, payload):
        """Returns (status, body_bytes, served_model_id_or_None, failovers)."""
        requested = payload.get("model")
        pinned = None
        if requested and requested not in ("auto", "mistral-auto"):
            pinned = self.by_id.get(requested)
            if pinned is None:
                return 400, _err(f"model not in router config: {requested}"), None, 0
            if not pinned.enabled:
                return 400, _err(f"model disabled in router config: {requested}"), None, 0
        messages = payload.get("messages") or []
        est_tokens = sum(len(json.dumps(m)) // 4 + 1 for m in messages)
        est_tokens += int(payload.get("max_tokens") or 0)
        tried = []
        failovers = 0
        while True:
            now = time.time()
            if pinned is not None:
                model = pinned if pinned.id not in tried else None
            else:
                with self.lock:
                    model = self._select(set(tried), now)
            if model is None:
                # Everything is parked (or tried): if the earliest unpark is
                # within the caller's patience, wait it out instead of
                # erroring — a parked model is a scheduled resource, not a
                # failure. Only a wait beyond max_wait earns a 429.
                wait = self._earliest_unpark(set(tried), pinned)
                if wait is not None and wait <= self.max_wait:
                    time.sleep(wait + 0.05)
                    continue
                self.persist()
                return (
                    429,
                    _err("all configured models are parked or exhausted", "rate_limit_exceeded"),
                    None,
                    failovers,
                )
            try:
                self._acquire(model, est_tokens)
            except RouterBusy as b:
                if pinned is not None:
                    self.persist()
                    return (
                        429,
                        _err(f"model {model.id} at its configured limit", "rate_limit_exceeded"),
                        None,
                        failovers,
                    )
                tried.append(model.id)
                continue
            with self.lock:
                model.requests += 1
                model.window.append(time.time())
                self.totals["requests"] += 1
            status, headers, raw = self._upstream(model, payload)
            with self.lock:
                model.last_status = status
                if status == 200:
                    model.served += 1
                    self.totals["served"] += 1
                    if failovers:
                        model.failovers_in += 1
                    try:
                        usage = json.loads(raw).get("usage") or {}
                        model.tokens_total += int(usage.get("total_tokens") or 0)
                    except ValueError:
                        pass
                    self._sync_buckets(model, headers)
                    self.persist()
                    return status, raw, model.id, failovers
                if status == 429:
                    model.http429 += 1
                    self.totals["http429"] += 1
                    model.parked_until = time.time() + self._park_seconds(headers)
                    self.persist()
                    if pinned is not None:
                        return status, raw, model.id, failovers
                    tried.append(model.id)
                    failovers += 1
                    self.totals["failovers"] += 1
                    continue
                if status == 0 or status >= 500:
                    self.persist()
                    if pinned is not None:
                        return (status or 502), raw, model.id, failovers
                    tried.append(model.id)
                    failovers += 1
                    self.totals["failovers"] += 1
                    continue
                # other 4xx: the request itself is at fault — no failover
                self.persist()
                return status, raw, model.id, failovers

    # -- reporting ----------------------------------------------------------
    def stats(self):
        now = time.time()
        with self.lock:
            data = self.state.snapshot_from(self.models, self.totals)
        out = {
            "ok": True,
            "uptime_seconds": round(now - self.started_at, 1),
            "headroom": self.headroom,
            "totals": data["totals"],
            "persist_write_errors": data.get("persist_write_errors", 0),
            "persist_last_write_error": data.get("persist_last_write_error"),
            "models": {},
        }
        for m in self.models:
            out["models"][m.id] = {
                **data["models"][m.id],
                "enabled": m.enabled,
                "configured_rpm": m.rpm,
                "effective_rpm": round(m.rpm * self.headroom, 3),
                "bucket_level": round(m.req_bucket.level(), 3),
                "attempts_last_60s": len([t for t in m.window if now - t < 60.0]),
                "parked": m.parked(now),
                "parked_for_seconds": round(max(m.parked_until - now, 0.0), 1),
                "parked_until_epoch": round(m.parked_until, 1),
                "header_drains": m.header_drains,
            }
        return out

    def models_view(self):
        now = time.time()
        return {
            "object": "list",
            "data": [
                {
                    "id": m.id,
                    "object": "model",
                    "enabled": m.enabled,
                    "parked": m.parked(now),
                    "configured_rpm": m.rpm,
                }
                for m in self.models
            ],
        }


def _err(message, etype="invalid_request_error"):
    return json.dumps({"error": {"message": message, "type": etype}}).encode()


# ---------------------------------------------------------------- HTTP

def make_handler(router):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):  # keep stdout clean; no payloads logged
            pass

        def _send(self, status, body, extra=None):
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/health":
                self._send(200, json.dumps({"ok": True, "ts": time.time()}).encode())
            elif self.path == "/v1/models":
                self._send(200, json.dumps(router.models_view()).encode())
            elif self.path == "/stats":
                self._send(200, json.dumps(router.stats(), indent=1).encode())
            else:
                self._send(404, _err("not found"))

        def do_POST(self):
            if self.path != "/v1/chat/completions":
                self._send(404, _err("not found"))
                return
            try:
                length = int(self.headers.get("Content-Length") or 0)
                payload = json.loads(self.rfile.read(length) or b"{}")
            except ValueError:
                self._send(400, _err("invalid JSON body"))
                return
            status, raw, served, failovers = router.handle_chat(payload)
            extra = {"X-Router-Failovers": str(failovers)}
            if served:
                extra["X-Router-Model"] = served
            self._send(status, raw, extra)

    return Handler


# ---------------------------------------------------------------- CLI

def main(argv):
    args = list(argv)
    config_path = DEFAULT_CONFIG
    if "--config" in args:
        i = args.index("--config")
        config_path = args[i + 1]
        del args[i : i + 2]
    if not args:
        sys.exit(__doc__.strip())
    cmd = args[0]

    if cmd == "models":
        r = Router(config_path)
        print(json.dumps(r.models_view(), indent=1))
        return
    if cmd == "stats":
        r = Router(config_path)
        print(json.dumps(r.stats(), indent=1))
        return
    if cmd == "chat":
        if len(args) < 2:
            sys.exit('usage: mistral_router.py chat "prompt" [--model ID] [--max-tokens N]')
        prompt, model, max_tokens, system = args[1], "auto", 300, None
        i = 2
        while i < len(args):
            if args[i] == "--model" and i + 1 < len(args):
                model = args[i + 1]; i += 2
            elif args[i] == "--max-tokens" and i + 1 < len(args):
                max_tokens = int(args[i + 1]); i += 2
            elif args[i] == "--system" and i + 1 < len(args):
                system = args[i + 1]; i += 2
            else:
                i += 1
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        r = Router(config_path)
        status, raw, served, failovers = r.handle_chat(
            {"model": model, "messages": messages, "max_tokens": max_tokens}
        )
        if status != 200:
            sys.exit(f"router HTTP {status} (served={served}, failovers={failovers}): {raw[:300]!r}")
        out = json.loads(raw)
        try:
            print(out["choices"][0]["message"]["content"])
        except (KeyError, IndexError):
            print(json.dumps(out)[:500])
            sys.exit(1)
        print(f"[router: served by {served}, failovers={failovers}]", file=sys.stderr)
        return
    if cmd == "serve":
        host, port, pidfile = "127.0.0.1", 8737, None
        i = 1
        while i < len(args):
            if args[i] == "--host" and i + 1 < len(args):
                host = args[i + 1]; i += 2
            elif args[i] == "--port" and i + 1 < len(args):
                port = int(args[i + 1]); i += 2
            elif args[i] == "--pidfile" and i + 1 < len(args):
                pidfile = args[i + 1]; i += 2
            else:
                i += 1
        r = Router(config_path)
        if pidfile:
            with open(pidfile, "w") as f:
                f.write(str(os.getpid()))
        server = ThreadingHTTPServer((host, port), make_handler(r))
        print(f"mistral_router listening on http://{host}:{port} (config {config_path})", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        return
    sys.exit(f"unknown command: {cmd}")


if __name__ == "__main__":
    main(sys.argv[1:])
