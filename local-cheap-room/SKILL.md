# Cheap Room Hunt

Find a dirt-cheap room with its own washroom and as little staff control as possible in the Vancouver area, using the sources and price floors already measured for this exact search.

## Start from the measured floors

- Read the home-search skill first for the general method, and use this skill only for what makes this hunt different.

- No Vancouver SRO or market room was found near $600 with a full private washroom in the Oct 30, 2026 search, so treat a $600 private-washroom room as unproven until a live listing shows it.

- The cheapest market rooms with their own washroom measured then were $1,100 at E 49th Ave and Tyne St in East Vancouver with a private 2-piece ensuite and a shared shower, and $1,200 on Franklin Street in Hastings-Sunrise with a private room and own washroom in a shared house.

- The cheapest nearby ensuite measured then was $700 in Surrey Newton in a shared house, which is not a Vancouver SRO.

- The only dirt-cheap private-washroom route found was BC Housing supportive studios at the $500 per month single shelter rate, available only through the Housing Registry or a referral waitlist with an operator and staff, never as an open listing.

- Run `scripts/room_score.py floors` to print these floors whenever the search needs them.

## Search the non-market sources first

- Check the BC Housing shelter list and the BC Housing Housing Registry, because supportive studios are the only route near the $500 rate.

- Check the City of Vancouver winter response list and the Lookout Society locations, because they hold the current shelter and supportive sites.

- Check the City of Vancouver Non-Market Housing Inventory, because it covers co-op and non-profit housing in every neighbourhood.

- Check the bc211 shelter list, because it updates twice a day and carries what the static lists miss.

- Phone a shelter for availability before reporting a bed count, because bed counts change daily and a published list total is not a live count.

## Search the market sources

- Check the rooms and shared sections of Craigslist Vancouver, Facebook Marketplace, and Kijiji, because market rooms with ensuites surface there and not on the big portals.

- Record each listing with rent, washroom class, staff control signals, neighbourhood, nearest station, URL, and posted date, and keep the raw listings as JSON so the run is queryable and repeatable.

- Classify the washroom exactly as full-private, ensuite with a 2-piece and shared shower, shared, or unknown, and never upgrade a 2-piece ensuite to a full private washroom.

- Read staff control from the listing itself, such as an on-site operator, a program, a curfew, or house rules, and mark it unknown when the listing says nothing.

## Score and rank

- Run `scripts/room_score.py score` on the listings file to get a ranked JSONL, highest first.

- The scorer rewards cheap rent, a full private washroom, and minimal staff control, and it adds station quietness from the proxy table when the nearest station is known.

- Duplicates collapse on the normalized URL, so the same listing under a different case or trailing slash counts once.

- Read the ranked list before presenting anything, and drop listings that are stale, closed, or priced as fantasies.

## Use the station proxy honestly

- Run `scripts/room_score.py quiet` to rank the 25 Vancouver and New Westminster SkyTrain stations by the Oct 30 proxy, which combines nearby listed SRO and shelter sites with nearby reported petty crime.

- The quietest five on that proxy are Oakridge-41st, Langara-49th, Marine Drive, Sapperton, and Braid, each at combined zero.

- The proxy is never a safety ranking and never a measure of encounters with any person, because no public source counts homeless-person encounters or police encounters per station.

- Keep the proxy label on every ranking that uses it, and keep police presence unknown unless a public source documents a station-specific operation with a date.

- The full station table and the site evidence live in `~/workspace/research_notes/vancouver-housing-crime-skytrain-map-20261030-1348/report.md`.

- Verified end to end on Nov 18, 2026 with fixture listings covering every washroom class and staff level, the three measured Oct 30 listings, and the quiet-station ranking checked against the report. No live listing was contacted during testing.

## Available connectors

- [Places Search](/opt/hatch/connectors/places/CONNECTOR.md) for transit, groceries, and services near a listing.

- [Google Calendar](/opt/hatch/connectors/google_calendar/CONNECTOR.md) for free time and viewing events.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- Use `browser.browse` to check a listing's current status, rent, and washroom details on the portal or the operator's own page.

- Use the BC Housing shelter list and Housing Registry pages, the City of Vancouver winter response list, the Lookout Society locations page, and the City Non-Market Housing Inventory for non-market housing.

- Use Craigslist Vancouver rooms and shared, Facebook Marketplace, and Kijiji for market rooms.
