#!/usr/bin/env python3
"""Search the raw Drive inventory by NAME field, full depth, with
transposition-tolerant matching (the standing SEARCH PROTOCOL).

Why this exists: literal matching missed CCTC_Complete_Business_Package
for "CTCC" (transposed acronym), and raw-line grep false-positives on
file IDs. This script matches on the NAME field only, scans the whole
96,825-row inventory back to the beginning, and reports both timestamps
(createdTime AND modifiedTime) because the May 11-12 bulk upload means
"May" files are often Feb-Apr content.

Modes:
  --exact TERM     case-insensitive substring on the name
  --tokens T1 T2   every token must appear in the name (case-insensitive)
  --fuzzy TERM     token-level match: a name token matches when it equals
                   the query token or has edit distance <= 2 (for query
                   tokens of 6 chars or fewer; longer tokens use distance
                   <= 3). Catches CTCC vs CCTC style transpositions.
  --ext EXT        restrict to a file extension (e.g. md, pdf)
  --after DATE / --before DATE   filter on createdTime (YYYY-MM-DD)

Output: JSONL hits (name, id, mimeType, size, createdTime, modifiedTime,
parents), newest modified first, plus a count line on stderr.

Usage:
  drive_search.py --fuzzy CTCC
  drive_search.py --exact cute-city-hero --ext png
  drive_search.py --tokens krampus logo --ext svg
"""
import argparse
import json
import os
import re
import sys

INVENTORY = os.path.expanduser(
    "~/workspace/inbox-zero-2026-11-18/drive-inventory-raw.jsonl")

TOKEN_RE = re.compile(r"[A-Za-z0-9]+")


def levenshtein(a, b):
    if a == b:
        return 0
    if abs(len(a) - len(b)) > 3:
        return 99
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def fuzzy_distance(query, name):
    """Best token-level edit distance, or None when no token matches.

    Alphabetic query tokens only match alphabetic name tokens, so hex
    fragments like 4ccc never match ctcc. Name tokens shorter than 3
    chars are skipped as noise."""
    qtok = TOKEN_RE.findall(query.lower())
    ntok = TOKEN_RE.findall(name.lower())
    if not qtok:
        return None
    best = 0
    for q in qtok:
        limit = 2 if len(q) <= 6 else 3
        cands = [n for n in ntok if len(n) >= 3
                 and (not q.isalpha() or n.isalpha())]
        dists = [levenshtein(q, n) for n in cands]
        d = min(dists) if dists else 99
        if d > limit:
            return None
        best = max(best, d)
    return best


def main():
    ap = argparse.ArgumentParser(description="Drive inventory name-field search")
    ap.add_argument("--exact")
    ap.add_argument("--tokens", nargs="+")
    ap.add_argument("--fuzzy")
    ap.add_argument("--ext")
    ap.add_argument("--after")
    ap.add_argument("--before")
    ap.add_argument("--limit", type=int, default=200)
    args = ap.parse_args()
    if sum(bool(x) for x in (args.exact, args.tokens, args.fuzzy)) != 1:
        print("drive_search: ERROR: give exactly one of --exact/--tokens/--fuzzy",
              file=sys.stderr)
        sys.exit(1)

    hits = []
    total = 0
    with open(INVENTORY, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            row = json.loads(line)
            name = row.get("name", "")
            dist = None
            if args.exact:
                if args.exact.lower() not in name.lower():
                    continue
            elif args.tokens:
                low = name.lower()
                if not all(t.lower() in low for t in args.tokens):
                    continue
            else:
                dist = fuzzy_distance(args.fuzzy, name)
                if dist is None:
                    continue
            if args.ext:
                ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
                if ext != args.ext.lower().lstrip("."):
                    continue
            ct = row.get("createdTime", "")[:10]
            if args.after and ct < args.after:
                continue
            if args.before and ct > args.before:
                continue
            hit = {"name": name, "id": row.get("id"),
                   "mimeType": row.get("mimeType"), "size": row.get("size"),
                   "createdTime": row.get("createdTime"),
                   "modifiedTime": row.get("modifiedTime"),
                   "parents": row.get("parents")}
            if dist is not None:
                hit["fuzzy_distance"] = dist
            hits.append(hit)
    if args.fuzzy:
        hits.sort(key=lambda h: h.get("modifiedTime") or "", reverse=True)
        hits.sort(key=lambda h: h["fuzzy_distance"])
    else:
        hits.sort(key=lambda h: h.get("modifiedTime") or "", reverse=True)
    try:
        for h in hits[:args.limit]:
            print(json.dumps(h, ensure_ascii=False))
    except BrokenPipeError:
        os._exit(0)
    print(f"drive_search: {len(hits)} hits / {total} rows scanned",
          file=sys.stderr)


if __name__ == "__main__":
    main()
