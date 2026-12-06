# Ledger Append

Record every action, decision, and chat in the append-only ledger with one command, and verify the write landed.

## Append every action

- Run `scripts/ledger_append.py` with an actor, a type, a summary, and a detail for each completed work block, using the actor name for the agent that did the work.

- The wrapper builds the entry with a UTC ISO timestamp and a content id, calls the ledger writer, and prints the sequence number it received.

- Use `--dry-run` first when testing the wrapper or when you only want to see the entry that would be written.

- Ledger every major work block as it completes, and never batch the day into a single entry from memory.

## Verify after writing

- The wrapper greps the ledger file for the new entry id after writing and fails when the id is not found.

- Check a write with grep, never with the memory index, because the index lags file writes.

- When a ledger claim matters later, its sequence number is the receipt.

## Never edit or delete

- The ledger is append-only, so a wrong entry is corrected by a new entry that supersedes it, never by editing the old line.

- Never store a password, a secret, or a credential value in a ledger entry.

- Verified end to end on Nov 18, 2026 with a dry run and a live append at sequence 14801, confirmed present by grep.
