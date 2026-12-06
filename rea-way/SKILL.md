---
name: rea-way
description: The estate pipeline binding of upstream REA (morluto/rea, MIT): run development work that touches existing, recovered, or third-party material under REA's own evidence discipline — observations, inferences, and unknowns distinguished, Evidence cited, a finding ledger kept — with the estate's register, ledger, sandbox, and PRAXIS bindings carried as labelled adapters. For reverse engineering itself, upstream's own skill (reverse-engineer-anything) governs verbatim; this skill does not restate it.
metadata:
  version: "2"
---

# The REA Way — estate pipeline binding of upstream REA

REA is upstream's work: **morluto/rea** (MIT), acquired whole at pinned
commit `c6438a886adc347d0d806334b23cbb215a2f65dd`, package
`rea-agents` 7.0.0, local tree `~/workspace/rea-lab/rea/`. This skill
binds the estate development pipeline to REA's discipline. It is an
**adapter, not a restatement**: where upstream has a procedure, term,
or artifact, upstream's governs and is cited; estate-only bindings are
confined to the sections labelled ESTATE ADAPTER. Alignment record:
`~/workspace/rea-lab/results/REA-ALIGNMENT.md` (DEC-2026-D4).

## For reverse engineering, use upstream's skill — verbatim

- Any task whose claim depends on a shipped binary or package,
  decompilation, requested runtime evidence, or comparison with
  behaviour not established by available source follows
  `~/workspace/custom-skills/reverse-engineer-anything/SKILL.md` —
  upstream's packaged skill, installed byte-true from the pinned tree
  (including its `references/`). Do not paraphrase it, summarize it
  into local dialect, or substitute this skill for it.
- Upstream's routing rules come from that skill: route the target
  first; connect only when needed; for an unsupported client use
  manual stdio registration or the CLI; `rea setup` shows its planned
  changes and is applied only after approval, and never installs or
  upgrades Node.js, npm, Java, Ghidra, IDA, or other unrelated
  software (upstream `AGENTS.md`, "Product and Authority";
  `.agents/skills/reverse-engineer-anything/SKILL.md`, "Connect only
  when needed").

## Upstream's discipline, adopted as written

These are upstream's terms. Use them as upstream uses them.

- **Distinguish the kind of every statement.** "Distinguish
  observations, derivations, inferences, and unknowns; preserve
  Evidence provenance and session semantics" (upstream `AGENTS.md`,
  "Product and Authority"). The packaged skill states the same rule
  for conclusions: "Every conclusion must distinguish observations,
  inferences, and unknowns. Cite Evidence IDs, preserve limitations
  and incomplete coverage, and never imply that static analysis
  observed execution." (`.agents/skills/reverse-engineer-anything/
  SKILL.md`, "Work summary-first").
- **Work summary-first.** Start from the default/summary result and
  its inline Evidence; page into retained Evidence
  (`parent_evidence_id`, `inspect_analysis_view`,
  `export_evidence_bundle`) instead of repeating an analysis to get a
  bigger response (upstream skill, "Work summary-first").
- **Keep a finding ledger.** "Keep a concise finding ledger linking
  each conclusion to Evidence IDs, confidence, evidence type, search
  boundary, and remaining unknowns, so later passes and parallel
  workers can reuse it." (upstream skill, "Plan broader
  investigations").
- **Close every question explicitly.** "Before finishing, mark each
  question of the request as answered, partially answered, or
  unresolved; keep bounded negative searches bounded, and do not
  describe a broad investigation as complete while required questions
  remain open." (upstream skill, "Plan broader investigations").
- **Reuse matching state; do not repeat identical analysis.** Inspect
  the current session, artifact identity, and prior Evidence first;
  reuse only state that matches the target artifact and the request's
  constraints (upstream skill, "Plan broader investigations").
- **Corroborate with the evidence type the conclusion requires.**
  Runtime observation only when static evidence cannot answer the
  question and the required host access exists (upstream skill, "Plan
  broader investigations").

## ESTATE ADAPTER — run records and the register

Upstream's finding ledger is the method; the estate's register is its
local instance. This mapping is an estate binding, not an upstream
term.

- Open a run record before other work in
  `~/workspace/rea-lab/results/pipeline-runs/RUN-<yyyy>-<nnn>-<slug>/`
  from `~/workspace/rea-lab/results/PIPELINE-RUN-TEMPLATE.md`. The run
  record is the finding ledger for pipeline work: every conclusion
  links to its evidence (an Evidence ID where REA produced one, a
  file/hash/command record where it did not), with confidence,
  evidence type, search boundary, and remaining unknowns.
- Search the prior record before opening new work: the register
  (`~/workspace/rea-lab/results/register.jsonl`) and its reports, then
  the capability registry (`~/workspace/capability-registry/
  registry.jsonl`). This is upstream's reuse rule applied to the
  estate archive (lab `AGENTS.md` §3: research is cumulative; a
  contradicting result supersedes explicitly via the register's
  `supersedes` field, never silently).
- Append the register row when the run closes; investigations also
  file a report from `results/INVESTIGATION-TEMPLATE.md`.
- Proof Ledger appends are main-chat acts (lab `AGENTS.md` §6). A
  lane records its register row and notes the ledger receipt as owed;
  it does not append to the ledger itself.

## ESTATE ADAPTER — census, containment, provenance

Estate bindings for handling material. Upstream's corresponding
positions: REA "analyzes a private copy and never writes the selected
database" / does not modify the target (upstream skill, IDA and
Ghidra passages); the lab constitution's containment rules
(`~/workspace/rea-lab/AGENTS.md` §4) govern escalation.

- Census every piece of existing, recovered, or third-party material
  before building on it: exact name, exact version or commit, SHA-256
  manifest. Compare dual surviving trees byte by byte with
  `~/workspace/rea-lab/sandbox/tools/rea_tree_diff.py`.
- Stage script-bearing or executable material with the estate sandbox
  (`~/workspace/sandbox/target/release/sandbox`: `stage`, `verify`,
  `run`); never execute such material bare on the host. Static
  analysis is the default; any execution escalation records target,
  host, reason, and cleanup path in the run record first.
- Write `PROVENANCE.md` beside any ported, recreated, or
  format-compatible code, from
  `~/workspace/rea-lab/PROVENANCE-TEMPLATE.md` (an estate adapter
  implementing upstream's Evidence-provenance rule; worked example:
  `~/workspace/rea-lab/recreation/gta2/PROVENANCE.md`). Unlicensed and
  strong-copyleft sources are study-only unless the operator has
  accepted the licence in the record.

## ESTATE ADAPTER — verdicts, ladder, and gates

Estate vocabulary, kept because the estate's other systems speak it.
It grades claims; it does not replace upstream's
observations/inferences/unknowns discipline above.

- Every claim in a receipt carries one verdict — PROVEN, DISPROVEN,
  or UNKNOWN — with the evidence type named, counts with
  denominators, and uncovered items named. The result's state is
  placed on the estate evidence ladder (DISCOVERED … COMPLETE) and
  never reported above what the evidence supports. TEST-VERIFIED or
  higher requires a differential check: a second independent path
  agreeing with the first.
- Gate attachment points: factory work orders and Exchange dispatch
  packets cite the run ID and spec in goal text; lane briefs handing
  over recovered or third-party material attach the census and
  provenance requirements; PRAXIS context-envelope items for target
  identity, prior art, and verification resolve from the run record.
- Programmes registered under this binding are listed in
  `~/workspace/rea-lab/PIPELINE-CITIZENS.md` (GTA2 recreation,
  GreenPAK reconstruction); read it when a task touches either.
- Commit verified work in the repository that owns it, same turn,
  selective staging, no destructive git operations; where a tree is
  not a git repository, say so in the receipt instead of inventing
  one.

## Run-record checklist (estate bookkeeping)

The run record's sections — intake, census, provenance, spec,
implementation, differential check, receipt — are the estate's
filing order for the finding ledger, retained from DEC-2026-D3 as
bookkeeping. They are not an upstream REA procedure and must not be
cited as one; inside any reverse-engineering phase, upstream's skill
and its investigation flow govern the work itself.

## Available connectors

- REA itself is wired into Muse as the local connector `custom.rea-local` (standing rea-agents 7.0.0 install, manual-stdio route — see ~/workspace/custom-connectors/custom.rea-local/CONNECTOR.md and DEC-2026-D5). Its static/inspection surface is allowlisted; execution surfaces stay blocked client-side under the lab containment rule.
- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
