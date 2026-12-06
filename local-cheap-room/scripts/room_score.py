#!/usr/bin/env python3
"""Score cheap-room listings against Zack's filters and rank SkyTrain stations
by the quietness proxy from the Oct 30, 2026 research report.

Sources: ~/workspace/research_notes/vancouver-housing-crime-skytrain-map-20261030-1348/report.md
and ~/memory/2026-10-30.md. Station scores are proxies (nearby listed
SRO/shelter sites + nearby reported petty crime), never a measurement of
encounters with any person. No public source counts encounters per station.

Scoring (deterministic, max 88):
  rent: <=600 +30, 601-800 +20, 801-1000 +12, 1001-1200 +5, over 1200 +0
  washroom: full-private +30, ensuite-2piece (shower shared) +15,
            shared +0, unknown +0 and flagged
  staff control: none/minimal +20, some +8, high +0, unknown +0 and flagged
  station quietness: (4 - combined proxy) * 2, unknown station +0

Usage:
  room_score.py score --listings listings.json --out ranked.jsonl
  room_score.py quiet [--city Vancouver|New Westminster] [--limit N]
  room_score.py floors
"""
import argparse
import json
import sys

# Station: (line, city, shelter 0-2, crime 0-2, note). Combined = shelter + crime.
STATIONS = {
    "Waterfront": ("Expo/Canada", "Vancouver", 2, 2, "DTES cluster within 1 km, CBD 8,177"),
    "Burrard": ("Expo", "Vancouver", 1, 2, "CBD 8,177"),
    "Granville": ("Expo", "Vancouver", 2, 2, "Homer/Helmcken/Seymour/Howe cluster, CBD 8,177"),
    "Vancouver City Centre": ("Canada", "Vancouver", 2, 2, "Same cluster as Granville"),
    "Yaletown-Roundhouse": ("Canada", "Vancouver", 1, 2, "CBD 8,177"),
    "Stadium-Chinatown": ("Expo", "Vancouver", 2, 2, "Chinatown/DTES cluster, CBD 8,177"),
    "Main Street-Science World": ("Expo", "Vancouver", 2, 2, "Borderline crime band, Strathcona 1,406 / Mt Pleasant 1,531"),
    "Commercial-Broadway": ("Expo/Millennium", "Vancouver", 0, 1, "Grandview-Woodland 1,007"),
    "Nanaimo": ("Expo", "Vancouver", 0, 1, "Kensington-Cedar Cottage 1,127"),
    "29th Avenue": ("Expo", "Vancouver", 0, 2, "Renfrew-Collingwood 1,819"),
    "Joyce-Collingwood": ("Expo", "Vancouver", 0, 2, "Renfrew-Collingwood 1,819"),
    "VCC-Clark": ("Millennium", "Vancouver", 1, 1, "Borderline, Klahowya ~700 m"),
    "Renfrew": ("Millennium", "Vancouver", 0, 2, "Borderline, north edge of Renfrew-Collingwood"),
    "Rupert": ("Millennium", "Vancouver", 0, 2, "Borderline, north edge of Renfrew-Collingwood"),
    "Olympic Village": ("Canada", "Vancouver", 1, 1, "Fairview 1,134"),
    "Broadway-City Hall": ("Canada", "Vancouver", 1, 1, "Fairview 1,134"),
    "King Edward": ("Canada", "Vancouver", 1, 0, "Yukon shelter ~500 m, South Cambie 238"),
    "Oakridge-41st": ("Canada", "Vancouver", 0, 0, "No listed site within 1 km, Oakridge 200"),
    "Langara-49th": ("Canada", "Vancouver", 0, 0, "No listed site within 1 km"),
    "Marine Drive": ("Canada", "Vancouver", 0, 0, "Only EWR seasonal at 1-1.2 km, not counted"),
    "New Westminster": ("Expo", "New Westminster", 2, 1, "NW scale, citywide crime proxy, neighbourhood unknown"),
    "Columbia": ("Expo", "New Westminster", 2, 1, "NW scale, citywide crime proxy, neighbourhood unknown"),
    "Sapperton": ("Expo", "New Westminster", 0, 0, "No listed site within 1 km, NW crime is citywide proxy"),
    "Braid": ("Expo", "New Westminster", 0, 0, "No listed site within 1 km, NW crime is citywide proxy"),
    "22nd Street": ("Expo", "New Westminster", 0, 0, "FLAGGED: planned 502 20th St site ~1 km, opening unconfirmed, excluded from the clean-zero tier"),
}

WASHROOMS = ("full-private", "ensuite-2piece", "shared", "unknown")
STAFF_LEVELS = ("none", "minimal", "some", "high", "unknown")


def fail(msg):
    print(f"room_score: ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def rent_points(rent):
    if rent <= 600:
        return 30
    if rent <= 800:
        return 20
    if rent <= 1000:
        return 12
    if rent <= 1200:
        return 5
    return 0


def washroom_points(w):
    return {"full-private": 30, "ensuite-2piece": 15, "shared": 0, "unknown": 0}[w]


def staff_points(s):
    return {"none": 20, "minimal": 20, "some": 8, "high": 0, "unknown": 0}[s]


def score_listing(d, i):
    rent = d.get("rent")
    if not isinstance(rent, (int, float)) or rent <= 0:
        fail(f"listing {i}: rent must be a positive number")
    washroom = d.get("washroom")
    if washroom not in WASHROOMS:
        fail(f"listing {i}: washroom must be one of {WASHROOMS}")
    staff = d.get("staff_control")
    if staff not in STAFF_LEVELS:
        fail(f"listing {i}: staff_control must be one of {STAFF_LEVELS}")
    station = d.get("station")
    station_pts = 0
    combined = None
    if station:
        if station not in STATIONS:
            fail(f"listing {i}: unknown station {station!r}")
        _, _, shelter, crime, _ = STATIONS[station]
        combined = shelter + crime
        station_pts = (4 - combined) * 2
    flags = []
    if washroom == "unknown":
        flags.append("washroom unknown")
    if staff == "unknown":
        flags.append("staff control unknown")
    if not station:
        flags.append("station unknown")
    total = rent_points(rent) + washroom_points(washroom) + staff_points(staff) + station_pts
    out = dict(d)
    out["score"] = total
    out["station_combined_proxy"] = combined
    out["flags"] = flags
    return out


def cmd_score(args):
    with open(args.listings, encoding="utf-8") as f:
        listings = json.load(f)
    if not isinstance(listings, list):
        fail("listings file must hold a JSON list")
    scored = [score_listing(d, i) for i, d in enumerate(listings)]
    scored.sort(key=lambda d: (-d["score"], d["rent"]))
    with open(args.out, "w", encoding="utf-8") as f:
        for d in scored:
            f.write(json.dumps(d) + "\n")
    print(f"{'score':>5} {'rent':>6}  {'washroom':<13} {'staff':<8}  title")
    for d in scored:
        print(f"{d['score']:>5} ${d['rent']:>5}  {d['washroom']:<13} "
              f"{d['staff_control']:<8}  {d.get('title', '?')}")
    print(f"\n{len(scored)} listings ranked, written to {args.out}")
    return 0


def cmd_quiet(args):
    rows = []
    for name, (line, city, shelter, crime, note) in STATIONS.items():
        if args.city and city != args.city:
            continue
        combined = shelter + crime
        flagged = "FLAGGED" in note
        rows.append((combined, flagged, name, line, city, shelter, crime, note))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    print("Quietest SkyTrain stations by the Oct 30 proxy (shelter + crime, 0 is quietest).")
    print("Proxy only, never a safety ranking and never a measure of encounters.")
    n = 0
    for combined, flagged, name, line, city, shelter, crime, note in rows:
        if args.limit and n >= args.limit:
            break
        mark = " [excluded from clean tier]" if flagged else ""
        print(f"  {combined}  {name} ({line}, {city}) shelter={shelter} crime={crime}{mark}")
        print(f"      {note}")
        n += 1
    return 0


def cmd_floors(args):
    print("Measured price floors, Oct 30, 2026 (Vancouver area, own washroom):")
    print("  No Vancouver SRO or market room found near $600 with a full private washroom.")
    print("  Cheapest market room with own washroom: $1,100, E 49th Ave and Tyne St,")
    print("    East Vancouver (private 2-piece ensuite only, shower shared).")
    print("  Next: $1,200, Franklin Street, Hastings-Sunrise")
    print("    (private room with own washroom in a shared house).")
    print("  Cheapest nearby ensuite: $700, Surrey Newton, shared house, not a Vancouver SRO.")
    print("  Only dirt-cheap private-washroom route: BC Housing supportive studios at the")
    print("    $500/month single shelter rate, via the Housing Registry or referral")
    print("    waitlist, with an operator and staff, never as an open listing.")
    return 0


def main():
    p = argparse.ArgumentParser(prog="room_score")
    sub = p.add_subparsers(dest="cmd", required=True)

    ps = sub.add_parser("score")
    ps.add_argument("--listings", required=True)
    ps.add_argument("--out", required=True)
    ps.set_defaults(fn=cmd_score)

    pq = sub.add_parser("quiet")
    pq.add_argument("--city", choices=["Vancouver", "New Westminster"])
    pq.add_argument("--limit", type=int)
    pq.set_defaults(fn=cmd_quiet)

    pf = sub.add_parser("floors")
    pf.set_defaults(fn=cmd_floors)

    args = p.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
