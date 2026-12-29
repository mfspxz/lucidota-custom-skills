# Mass Inference Dispatch

## Build real jobs, not filler

- Tie every job to a real unit of work before firing, naming its row, crate, file, or other destination, the source material bound into its prompt, and the gate its output must pass to land.

- Never pad a batch to the requested count with synthetic combinations of domains and task classes, because probe volume presented as build work moves almost no code and the user will ask what the jobs actually did.

- Label a batch as probes when probing rate, model behaviour, or truncation is the real purpose, and keep probe results out of every build progress count.

- Say plainly when the real denominator is smaller than the requested count, then map several materially different jobs onto each real unit with distinct sub outcomes or report the shortfall, and never invent units to reach the number.

- Validate the whole list before firing, checking that every job has its source bound, its model pin is still serving, and its destination exists, and hold the jobs that fail validation with their named cause instead of firing them to fail.

## Show the list and map before firing

- Present the full job list with its logical map, destinations, sequencing rationale, expected landing, and waves to completion before firing whenever the user asks to see the jobs or holds firing for approval.

- Hold all firing until that approval lands, and fire only the scope approved, whether that is one wave or the whole batch.

- Disclose any jobs already fired before a hold arrived, with their checkpoint state, instead of presenting the batch as untouched.

- Answer what the jobs move forward from the map itself, naming the destination each group lands in, and admit it directly when a past batch was synthetic probes rather than build jobs.

## Calibrate with a pilot

- Probe the named model first and report the context window and token cap you actually set, because an unproven cap claim and a tiny cap both waste the batch.

- Give reasoning models a generous completion budget, since they spend tokens on reasoning before content, and treat a length finish reason as truncated and unusable rather than as an answer.

- Fire a small pilot wave first, inside the approved scope, and read its usable rate before the full batch, then recalibrate the cap, prompt size, or model pin when truncation dominates.

- Swap a dead or retired model pin only within what the user approved, and record every swap beside the job it changed.

## Fire separate contexts under one limiter

- Send each job as its own request in its own context window, never as one giant combined context, and say so plainly when the user checks.

- Pace all shards through one aggregate rate limiter, keeping concurrency multiplied by per agent rate at or under the approved aggregate cap.

- Checkpoint one row per job as it completes, recording transport result, finish reason, and usability, so an interruption leaves exact coverage instead of a guess.

- Stop firing on a real rate limit response and resume only the missing jobs after the window, and distinguish a rate limit in the response status from the same digits appearing inside generated content.

## Adjudicate, integrate, and count honestly

- Report fired, transport ok, usable, adjudicated, and integrated as separate counts over the batch denominator, because each step loses jobs and collapsing them inflates progress.

- Count a job as integrated only when its output is adjudicated into a landed change at its destination with its checks run and a receipt recorded, and count text alone as zero toward the denominator.

- Count a rejected or killed output as adjudicated and not integrated, with the reason kept beside the job.

- Report the denominator units closed separately from jobs integrated, since several jobs can land on one unit and one job closing a unit is the progress the user asked for.

- Reconcile every headline count against its split before reporting or relaying it anywhere. Add the split parts with a deterministic command through `muse.exec`, and send the numbers only when the parts sum to the headline, or when the headline is explicitly labelled as a different subset with its own denominator. When they do not reconcile, report that denominator as unknown and name the mismatch instead of inventing a subset explanation to rescue it.

- Label what changed whenever a count jumps sharply between reports, naming whether new work landed, a gate opened, acceptance runs executed, or the counting bar itself changed, so a large jump never reads as the bar quietly moving.

## Available connectors

- [NVIDIA NIM](~/workspace/custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md) for NIM model calls, model pins, and the reasoning token behaviour of its CLI.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use the resumable probe battery method for checkpoint rows and missing only resume when the batch is long enough to be interrupted, and keep its coverage reporting separate from integration counting.

- Fire fewer, larger jobs with full source context bound in when the pilot shows thin prompts producing unusable output, since usable rate beats call count.

- Sequence waves so early jobs unblock later destinations, and re-map the remaining jobs after each wave instead of firing a stale list to the end.
