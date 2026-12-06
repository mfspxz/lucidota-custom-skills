# Messenger Outbox Drafts

Write every pending Messenger reply first, pile the drafts into a queue file, and let Tasker on the phone batch-send the pile when the batch is complete.

## Write all drafts first

- Read the pending conversations through the Messenger connector and draft a reply for each one in the user's voice before writing any file.

- Keep every draft to a single line with no newline characters and no triple pipe sequence anywhere in the text.

- A message that needs a line break becomes consecutive drafts to the same target, one per line.

- Get the user's approval on the drafts before anything is queued for sending.

## Build the queue

- Run `scripts/outbox_writer.py build` with a drafts JSON list of user id, display name and text, and let it assign a slug shaped like YYYYMMDD-HHMM-N.

- The writer validates every draft and refuses to write anything when one fails, so a failed build means the batch is not written and you say so.

- Check the built file with `scripts/outbox_writer.py validate` before it goes anywhere.

- Never hand-write a queue file and never overwrite one that already exists.

## Fire the batch

- Overwrite the manifest with `scripts/outbox_writer.py manifest` only after every queue file in the batch is uploaded to the Drive folder TaskerOutbox.

- The manifest lists queue filenames one per line with no trailing newline, and Tasker fires on the file closing, so the manifest is written once per batch and never appended to.

- Upload the queue files and the manifest to Drive with the Drive connector, then let FolderSync carry them to the phone.

## Confirm completion

- Check for the completion file with `scripts/outbox_writer.py done-check` before writing the next manifest.

- One batch stays in flight at a time, and a new manifest waits until the previous batch shows done.

- A queue that dies mid-batch stays unarchived on the phone, so re-list it in the next manifest only after checking which of its drafts already sent.

## What can go wrong

- A trailing newline or a blank line in a queue file makes Tasker open an empty thread and stop the task, which is why the writer and the validator exist.

- The phone must be on and unlocked while a batch sends, because the automation cannot tap through a lock screen.

- The send tap is the one unproven piece of the Tasker project, so the first run is one draft with the user watching, and a miss leaves the text sitting unsent rather than sending anything wrong.

- The full workflow lives at `~/workspace/tasker-messenger/OUTBOX-WORKFLOW.md`, and the Tasker project lives at `~/workspace/tasker-messenger/Messenger-Outbox.prj.xml`.

- Verified end to end on Nov 18, 2026 with fixture drafts, byte-exact format checks, four failing-input tests, and a live Drive completion check. A live send on the phone is still untested and is the user's step.
