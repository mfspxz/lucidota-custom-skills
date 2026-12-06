#!/usr/bin/env python3
"""Build and validate Tasker Messenger outbox queue files and manifests.

Queue format (exact, per ~/workspace/tasker-messenger/OUTBOX-WORKFLOW.md):
  one draft per line: user_id|||display_name|||text
  lines joined with \\n, NO trailing newline, NO blank lines,
  text is single-line and never contains |||.

Manifest format (outbox.ready): queue filenames, one per line,
NO trailing newline, NO blank lines. Overwritten per batch, never appended.

Fail-closed: any validation failure exits 1 and writes nothing.

Usage:
  outbox_writer.py build --drafts drafts.json --slug 20261118-1630-1 --out-dir DIR
  outbox_writer.py build --drafts drafts.json --out-dir DIR   (slug auto-generated)
  outbox_writer.py manifest --queues slug1.queue slug2.queue --out-dir DIR
  outbox_writer.py validate --queue file.queue
  outbox_writer.py done-check --slug 20261118-1630-1   (checks Drive status/ for .done)
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

OUTBOX_DIR = os.path.expanduser("~/workspace/tasker-messenger/outbox-staging")
STATUS_FOLDER_ID = "1gPmVM3KE38fBZ8XnrvksYkhDPTfYYIep"
GWS_CLI = "/opt/hatch/bin/hatch_gws_cli"

SLUG_RE = re.compile(r"^\d{8}-\d{4}-\d+$")


def fail(msg):
    print(f"outbox_writer: ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def validate_draft(d, i):
    uid = d.get("user_id")
    name = d.get("display_name")
    text = d.get("text")
    if not isinstance(uid, str) or not uid.strip():
        fail(f"draft {i}: user_id must be a non-empty string")
    if "|||" in uid:
        fail(f"draft {i}: user_id must not contain |||")
    if not isinstance(name, str) or not name.strip():
        fail(f"draft {i}: display_name must be a non-empty string")
    if "|||" in name:
        fail(f"draft {i}: display_name must not contain |||")
    if not isinstance(text, str) or not text.strip():
        fail(f"draft {i}: text must be a non-empty string")
    if "\n" in text or "\r" in text:
        fail(f"draft {i}: text must be single-line (no newline characters)")
    if "|||" in text:
        fail(f"draft {i}: text must not contain |||")
    return uid, name, text


def auto_slug(out_dir):
    now = datetime.now(timezone.utc).astimezone()
    base = now.strftime("%Y%m%d-%H%M")
    n = 1
    while True:
        slug = f"{base}-{n}"
        if not os.path.exists(os.path.join(out_dir, slug + ".queue")):
            return slug
        n += 1


def cmd_build(args):
    with open(args.drafts, encoding="utf-8") as f:
        drafts = json.load(f)
    if not isinstance(drafts, list) or not drafts:
        fail("drafts file must be a non-empty JSON list")
    lines = []
    seen = set()
    for i, d in enumerate(drafts):
        uid, name, text = validate_draft(d, i)
        line = f"{uid}|||{name}|||{text}"
        if line in seen:
            fail(f"draft {i}: duplicate of an earlier draft in this batch")
        seen.add(line)
        lines.append(line)
    out_dir = args.out_dir or OUTBOX_DIR
    os.makedirs(out_dir, exist_ok=True)
    slug = args.slug or auto_slug(out_dir)
    if args.slug and not SLUG_RE.match(slug):
        fail(f"slug {slug!r} must match YYYYMMDD-HHMM-N")
    qpath = os.path.join(out_dir, slug + ".queue")
    if os.path.exists(qpath):
        fail(f"queue file already exists: {qpath} (never overwrite a queue)")
    body = "\n".join(lines)  # no trailing newline by construction
    with open(qpath, "w", encoding="utf-8", newline="") as f:
        f.write(body)
    print(f"queue: {qpath} ({len(lines)} drafts, {len(body.encode())} bytes)")
    print(f"slug: {slug}")
    return slug


def cmd_manifest(args):
    out_dir = args.out_dir or OUTBOX_DIR
    os.makedirs(out_dir, exist_ok=True)
    for q in args.queues:
        if not q.endswith(".queue"):
            fail(f"manifest entries must be .queue filenames: {q!r}")
        if not os.path.exists(os.path.join(out_dir, q)):
            fail(f"queue file not in {out_dir}: {q}")
    body = "\n".join(args.queues)  # no trailing newline
    mpath = os.path.join(out_dir, "outbox.ready")
    with open(mpath, "w", encoding="utf-8", newline="") as f:
        f.write(body)
    print(f"manifest: {mpath} ({len(args.queues)} queues)")


def cmd_validate(args):
    with open(args.queue, "rb") as f:
        raw = f.read()
    if raw.endswith(b"\n"):
        fail(f"{args.queue}: trailing newline present (must have none)")
    if b"\r" in raw:
        fail(f"{args.queue}: carriage return present")
    text = raw.decode("utf-8")
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if not line.strip():
            fail(f"{args.queue}: blank line at line {i + 1}")
        parts = line.split("|||")
        if len(parts) != 3:
            fail(f"{args.queue}: line {i + 1} has {len(parts)} |||-fields, expected 3")
        if not all(p.strip() for p in parts):
            fail(f"{args.queue}: line {i + 1} has an empty field")
    print(f"valid: {args.queue} ({len(lines)} drafts)")


def cmd_done_check(args):
    q = f"'{STATUS_FOLDER_ID}' in parents and name = '{args.slug}.done'"
    r = subprocess.run(
        [GWS_CLI, "drive", "files", "list", "--params",
         json.dumps({"q": q, "fields": "files(id,name)"})],
        capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        fail(f"Drive list failed: {r.stderr.strip()[:300]}")
    files = json.loads(r.stdout).get("files", [])
    if files:
        print(f"done: status/{args.slug}.done exists ({files[0]['id']})")
    else:
        print(f"pending: status/{args.slug}.done not found — do not write the next manifest yet")
        sys.exit(2)


def main():
    p = argparse.ArgumentParser(description="Tasker Messenger outbox writer")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build a .queue file from drafts JSON")
    b.add_argument("--drafts", required=True)
    b.add_argument("--slug")
    b.add_argument("--out-dir")
    b.set_defaults(fn=cmd_build)
    m = sub.add_parser("manifest", help="overwrite outbox.ready with queue names")
    m.add_argument("--queues", nargs="+", required=True)
    m.add_argument("--out-dir")
    m.set_defaults(fn=cmd_manifest)
    v = sub.add_parser("validate", help="validate a .queue file byte-exactly")
    v.add_argument("--queue", required=True)
    v.set_defaults(fn=cmd_validate)
    d = sub.add_parser("done-check", help="check Drive status/ for a slug .done file")
    d.add_argument("--slug", required=True)
    d.set_defaults(fn=cmd_done_check)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
