# Cash-Now Gig Sweep

Find remote cash-now gigs across Canada, score them against what actually pays, and draft truthful applications for the ones that qualify.

## Search the sources

- Start with the Craigslist gig sections for the cities in scope, checked live in the browser, because Craigslist listings do not surface well through general web search.

- Add aggregator results through `browser.search` with queries shaped like remote task plus cash plus the city, and record each listing with title, URL, city, source, posted date, pay when stated, and a snippet.

- Keep the raw listings as JSONL so the run is queryable and repeatable.

- Treat a listing behind a CAPTCHA as blocked and move on, and never try to bypass the challenge.

## Score and rank

- Run `scripts/gig_score.py` on the listings file to get a scored JSONL and an optional CSV table, highest first.

- The scorer rewards remote work, cash-now pay signals, task-shaped work, urgency, and stated pay, and it flags scam signals such as upfront fees and crypto without removing the listing.

- A degree or years requirement is a flag only, never a rejection, because the user does not self-filter on posted requirements.

- Duplicates collapse on the normalized URL, so the same listing under a different case or trailing slash counts once.

- Read the ranked list before drafting anything, and drop listings that are stale, US-only, or pay-claim fantasies such as hundreds per hour for entry-level task work.

## Draft truthful applications

- Draft one application per qualifying gig in the user's voice, answering every question truthfully and never inventing a degree, years of experience, or a qualification.

- Use his current phone number from memory, and check it is current before writing it into any draft.

- Keep numbers literal in every report, so a target list is never presented as submissions and a qualifying gig is never presented as an application sent.

## Track submissions versus blocked

- Record each gig as submitted, drafted, or blocked with the reason, and keep the record in the goal folder for the sweep.

- A blocked gig stays on the board with its named missing input, and an alternative lane runs meanwhile.

- Verified end to end on Nov 18, 2026 with a six-listing fixture set covering scoring, scam flags, degree flags, and URL-variant dedupe, plus a live probe that scored three real listings from a web search. A full Canada-wide sweep run and a live Craigslist read are still untested.
