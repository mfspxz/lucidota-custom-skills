# VM Disk Cleanup

## Measure the right disk first

- Run `df -h` on the home directory before deleting anything and record total size, used space, and available space, because available space measured by `df` is the number the cleanup target is judged against.

- Treat the VM home disk and every external service as different disks, so a full VM drive is fixed only by removing local material and never by deleting anything from Google Drive, GitHub, or another external service.

- Convert the order into one measured target before starting, stating it as available space out of total size, and check any percentage the user gave against that same total.

- Distrust directory size sums as proof of reclaimed space on this btrfs disk, where shared extents make `du` overcount, and re-measure with `df` after each class of deletions instead of adding up the sizes of what was removed.

## Pause and prioritize as ordered

- Treat a cleanup order that pauses other work as total, so stop dispatching and reporting unrelated jobs until the measured target is met or a genuine blocker needs the user.

- Work the cleanup without interim progress reports when the user said not to be bothered.

## Delete only what is safe to lose

- Classify every candidate before deleting it, and delete only regenerable build output and caches, scratch files, duplicates proven identical by hash, or material verified as preserved elsewhere.

- Verify preservation before deleting the local copy, with a remote head check for pushed repositories or a hash comparison for an uploaded archive, and treat an unverified copy as no copy at all.

- Keep unique source, uncommitted or dirty working trees, ledgers, memory files, keys, and any tree an active lane is using, however large they are.

- Check for running processes before removing a build directory, because a live service may be executing a binary from inside it, and leave that directory alone or restart the service from a kept binary first.

- Remove the largest safe class first, re-measure available space, and continue class by class until the target is met, so the riskiest judgement calls are only made if the easy space is not enough.

- Stop once measured available space reaches the target, and do not delete further material for its own sake.

## Keep the disk from refilling

- Sweep the build directories and scratch a job created in the same turn that job finishes, instead of leaving them for a later cleanup order.

- Check available space and free memory before starting work that clones, downloads, or builds at scale, free safe space first when the check shows the work would fill the disk, and do not start a big build with under 20 GB available or under 800 MB of free RAM.

- Prefer one shared build directory or cache over a fresh copy per lane or per checkout when the tooling supports it.

- Say plainly when a job needs more disk than the safe headroom allows, instead of starting it and letting it fail partway or squeeze out other work.

## Report the measured result

- Report starting available space, ending available space measured by `df`, and the classes of material removed, in one short message.

- Never report a cleanup done on the strength of what was deleted, a percentage estimate, or partial progress, because only the measured available space against the target settles it.

- State what was deliberately kept and why when the target was not reached, and name the decision that would unblock the rest, so the shortfall reads as a named decision for the user rather than unfinished sweeping.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Compress cold archives that must stay local when deletion is not safe, and verify the archive opens and hashes match before removing the uncompressed original.

- Rebuild a deleted build directory on demand rather than keeping it, and accept the rebuild cost as the price of the headroom.
