# Factory Lane Operations

Launch organelle factory jobs at the width the box can actually compile, reset failed units through the receipt file, and verify assemblies by running their tests directly.

## Know the factory

- The factory lives at `~/workspace/organelle/factory`, and the scheduler binary is `scheduler/target/debug/organelle-factory`.

- Build and test the scheduler only from the scheduler directory, because building from the factory root targets a different directory and runs a different test set.

- A work order file holds a title line, a rules block, a types block with one numbered line per unit giving its struct and its input and output type refs, and numbered goal lines, one per unit.

- The scheduler turns each goal into one work unit, dispatches up to the parallel limit per round, and composes the finished units into an assembly under the job directory.

- The factory dep set, the contract-definitions injection, and the repair loop live in the workers and the scheduler, so read them before changing how a job runs.

## Launch at the width the box holds

- Run at most three jobs at a time, each with `--parallel 6`, rolling, because the box has one and a half shared CPUs and the compile step is the binding constraint, not provider quota.

- Launch with `FACTORY_PROVIDERS=deepseek,nvidia` and the adaptive NVIDIA model set: `FACTORY_NVIDIA_MODEL=nvidia/nemotron-3-ultra-550b-a55b` (dense tier), `FACTORY_NVIDIA_FAST_MODEL=nvidia/nemotron-3.5-bolt-e4b` (fast tier), `FACTORY_NVIDIA_MEDIUM_MODEL=poolside/laguna-xs-2.1` (medium tier). The adapter picks per unit by size — dense units → 550b, small/repair units → bolt-e4b, the rest → laguna-xs — because NVIDIA is a suite, not one model; a single hard-wired model is the bug pattern (2026-11-19 correction). 550b verified 2026-11-19: passed the w3run-port unit 30/30 first attempt, zero repairs; bolt/laguna verified clean non-reasoning content the same day. `FACTORY_NVIDIA_MODEL_MODE=pin` restores single-model behavior (escape hatch only).

- Put `$HOME/.cargo/bin` on the path before launching, because cargo is not on the default path.

- Pass `--timeout 1200` and an `--input-hash` that is the sha256 of the workorder file, and recompute the hash whenever the work order changes.

- Always pass `--workdir <job dir>` so worktrees namespace per job (`p6v21` → `p6v21-uN`). Without it the scheduler falls back to `job` and concurrent jobs share `job-uN` worktrees — p6v21 launch 1 collided with 3hop and had to be aborted (2026-11-19). `factory_lane.py launch-cmd` adds it automatically; hand-rolled launches must add it too.

- Run `~/workspace/custom-skills/local-factory-lane/scripts/factory_lane.py launch-cmd` to print the exact launch command with its hash, and add `--exec` only when the lane is free, because the script refuses to launch while three factory jobs are already running.

## Read the receipt file on failure

- A failed unit is not re-dispatched on re-run, so a relaunch without a reset silently does nothing for that unit.

- The receipt file at `receipts/units/<id>.receipt.json` is authoritative for why a unit failed, because state.json carries no failure detail.

- Read the receipt's test tail, which is a list of lines, and diagnose whether the failure is a spec gap in the goal text or a factory defect.

- A spec gap gets fixed by tightening the goal text in the work order, which changes the input hash, while a factory defect gets fixed in the factory itself, and neither gets fixed by a blind retry.

## Reset and relaunch

- Run `~/workspace/custom-skills/local-factory-lane/scripts/factory_lane.py reset-unit` for the failed unit, because it prints the receipt summary, sets the unit back to pending, drops any stale receipt or note keys, and verifies the reset by reading state.json back before it reports success.

- Never relaunch before the reset is verified on re-read, because a parallel exec can race a reset against a relaunch.

- Relaunch with the same command and the recomputed input hash, and leave the other units alone, because their receipts still stand.

## Verify by direct test

- A job is done only when `cargo test` run directly in the assembly directory passes, so run `~/workspace/custom-skills/local-factory-lane/scripts/factory_lane.py verify` and read the passed and failed counts from its output.

- Never trust state.json or a receipt claim alone, because a poisoned build cache once made receipts lie while the assembly tests stayed true.

- Check `~/workspace/custom-skills/local-factory-lane/scripts/factory_lane.py status` for the unit counts by status, the failed units with their receipt paths, and the assembly test results.

- Keep build caches per job, never share one target directory across jobs, because all jobs name their unit crates the same way and cargo fingerprints by name.

- Never use a destructive git operation in the factory or any worktree, and never stage, reset, or clean another lane's uncommitted work.

- Verified end to end on Nov 18, 2026 with a fixture job covering status counts, a launch command whose hash matched sha256sum, a failed-unit reset verified on re-read, a refusal to reset a done unit, and direct-test verification green on a passing crate and red on a failing crate. No real factory job was launched during testing.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
