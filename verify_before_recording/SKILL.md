# Verify Before Recording

## Assert the tool actually ran

- Run the tool on its own first and read its version or a known good output before trusting any sweep, test, or build that depends on it.

- Put required binaries on the path explicitly before the run, for example by exporting the cargo path, and confirm the resolved binary path in the output.

- Treat an empty, instant, or all clean result from a tool you have not asserted as unknown, never as a pass.

- Split chained commands so a failure in one step cannot hide inside the output of the next step, and check the exit status of each step separately.

## Read the real output before claiming

- Wait for the command, test, or delegated lane to finish, then read its actual output, counts, and exit status before writing any summary of it.

- Match the claim to the exact output you read, naming passed and failed counts, the directory or tree tested, and the boundary reached, such as test verified rather than operationally verified.

- Hold the claim when output is partial, still running, or produced by a different tree, model, or version than the one the claim describes.

- Re-run the check yourself when a receipt, a state file, or another agent reports success without the underlying output attached.

## Re-verify signatures after the last edit

- Treat signing as the last write to a deliverable, and run the signature verification after signing and after any later edit to the signed file, its sidecar, or its manifest entry.

- Stop and re-sign when a file changes after it was signed, because the earlier signature no longer covers the current bytes even when the edit looks trivial.

- Check that the sidecar file exists on disk for every manifest entry you rely on, and read the verification output for each one instead of trusting the manifest row alone.

- Name the verification run in the handoff or ledger entry, with the count verified and the count failed, and place that entry after the final edit and the final verification.

- Re-verify every signature a lane reports when the lane also edited files after its signing step, and record a failed verification as a failed deliverable rather than a paperwork detail.

## Record only after verification

- Write the ledger entry, status update, or signature only after the verification above, and include the evidence handle the entry rests on.

- Correct a premature entry with a new superseding entry that names the earlier entry and the re-run result, never by editing the original.

- Report a blocked or failed verification plainly with the missing input or the failing output, and keep other lanes moving while that one waits.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Prefer a deterministic checker or a direct test run over an agent summary whenever the claim will be signed, ledgered, or reported to the user.

- Use incremental output files for long lanes, so a lane that dies silently still leaves verifiable partial evidence instead of an unverifiable final claim.
