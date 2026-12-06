#!/usr/bin/env python3
"""Job application tracker: a JSONL ledger of targets with receipts.

States: queued -> submitted | blocked | closed | skipped. Only queued records
move, and every move needs its evidence: a submission carries a receipt
(route, confirmation text, application id when shown), a block or close or
skip carries a reason. A target list is never a submission count.

Ids are sha256 of canonical JSON {company, role, url}, stable across runs.
URL dedupe normalizes (strip trailing slash, case-fold host).

Default ledger: ~/workspace/job-hunt-100/applications.jsonl
Target list it imports: ~/workspace/job-hunt-100/targets-2026-10-27.md

Usage:
  job_tracker.py add --company C --role R --url U [--location L] [--route R]
      [--stale-check] [--notes N] [--ledger PATH]
  job_tracker.py submit --id ID --route email|portal --confirmation TEXT
      [--application-id ID] [--ledger PATH]
  job_tracker.py block|close|skip --id ID --reason TEXT [--ledger PATH]
  job_tracker.py scoreboard [--goal N] [--ledger PATH]
  job_tracker.py list [--state S] [--ledger PATH]
  job_tracker.py import-targets --file FILE [--ledger PATH] [--dry-run]
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from urllib.parse import urlparse

DEFAULT_LEDGER = os.path.expanduser("~/workspace/job-hunt-100/applications.jsonl")
STATES = ("queued", "submitted", "blocked", "closed", "skipped")
ROUTES = ("email", "portal", "dm", "board")
ENTRY_RE = re.compile(
    r"^(\d+)\.\s+\*\*(.+?)\*\*\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(https?://\S+)(?:\s*\|\s*(.*))?$"
)


def fail(msg):
    print(f"job_tracker: ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def normalize_url(url):
    p = urlparse(url.strip())
    host = (p.hostname or "").lower()
    path = (p.path or "").rstrip("/")
    netloc = host + (f":{p.port}" if p.port else "")
    return f"{p.scheme}://{netloc}{path}" + (f"?{p.query}" if p.query else "")


def target_id(company, role, url):
    canon = json.dumps({"company": company, "role": role, "url": normalize_url(url)},
                       sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canon.encode()).hexdigest()


def load_ledger(path):
    records = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    records.append(json.loads(line))
    return records


def save_ledger(path, records):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    os.replace(tmp, path)


def resolve(records, prefix):
    matches = [r for r in records if r["id"].startswith(prefix)]
    if not matches:
        fail(f"no record matches id prefix {prefix!r}")
    if len(matches) > 1:
        fail(f"id prefix {prefix!r} matches {len(matches)} records, be more specific")
    return matches[0]


def cmd_add(args):
    if args.route not in ROUTES:
        fail(f"route must be one of {ROUTES}")
    records = load_ledger(args.ledger)
    url = normalize_url(args.url)
    rid = target_id(args.company, args.role, url)
    for r in records:
        if r["id"] == rid:
            print(f"duplicate: already tracked as {r['state']} id={rid[:12]}")
            return 0
        if normalize_url(r["url"]) == url:
            print(f"duplicate URL: already tracked as {r['company']} / {r['role']} "
                  f"({r['state']}) id={r['id'][:12]}")
            return 0
    rec = {
        "id": rid, "company": args.company, "role": args.role, "url": url,
        "location": args.location or "", "route": args.route,
        "state": "queued", "stale_check": bool(args.stale_check),
        "flag": "", "notes": args.notes or "",
        "created": now_iso(), "updated": now_iso(),
        "receipt": None, "reason": None,
    }
    records.append(rec)
    save_ledger(args.ledger, records)
    print(f"added: {args.company} / {args.role} id={rid[:12]} state=queued")
    return 0


def _transition(args, new_state, extra):
    records = load_ledger(args.ledger)
    rec = resolve(records, args.id)
    if rec["state"] != "queued":
        fail(f"{rec['company']} / {rec['role']} is already {rec['state']}, "
             f"cannot move to {new_state}")
    rec["state"] = new_state
    rec["updated"] = now_iso()
    rec.update(extra)
    save_ledger(args.ledger, records)
    print(f"{new_state}: {rec['company']} / {rec['role']} id={rec['id'][:12]}")
    return 0


def cmd_submit(args):
    if args.route not in ("email", "portal"):
        fail("submit route must be email or portal")
    if not args.confirmation.strip():
        fail("submit needs --confirmation text from the confirmation page or email")
    receipt = {
        "route": args.route,
        "confirmation": args.confirmation,
        "application_id": args.application_id or "",
        "submitted_at": now_iso(),
    }
    return _transition(args, "submitted", {"receipt": receipt})


def cmd_block(args):
    return _transition(args, "blocked", {"reason": args.reason})


def cmd_close(args):
    return _transition(args, "closed", {"reason": args.reason})


def cmd_skip(args):
    return _transition(args, "skipped", {"reason": args.reason})


def cmd_scoreboard(args):
    records = load_ledger(args.ledger)
    counts = {s: 0 for s in STATES}
    for r in records:
        counts[r["state"]] += 1
    queued_stale = sum(1 for r in records
                       if r["state"] == "queued" and r.get("stale_check"))
    print(f"ledger: {args.ledger}")
    print(f"total targets: {len(records)}")
    for s in STATES:
        print(f"  {s}: {counts[s]}")
    print(f"submitted vs goal {args.goal}: {counts['submitted']}/{args.goal}")
    print(f"queued needing a stale-check first: {queued_stale}")
    blocked = [r for r in records if r["state"] == "blocked"]
    if blocked:
        print("blocked:")
        for r in blocked:
            print(f"  {r['company']} / {r['role']}: {r.get('reason', '')}")
    return 0


def cmd_list(args):
    records = load_ledger(args.ledger)
    if args.state:
        if args.state not in STATES:
            fail(f"state must be one of {STATES}")
        records = [r for r in records if r["state"] == args.state]
    for r in records:
        stale = " STALE-CHECK" if r.get("stale_check") else ""
        print(f"{r['id'][:12]} [{r['state']}] {r['company']} / {r['role']}"
              f" | {r['url']}{stale}")
    print(f"\n{len(records)} records")
    return 0


def parse_targets_file(path):
    parsed, failed = [], []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            m = ENTRY_RE.match(line)
            if not m:
                if re.match(r"^\d+\.\s", line):
                    failed.append(line[:120])
                continue
            _, bold, location, route_raw, url, notes = m.groups()
            notes = notes or ""
            if " \u2014 " in bold:
                company, role = bold.split(" \u2014 ", 1)
            else:
                company, role = bold, ""
            route = route_raw.strip().lower()
            route = {"portal": "portal", "dm": "dm",
                     "company/board page": "board"}.get(route, "portal")
            parsed.append({
                "company": company.strip(), "role": role.strip(),
                "location": location.strip(), "route": route,
                "url": url.strip(), "notes": notes.strip(),
                "stale_check": "STALE-CHECK" in line,
                "flag": "FLAG" in line,
            })
    return parsed, failed


def cmd_import_targets(args):
    parsed, failed = parse_targets_file(args.file)
    print(f"parsed {len(parsed)} targets, {len(failed)} unparsable entry lines")
    for line in failed:
        print(f"  FAILED: {line}")
    if failed:
        fail("refusing to import with unparsable entries; fix the parser first")
    if args.dry_run:
        print("dry run, nothing written")
        return 0
    records = load_ledger(args.ledger)
    seen = {r["id"] for r in records}
    added = 0
    for t in parsed:
        rid = target_id(t["company"], t["role"], t["url"])
        if rid in seen:
            continue
        seen.add(rid)
        records.append({
            "id": rid, "company": t["company"], "role": t["role"],
            "url": normalize_url(t["url"]), "location": t["location"],
            "route": t["route"], "state": "queued",
            "stale_check": t["stale_check"], "flag": "FLAG" if t["flag"] else "",
            "notes": t["notes"], "created": now_iso(), "updated": now_iso(),
            "receipt": None, "reason": None,
        })
        added += 1
    save_ledger(args.ledger, records)
    print(f"imported {added} new targets, {len(records)} total in ledger")
    return 0


def main():
    p = argparse.ArgumentParser(prog="job_tracker")
    p.add_argument("--ledger", default=DEFAULT_LEDGER)
    sub = p.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("add")
    pa.add_argument("--company", required=True)
    pa.add_argument("--role", required=True)
    pa.add_argument("--url", required=True)
    pa.add_argument("--location", default="")
    pa.add_argument("--route", default="portal")
    pa.add_argument("--stale-check", action="store_true")
    pa.add_argument("--notes", default="")
    pa.set_defaults(fn=cmd_add)

    ps = sub.add_parser("submit")
    ps.add_argument("--id", required=True)
    ps.add_argument("--route", required=True)
    ps.add_argument("--confirmation", required=True)
    ps.add_argument("--application-id", default="")
    ps.set_defaults(fn=cmd_submit)

    for name, fn in (("block", cmd_block), ("close", cmd_close), ("skip", cmd_skip)):
        px = sub.add_parser(name)
        px.add_argument("--id", required=True)
        px.add_argument("--reason", required=True)
        px.set_defaults(fn=fn)

    pb = sub.add_parser("scoreboard")
    pb.add_argument("--goal", type=int, default=100)
    pb.set_defaults(fn=cmd_scoreboard)

    pl = sub.add_parser("list")
    pl.add_argument("--state", default="")
    pl.set_defaults(fn=cmd_list)

    pi = sub.add_parser("import-targets")
    pi.add_argument("--file", required=True)
    pi.add_argument("--dry-run", action="store_true")
    pi.set_defaults(fn=cmd_import_targets)

    args = p.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
