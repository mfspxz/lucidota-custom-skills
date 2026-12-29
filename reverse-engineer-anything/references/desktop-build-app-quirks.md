# Desktop build — per-app quirks

Detail for [desktop-build.md](desktop-build.md): app-specific exceptions to
its generic rules. Open when choosing an install or driving a named app.

## Install and entry specifics

- `extra_packages` cases: MyPaint needs
  `{"kind": "archive", "package": "mypaint", "extra_packages": ["librsvg2-common"]}`
  for its SVG icons; Freeplane `["openjdk-17-jre"]`, since its launcher
  refuses noble's Java 21; QElectroTech's recommended element library
  `qelectrotech-data`, without which no component can be placed.
- An AppImage installs its own desktop entry, so `desktop_entry` is the
  `.desktop` file at the top of the image, such as FreeCAD's
  `org.freecad.FreeCAD`. A wrong name fails the start with the entries the
  image has: start again with one of them. The image brings its libraries,
  so `extra_packages` is rarely needed; FreeCAD 1.1.4's needs none.
- Known entries/classes: Inkscape `org.inkscape.Inkscape` / `Inkscape`;
  AbiWord `abiword` / `Abiword`; Gnumeric `org.gnumeric.gnumeric`.
- To find the entry, read the package's file list: its page on
  packages.ubuntu.com, or `apt-get download PKG && dpkg -c PKG_*.deb` where
  apt runs. The entry may ship in a companion `-data`/`-common` package
  (Planner's in `planner-data`): read that list too. `StartupWMClass` may
  not be the window's real class, so do not take `window_class` from it: MuseScore 3's says
  `mscore3`, its window's is `MuseScore3`. The export uses the class the
  capture saw.

## Driving and seed preparation specifics

- Save As folders: most apps open in the home (click Documents in the
  sidebar); Scribus opens in `~/Documents` and its sidebar has no Documents
  entry. HomeBank's Save button can be off-screen (confirm with Return), and
  its title never shows an unsaved mark: a greyed Save/Revert, or the file
  reopened from recent files, confirms the save. Check the saved path in
  title/status bar, or the dialog's folder when only the name shows.
- JabRef 3.8 writes `<file>.bak`/`<file>.sav` beside a saved `.bib`; in the
  owned folder they seed and show as draft noise: trash before `seed` if
  they should not ship.
- Inkscape's "show this every time" choice may save too late to reach the
  seed: expect the dialog in the witness too.
- Freeplane writes `~/.config/freeplane/1.7.x/auto.properties` only once
  Preferences is confirmed; a seed without it reopens its documentation map.
- Gnote saves cursor and selection with the note: clear both before `seed`.
- An app whose state folder is named after it, such as
  `~/.local/share/gnote`, or after it and its version, such as TreeLine's
  `~/.treeline-3.1`, is found without `state_paths`.
- Crash-recovery state example: MyPaint's "Recover interrupted work?".
- Split-run examples: Writer's revision ids split a paragraph into spans,
  maybe with automatic style `P1`; AbiWord wraps each insertion in `<c>` —
  find its paragraph by the kept `xid` (see desktop-build-checks.md).

## Per-app notes

- gLabels edits an object's text in Object properties → Text, not on the
  canvas.
- In Grisbi's transaction form Return moves to the next field; only Return
  in the last field, Notes, records the transaction.
- ghostwriter autosaves a new document as `~/Documents/untitled-1.md`: name
  it with File → Rename, not Save As; Ctrl+Shift+S does nothing, and Enter
  after a checklist item starts another `- [ ]` item.
- KMyMoney's first launch opens the New File Setup wizard; Finish asks for a
  storage type (XML), then a Save As where typing `Documents/<name>.kmy`
  works. Its date field is a sectioned Qt editor: double-click the month and
  type each part, since Ctrl+A garbles it. A new transaction's payee comes
  prefilled and selected. Amounts are saved as reduced fractions, such as
  `-1749/20`, so compare them exactly. Untick Help → Tip of the Day → "Show
  tips on startup" before `seed`, or the tip appears at every boot.
- QElectroTech: an element dropped from Collections follows the pointer until
  a click on the folio places it. Its title shows only the app, so it needs
  `state_paths`; its settings are in `~/.qet`.
- Rosegarden: after a dialog its Transport window can take keyboard focus,
  so save with File → Save.
- Pencil2D: the Tools dock is too narrow for its buttons, so use shortcuts
  (B for the brush); double-click a layer's name to rename it.
- Umbrello: the title shows no unsaved mark, so confirm a save with a probe
  checkpoint. An Untitled document autosaves `~/autosave.xmi`: delete it
  before `seed`. Add attributes from the tree: right-click the class → New →
  Attribute.
- Hydrogen: the computer has no audio device, so Hydrogen falls back to a
  null driver and its BPM field snaps back to 120 within about 100 ms.
  Before `seed`, set Preferences → Audio System → ALSA with device `null`
  and click "Apply and restart output", which `~/.hydrogen/hydrogen.conf`
  keeps for the seed; also set autosaves per hour to 0, and dismiss the
  development-version dialog with "Don't show again". `pulseaudio` as an
  extra package does not help.
- Poedit cannot add entries by hand. Use File → New, pick the language and
  save to `Documents` first (Sources Paths stays locked until then), then
  Properties → Sources Paths → + → Add Files with a source such as
  `/usr/lib/python3.12/argparse.py`. It writes `fr.mo` beside the `.po`, and
  the language box's autocomplete popup takes the first OK click.
- CherryTree: its first-run autosave "Choose Storage Type" dialog swallows
  keys, so save once early as `.ctd` and untick autosave.
- VSCodium (its tarball, with `extra_packages: ["libnss3",
  "libasound2t64"]`) runs on outside REA's reach, so `stop_build_capture`
  fails to clean it up: after `end`, quit it with Ctrl+Q, then stop. Enter
  accepts its word suggestions, so press Escape after typing a line.
- Glade: a new widget's id is empty until you set it, and a second save
  writes a `.glade~` backup, which shows in the draft as an unrelated
  change. A backup present at `seed` is seeded with the document, so trash
  it before `seed`. The draft names a button's `<child>` by the id
  its widget carries, `[name=child][>object@id=submit_button]`, which moving
  the button keeps; give the widget an id before `seed` so it can.
- VYM: the title never names the map, so pass `Documents/<map>.vym` in
  `state_paths`. Its settings live in `.config/InSilmaril` and are written
  only at a clean exit. It writes `<map>.vym.lock` while a map is open, so
  close the map before `seed`. Press A only after clicking a branch on the
  canvas: keys typed in the tree editor run other shortcuts.
- KmPlot: Create → Cartesian Plot, then edit the formula in the Function
  tab and press Return. It stores minus as U+2212 (`−`). Its file:// title
  still names the file.
- RedNotebook keeps each month in `~/.rednotebook/data/YYYY-MM.txt`, YAML
  read as text, folded at about column 80: pick check phrases the fold keeps
  on one line.
- Qt5 apps saving with QDom, such as KmPlot, write attributes in a random
  order in each process, so check their XML by element, never by whole line.
- Gnumeric's Save As dialog
  runs off the 1280×800 screen: type `~/Documents/<name>` in Name and press
  Return. Rename a sheet with right-click on its tab, then Rename….
- Parley's title shows the collection's title, so name the file in
  `state_paths`. File → New opens the new collection's Properties dialog:
  confirm it with OK, since Cancel keeps the old collection and its autosave
  lock open. A new collection starts with 15 blank entries: delete them.
  Pick languages from the dropdown; a typed name keeps the previous locale.
  While a document is open KDE keeps an autosave and its `.lock` in
  `~/.local/share/stalefiles/parley/`, and there is no File → Close: before
  `seed`, use File → New, then reopen the collection from Open Recent.
- Sigil: pass `extra_packages: ["libqt5svg5"]`, or its SVG toolbar icons are
  blank. Its title names the book, so it needs no `state_paths`. It unpacks
  the open book into `.local/share/sigil-ebook/sigil/workspace/Sigil-XXXXXX/`
  and deletes it on exit, so never name the whole `sigil-ebook` folder: that
  seeds the stale copy.
- TreeLine: File → New opens a template window. Book List's CATEGORY makes
  AUTHOR children by default; change it under Data → Configure Data Types →
  Default Child Type. A new child opens an inline rename showing "", so
  press Escape and fill its fields in the Data Edit tab. Ctrl+A adds a child
  node even while a field has focus. Clicking a node already selected starts
  an inline rename, so Ctrl+X then cuts its text: cut a node from its
  context menu. It saves nodes sorted by their
  generated uid1, so their order changes from run to run. The draft names a
  new node by its format and a field of its `data`,
  `/nodes/[format=BOOK][>data~1Title=The Silk Roads]`, and checks its other
  fields through that, so give each new node a title no other node has.
- Freeplane's first launch opens a documentation map: close it with Ctrl+W.
  Its Ctrl+N asks for a template.
- MyPaint 2.0.1 crashes on brush strokes on the build computer: build its
  seed with flood fill and layer operations.
- GnuCash's Ctrl+S on a new book opens a Save dialog with no format choice:
  use File > Save As to pick XML. Close the book (File > New File) before
  `seed`, so its `.LCK` lock is not seeded.

## `state_paths`: when the title does not name the document

- MuseScore's title shows the score title: pass e.g.
  `{"computer_id": ..., "state_paths": ["Documents/MuseScore3/Scores/Morning_Song.mscz"]}`
  plus `.config/MuseScore`. gLabels' title leaves out the extension and
  Grisbi's shows the entity's name: both need `state_paths`.
- Zim notebook (`Notebooks/Notes`, a `.txt` per page): pass the folder.
  Every page is then a document, so the bundle opens none at launch and the
  app starts where it keeps its place; check the page the task changes.

## Format, autosave and lock examples

- gzip app formats REA reads inside: Gnumeric `.gnumeric`, Dia `.dia`,
  Inkscape `.svgz`. Dia's "Compress diagram files" is unticked by default,
  which REA reads as plain XML.
- Autosave/state-store examples: Osmo keeps contacts in
  `~/.local/share/osmo/contacts_records.xml` and saves after every change;
  Gnote saves on its own too. Leave "save it" out of their prompts.
- Lock files left out of the seed include LibreOffice's `.lock` and
  `.~lock.<name>#`, GnuCash's `<book>.LCK` and Grisbi's `.<file>.lock`.
  Rosegarden also writes `.~lock.<name>#` and autosaves beside a document;
  closing the document before `seed` covers them.
- Unowned-folder limitation example: `~/.config/MuseScore` unseeded means
  MuseScore starts without its settings. A dconf first-run tip turned off
  is likewise unseeded when `~/.config/dconf/user` is unread.
