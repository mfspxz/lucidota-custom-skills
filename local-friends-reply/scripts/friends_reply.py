#!/usr/bin/env python3
"""Friends-reply workflow helpers: pending queue, draft validation, flirt gate, graph triples.

Policy source: ~/workspace/friends-graph/REPLY-POLICY.md (ordered Nov 18, 2026,
runs through Nov 25, 2026). This script enforces the policy hard rules
fail-closed. Voice and judgment stay with the agent.

Usage:
  friends_reply.py pending [--state-dir DIR]
  friends_reply.py validate-draft --cid CID --draft-file FILE [--flirt-confirmed]
  friends_reply.py flirt-gate --cid CID --sender NAME [--confirmed] [--state-dir DIR]
  friends_reply.py graph-add --graph FILE --subject S --verb V --object O \
      --state proven|claimed|unknown --source SRC
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone

FRIENDS_DIR = os.path.expanduser("~/workspace/friends-graph")
STATE_DIR = os.path.join(FRIENDS_DIR, "state")
END_DATE = "2026-11-25"
PHONE = "236-979-8735"

THREADS = {
    "cid.g.7860274597430152": {
        "name": "Keri Snider",
        "mode": "light, warm, chatty",
        "fuel": "Toronto, CBC MarComms secondment, mum Isabelle just turned 75, "
                "Cabbagetown Halloween record (947 trick-or-treaters). "
                "She said love you first, warmth back is fine.",
    },
    "cid.g.775893374841105": {
        "name": "Ken Butler",
        "mode": "light, warm, chatty",
        "fuel": "Salt Spring Island DJ (djlatterdaysaint), Wicked Woods festival, "
                "asked about a tattoo Oct 20. Trailer-park rust project. "
                "Lost Fatrick Patrick and Mr Mikko Myagi recently, "
                "do not bring it up unless he does.",
    },
    "cid.g.2867278410148481": {
        "name": "Andrew Be (Andrew Bankley)",
        "mode": "light, warm, chatty",
        "fuel": "Vancouver photographer, lived in Brazil, Party Andrew, "
                "email fluidphoto73@hotmail.com. Sends reels. Oct 10 he said "
                "call Rob about Zack's stuff, which Rob is still unknown, "
                "ask if it comes up naturally.",
    },
    "cid.g.2001096243919316": {
        "name": "Isla Rose",
        "mode": "deeper, ask her questions, get her talking",
        "fuel": "Almost nothing known, not a FB friend, single Hey yo Oct 28. "
                "Learn who she is through the conversation. Ask, do not assume.",
    },
    "cid.g.8403815496394764": {
        "name": "Julia Mercedes Barros",
        "mode": "deeper, ask her questions, get her talking",
        "fuel": "Moved to Vancouver Jul 2026, new job, new place, nesting, "
                "cats Milo and Meemo, dog bubba. Shambhala outreach. "
                "She was worried about his health, reassurance landed, "
                "now ask about HER: the job, the place, the cats.",
    },
}

TRAUMA_PHRASES = [
    "homeless", "sleeping rough", "no fixed address", "living on the street",
    "phone was stolen", "my phone got stolen", "stolen phone", "got robbed",
    "my phone was taken", "no phone",
]
KNOWN_ADDRESSES = ["5490 ash", "927 surrey"]
MEDIA_CLAIMS = [
    "saw your photo", "saw the photo", "nice pic", "cute photo", "great photo",
    "loved the photo", "heard your voice note", "listened to your voice note",
    "nice voice note", "saw your reel", "watched your reel",
]
ADDRESS_RE = re.compile(r"\b\d{1,6}\s+[A-Za-z]+ (St|Street|Ave|Avenue|Rd|Road|Blvd|Dr|Drive|Cres|Way)\b")
POSTAL_RE = re.compile(r"\b[A-Za-z]\d[A-Za-z]\s?\d[A-Za-z]\d\b")
PHONE_RE = re.compile(r"\b(\+?1[-. ]?)?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
MAX_MESSAGES = 2
MAX_CHARS = 500
STATES = ("proven", "claimed", "unknown")


def fail(msg, code=1):
    print(f"friends_reply: ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def check_expiry():
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if today > END_DATE:
        fail(f"friends-reply workflow expired {END_DATE} (today {today}); no replies")


def cmd_pending(args):
    state_dir = args.state_dir
    pending_path = os.path.join(state_dir, "pending.jsonl")
    water_path = os.path.join(state_dir, "last-seen.json")
    entries = []
    if os.path.exists(pending_path):
        with open(pending_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
    water = {}
    if os.path.exists(water_path):
        with open(water_path, encoding="utf-8") as f:
            water = json.load(f)
    if not entries:
        print("no pending replies")
        return 0
    for e in entries:
        cid = e.get("cid", "")
        t = THREADS.get(cid, {"name": e.get("sender_name", "?"), "mode": "?",
                              "fuel": "unknown thread"})
        ts = e.get("timestamp", 0)
        when = datetime.fromtimestamp(ts / 1000, tz=timezone.utc).isoformat() if ts else "?"
        mark = water.get(cid, 0)
        seen = "at watermark" if ts and ts <= mark else "newer than watermark"
        print(f"--- {t['name']} ({cid}) [{t['mode']}] ---")
        print(f"fuel: {t['fuel']}")
        print(f"inbound {when} ({seen}): {e.get('body', '')}")
    print(f"\n{len(entries)} pending entries")
    return 0


def cmd_validate_draft(args):
    check_expiry()
    if args.cid not in THREADS:
        fail(f"cid {args.cid} is not one of the five friends threads")
    with open(args.draft_file, encoding="utf-8") as f:
        text = f.read()
    messages = [ln for ln in text.splitlines() if ln.strip()]
    if not messages:
        fail("draft file is empty")
    if len(messages) > MAX_MESSAGES:
        fail(f"draft has {len(messages)} messages, max is {MAX_MESSAGES}")
    for i, msg in enumerate(messages, 1):
        if len(msg) > MAX_CHARS:
            fail(f"message {i} is {len(msg)} chars, max is {MAX_CHARS}")
        low = msg.lower()
        for phrase in TRAUMA_PHRASES:
            if phrase in low:
                fail(f"message {i} contains trauma-dump phrase: {phrase!r}")
        for addr in KNOWN_ADDRESSES:
            if addr in low:
                fail(f"message {i} shares his address: {addr!r}")
        if ADDRESS_RE.search(msg):
            fail(f"message {i} contains a street address pattern")
        if POSTAL_RE.search(msg):
            fail(f"message {i} contains a postal code pattern")
        for claim in MEDIA_CLAIMS:
            if claim in low:
                fail(f"message {i} claims to have seen or heard media: {claim!r}")
        if PHONE_RE.search(msg) and not args.flirt_confirmed:
            fail(f"message {i} contains a phone number without --flirt-confirmed")
    t = THREADS[args.cid]
    print(f"VALID: {len(messages)} message(s) for {t['name']} ({t['mode']})")
    return 0


def cmd_flirt_gate(args):
    check_expiry()
    if args.cid not in THREADS:
        fail(f"cid {args.cid} is not one of the five friends threads")
    if not args.confirmed:
        print("FLIRT RULE BAR (do not share the number unless every part holds):")
        print("  her messages are unmistakably, strongly flirtatious,")
        print("  pointed directly at Zack, not just warm or friendly,")
        print("  super obvious. When in doubt, escalate to Zack instead.")
        print("Re-run with --confirmed only when the bar is met.")
        return 2
    state_dir = args.state_dir
    os.makedirs(state_dir, exist_ok=True)
    record = {
        "cid": args.cid,
        "sender": args.sender,
        "ts": datetime.now(timezone.utc).isoformat(),
        "action": "number_handoff",
    }
    with open(os.path.join(state_dir, "flirt-handoffs.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print(f"handoff text for {args.sender}: text me \u2014 {PHONE}")
    print("recorded to flirt-handoffs.jsonl; report it to Zack right away")
    return 0


def cmd_graph_add(args):
    if args.state not in STATES:
        fail(f"state must be one of {STATES}, got {args.state!r}")
    with open(args.graph, encoding="utf-8") as f:
        graph = json.load(f)
    triples = graph.get("triples")
    if not isinstance(triples, list):
        fail(f"{args.graph} has no triples list")
    triple = [args.subject, args.verb, args.object, args.state]
    tid = hashlib.sha256(
        json.dumps(triple, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if triple in triples:
        print(f"already present: {triple} id={tid[:16]}")
        return 0
    triples.append(triple)
    with open(args.graph, "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=1)
        f.write("\n")
    print(f"added: {triple} id={tid[:16]} source={args.source} "
          f"triples={len(triples)}")
    return 0


def main():
    p = argparse.ArgumentParser(prog="friends_reply")
    sub = p.add_subparsers(dest="cmd", required=True)

    pp = sub.add_parser("pending")
    pp.add_argument("--state-dir", default=STATE_DIR)
    pp.set_defaults(fn=cmd_pending)

    pv = sub.add_parser("validate-draft")
    pv.add_argument("--cid", required=True)
    pv.add_argument("--draft-file", required=True)
    pv.add_argument("--flirt-confirmed", action="store_true")
    pv.set_defaults(fn=cmd_validate_draft)

    pf = sub.add_parser("flirt-gate")
    pf.add_argument("--cid", required=True)
    pf.add_argument("--sender", required=True)
    pf.add_argument("--confirmed", action="store_true")
    pf.add_argument("--state-dir", default=STATE_DIR)
    pf.set_defaults(fn=cmd_flirt_gate)

    pg = sub.add_parser("graph-add")
    pg.add_argument("--graph", required=True)
    pg.add_argument("--subject", required=True)
    pg.add_argument("--verb", required=True)
    pg.add_argument("--object", required=True)
    pg.add_argument("--state", required=True)
    pg.add_argument("--source", required=True)
    pg.set_defaults(fn=cmd_graph_add)

    args = p.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
