# Technical Writing

## Purpose

Transfer working understanding with zero ambiguity about what's proven,
what's unknown, and what to type. The reader should be able to act without
asking a follow-up.

## Workflow

1. Identify the reader's job (operate / integrate / audit / decide) and write
   to that job only.
2. Structure: what it is (one paragraph) → contract/guarantees → how to use
   it (commands, copy-pasteable) → failure modes and limits → where the truth
   lives (source file, not this doc, when they conflict).
3. Every command shown was run or is marked UNVERIFIED. Every number is
   labeled measured or estimated, with its configuration.
4. Trinary discipline: PROVEN / DISPROVEN / UNKNOWN tags on claims that
   matter. Unknown stays unknown — never filled with plausible prose.

## Output Contract

- Contracts before prose: state the invariant, then explain it.
- No "simply", no "just", no "easy". Difficulty is the reader's call.
- Examples are real (from the repo) or explicitly synthetic. Never present a
   synthetic example as observed behavior.
- Docs support code; they never substitute for it (failure #24).

## Operating Rules

1. When doc and contract disagree, the contract wins — say so in the doc.
2. Keep the operational core in the doc; move tutorials and schema dumps to
   references/.
3. Rust-first: code samples default to Rust; Python only as glue, JS only
   where the platform demands.
4. Secret-scrub before commit: no credential material in docs, ever.
## Available connectors

Use `muse.connector_search` to find the current connector docs before following
recovered instructions.
