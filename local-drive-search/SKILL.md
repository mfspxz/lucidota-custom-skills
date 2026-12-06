# Drive Inventory Search

Search the whole Drive corpus by file name, back to the beginning, with matching that survives typos and transposed acronyms.

## Search the raw inventory

- Run `scripts/drive_search.py` against the raw inventory at `~/workspace/inbox-zero-2026-11-18/drive-inventory-raw.jsonl`, which holds 96,825 rows, and never conclude anything from a report summary alone.

- Match on the name field only, because raw-line grep false-positives on file IDs.

- Cover the full depth every time, and report both the created and modified timestamps for each hit, because the May bulk upload means May files are often February to April content.

## Go transposition-tolerant

- Use fuzzy mode for short acronyms and names, since literal matching missed a business package filed under CCTC when the query was CTCC.

- Fuzzy mode matches name tokens within edit distance 2 for short tokens and distance 3 for longer ones, and it sorts hits by distance first.

- A four-character fuzzy query returns a broad net, so read the top results by distance and confirm the real find with an exact search before reporting it.

## Reconcile before concluding absence

- When names fail, run a Drive fullText content search before concluding anything is absent.

- Reconcile every find against any in-corpus manifest, checking counts, names, and dates, before reporting it.

- State search coverage explicitly in every answer, naming what was searched, how, and what remains unsearched, and never make a blanket absence claim.

- Verified end to end on Nov 18, 2026: fuzzy CTCC finds CCTC_Complete_Business_Package at distance 2, the run26 bundle prefix matches exactly 26 parts, krampus_logo.svg matches exactly once, and cute-city-hero correctly returns zero hits.
