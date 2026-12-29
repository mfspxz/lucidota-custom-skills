# Desktop build — draft notes and check-writing detail
Detail for [desktop-build.md](desktop-build.md). Open when
`stop_build_capture` returns an empty/thin draft, or when writing checks
from `draft.files` values.

## When the draft is empty or thin

When `draft.files` is empty, `draft.notes` says why:
- `no_change`: nothing was saved between `seed` and `end`. Capture again
  on a new build computer, and save before marking `end`. When the app
  keeps the task's state only on screen, such as a calculator's result,
  judge the screen instead (see desktop-build-readers-judges.md).
- `unowned_changes` with `no_document`: the app saved your document
  where REA did not count it as the app's. Its `files` list what changed,
  with their roles; the document is among them. Close the computer and
  capture again on a new one with that path in `state_paths`; the export
  refuses a check on a file outside the owned paths.
- `uncheckable_changes`: the app saved the change in dconf, as gedit does
  its preferences, and no check reads dconf. Saving again does not help:
  choose a change the app saves in a file, and capture again on a new
  build computer, or judge the screen (see desktop-build-readers-judges.md).
- `unreadable_changes`: a dconf database changed but REA could not read
  it; `error` says why. This is not evidence the app saved there: report
  the error rather than changing the task.

A note with a `file` says why that file's suggestions are thin:
- `by_position`: only position names what changed; its `elements` lack
  a naming attribute. Name a record that keeps its fields as child
  elements by one of them, as Osmo's contact by
  `[name=contact][>first_name=Delphine]`, a JSON record by a field
  inside it, `[>data/Title=…]` (`~1` for the `/` inside a pointer), or
  an element by an id its child carries, `[>object@id=…]`; count records
  with `member_count`, `matching` `[name=contact]`; otherwise check an
  ancestor's text, or give the element an id in the app and capture again.
- `view_state_only`: every change is view state, a renumbered id or a
  time the app stamps, and its `pointers` are the checks kept. The edit
  was likely not saved: capture again and save it before `end`.
- `long_text`: the element's text is too long to check whole; check a
  phrase in it with `text_contains`.
- `cut_view` or `unreadable_view`: REA's view holds only part of the
  file, or none a check can read, such as a binary format. For a binary
  file, read it with a reader (see desktop-build-readers-judges.md).

## Reading values and writing checks

- Read each file's `values` before writing checks: every value the change
  added, changed and removed, with `before` and `after` (an uncut scalar, or
  a preview cut at 600 characters) at the pointer a check names it by. Copy
  the pointer. Copy `after` into `value` only when it is an uncut scalar: a
  string without a trailing `…`, a number, or a boolean. Compact XML and a
  JSON array or object are preview strings, so a `value_equals` check needs
  the structured value from the file's view, and element text uses
  `text_equals` or `text_contains`.
  Only XML files, archives, JSON and key files have values: a text file's
  or SQLite database's `change` already lists its lines and rows.
  `refers_to` says what a number or id stands for, such as `category="44"`
  naming `<cat key="44" name="Groceries"/>`, or a new KMyMoney
  transaction's splits naming their account and payee; use it for the
  prompt's words. `alternatives` gives a changed value's pointer by the
  element's other names, such as a label beside an id, to pick another key
  without another export.
  Skip entries whose `note` is `by_position` (no check can use that
  pointer) or noise (`view_state`, `renumbered`, `volatile`,
  `timestamp`, `upkeep`, `layout`). `values_cut` means a limit left some out.
- Select elements by what they hold, never by position: SVG text by id,
  `/root/children/[name=g][@inkscape:label=Layer 1]/children/[name=text][@id=headline]/children/[name=tspan]/children/0`,
  or an ODF paragraph by style,
  `/entries/[name=content.xml]/view/root/children/[name=office:body]/children/[name=office:text]/children/[name=text:p][@text:style-name=Title]/children/0`.
  A selector must match exactly one element, so give the target a unique id
  or style in the seed. The draft's pointers already do this: a name-like
  attribute such as Scribus's `ANNAME` before a coordinate, and two
  attributes together where one is not enough, as a spreadsheet cell's
  `[@Col=3][@Row=2]`. Only an element's text is read by position, as
  `children/0`.
- When an app may split an element's text into runs, check it whole:
  `text_equals` (or `text_contains` for a value inside a sentence) on the
  element compares all its text, however it is split. Add
  `normalize_whitespace: true` when the app may reflow spaces. Example, an
  AbiWord paragraph by its stable id:
  `{"kind": "text_contains", "file": "Documents/memo.abw", "pointer": "/root/children/[name=section]/children/[name=p][@xid=6]", "value": "at 3:30 PM"}`.
  Point a text check at the paragraph or another element the edit keeps,
  never at a run such as AbiWord's `[name=c]`: a reopened document splits
  the text into several runs. The draft lists only what changed; an
  unchanged element is in `draft.guards` when it is a like sibling of a
  changed one, and otherwise use the app's usual numbering, such as another
  paragraph's `xid`, and let the export confirm it.
- In an ODS spreadsheet no attribute names a row: the draft names it by its
  label cell, `[name=table:table-row][>table:table-cell=February]`. Where no
  cell names it alone, name the sheet in the seed, and check its whole
  text: `text_equals` on
  `/entries/[name=content.xml]/view/root/children/[name=office:body]/children/[name=office:spreadsheet]/children/[name=table:table][@table:name=Q1 Sales]`,
  or a stretch of it with `text_contains`. Cell texts join with nothing
  between, so a row reads `February23100`.
- For a line added to free text, such as an item on a note's list, the
  draft compares the whole text with `text_equals`. This rejects longer or
  negated items, but can reject a correct edit with different ordering or
  spacing. Report that limitation when the task permits such variations.
- For a note placed by its own `x` and `y`, such as Xournal++'s `<text>`
  on a layer, the draft checks its text on the layer with `text_contains`,
  which passes wherever the user puts it, and guards each note it kept.
- Some apps keep text in an attribute, one element per run, such as
  Scribus's `<ITEXT CH=...>`: add `"text_attribute": "CH"` to `text_equals`
  or `text_contains` on the frame,
  `/root/children/[name=DOCUMENT]/children/[name=PAGEOBJECT][@ANNAME=Headline]`,
  to read its runs' values joined.
- When the draft shows no values or no checks, a scratch export can expose
  `envs/<env>/seed/` only after the task has at least one valid check: it must
  pass on the captured end state and fail on the seed. Before the first
  successful export, use `act_on_build_computer` to open the saved file in an
  available GUI text editor or viewer and inspect its actual representation
  without changing it. Use the visible saved content and the task's edit to
  write a check; an export refusal can also name the end state's value, such
  as `is "44", not "1"`. If the file cannot be inspected or expressed by a
  supported check, report the limitation instead of guessing a check.
- Where easy, add one check that the rest is untouched, such as another
  text's value the edit must leave alone. `draft.guards` offers them at
  their seed values, which the end holds too: a field on the nearest like
  siblings, one the user sets, such as Planner's `work`, before a default
  they all share; the text an addition kept; a text file's lines beside its
  new one. Copy one or two into `checks`; they pass on the seed, which is
  fine, since the export needs only one check to fail there.
- The draft suggests a decimal the app writes as text, such as `146.83`,
  as a number with `tolerance: 0.001`; keep the tolerance for any number
  you check that way.
- When the draft shows an XML document's changes as `lines`, REA read it
  as text, for example because its DOCTYPE declares entities. Selectors are
  impossible there, and `line_count` with `contains` only approximates a
  value: `3:30` also matches `13:30`. Bound it with neighbouring text and
  name the check as approximate in the report's limitations.
- Some apps save a document reloaded from disk differently from one typed
  in the same session: AbiWord wraps each new insertion in its own markup.
  Your build's end state hides this, which is why whole-text checks matter;
  expect the witness to show the real format.

The kinds and pointer rules are in
[the desktop tasks section](environments.md#pick-the-checks).
