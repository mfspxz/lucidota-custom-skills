# Desktop app environments from a request

Use when someone asks for a Linux desktop app environment with a task, e.g.
"an Inkscape environment where the agent changes a poster's headline and
saves it". You drive the app on a build computer through REA's MCP tools,
write the task, export the bundle, witness it fresh. REA runs no model.
MCP-only; needs a Linux host with Docker, agentenv, REA's packed runtime.
A start reporting one missing: tell the person to run
`rea doctor --provider desktop_build` and apply its fixes, or
`rea setup --client <client> --desktop-build` and restart the client; stop.

Rules:

- Drive only with `act_on_build_computer`: never script the app, run
  commands in the computer, or write its files another way. Sole exception:
  a task's reader, which REA runs to check a file; it never makes seed/edit.
- Ask the upfront questions once, then work on your own; pause only when
  blocked. Seed content is synthetic, never real personal data.
- Close every computer you start, on success and on failure. Note the start
  time; the report gives the build time.
- Before driving a named app, check `desktop-build-app-quirks.md` for it:
  ~30 apps have a recorded install, save, title, lock or first-run trap.

## Ask once

One message, only what the request leaves open; keep the list for the
report. All answered: start without asking.

1. App and task, if unclear: what changes, in which document.
2. A starting file of their own, or you make one.
3. Measure after the witness? With which model, within which budget, harden
   until it lands in the band?
4. If so, review the tasks before those solves?

Cannot ask (headless `claude -p`): defaults, stated in first message and
report — archive install, synthetic seed, skip review, measure each task
within $4 total, named model, no hardening.

## When you are blocked

Stop, say what you need and wait only for:

- A licence the app/installer asks someone to accept: never accept it alone;
  name it and where to read it; once the person says they accept, record
  their words with `record_build_consent` kind `licence` and accept for them.
- Credentials: person writes each secret alone in a file named by a handle
  you choose (`keepassxc-master`) in `~/.config/rea/build-secrets/`
  (`$XDG_CONFIG_HOME` if set), `chmod 600`; wait for their word, then
  `type_secret`. Never ask in chat; never read/list/print that folder.
- A signed-in seed: withheld by default (below). Seed it only when the
  person says the bundle may hold it: `record_build_consent` kind
  `seed_sign_in`, export with `seed_sign_in: true`.
- An install this flow cannot do (below).

Decide everything else yourself; note it in the report.

## Sign-in and licence state

Sign-in/licence state is withheld from the seed; the receiver supplies
their own. Mark `pre-sign-in` just before and `post-sign-in` just after,
both before `seed`: owned files changed between them are withheld, left out
of the draft. A first-launch file (trial licence) changes before you can
mark: name it in `export_build_environment`'s `withhold`. `withheld_files`
lists each with the env var a deploy reads it from and the secret handle
holding its bytes; a check may not name one. Exact-bytes copies (`.bak`) are
refused, differing backups are not caught: trash backups before `seed`.
Withhold explicitly anything else the person calls sensitive; REA infers no
secrecy from value shape or file name.

## Choose the install

Ubuntu 24.04 (noble), this host's architecture only. First source that has
the app:

| Source | `install` |
| --- | --- |
| Ubuntu archive | `{"kind": "archive", "package": "inkscape"}` |
| PPA / vendor apt repo | `{"kind": "apt_repository", "package", "uri", "suite", "components", "key_file"}` |
| `.deb` by URL | `{"kind": "package_file", "url", "sha256", "architecture", "dependencies"}` |
| AppImage by URL | `{"kind": "appimage", "url", "sha256", "architecture", "extra_packages"}` |
| Tarball by URL | `{"kind": "tarball", "url", "sha256", "architecture", "program", "name", "extra_packages"}` |

- PPA: `uri` `https://ppa.launchpadcontent.net/OWNER/NAME/ubuntu`, `suite`
  `noble`, `components` `["main"]`; `key_file` is the repo signing key saved
  on this host, fetched for a PPA from keyserver.ubuntu.com by the
  fingerprint its Launchpad page shows.
- App exits at launch for a runtime piece its package lacks, or a merely
  recommended package holds its content: new build computer with it in
  `extra_packages` (≤16 archive names; export installs them too). Known
  cases in the quirks file.
- `.deb` only when absent from the archive, never to add a package. Ask the
  requester for URL/SHA-256; do not fetch vendor pages. `dependencies` = its
  `Depends` + missing runtime; installs network-off.
- AppImage/tarball only when no package has the app. Pin the release URL
  (this architecture) and published SHA-256 (GitHub asset digest,
  `SHA256SUMS`); ask the requester if none is published. Downloaded when the
  bundle is put, other bytes refused, unpacked under
  `/opt/rea-apps/<desktop_entry>` network-off; export downloads the same.
  AppImage installs its own entry. Tarball has none: `program` is its path
  inside, REA writes entry `desktop_entry` running it with files it opens,
  `name` is the menu label; it uses the computer's libraries, so name lacks
  in `extra_packages`. gzip/bzip2/xz read; zstd not.
- Flatpak/snaps unsupported: say so, stop. Flatpak needs user namespaces
  the container does not grant: a Flathub app installs, never opens; ask for
  its AppImage/tarball/`.deb`. Snap-only archive packages (noble `firefox`)
  count as snaps. No build for this architecture cannot install either.
- `desktop_entry` = `.desktop` name under `/usr/share/applications` without
  `.desktop` (e.g. `org.inkscape.Inkscape`); add `window_class` when known.
  Finding the entry, and why `StartupWMClass` lies, are in the quirks file.

## Drive the app

- `computer_id` and action fields at top level: click `{x, y, count}`,
  scroll `{x, y, direction, amount}`, screenshot region `[x0, y0, x1, y1]`.
  Rest in [the build-computer guide](https://github.com/morluto/rea/blob/main/docs/desktop-build-computer.md).
- Screenshot before pointing: points are latest-frame pixels. Oversized
  response: `region`, or `jpeg` at lower `quality`. `region` crops the
  latest frame, never recaptures: full screenshot or `wait`
  `screenshot: true` first; the crop becomes the latest frame, so
  full-screenshot again before pointing.
- A caret does not prove focus. After a toolbar control, click into the
  document, type a few characters, look, then type long text. Before `type`,
  verify cursor/focused field in a screenshot: in single-key-shortcut apps
  (Inkscape) unfielded typing runs as commands.
- Dialogs: `key` Return, not trailing `\n` in `type`. Prefer shortcuts to
  pointer paths: `key` takes `keys`, one chord (`["Control", "s"]`); `type`
  turns `\n` into Enter. Action screenshots are immediate: after a
  menu/dialog/window opens, `{"action": "wait", "ms": 500, "screenshot": true}`.
- Request-started: app closed, `start_build_capture` opens it — never open
  it first, never close it while capturing (capture ends on exit). Closed
  otherwise: Applications → Other → environment name.
- `{"action": "type_secret", "secret": "<handle>"}` only into a field that
  masks input — verify dots in a screenshot. A visible-text field (many
  licence-key boxes) shows in screenshots: never type a secret there; say
  the app needs a secret the build cannot type unseen, and stop.
  `type_secret` takes no `screenshot`; `wait` after it. A refusal names the
  secret's file and the problem: tell the person, never the value.
- Save As: check the dialog's folder, type only the file name. Taller than
  1280×800 hides buttons: maximize from title bar or Return. GTK dialog
  ignoring clicks/off-screen: type `~/Documents/<name>` in Name, Return.
  Answer save questions, verify saved path + no unsaved mark before any
  checkpoint/check. Per-app traps: quirks file.
- Qt spin boxes change on scroll: move the pointer off before scrolling.
- Before `seed`: home saves are seed — trash strays/backups/autosaves
  (trashed = left out, in `limitations`); dismiss first-run dialogs; confirm
  Preferences so late settings land (probe `changed_files`); click into the
  document clearing saved selection; close it where possible so no lock
  seeds. After a crash, recapture fresh: no crash-recovery state in seed.
- Give the changed thing a stable name/id where the app has one, so a check
  can select it. Apps split text into runs: check it whole with
  `text_equals`, find the paragraph by something the edit keeps.

## Build the seed and the edit

1. `start_build_computer`,
   `{"source": {"kind": "request", "desktop_entry": ..., "install": ...}}`.
   First start builds the image; simultaneous starts wait for each other;
   either can take minutes. Failed start: fix the request or stop if the
   install cannot work; close any `computer_id` the error names.
2. `start_build_capture` returns once the window is open.
   `package_lists_error` may stop it finding package sources; export says
   when that matters. App exits pre-window: exit code + stderr tail may name
   the lack (icon loader, Java) — close, restart with it in
   `extra_packages`, or stop as unsupported. A file counts as the document
   only when the title shows its name or `~/` path; otherwise pass the save
   path in `state_paths` (home-relative, need not exist) plus the settings
   folder if its name differs from the app's, keeping dismissed dialogs
   dismissed. Never a launch argument instead. Folder-of-pages documents:
   pass the folder. Examples: quirks file.
3. Seed through the app, saved from the app under `~/Documents`: build it
   there, or write its source where the app edits that format as text and
   re-save from the app. Real-looking, synthetic: the changed thing plus a
   few it must leave alone. One document only — the bundle opens it at
   launch iff exactly one, else its own screen. Requester's file: read it
   here, rebuild with synthetic data replacing personal data; REA cannot
   copy a file in.
   - Self-saving data-store app: no document, that state is the seed; mark
     `seed` once written. Probe checkpoint (`probe-1`): `changed_files` ≤10
     since the previous — title-named, then `state_paths`, then held-open,
     caches last; `more_changed_files` counts the rest.
   - gzip formats are read inside, checks as if uncompressed; compression
     off by default reads as plain XML. Binary-read formats (xz) have no
     view: save in a readable offered format, reopen, verify plain Ctrl+S
     keeps it. Task about the binary format (`.xcf`, `.blend`): keep it,
     check via a reader (`desktop-build-readers-judges.md`).
4. Seed saved → `mark_build_checkpoint` name `seed`. Not before.
5. Make the task's change as a user would; save.
6. Change saved → checkpoint `end`. More tasks stack on the last, marked
   `end-<task name>`; each checks at its own end (checks must not read later
   changes) and solvers start from the seed (no task needs an earlier one).
   Then a near miss per task — plausible wrong edit — saved, marked
   `near-<task name>`; export refuses one passing every check. Near misses
   after the last end: later drafts start from the prior end.
7. `stop_build_capture`. Read `draft.files` (net change, `values`),
   `draft.task.checks`, `draft.guards`, `draft.notes`, `limitations`;
   `later_drafts` entries repeat this per later task from the prior end.
   `draft` null → `draft_refusal`: missing `seed`/`end` = recapture fresh;
   a failed draft command names its cause. Declared secret used: drafting
   withheld, write the task manually, export.
   Empty `draft.files` or thin suggestions: `draft.notes` says why
   (`no_change`, `unowned_changes`, `uncheckable_changes`,
   `unreadable_changes`, `by_position`, `view_state_only`, `long_text`,
   `cut_view`, `unreadable_view`) — meanings and recoveries in
   `desktop-build-checks.md`.

## Write the task

`{"name", "prompt", "checks"}` from the draft and what you did, per task.

- `name`: lowercase letters, digits, hyphens; not `smoke`.
- `prompt`: requester's words, app's terms, starts with the app name,
  names the document as a user would, ends with saving ("In Inkscape,
  change the poster's headline in Documents/poster.svg to Summer Bake Sale
  and save it"). App name sends the solver to the screen; its shell cannot
  see the files. Omit saving for autosave apps: grading waits for files
  held 3 s; a save >3 s after it stops is missed — name such apps in the
  report. Never storage internals, never the checks.
- Checks are file-based content proving the edit, never only exists/changed.
  Start from suggestions; keep what the user did, drop save-mechanics.
  Exact values, so a typo/wrong number fails. Select by content, never
  position; check split-run text whole. Add 1–2 `draft.guards` checks that
  the rest is untouched where easy; they pass on the seed, fine — export
  needs only one check failing there.
- Reading `values`, pointers, selector forms, ODS/free-text/placed-note/
  attribute-text checks, tolerance, XML-as-text approximation, and no
  values/checks recovery: `desktop-build-checks.md`. Kinds and pointer
  rules: [desktop tasks](environments.md#pick-the-checks).
- No file shows the change → judge the screen; binary document → reader.
  Both in `desktop-build-readers-judges.md`.

## Export

`export_build_environment`: `tasks`, `directory` (absolute, new/empty).
Entries `{"task": ..., "end_checkpoint": ...}`; omit `end_checkpoint` for
the `end` task. Export seeds `seed` state, replaces host name, `user@host`,
home path (bare user name, e.g. AbiWord author `user`, stays), checks seed,
own end, near miss if taken. Refuses unless ≥1 check fails seed, all pass
end, one fails near miss; says which task/why. Fix, re-export (new folder if
the old is non-empty). The eval lists every task; a run runs them all.
Refusal naming a secret handle = bundle holds that secret, usually
sign-in/licence seed state: report, stop, never work around. Keep
`seed_files`, `scrubbed_files`, `unscrubbed_files`, `limitations` for the
report, and the build computer open until the witness holds.

Limitations name unowned/unseeded app folders: the app starts without
them — expect wizard/tour/"restore session?" every boot; witness shows one
→ recapture with them in `state_paths`, dialogs dismissed before `seed`.
Held locks are left out ("Left out of the seed"), but a seeded lock can
refuse every save: witness "file is locked" → delete it from the bundle
seed, re-witness fresh. LibreOffice: own `.config/libreoffice`, close the
document before `seed`, reopen from Recent Documents to edit; its recovery
list is left out, else the bundle boots into recovery.
`~/.config/dconf/user` unread = dconf settings unseeded: recapture. Seeded
WebKit/Chromium/QtWebEngine storage is named; clean boot → report it.

## Witness

Per task: fresh bundle computer, from the prompt, as a solver would; a
computer is witnessed once, own record folder each. Never replay build
actions/coordinates or check mid-edit to steer — solvers never see checks.
`check_build_task` always gets the task exactly as exported.

1. `start_build_computer` bundle source, plus
   `"settings": {"<variable>": "<handle>"}` per `withheld_files` entry, or
   deploy is refused and agentenv keeps that bundle's build failed — use a
   fresh copy. Seed in place; document opens iff exactly one and the app
   takes a file; `limitations` say none opens → open the prompt's path as a
   solver would. `wait` screenshot first. Never-ready start naming seed
   locks: delete them from the bundle, restart.
2. `check_build_task` `stage: "seed"`, `directory` a new/empty record folder.
   A check must fail. Recording starts; later stages take no `directory`.
3. Do the task from the prompt, save. `stage: "after_edit"`: all pass. Checks
   wait for files held 3 s as the verifier does, so autosave needs no wait.
   `settled: false` = still changing at the 15 s bound; `read_cut: true` = a
   slow read still running there.
4. Near miss on top (typo/wrong number), save. `stage: "near_miss"`: a check
   must fail.
5. `act_on_build_computer` `action: "reset"`, then `stage: "after_reset"`:
   a check must fail again.
6. Last stage ends it: `witness.record` has verdict, `witness.json` path,
   recording segments in `directory`. Close the witness computer.

A failed stage ends the witness `failed`. Decide from check results:
`after_edit` fails but file is right → brittle check, fix, re-export, new
computer; your edit was wrong → witness again in a new computer;
`near_miss` passes → checks too loose, tighten, re-export, re-witness;
`after_reset` passes → reset did not restore the seed, report as limitation.
Stop after three witnesses of a task; report what still fails.

## Measure

Only if asked or by headless default. Review-first: show prompts/checks,
wait for approval. `measure_build_task` per task: `bundle`, `task`,
`model`, `budget_usd` share. 3 solves fresh, +2 unless none/all passed;
keeps 1–3 of 5 (`in_band`). Stops before a solve the largest cost so far
would push past budget; writes `difficulty.json` + bundle README. Endpoint
required where REA starts: `LITELLM_BASE_URL`+`LITELLM_API_KEY` or `[model]`
`base_url`+`api_key` in `.agentenv/config.toml`; missing → say what to set,
stop. Read `failures_per_check`/`failed_checks` before calling it hard: a
check failing most failed solves while the screen is right is brittle —
fix, re-export, re-witness, not difficulty.

## Harder tasks

Harden a `too_easy` task, re-measure within budget. Solvers fix slips on
screen: one edit with the value in the prompt is solved almost every time;
TreeLine/Sonnet 5.5 measurements (2026-11-10) also solved an extra dialog, a
conditional move of seven records, ten corrections from a second document.
Try one at a time, measuring each:

- A longer chain of exact edits, each checked whole: one slip fails it.
- Facts read in one view, used in another: from a second document the app
  opens or another record, not the prompt ("the same year as The Quiet
  Glacier's").
- Distractors beside each target: near-identical names/values, a guard on
  each staying as it was.
- Mistakes invisible once saved: display rounded/formatted unlike storage,
  or an edit kept only when its field loses focus.

Stop when budget cannot cover 3 hardened solves; report bands. Soundness:
fail seed, pass end, near miss fails, other valid ways pass — values, never
order/method. Second document in seed; `member_count` counts, selectors name
records; no check joins two records.

## Close and report

Close every computer still open, also after failure; retry a failed close,
and if it still fails tell the requester what is left. Never publish or
share the bundle yourself.

Report: bundle path, environment name; per task name/prompt/end checkpoint;
each check, why it proves the edit and fails the near miss, reader commands;
witness stages/results, verdict, `witness.json`/recording paths; seed
contents; `scrubbed_files`/`unscrubbed_files` (unscrubbed names host/user:
review before sharing), `recompressed_files` count (gzip headers cleared,
content unchanged); limitations (capture, export, undone); measured band,
passes, turns, cost, failures per check; build time, questions asked.

## Detail Files

- `desktop-build-app-quirks.md` — install/entry specifics; per-app driving,
  save, title, lock, seed traps. Open (`muse.read`) before installing or
  driving a named app.
- `desktop-build-checks.md` — empty/thin-draft notes and recoveries; reading
  `values`; selector/guard/special check forms. Open on an empty/thin draft
  or before writing checks.
- `desktop-build-readers-judges.md` — GIMP/Blender/LibreOffice readers,
  limits; screen-judge rules/model/cost. Open on `unreadable_view` or when
  no file shows the change.
