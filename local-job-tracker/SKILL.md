# Job Application Tracker

Find roles, draft truthful covers, apply, and track every target as submitted versus blocked with receipts, against the hundred-application goal.

## Find roles without self-filtering

- Start from the existing target list at `~/workspace/job-hunt-100/targets-2026-10-27.md`, which holds 108 researched AI roles, and add new roles to the ledger with `scripts/job_tracker.py add`.

- A posting that asks for seven or more years of experience or a university degree is included anyway, because the user does not self-filter on posted requirements.

- Record the requirement as written, and never use it as a reason to drop a role.

- Copy every link verbatim from a search result or the posting itself, and never guess or construct a URL.

## Verify the role is open first

- Check each posting is still live before any application lane launches against it, because dead links burn whole waves.

- Entries marked stale-check need the open check first, and the Oct 27 wave proved the risk reaches beyond the flagged set, so verify-open-first applies to every target.

- A role that was removed or closed goes to closed with the evidence, and the closest current role is never substituted without the user asking.

## Draft truthful covers

- Draft one cover per role in the user's voice, grounded in his resume at `~/workspace/job-hunt-100/resume-master.txt` and the templates under `~/workspace/job-pipeline/applications/`.

- Answer every question truthfully, and never invent a degree, years of experience, a qualification, or a number.

- Use his current phone number from memory, and check it is current before writing it into any draft.

- Keep his pitch register, which is the right contract at the right price with proven numbers only, not a nine-to-five job seeker.

## Apply email first, then portals

- Prefer an email apply route when one exists, because it skips the form walls that blocked whole waves before.

- Portal forms go through the browser, one role per lane, with the resume attached and every field answered truthfully.

- A mandatory phone or street address field with nothing on file is a block, never an invention, so record it as blocked with the field named.

- A CAPTCHA or human-verification challenge at submit is a block, never a bypass, so record it as blocked and move on.

- An account-gated board with no account on file is blocked with the account named, and no account is created without the user.

## Track submitted versus blocked

- Every target lives in the JSONL ledger at `~/workspace/job-hunt-100/applications.jsonl`, and the tracker script owns its writes.

- Record a submission with `scripts/job_tracker.py submit`, giving the route and the confirmation text from the confirmation page or email, plus the application id when one is shown.

- Record a block, a close, or a skip with the reason, using `scripts/job_tracker.py block`, `close`, or `skip`.

- Only queued records move, so a record that already sits in a terminal state cannot be moved again.

- Report submitted versus blocked with the numbers literal, so a target list is never presented as submissions and an in-flight lane is never presented as applied.

- Run `scripts/job_tracker.py scoreboard` for the counts, the progress against the hundred goal, and the blocked list with reasons.

- Seed the ledger from the existing target list with `scripts/job_tracker.py import-targets`, and run it with `--dry-run` first to prove the parser handles every entry.

- Verified end to end on Nov 18, 2026 with fixture targets covering add, duplicate URL collapse, submit with receipt, block, close, skip, an illegal re-transition refusal, id stability across runs, and a dry-run import that parsed all 108 entries of the real target list. No real application was submitted during testing.

## Available connectors

- [Gmail](/opt/hatch/connectors/gmail/CONNECTOR.md) for email apply routes and for checking confirmation mail.

- [Google Drive](/opt/hatch/connectors/google_drive/CONNECTOR.md) for the resume and cover files when they live in Drive.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- Use `browser.browse` for portal applications, because forms need a live browser session, and carry the exact role URL, the resume file, and the truthful answers into the task.

- Verify each posting is open with a text fetch before launching a browser lane, because a dead link wastes the lane.
