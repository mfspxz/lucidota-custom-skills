# Resumable probe battery

## Size the run before starting

- Multiply the item count by the probes per item and by the per-probe timeout to get the worst case, and treat any battery whose worst case passes a few minutes as interruptible.

- Read the battery script before running it and note where it checkpoints, what one checkpoint row proves, and whether it can run a subset of items.

- Record the run identity before starting, such as the run timestamp the script stamps on its rows, so rows from this run can be told apart from earlier runs.

## Run it so a kill does not erase it

- Start a long battery detached from the calling shell, with its output going to a log file in the workspace, and follow progress by reading the log and the checkpoint rows.

- Poll the checkpoint file for new rows instead of holding one long foreground command open, because the shell, the session, or the machine can be restarted under a foreground run.

- Check whether an orphaned battery process is still alive and still appending rows before starting anything new, and let a live orphan finish rather than probing the same items twice.

## Resume only what is missing

- After any interruption, read the checkpoint rows for this run and list which items are done and which are missing before deciding anything.

- Resume only the missing items when the script supports a subset, and when it does not, probe the missing items with the same probes the battery would have run and append rows in the same shape.

- Never re-run the whole battery to recover a partial run, because that re-probes finished items, duplicates their rows, and can be killed again at the same place.

- Never substitute a single quick probe for an item whose full probe set did not run, and never report that item as fully measured.

- Treat a repeated external kill as a coverage result to report, not as a reason to loop retries inside the same run.

## Report coverage honestly

- Report coverage as items done over items total, name every missing item, and say plainly when full completion is not certified.

- Compare status changes only for items measured in both runs, and keep a permanently retired or end-of-life item distinct from a new failure.

- Say where the checkpoint rows and the run log live so the next run can resume from evidence instead of memory.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Add a subset or resume option to the battery script itself when you own it, so missing-only resume is one command instead of hand-built probes.

- Shorten the per-probe timeout or split the battery across runs when the same items time out every cycle, and record that choice where the schedule is defined.
