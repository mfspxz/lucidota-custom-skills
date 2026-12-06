# Awesome Reverse Engineered — discovery index

Search a local mirror of alexgaoth/awesome-reverse-engineered: a categorized
index of reverse-engineered, reimplemented and revived software projects.
Use it for capability discovery — when a capability might already exist as a
clean-room reimplementation, an alternative client, a protocol
reimplementation, or a revival of a dead service — before building anything.

## Provenance (read first)

- Zack ordered this installed 2026-11-29 via `npx skills add
  alexgaoth/awesome-reverse-engineered`. The CLI ran, but its git clone of
  github.com is blocked by this VM's egress proxy (CONNECT 403), so the CLI
  installed nothing.
- CORRECTION (2026-11-29, found by the mirror-completeness audit): an
  earlier version of this note claimed upstream ships no SKILL.md. That
  was wrong — it was inferred from a partial fetch. The acquisition
  manifest shows upstream DOES ship
  `skills/find-reverse-engineered/SKILL.md` (4,010 bytes); that file
  failed to fetch (timeout) and a refill is in flight. This file remains
  a locally authored wrapper around the local mirror; once the upstream
  skill file lands it gets installed on its own terms and this wrapper
  is revisited.
- Mirror: `~/workspace/OPERATION-NEPOTISM/src-awesome/alexgaoth--awesome-reverse-engineered/`
  acquired via the jsDelivr route with per-file sha256 receipts
  (`.acquisition.json` in the mirror root). Current coverage, verified
  against `.acquisition.json` and the files on disk (2026-11-29):
  **20 of 20 category files present, 19,026 lines total** — the category
  index itself is complete. 13 non-category files failed to fetch (curl
  timeouts): README.md, SOURCES.md, LICENSE, data/entries.json,
  data/removed.json, docs/data.json, docs/index.html, docs/og.png,
  scripts/refresh.py, scripts/render.py, .claude-plugin/plugin.json, and
  upstream's own skills/find-reverse-engineered/SKILL.md with its
  scripts/re_index.py.

## How to use

- The index lives in `categories/*.md` in the mirror — one file per domain
  (game decompilations, firmware/embedded, network/wire protocols,
  file formats, alternative frontends, third-party clients, online-service
  revivals, AI tools, Apple ecosystem, automotive, IoT hardware, drivers,
  industrial automation, messaging, mobile, desktop reimplementations,
  re-tooling, and more).
- Search deterministically first: `grep -ri "<term>" categories/` in the
  mirror. Read the matching category file sections in full before drawing
  conclusions — an entry is a pointer to a project, not a verified
  capability.
- Every candidate found here goes through the normal pipeline before any
  use: acquire the source, adversarially verify claims against the code,
  register with provenance. An index listing proves existence of a link,
  nothing more (ternary: the capability stays UNKNOWN until audited).
- The mirror also carries `.claude-plugin/marketplace.json` and a refresh
  workflow (`.github/workflows/refresh.yml`) — upstream metadata, preserved
  as evidence, not executed.
