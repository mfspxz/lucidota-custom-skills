# Estate Git Push

## Census before claiming

- Enumerate the repositories in scope with a deterministic script through `muse.exec`, and record the denominator before pushing anything.

- Run the census, fetch, dirty checks, pushes, and remote head verification in parallel with bounded concurrency, around eight repositories at a time, and never walk the estate one repository at a time. A serial census is the known slow path here. On 2026-12-27 the parallel form did the whole estate census in about ninety seconds, while the serial form was still running after ten minutes, twice in one day.

- Reuse the existing parallel sync at `~/workspace/bin/github-sync.py` when it is present and its scope fits, since it already fetches every repository, fast forwards clean trees that are behind, pushes clean trees that are ahead, and writes `~/workspace/github-sync/latest-summary.json`. Read that script before relying on it, note that its dirty count covers tracked changes only, and write a new parallel census only for the part it does not cover, such as selective commits in dirty trees.

- Give every per repository command a timeout, mark a repository that times out as unknown, and keep moving. One slow dirty check never holds the whole batch or the status answer hostage.

- Record each repository with separate flags for dirty, ahead of its remote tracking ref, without a remote, without a head commit, and unknown, because those flags overlap and their counts do not sum to the denominator.

- Read the flags with `git -C <repo> status --porcelain`, `git -C <repo> remote`, `git -C <repo> rev-parse HEAD`, and `git -C <repo> rev-list --count @{upstream}..HEAD` when an upstream exists, and keep the per repository rows in a file the user can inspect.

- Count a repository as complete only when it is clean, has a remote, and has zero unpushed commits, and use that complete count over the denominator for the headline percentage.

- State whether ahead counts come from a fresh fetch or from local remote tracking refs, because a percentage built on stale tracking refs is not live verified.

- Treat a dirty tree as unpushed work even when its branch has no unpushed commits, and never clean, stash, reset, or force checkout a tree to make the census look better.

- Leave a repository that another active lane is writing in out of the batch, and name it in the report instead of pushing under that lane.

## Test each route separately

- Name the exact route you are testing, because a GitHub connector permission denial, a git transport with no credential, and an API token that only a connector surrogate can present are three different blockers with three different fixes.

- Test a credential by invoking it on a harmless read and reading the result, and never report a stored credential as working or dead from its presence alone.

- Remember that a token held for API calls through a surrogate never enters a shell process, so plain git cannot spend it, and do not report that route as a git push route.

- Treat a connector snapshot upload as a file snapshot rather than a push, because it carries no local commit history, tags, deletions, or binary contents, and use it only when that loss fits what the user asked for.

- Push through the first route that works for a repository instead of firing every route at once, and retest the route when a later repository fails, because repository selection can differ per repository.

## Push one, then the batch

- Push one representative repository first and read back the remote head, then continue with the rest only when that pilot lands. The pilot proves the route before the parallel batch starts.

- Commit dirty work only in the way the user directed for that tree, with selective staging, and keep unrelated changes in separate commits. Prepare different trees in parallel and keep the staging inside one tree serial, so selective commits never become the serial bottleneck either.

- Create a missing remote repository only when the user directed creation, and record the new remote beside the local path in the census file.

- Verify each push by comparing the local head with the remote head after the push, and report commits landed separately from repository complete, because a dirty tree can have every commit pushed and still hold unpushed work.

- Keep going past a blocked repository with the independent ones, and collect every blocked repository with its named cause instead of stopping the whole batch or retrying the same failing route.

## Report status in plain English

- Answer a push status question with the verified numbers first, giving the complete count over the denominator and its percentage, then the overlapping dirty, no remote, and unpushed commit counts with the repositories behind them. When a fresh census is still running, answer from the last census file or sync summary, label its age, and label a sync summary count as tracked changes only, instead of reporting that there is no denominator yet.

- Name the one blocker and the one action that unblocks it when a push cannot land, and say plainly what will happen the moment that action is done.

- Never echo the push order back as a status, and never present an exit code, a started lane, or a snapshot upload as a landed push.

- Say unknown for any repository the census could not classify, and keep unknown out of both the pushed count and the blocked count.

## Available connectors

- [GitHub](/opt/hatch/connectors/github/CONNECTOR.md) for repository access through the official MCP server and for snapshot uploads when a snapshot fits the request.

- [GitHub vault PAT](~/workspace/custom-connectors/custom.github/CONNECTOR.md) for API calls through the vault stored token, which proves API access and does not give plain git a credential.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Re-run the census after the batch and report the before and after counts side by side, so progress is a measured difference rather than a claim.

- Offer a zip or bundle of the unpushed trees when no push route is open and the user wants a backup in hand, after a secret scan of what goes in, and label it as a backup rather than as a push.
