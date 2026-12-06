# Corpus Detective — Workflow Algorithm

Normative companion to `SKILL.md` in this directory. Written from the Gemini
Haul run of Nov 23 2026; every step below either ran that night or is the fix
for something that went wrong that night (the failure is cited where it taught
the step). Terms: a **lane** is one dispatched agent with one question and a
signed receipt. The **coordinator** dispatches lanes, verifies end states,
and is the only role that talks to the user or assembles the final report.

```
ALGORITHM corpus_detective(corpus_source, user):
  INPUTS : source account/export, user's find-list (things they remember),
           estate records (inventory, idea register, ledger, hypertimeline)
  OUTPUTS: verified backup, corpus index, extraction set (verified),
           embeddings (reconciled), pattern reports, find reports,
           final report (signed)
  INVARIANTS (checked at every phase gate):
    I1  nothing deleted, ever; originals byte-untouched
    I2  every claim in every deliverable is proven|claimed|unknown + evidence
    I3  every absence claim carries a coverage line
    I4  every deliverable signed (pl wsign) + ledgered before it is reported
    I5  RAM available >= 800 MB before any lane starts or continues
```

## Phase 0 — CAPTURE

```
0.1  enumerate(source) -> stated_count            # what the source claims
0.2  enumerate_physical(source) -> physical_count # what the UI actually lists
     IF physical_count != stated_count:
        capture to the PHYSICAL limit; record both numbers; the delta is a
        named gap, not a footnote.
        [Nov 23: stated 122 chats; sidebar kept growing past 533.]
0.3  FOR each item, in listed order:
        open; expand ALL collapsed content (loop until zero expand controls);
        capture full text (full-page PDF or native export);
        record manifest row {seq, title, kind, bytes, source_id}
0.4  FOR each attachment/media inside items:
        TRY every download route the UI offers;
        IF none works: mark row {attachment: NOT_DOWNLOADABLE,
        content_preserved_in: <parent capture>}   # never just skip
0.5  dedupe pass on captures: identical (title, bytes) -> one row, dupes named
     [Nov 23: 197 candidates - 4 (2 sha-dupes, 2 failed captures) = 193.]
GATE 0: manifest count == files on disk; every gap named in the manifest.
```

## Phase 1 — BACKUP + VERIFY

```
1.1  create/find target folder in user's Drive ("<Corpus> Full Backup <date>")
1.2  build upload plan: name = source title (metadata title field when the
     format carries one), collisions suffixed, never overwritten silently
1.3  upload with a RESUMABLE runner: log line per file OK|FAIL; runner skips
     OK names on re-run; FAIL lines persist as history until an OK lands
1.4  VERIFY: list the folder (paginate fully); compare (count, names) to the
     manifest. A copy is not a move; sources stay where they were.
GATE 1: listing == manifest, or the delta is named. "Uploaded" is not
        "verified" until this gate passes.
```

## Phase 2 — CORPUS

```
2.1  FOR each capture: extract plain text deterministically (pdftotext for
     PDF; native parsers otherwise) -> corpus/NNN.txt (NNN = manifest order)
2.2  corpus-index.tsv: {n, chars, title, source_path}
2.3  all ids downstream = sha256(content); NEVER python hash() (salted).
GATE 2: file count == manifest chat count; total chars recorded.
```

## Phase 3 — EXTRACTION WAVE

```
3.1  split corpus-index into S slices (S = lane count; ~34 items/lane worked)
3.2  assign providers: alternate DeepSeek / NIM-pinned across slices so a
     provider failure mode never owns the whole corpus
3.3  NIM pinning: model string "<lane>/<model-id>" (e.g.
     "nim/nvidia/nemotron-3-ultra-550b-a55b"); EVERY response must carry
     x-model-served == pinned AND x-model-substituted != true;
     a substituted response is DISCARDED and re-run, and logged
3.4  pacing: aggregate NIM <= 60 RPM across all lanes (per-lane spacing =
     60/lane_count); on 429/5xx: back off 60 -> 50 -> 39 aggregate;
     NEVER burst through a rate limit
3.5  per item: IF chars > 60000: segment at paragraph boundaries into
     <=48000-char segments; extract each; one merge call (dedupe + unify);
     segment count recorded in the output. Truncation is forbidden.
3.6  extraction prompt (verbatim, chat text appended):
     "You are extracting a structured record from one of Zachary Cameron's
     <source> conversations. <one line of estate context>. Extract
     EXHAUSTIVELY and LITERALLY. Rules: (1) Never invent a date, name,
     number, or fact - if it is not in the text, write null or omit.
     (2) Dates: earliest and latest the conversation references or is dated
     by; distinguish mentioned dates from the conversation's own date.
     (3) Art direction: quote VERBATIM, never paraphrase.
     (4) Claims get ternary state: proven (text shows evidence), claimed
     (asserted), unknown (unclear) + basis. (5) Surprises: anything that
     contradicts or is absent from a typical project record - forgotten
     projects, reversed decisions, unrecorded people, lost assets, other
     versions of events. Name them plainly. Return ONLY JSON:
     {title, conversation_date, date_range_mentioned, summary (200-400
     words, factual), decisions[], projects[{name, what_happened}],
     people[], places[], artifacts[], art_direction_quotes[], claims[]
     {statement, state, basis}, timeline_events[{date, event}],
     open_threads[], surprises[]}"
3.7  wrapper per output: {n, title, chars, segments, provider, model_served,
     extraction{...}} -> extractions/NNN.json
3.8  lane receipt: slice, done/failed with reasons, calls per provider,
     substitutions seen, wall time. Signed + ledgered.
GATE 3: outputs + named failures == slice size, per lane. A lane's "done"
        is reconciled by the coordinator against the slice, never taken
        on the lane's word.
KNOWN DEFECTS this phase produces (Phase 5 exists because of them):
  - invented day-precision on partial dates ("Oct 2026" -> "2026-10-01")
  - descriptive project labels coined by the model, presented as names
  - quotes broken by punctuation drift (curly vs straight apostrophes)
  - user's own garbled name variants promoted to canonical identities
```

## Phase 4 — EMBEDDINGS

```
4.1  chunk corpus at ~1800 chars on paragraph boundaries;
     chunk_id = sha256(chunk_text)
4.2  embed via the estate's proven NIM embed path (reference implementation
     wins over reinvention); model pinned; probe-verify servable first
4.3  on provider content-screening 422: recursive BISECTION to isolate the
     offending chunk; record it in rejected.jsonl; never retry blindly,
     never drop silently. [Nov 23: 31 chunks / 15 files rejected; one file
     lost its only chunk -> zero vectors -> named as needing another route.]
4.4  output embeddings.jsonl {chunk_id, n, title, chunk_idx, chars, vector}
GATE 4: RECONCILIATION EXACT: embedded_occurrences + rejected_occurrences
        == total_chunk_occurrences. Anything less is not done.
```

## Phase 5 — VERIFICATION SWEEP (deterministic; no model calls)

```
5.1  FOR each extraction JSON vs its corpus/NNN.txt:
     a. every people[]/projects[] string must appear verbatim
        (case-insensitive) in the source -> else FLAG(name)
     b. every art_direction_quotes[] entry must be an exact substring
        (whitespace-normalized) -> else FLAG(quote)
     c. every timeline date must appear in the source in SOME common
        rendering (ISO, long-form, partial) -> else FLAG(date);
        day-precision present in output but only month-precision in
        source -> FLAG(precision)   # the "2026-10-01" defect
5.2  CALIBRATION (mandatory before citing any flag class):
     hand-grep a sample of flags per class. A flag is a nomination.
     [Nov 23: the flagship "fabrication" - names "Zario"/"Rowalyn" -
     FAILED calibration: both strings are in the source, in the user's
     own garbled all-caps typing. The check was right to flag the chat
     (other strings failed) and the semantic concern was real (variants
     promoted to canonical names), but the verbatim verdict was wrong.
     Both the flag AND the correction ship in the report.]
     Watch for checker artefacts: ISO timestamps false-flagging on
     boundary guards; full legal names absent because sources rarely
     spell them (a class pattern, not per-item invention).
5.3  outputs: per-item verdicts CLEAN|FLAGGED(+exact failed strings);
     re-extraction list = FLAGGED + NO-EXTRACTION items
GATE 5: 100% of landed extractions checked; coverage stated on the report's
        face; script kept beside the report for the assembly re-run.
```

## Phase 6 — PATTERN LANES (parallel; one question per lane)

```
P-GEOMETRY (embeddings + corpus index):
  spherical k-means (deterministic init, no RNG) OR best available;
  k by a STATED parsimony rule (e.g. smallest k reaching 90% of best
  silhouette over a swept range); report silhouettes honestly - low
  silhouette = working map, not taxonomy.
  chat-centroid similarity -> twin map (same conversation, two titles);
  chunk-pair cosine >= 0.95 across different chats -> near-duplicate set;
  outliers = lowest mean-similarity chunks, listed with ids + text head.
  [Nov 23: k=20; twins at 0.966; exactly 50 near-dup pairs; the most
  isolated chunk in the haul was one-off life-admin inside chat 086.]

P-ENTITIES (extractions + corpus):
  census {projects, people, places, artifacts} x chat counts;
  co-occurrence triples {a, b, chats[], ternary} with sha256 ids;
  bridges = entities ranked by distinct-project reach, universal hubs
  (the user, the home city) set aside before ranking;
  DROPPED THREADS = entities in exactly 1 item, each with a raw-text
  recurrence scan over the FULL corpus before "never again" is claimed;
  open_threads harvested verbatim, grouped by source item.
  ENTITY RESOLUTION is explicit: no fuzzy merging; variants listed as
  variants. (mfspx-as-person and Rowyn/Rowalyn are the cautionary cases.)

P-CONTRADICTIONS (extractions + corpus greps + estate records):
  group claims by resolved entity; same entity + incompatible values ->
  conflict entry with BOTH sides quoted + sources + ternary verdict;
  corpus-vs-record: items in the corpus absent from inventory/register/
  ledger -> unknown-to-the-record list (the find-wave seed list);
  record claims the corpus contradicts or predates -> challenged list;
  asset existence: every file/zip/repo the corpus names -> FOUND(path)
  or NOT FOUND(coverage per surface);
  reviewer-state artefacts (score drift within one item) noted as such.
  Non-corpus items (other people's chats pasted in) excluded as evidence,
  and the exclusion stated.

P-TIMELINE (extractions + corpus date-mining + ledger):
  IF extractions < 100 items: ALSO run a deterministic date-pattern pass
  over 100% of corpus texts (calendar-validated, deduped).
  merge -> hypertimeline.jsonl {date, precision, event, source_item,
  verbatim_basis, origin: extraction|mined};
  unplaced events (null/partial dates, no same-item year anchor) are
  COUNTED and left unplaced - never guessed into the line;
  bursts + gaps; for each modern gap, cross-check the other record
  (ledger) for the same window: gap-in-corpus vs gap-in-world are
  different findings; run the INVERSE check too (record thin where
  corpus is dense = the corpus is the primary source for that window);
  sequence breaks: same event, two dates; events outside their own
  item's stated range (corroboration hunt before calling either wrong);
  undated items: best-evidence bounds or UNKNOWN.
  NAME THE TIME SIGNAL on the report's face: dates MENTIONED in items
  are not item dates (Nov 23: only 9/135 items carried a real date).

P-RESEARCH (web; the "normal research" lane):
  SOTA methods survey from primary sources; each method mapped to the
  running lanes: covered / gap / inapplicable (with the reason - e.g.
  late chunking cannot apply to pooled API vectors);
  NLI/LLM-judge contradiction tools: nominators only, with measured
  accuracy cited when available;
  external references: frequency table from titles + corpus grep;
  the load-bearing sample verified live (existence, terms, deadlines,
  status changes); unknowns stated, never filled in.

P-TOPICS (embeddings only; zero new model calls):
  topic model over precomputed vectors (BERTopic if available, else the
  deterministic equivalent - reduction + clustering + c-TF-IDF - with
  the substitution stated); topics with sizes, terms, representatives;
  per-item topic table; topics-over-time ONLY over the dated subset,
  exclusions named; singleton topics (1 item) listed separately.

P-EXISTENCE (security-shaped unknowns only):
  HARD RULE: existence + metadata only (path, size, mtime, sha256).
  Contents are NEVER opened; a credential-shaped hit stops that branch
  on contact. Surfaces: workspace find, git histories, Drive inventory,
  ledger references, corpus mentions. Verdict per surface FOUND|NOT FOUND
  (+coverage). For code allegations ("X is theater"): read the CODE
  (call sites, producers, verifiers), verdict proven|disproven|unknown
  with file:line evidence.
```

## Phase 7 — FIND WAVES

```
7.1  seed list = P-CONTRADICTIONS unknown-to-the-record list
     + the user's own remembered items (the user's "it exists" is
     evidence; treat the item as lost, not imaginary)
7.2  batch: ~4-5 items per lane; each item gets the full search order:
     (1) hypertimeline + prior corpora (parsed chat archives)
     (2) Drive: inventory name search (transposition-tolerant) +
         recovered containers' extracted contents
     (3) estate/workspace: grep by name AND by function/concept
         (semantic search defeats renames)
     (4) mail/messages if the item looks like a correspondent's work
     (5) web (last, and only for external things)
7.3  per item: FOUND {path/id, what it actually is, evidence}
     or NOT FOUND {coverage per surface}. Exhaustion is the stopping
     rule; "probably never existed" is a banned verdict.
7.4  found code gets the treatment standard on a later pass (preserve
     as-found in git, then fix) - the find wave itself changes nothing.
```

## Phase 8 — ASSEMBLY (coordinator only)

```
8.1  wait for: extraction wave complete (or its failures named),
     extension captures folded in (dedupe by title + sha256 against
     pass 1; upload plan 2; backup re-verified at GATE 1)
8.2  re-run Phase 5 checker over the FINAL full set; re-run P-ENTITIES
     and P-TIMELINE scripts at full coverage (they are idempotent)
8.3  apply the twin map: no finding may double-count a twin pair
8.4  assemble the full report:
     - corpus accounting (stated vs physical vs captured vs gaps)
     - per-item extraction index
     - hypertimeline + burst/gap findings (incl. inverse gaps)
     - graph: entity census, bridges, dropped threads, open threads
     - contradictions with both sides + verdicts
     - unknown-to-the-record items + find-wave outcomes
     - external-reference verifications
     - surprises, named as surprises, each with its evidence chain
     - coverage + limitations on the face of the report
8.5  fold durable findings into memory + the art canon (per-project,
     NOTs first, verbatim) where they belong; the report is not the
     only place a finding is allowed to live
8.6  sign the report; ledger the run; update the tracked goal
GATE 8: every number in the report traces to a signed lane receipt or a
        deterministic script the coordinator re-ran. Nothing ships on a
        lane's say-so.
```

## Dispatch discipline (all phases)

- Lane briefs are tight: one task, the inputs with absolute paths, the
  output path, the gates, the RAM rule, the signing rule. Context lives
  in files the lane reads, not in the brief.
- Independent lanes dispatch in ONE batch; dependent lanes wait for
  their input gate, not for a schedule.
- A lane that dies silently: check disk state before believing anything;
  re-dispatch the slice, never the whole wave.
- The coordinator verifies end states (files exist, signatures verify,
  counts reconcile) before reporting any lane's result to the user.
- Progress notes from lanes are not results. Completions are.
