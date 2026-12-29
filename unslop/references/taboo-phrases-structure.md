# Taboo Phrases: Structural Detail

Fine print for the structural and document-level tells cataloged in
`references/taboo-phrases.md`: frequency gates, worked examples, enforcement
boundaries, and genre caveats. The catalog gives the rule; this file decides
borderline cases.

## Slogan & Template Cadence: gates

Fixes: combine a two-beat imperative into one sentence; vary repeated
"<plural noun> that <verb>." structure; rewrite "One X, N Y." as a normal
sentence; state the mechanism instead of "ships inside/with". The fragment
template fires only at 2+ occurrences; slogan/spec fragment lines fire only as
whole lines, embedded counts stay clean.

The headline-cadence family generalizes the two-beat imperative slogan to ANY
standalone line built wholly from two-to-four short sentences (each &le;5 words,
subject-verb, imperative, or a bare noun phrase): "One command. A real URL." /
"Reviewers click. The agent fixes." A single such headline is voice, so it fires only
at document frequency &ge;3. It is anchored to a full line — a line that opens with any
long sentence, or a short-sentence run flowing inside a paragraph, is spared. Honest
limit: in plain text "standalone headline" can only be approximated as "a line whose
whole content is the short-sentence pair," so the tell is gated on frequency, not on
proof that the line is a real heading.

## Headings and Slide Titles: examples

Prefer:

- "The Week 1 capstone is a clean run with recorded agreement."
- "Order, verbosity, and self-preference bias the judge."
- "Each capstone must clear three gates."
- "Can one packet reconstruct both products?"

For a bad or conflicting evaluation, name the discrepancy or its human/system
cause. Do not preserve tool agency by changing "the judge lies" into "the judge
gives a false verdict"; for example, use "One response receives conflicting
labels" when that is the supported claim.

Rewrite:

- Calendar or program containers delivering outcomes: "Week 1 ends with a
  calibrated eval"; "Demo day closes the cohort."
- Tools, scores, data, or packages given narrative or volitional agency: "Your
  judge is lying"; "A score hides five failures"; "The package outlives the
  cohort."
- Abstract uplift transformations: "Taste becomes infrastructure"; "Unlocking
  the power of clinical intelligence."
- Generic handles that make the body do all the work: "Architecture", "Proof
  plan", "Three pillars", "What the budget buys."
- Repeated counting or journey frames that describe the deck instead of the
  claim.

## Tool Anthropomorphism: shapes and tier gating

- Reflexive self-agency: "The suite defends itself." / "The rules update themselves." / "It graded its own reflection." — A tool acting on itself is personification; state what it does and to what
- Volitional verb on a standalone headline line: "The bench decides which model does which job." / "It hunts instances, not word lists." — A tool doesn't decide, hunt, want, or know; say what it does mechanically

Tier gating: the reflexive shape fires anywhere the tool-noun subject takes a
reflexive object directly after the verb. The volitional shape (decides, hunts,
wants, knows, believes, cares, refuses, judges, thinks) fires only when the
whole line is the short sentence, the headline/slogan position.

## Macro Structure: enforcement and genre caveats

These are document-level tells. Some are deterministic and cross-referenced to
`scripts/structure_scan.py`; others require agent judgment and are not
scanner-enforced.

| Tell | Enforcement | Genre caveat |
|------|-------------|--------------|
| Both-sidesism | Agent judgment — not scanner-enforced. Watch for "on one hand/on the other hand" that refuses to choose when the piece owes the reader a conclusion. | Balanced journalism, judicial analysis, and literature reviews may need genuine opposing views. |
| Templated redemption arc | Agent judgment — not scanner-enforced. Watch for a too-clean fall, lesson, transformation, uplift sequence. | Memoir, sermons, and some case studies may intentionally use an arc. |
| Preview/recap symmetry | Cross-check `conclusion_coda` and `summary_sandwich`; agent judgment decides whether the ending adds anything. | Abstracts, executive summaries, and TL;DRs can legitimately restate the main point. |
| Over-determination | Agent judgment — not scanner-enforced. Watch for explicit theme-stating that explains what the reader should infer. | Explainers, tutorials, and accessibility-minded docs may need explicitness. |
| Elegant variation pointer | Agent judgment — not scanner-enforced. Watch for one referent cycling through many labels to avoid repetition. | Literary prose and journalism may vary references for rhythm, as long as clarity survives. |
| Uniform emotional register | Agent judgment — not scanner-enforced. Watch for every paragraph landing at the same polished confidence level. | Formal reports and reference docs may intentionally keep emotional texture low. |

Related deterministic metrics: `sentence_burstiness`, `bold_colon_listicle`,
`one_line_staccato`, `connective_paragraph_openers`, `signpost_density`,
`opener_repetition`, and `participial_closer_share`.

## Silhouette: metrics and anti-gaming

| Tell | What fires |
|------|------------|
| Scaffold openers | Body paragraphs opening on a discourse-cue class instead of their own claim — scanner-enforced (`scaffold_opener_share`). |
| Recap loop | Opening vocabulary that vanishes mid-document and returns at the end — scanner-enforced (`callback_content`, strongest single tell). |
| Rotating opener roles | Several distinct cue-opener classes rotating like a template — scanner-enforced (`role_entropy_bits`). |
| Preview-then-fulfill | Intro content words reappearing as body-paragraph heads — scanner-enforced (`preview_fulfillment`). |
| Heading preview | Section headings restating the intro's outline — scanner-enforced (`heading_preview`, retained under `--genre docs`). |

Anti-gaming: a cue-deletion attack collapses the scaffold and role metrics, so
silhouette must be scored jointly with `structure_scan.py` (staccato /
opener_repetition) as the lower fence.
