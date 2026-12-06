---
name: louisiana
description: OPERATION LOUISIANA standing operating procedure — build and repair deterministic engineering machinery under the anti-self-certification invariants. Use whenever Louisiana work is ordered or referenced (rating or attacking the Polaris Omega / luci2ota build, red-teaming a component, repairing a proven defect, reducing machinery, verifying invariant enforcement, promoting a change), and whenever any estate work needs the attack → repair → counterattack → reduce → verify → promote loop. The six capabilities are durable workflow definitions in ~/workspace/OPERATION-LOUISIANA/workflows/ — run them from there; do not re-derive this procedure from chat history.
---

# OPERATION LOUISIANA — The Perfect Engineer

## Prime directive

Build an engineering machine that happens to have access to intelligence,
rather than an intelligent machine pretending to be an engineer.

The deterministic engine is the engineer. The LLM is a replaceable component —
a probabilistic function with an explicit contract. It may propose candidate
interpretations, hypotheses, draft code, and workflow structures at named
proposal points. Its output is **data, not authority**: it never grants
permissions, never declares its own proposals verified, never modifies routing
or acceptance policy, never circumvents resource limits, and never suppresses
contradictory results. Model failure degrades capability gracefully; it never
collapses the system. Unknown is a valid state. Incorrect certainty is not.

Programme home: `~/workspace/OPERATION-LOUISIANA/`

- `baseline-bundle.zip` — the converged Polaris Omega package as received
  (sha256 ba7c3147…), frozen. Never modified.
- `src/` — the working copy. All building happens here, never in the baseline.
- `redteam/` — Lane A (workflow) and Lane B (verifiers) reports and the
  executable counterexample corpus. Preserved permanently.
- `receipts/` — fix-lane reports and before-state copies
  (`before-fix-lane*/`) preserved before every edit.
- `workflows/` — the six capability definitions + the composed loop (below).
- `ROUTER-ESTATE-INVENTORY.md` — what already exists for the routing organ.

## The ten invariants (Order 002 — verbatim, non-negotiable)

The common defect across every Louisiana finding is **self-certification**.
These invariants are enforced at the smallest shared enforcement boundary,
never patched per-consumer:

1. No proposal controls its acceptance policy.
2. No producer certifies its own output.
3. No receipt establishes authority merely through structural validity.
4. No workflow reaches verified completion without satisfying every mandatory, applicable verification obligation.
5. No missing evidence becomes affirmative evidence.
6. No aggregation silently discards contradictory evidence.
7. No padding changes the measured dependence on inference.
8. No verification mechanism passes vacuously.
9. No untrusted model output directly authorizes a state mutation.
10. No component may alter the conditions governing its own promotion.

Supporting rules that follow from them:

- A verification receipt binds the exact claim, input digest, output digest,
  verifier identity and version, policy version, execution identity, and
  applicable evidence — in the in-toto Statement v1 layout (see
  `workflows/README.md`). Receipts are single-use per execution identity:
  forged or replayed receipts never satisfy completion. Authenticity
  establishes provenance; it does not establish correctness.
- **Execution completion is not verified success.** Failed, cancelled,
  disputed, and inconclusive workflows terminate honestly in their own states
  and are never misrepresented as successful.
- **95/5 is measured, not counted.** Report model invocations, generated
  tokens, model-dependent decisions, model-dependent execution time, and
  authority-bearing decisions separately. Step counts are a diagnostic, never
  the metric. Exact zero-inference enforcement survives as an independent hard
  constraint (a policy cap of 0 rejects any model proposal at any scale).
- Every recurring invariant becomes an unconditional deterministic function.
- Lifecycle and authorization machinery gets a formal transition model:
  exhaustively explore bounded state spaces, challenging ordering,
  duplication, omission, replay, substitution, stale evidence, concurrency,
  and policy changes.

## The six capabilities (durable definitions, not permanent agents)

Definitions: `~/workspace/OPERATION-LOUISIANA/workflows/`
(`attack.json`, `repair.json`, `counterattack.json`, `reduce.json`,
`verify.json`, `promote.json`, composed by `louisiana-loop.json`).
Each is a current `luci2ota-layer2` `WorkflowSpec` plus an `x-louisiana`
extension (typed I/O, dependencies, verification obligations, receipt
requirements — the typed-DAG migration target). Run a capability by executing
its definition's steps under the governor-pinned policy.

- **ATTACK** — run against any component carrying a consequential claim, and
  first against anything newly built or converged. Discover executable
  counterexamples; grade claims PROVEN / DISPROVEN / UNKNOWN from executed
  fixtures and independent oracles only.
- **REPAIR** — run on DISPROVEN claims with reproducing fixtures. Minimal
  correction at the smallest shared enforcement boundary (standard below).
- **COUNTERATTACK** — run on every repair, without exception, before anything
  downstream. Attack the correction, the red team's own fixtures, and the
  acceptance criteria. A confirmed self-certification breach blocks promotion
  absolutely.
- **REDUCE** — run on counterattack-clean state. Stronger guarantees with
  less code, fewer privileged interfaces, fewer representable invalid states,
  fewer dependencies. Make invalid states unrepresentable wherever practical.
  Any verdict change across a reduction reverts it.
- **VERIFY** — run before any promotion, in a fresh context, from primary
  artifacts. Independently establish that the explicit invariants are
  enforced: full suite + full fixture corpus + named invariant probes +
  bounded state-space exploration + measurement recomputation. State the
  verification boundary (what was not checked) in the report.
- **PROMOTE** — run only on a VERIFY receipt of PROVEN with complete
  obligation coverage. Selective commit by explicit path list, signed
  artifacts, registry update as a PENDING-CHAIN draft, ledger payload.
  Promotion is based on independently demonstrated enforcement of explicit
  invariants — **never on green tests alone**.

The cycle is REPAIR → ATTACK → REDUCE → VERIFY → PROMOTE → REPEAT:
counterexample first, then the adversarial half (attack, counterattack),
then reduction, then independent verification, then evidence-bound
promotion. The loop terminates honestly — UNKNOWN, DISPROVEN-for-now, or
budget exhausted — and never manufactures work to stay alive.

## Reuse-first law

Before building anything, search what already exists, in this order:
capability registry (`~/workspace/capability-registry/registry.jsonl`) →
estate indexes (`ALGO-INDEX.md`, `TOOL-INDEX.md` under
`~/workspace/hypertimeline-analysis-2026-11-27/`) → IX for code structure →
the estate source itself. **A registry hit must be wired, not
reimplemented.** The registry already holds an installed gate-and-receipt
shelf — `ref-replay-registry`, `ref-hash-seal`, `ref-typed-hash`,
`ref-typed-commit`, `ref-policy-gate`, `ref-evidence-gate`,
`ref-epistemic-gate`, `ref-verified-context`, `ref-ledger-append`,
`ref-keystore`, `ref-credential-broker`, `organelle/claim-reconciler` — plus
`proof-ledger-wsign` (proven) for Ed25519 signing. Any new implementation
requires a written justification naming why the existing mechanism cannot be
reused, repaired, or adapted. Never implement a second version of an existing
capability without that demonstration.

## Counterexample-first repair standard

1. **Fixture before fix.** No repair starts without a reproduced,
   executable counterexample. A finding that does not reproduce is UNKNOWN,
   not repaired.
2. Preserve before-evidence (originals copied to `receipts/before-*/` with
   digests) before any edit. Originals and baselines are never modified.
3. Smallest correct change at the smallest shared enforcement boundary.
4. **The fix must kill the fixture** — and the full pre-existing test suite
   must still pass (zero silent capability loss), and the full redteam
   corpus must be re-run (a fix may resurrect an older defect).
5. The killed counterexample becomes a permanent regression fixture.
6. Then COUNTERATTACK attacks the repair, and VERIFY establishes the result
   independently. Green tests alone never promote anything.

## Standing facts a Louisiana session must not rediscover

- The converged build's foundations were rated 6.5/10 (Nov 29, 2026):
  graphapp, BABEL, lowland, and the four-layer trust architecture are worth
  preserving; the routing organ does not exist yet and is the principal
  deliverable once the trust boundary survives.
- Proven foundation defects (Lane A, all charges PROVEN, 11 executable
  counterexamples in `redteam/workflow-counterexamples.rs`): the flat
  `WorkflowSpec` wearing a DAG's name; the self-set AI cap; floor-division
  cap-0 bypass; the padding game; shared and unbound verification.
- Proven verifier defects (Lane B, 13 findings): lifecycle `Done` reachable
  with no receipt at all; BABEL's lossy gate unable to fail and passing
  vacuously; self-minted MutationGate receipts; an empty query returning
  Proven; non-sticky graphapp verdicts (B2 persists; the A1 fold defect was
  genuinely fixed in convergence).
- The converged graphapp silently lost the PERMISSION-01 authority gate
  (present, 52/52 tests, in `~/workspace/kernel-bench`'s merge.rs). Any
  convergence or reduction work must reconcile divergences by differential
  verification — unknown equivalence is not equivalence.
- Estate substrate to build on: converged graphapp (operational std-only
  algorithms, anytime search with budgets, deterministic actor engine);
  workflow-db (14,508 workflows — hashes and occurrence pointers only, so a
  structure-extraction pass precedes any workflow retrieval); the capability
  registry (137 entries, contracts too thin to route on — typed I/O,
  problem-class, and complexity fields are the gap).

## House rules that bind Louisiana work

- Rust only for first-party implementation. Cargo always under
  `systemd-run --scope`; never build in `/tmp`; disk gate 20 GB free,
  RAM gate ~800 MB free.
- No destructive git operations, ever (no reset, stash, clean, force-push,
  history rewriting). Stage selectively by path; commit verified changes.
- Preserve originals, counterexamples, and failed approaches. Nothing is
  deleted to make a result look clean.
- Every claim carries its verification boundary on the ten-state ladder;
  never promote beyond demonstrated evidence.
- Deliverables get signed receipts (`~/workspace/proof-ledger/pl wsign`),
  and consequential transitions get ledger entries via the governor.
