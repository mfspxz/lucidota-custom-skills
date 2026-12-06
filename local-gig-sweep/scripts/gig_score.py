#!/usr/bin/env python3
"""Score and rank cash-now remote gig listings for Zack.

Input: JSONL, one listing per line:
  {"title": ..., "url": ..., "city": ..., "source": ..., "posted": ...,
   "pay": ... (optional), "snippet": ... (optional)}

Scoring is deterministic and rule-based, tuned to his standing rules:
  - remote and cash-now are what counts; a degree or years requirement is
    NEVER a rejection, only a flag (no self-filtering on posted requirements)
  - upfront-fee, crypto and investment language is a scam flag, not a score
  - duplicates collapse on NORMALIZED url (strip trailing slash, case-fold
    host), never on the exact string

Output: scored JSONL (highest first) to stdout, plus a CSV table when
--csv is given. Exit 0 always on a successful run; input errors exit 1.

Usage:
  gig_score.py --in listings.jsonl [--csv scored.csv] [--min-score 0]
"""
import argparse
import csv
import json
import re
import sys
from urllib.parse import urlparse

REMOTE = ["remote", "work from home", "wfh", "online", "virtual", "work-from-home"]
CASH = ["cash", "same day pay", "same-day pay", "daily pay", "immediate pay",
        "e-transfer", "etransfer", "paid today", "quick pay", "weekly pay"]
TASKY = ["data entry", "testing", "game test", "user test", "transcri",
         "writing", "research", "survey", "moderator", "support", "assistant",
         "label", "annotation", "qa", "proofread", "translation"]
SCAM = ["upfront fee", "pay to start", "starter kit", "investment opportunity",
        "crypto", "bitcoin", "forex", "mlm", "multi-level", "guaranteed income",
        "wire transfer", "gift card"]
DEGREE = ["degree required", "bachelor", "master's", "phd required",
          "years of experience", "yrs experience", "certification required"]
URGENT = ["urgent", "immediate start", "asap", "needed now", "hiring now"]


def normalize_url(u):
    try:
        p = urlparse(u.strip())
        host = (p.netloc or "").lower()
        path = (p.path or "").rstrip("/") or "/"
        return f"{p.scheme.lower()}://{host}{path}"
    except Exception:
        return u.strip().rstrip("/").lower()


def score_listing(l):
    text = f"{l.get('title', '')} {l.get('snippet', '')}".lower()
    score = 0
    why = []
    for kw in REMOTE:
        if kw in text:
            score += 3
            why.append(f"remote:{kw}")
            break
    for kw in CASH:
        if kw in text:
            score += 3
            why.append(f"cash:{kw}")
            break
    for kw in TASKY:
        if kw in text:
            score += 2
            why.append(f"task:{kw}")
            break
    for kw in URGENT:
        if kw in text:
            score += 1
            why.append(f"urgent:{kw}")
            break
    if l.get("pay"):
        score += 2
        why.append("pay:stated")
    flags = []
    for kw in SCAM:
        if kw in text:
            flags.append(f"scam-signal:{kw}")
    for kw in DEGREE:
        if kw in text:
            flags.append(f"degree-or-years:{kw}")
    return score, why, flags


def main():
    ap = argparse.ArgumentParser(description="Score cash-now remote gig listings")
    ap.add_argument("--in", dest="infile", required=True)
    ap.add_argument("--csv")
    ap.add_argument("--min-score", type=int, default=0)
    args = ap.parse_args()

    seen = {}
    dupes = 0
    with open(args.infile, encoding="utf-8") as f:
        for ln, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                l = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"gig_score: ERROR: line {ln}: bad JSON: {e}", file=sys.stderr)
                sys.exit(1)
            url = l.get("url", "")
            if not url:
                print(f"gig_score: ERROR: line {ln}: missing url", file=sys.stderr)
                sys.exit(1)
            key = normalize_url(url)
            if key in seen:
                dupes += 1
                continue
            score, why, flags = score_listing(l)
            l["score"] = score
            l["score_why"] = why
            l["flags"] = flags
            seen[key] = l

    rows = sorted(seen.values(), key=lambda r: (-r["score"], r.get("title", "")))
    kept = [r for r in rows if r["score"] >= args.min_score]
    for r in kept:
        print(json.dumps(r, ensure_ascii=False, sort_keys=True))
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["score", "title", "city", "source", "pay", "flags", "url"])
            for r in kept:
                w.writerow([r["score"], r.get("title", ""), r.get("city", ""),
                            r.get("source", ""), r.get("pay", ""),
                            ";".join(r["flags"]), r.get("url", "")])
    print(f"gig_score: {len(seen)} distinct, {dupes} dupes dropped, "
          f"{len(kept)} at/above min-score {args.min_score}", file=sys.stderr)


if __name__ == "__main__":
    main()
