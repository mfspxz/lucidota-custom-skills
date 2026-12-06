#!/usr/bin/env python3
"""Append one entry to ~/ledger/ledger-NNNN.jsonl via the ledger-rs CLI.

Migrated 2026-11-24 (INX-038, cutover batch 1): the old path imported
the Python ledger module and called its write function in-process.
This wrapper now shells to the ledger-rs binary
(~/workspace/ledger-rs/target/release/ledger), whose append contract is
identical (positional JSON entry; the writer recomputes the canonical
content id) and whose ids verify under the same sha256 canonical-JSON
rule (ledger-rs/tests/pyjson_vectors.rs, 4/4). After the append it
verifies the write landed with grep. Never edit or delete ledger rows.

Usage:
  ledger_append.py --actor muse-main --type build --summary "..." --detail "..."
  ledger_append.py --actor muse-main --type note --summary "..." --dry-run
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone

LEDGER_RS = "/home/hatch/workspace/ledger-rs/target/release/ledger"
LEDGER_FILE = "/home/hatch/ledger/ledger-0001.jsonl"


def main():
    ap = argparse.ArgumentParser(description="Append one ledger entry")
    ap.add_argument("--actor", required=True)
    ap.add_argument("--type", dest="etype", required=True)
    ap.add_argument("--summary", required=True)
    ap.add_argument("--detail", default="")
    ap.add_argument("--access", default="private")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    ts = datetime.now(timezone.utc).isoformat()
    entry = {"ts": ts, "actor": args.actor, "type": args.etype,
             "access": args.access, "summary": args.summary,
             "detail": args.detail}
    if args.dry_run:
        print("DRY RUN — entry that would be appended:")
        print(entry)
        return
    r = subprocess.run([LEDGER_RS, json.dumps(entry)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"ledger_append: ERROR: ledger-rs append failed: "
              f"{r.stderr.strip()}", file=sys.stderr)
        sys.exit(1)
    # ledger-rs prints: ok seq=N id=HEX file=ledger-NNNN.jsonl size=B
    eid = ""
    for tok in r.stdout.split():
        if tok.startswith("id="):
            eid = tok[3:]
    if not eid:
        print(f"ledger_append: ERROR: no id in ledger-rs output: "
              f"{r.stdout.strip()}", file=sys.stderr)
        sys.exit(1)
    # verify-after-write with grep, never the memory index
    g = subprocess.run(["grep", "-c", eid, LEDGER_FILE],
                       capture_output=True, text=True)
    n = int(g.stdout.strip() or 0)
    if n < 1:
        print(f"ledger_append: ERROR: id {eid} not found after write",
              file=sys.stderr)
        sys.exit(1)
    print(f"ledger_append: verified id {eid} present ({n} match)")


if __name__ == "__main__":
    main()
