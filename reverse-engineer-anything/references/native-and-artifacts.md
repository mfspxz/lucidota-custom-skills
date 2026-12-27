# Native, managed, and packaged artifacts

Routing index for REA's native, managed, and packaged-artifact tools. Each
entry names the tool that answers the question; the full contract — exact
parameters, preserved fields, coverage limits, CLI spelling — is in the
detail files at the end. Open the relevant detail section before calling a
tool whose limits you have not read.

## Rules that hold across these tools

- Offline inspectors take an explicit local path, need no `open_binary`, no
  target execution, and usually no vendor toolchain. CLI form is the tool
  name with hyphens plus `PATH` (`inspect_pe_imports` →
  `rea inspect-pe-imports PATH`) unless a detail section says otherwise.
- Preserve the artifact SHA-256, original file ranges, spellings, order, and
  duplicates the tool reports. A missing table, section, or record is
  observed absence of that structure in that file — not proof the fact
  never held in another container, catalog, or overlay. Null means not
  established; never coerce it to empty, zero, or false.
- Declared metadata (headers, manifests, signatures present, digest
  matches) is not verified authenticity and not runtime behavior. Static
  differences and pseudocode are observations and candidates, not original
  source and not observed execution.
- Large results: select `detail: "summary"` on the first MCP call where
  offered. Complete Evidence stays retained; page rows with
  `inspect_analysis_view` from `normalized_result.parent_evidence_id`,
  selecting exact IDs/names, only needed fields, and offset/limit. CLI
  summary delivery generally requires `--evidence_output BUNDLE`. Retained
  views are historical records, not fresh filesystem checks.
- Universal Mach-O inputs need `architecture` where a section says so.
  Encrypted members are inventoried, not extracted or decrypted.

## Comparing releases: match, then compare

On one MCP connection, retain `list_procedures` Evidence from each target
and reuse its exact IDs after target switches or `close_binary`. For a
handoff or new process, export the complete bundle and import it there,
including its source closure. `reset_investigation` clears retained
records; optional `save_path` checkpoints them before clearing.

`match_native_functions` pairs unique exact names and, when supplied,
complete observed body bytes. Reuse same-context `list_names`,
`procedure_info`, `read_bytes`, and `analyze_function` dossiers as
`left_observations`/`right_observations`; an `analyze_function` summary
contributes its `parent_evidence_id` as a `retained-evidence` reference, not
the summary itself. Do not decompile every function merely to match it.
Page its retained parent via `inspect_analysis_view` `function-matches`
collections `matches` and `functions`, selecting columns and batching IDs;
aliases remain unresolved, and unpaired observations do not prove additions
or removals. Matched dossier pairs feed `compare_functions`; otherwise
analyze just the chosen pairs.

Aggregate with `find_changed_behavior`, selecting each comparison's exact
`retained-evidence` ID instead of resending full records (inline Evidence
is accepted; references belong to the current server, so after handoff
import the original bundle with its source closure; never substitute
dossier IDs or summary views). Static differences remain behavior
candidates; runtime behavior is unknown unless separately observed.

On a matching representation refusal, inspect `details.limit` and raise
`native.matching_representation_bytes` via `update_analysis_settings`
before retrying the unchanged request. CLI seed:
`REA_NATIVE_MATCHING_REPRESENTATION_BYTES`; default 96 MiB, range 1 byte to
1 GiB, does not bound process RSS. Keep complete inventories: splitting
them changes global name/body uniqueness.

## Offline inspectors: which tool answers what

Full contracts: [native-offline-inspectors.md](native-offline-inspectors.md) and, for PE/Mach-O/ELF tables and kernel/crash artifacts, [native-format-inspectors.md](native-format-inspectors.md).

- Apple app, no executable opened: `open_bundle_resources`, then
  `inspect_plist`, `decode_interface_builder`, `inspect_asset_catalog`, or
  `inspect_keyed_archive` (CLI takes the app path; archive form
  `inspect-keyed-archive APP_PATH RELATIVE_ARCHIVE_PATH`). Preserve
  `resource_root`, hashes, null executable identity; export Evidence before
  closing or switching roots.
- Installation directory, runtime unknown: `inspect_desktop_application`;
  page kind `desktop-application`. Summary `probe_issues` previews are
  display data — select `has_issues: true` files for exact failures.
- What static analysis of a shipped `.app`/install dir/ASAR/executable
  recovers: `audit_release_exposure` (unknown/unassessed checks stay; not
  proof of security; `text.credential_markers` is rule id + location only).
  Unassessed: `native.hardening`, `macho.hardened_runtime`,
  `android.manifest` → `inspect_binary_hardening`, `inspect_signature`,
  `inspect_android_package`.
- Go: `inspect_go_binary` (versions, replacements, settings; optional
  inferred string literals; missing record is unknown, not non-Go;
  CycloneDX via kind `cyclonedx`). Models: `inspect_model_artifact`
  (GGUF v2/v3, safetensors; header-only reads no weights, `hash: "full"`
  streams all bytes). IL2CPP: `inspect_il2cpp_metadata` (v24/27/29/31/39;
  unrecognized magic may be encryption, unsupported). Rust:
  `inspect_rust_binary` (`.dep-v0`; missing is null, not no dependencies;
  WebAssembly `bits: null` uncoerced). Maven/Gradle:
  `inspect_maven_gradle_metadata` (no interpolation/inheritance;
  `unresolved` preserved).

PE/Mach-O/ELF structure (offline): `inspect_pe_certificates` (Authenticode,
signer/X.509; chains unobserved), `inspect_pe_imports` (names, ordinals,
delay-load, imphash), `inspect_windows_shortcut` (`.lnk`; unknowns raw),
`inspect_pe_load_config` (TLS callbacks, cookie, SafeSEH/CFG/XFG; guard
flags inferred), `inspect_pe_unwind_ranges` (x64 ranges; chained =
fragments, leaf = no entry), `inspect_macho_function_starts` (starts +
data-in-code; no disassembly), `inspect_pe_overlay` (post-image bytes;
packers not identified), `inspect_binary_hardening` (PIE/NX/RELRO/CF;
missing import `unknown`, signatures presence only),
`inspect_elf_notes`, `inspect_dwarf_units` (DWARF file inside `.dSYM`),
`inspect_elf_debug_link` (candidate verdict; lookup paths not opened),
`inspect_elf_dependencies` (needed/SONAME/rpath unexpanded/versions;
relocatables → `inspect_kernel_module`, cores → `inspect_recorded_crash`),
`inspect_native_initializers` (keep `resolution`),
`inspect_elf_unwind_ranges`, `inspect_apple_ips` (only `bug_type` `"309"`
is a crash body), `inspect_kernel_module` and
`inspect_kernel_build_config` (compressed/unsupported payloads name
`external_decompression`), `inspect_python_pyc` (3.7–3.15, not decompiled).

### Debian packages

`inspect_deb_package` — ar members, control identity, relationships,
maintainer-script presence, data.tar inventory. Script text is never
returned or executed; gzip/zstd/xz/uncompressed members decode, bzip2/lzma
are unsupported; signatures unverified; missing fields stay null.

More offline inspectors: `inspect_erlang_beam` (null counts ≠ empty
tables), `inspect_nuget_nupkg` (roles are folder conventions),
`inspect_vsix_package` (both manifests, disagreements kept),
`inspect_oci_image_layout` (directory form only; Env values unless
`include_env_values: false`), `inspect_yara_matches` (caller rules only,
installed `yara` via `REA_YARA_COMMAND`, never a shell; `data` is display
text), `inspect_sqlite_database` (one exact table; no Node.js 22.x;
consumes sibling `-wal`; private copies), `inspect_recorded_crash`
(historical PIDs never authorize attach), `inspect_binary_layout` (page
the retained record, do not re-run), `inspect_wasm_artifact` +
`compare_wasm_interfaces` (summary first; static equality ≠ runtime
compatibility), `inspect_apk_signature` (digest match ≠ verification;
`posture` never claims authenticity).

## Native targets after `open_binary`

Full contracts: [native-targets-ghidra.md](native-targets-ghidra.md).

Use focused search, procedure, and function tools directly;
`binary_overview` when inventory context helps. Prefer literal search,
names, decompilation, callers, callees, cross-references. Addresses and
pseudocode are observations, not original source; unavailable facts stay
unknown, not false.

Paging: `procedure_pseudo_code` summary retains the full observation
without the body; page kind `native` facet `pseudocode` by
`coverage.next_offset` (UTF-16 units; null ≠ empty). `analyze_function`
replies with a summary — page its facets from the parent ID; null counts
mark unrecorded facets. `inspect_macho`: summary, then page facets;
`source_exhaustive: false` means unreturned symbols may exist. Large
`get_call_graph`/caller/callee queries: summary = first 64 observations,
then page `native-observation` records with coverage. Small complete
replies can cost fewer tokens than extra pages.

`observe_native_calls` runs the Mach-O under LLDB with explicit breakpoints
and bounded `duration_ms`/`max_events` — the target executes and may change
files or use the network; hardened runtime needs `get-task-allow`;
breakpoints use runtime names (`main`, not `_main`); set `module` for one
image. `binary_session` (no arguments) reports target/provider/alignment;
its summary tool inventory is grouped by status, `{"detail": "complete"}`
adds remediation/diagnostics/capabilities, `tools/list` stays canonical,
and each capability set's `shared_limitations` prepends to group
limitations.

Static memory vs file bytes: Ghidra `read_bytes` reads initialized analysis
memory with fixups, not a process — check `returned_bytes`/`complete`;
incomplete is missing coverage, not zeros. `address_to_file_offset` anchors
one address only. Constructor-populated pointer slots: uninitialized/zero
proves no runtime value — follow `xrefs`. DOS MZ:
`inspect_native_load_image`. Decompilation accepts `procedure:
"file-offset:0x..."` (ambiguous mappings fail; ELF VAs ≠ file offsets).
Body ranges have inclusive ends and gaps; packed identities stay separate;
ObjC null flags mean not established.

### Continue editable Ghidra analysis across processes

After selecting Ghidra, `binary_session`'s provider
`capabilities[].shared_limitations` states whether Program checkpoints are
enabled or the session is ephemeral; checkpoint mode alone does not prove a
Program was restored. In ephemeral mode, set `REA_GHIDRA_CHECKPOINT_DIR` to
a private absolute directory in REA's launch environment and restart the
MCP server — no tool call enables it. With it enabled, opens restore
compatible Programs, initial analysis is saved, and `close_binary` saves
later edits; repair a save failure and retry close. Cancellation or process
failure can lose edits after the last save; unfinished initial analysis
cannot resume. Evidence/Unknown history and query snapshots persist
separately.

Caller-project reuse instead: `REA_GHIDRA_PROJECT_PATH` (`.gpr` marker) and
optional `REA_GHIDRA_PROGRAM_NAME`, restart/reconnect before `open_binary`.
REA opens a fingerprint-bound owned copy read-only with no analysis;
originals are untouched, edits are unavailable, and the recorded import
digest must match the target.

### Ghidra startup deadline recovery

First-query `provider_timeout` can cover import, auto-analysis, bridge
startup, and readiness; default 330,000 ms via
`REA_GHIDRA_STARTUP_TIMEOUT_MS`. When the error names
`ghidra.startup_timeout_ms`, `update_analysis_settings` `action: "set"` a
larger value within the reported bounds, resolve retained cleanup, and
retry — no restart needed; an accepted startup keeps its original budget.
Per-function timeout: update `ghidra.decompile_timeout_seconds` (explicit
`null` removes it) and retry on the existing Program. Runtime updates die
with REA; environment seeds future processes. The client tool-call deadline
must allow startup plus query; CLI avoids the MCP deadline but keeps the
provider one. A timeout establishes neither complete analysis nor absence
of code.

Bridge ceiling (Hopper/Cutter): `REA_BRIDGE_MAX_REQUEST_BYTES`, unset =
16777216, range 7464–536870887, payload excluding the terminating LF;
invalid values are configuration errors, never a fallback. Runtime key
`bridge.max_request_bytes`, but start the bridge from the same environment;
a live bridge with a differing ceiling fails discovery and a discarded
response stays unknown execution with `output_truncated`. The 25000 ms
Cutter deadline and 256-candidate discovery budget have no override.

## Managed PE/CLI

Full contracts: [managed-packages-extraction.md](managed-packages-extraction.md).

Start with `inspect_managed_artifact` — execution-free; never claim it
loaded, reflected, executed, or resolved the assembly. Summary first, then
page kind `managed` collections `references`/`resources`/`attributes`;
exhausted rows do not prove completeness under partial coverage.
`inspect_managed_members` always returns assembly-wide `member_refs`; for
one type use summary with `type_names`, then page kind `managed-members`
collections (`types`, `exported_types`, `fields`, `methods`, `member_refs`,
`call_edges`, `field_accesses`, `user_strings`, `unresolved_definitions`)
with exact `names`/`declaring_types` filters; check
`unresolved_filter_rows` before reading an empty match as absence.

### .NET NativeAOT

NativeAOT is native machine code; CIL decompilers cannot recover method
bodies. Absent managed metadata/CIL, route to native analysis, not source
recovery: identify PE/COFF/ELF/Mach-O by bytes, inventory packaged apps
first, and call output pseudocode/inference. The built-in read-only parser
covers x64 PE with .NET 8 RTR 9.1 metadata (also on Windows Ghidra P0; read
frozen literals from its report, `search_strings` excludes them). An
optional Linux Ghidra adapter needs an explicitly configured NativeAOT JAR.
Recovered types are not original C#.

## Packages, extraction, and raw images

`inspect_artifact` inventories bundles/archives/ZIP/APK/IPA/MSIX/AppX/
ASAR/DMG with the complete graph inline. `project_apple_application_graph`
reports nested bundles by path convention (read `info_plist_path` with
`inspect_plist`); `trace_dylib_resolution` follows `@rpath`/
`@loader_path`/`@executable_path` loads, system paths undetermined.
`extract_artifact` materializes regular files into an REA-chosen temp
directory (optional `integrity_policy`); symlinks/encrypted entries are
inventory only; DMG extraction is unavailable (mount read-only yourself).

Route notes: iNES/NES 2.0 units are not bank maps; UNIF/dirty/malformed/
truncated refused. DOS COM needs `format: "dos-com"` (ComLoader
`0000:0100`, fallback `1000:0100`); PSP/stack/device unmodeled.
`inspect_byte_entropy` triages ranges. Firmware:
`inspect_firmware_architecture_candidates`,
`inspect_firmware_vector_table`, `inspect_firmware_mmio`,
`inspect_esp_nvs`, `inspect_procedure_hardware_instructions`. Headerless:
`format: "raw-binary"` + `architecture` (`x86`/`x86_64`/`arm`/`arm64`/
`6502`/`m68k`/`8051`) + `entry_point`; Hopper/IDA refuse; Cortex-M adds
`architecture_variant` + `base_address` together. HEX/S-record/UF2/DfuSe
are containers: extract a region, open it raw at its start.
`annotate_native_function` is atomic and persists only via checkpoint-mode
close; asserted layouts are hypotheses; get `analyze_function` Evidence
before/after edits for `compare_functions`; `set_address_name(s)` returns
per-address booleans. Offline: `inspect_pe_resources` (payloads opaque)
and `inspect_native_exports` (partial ≠ absent), contracts in
`native-format-inspectors.md`; Mach-O via `inspect_macho`.

## Container catalog

Full contracts: [container-artifacts.md](container-artifacts.md). Same
`inspect_artifact`/`extract_artifact` workflows; detection by bytes, not
filename; disagreements leave coverage `unknown`; signatures located, not
verified; nothing executed; empty filtered pages prove no absence under
unknown coverage.

- Godot PCK (MD5 ≠ SHA-256; no decryption/decompilation), UnityFS (LZ4
  streams; encryption/LZMA unknown), `.wxapkg` (`V1MMWX` encrypted,
  extraction refused), macOS `.pkg` (`pbzx` unsupported; installer JS never
  runs), uImage (declarations, stored payloads), Android boot/DTBO (kind
  not in header; extract `dtb` for `inspect_devicetree`), ISO 9660 (one
  tree walked; coverage `unknown` with another tree), bFLT (no CPU in
  header; open `text.bin` raw).
- Game Boy/GBA/NDS ROMs (stored members; encryption/compression not
  decoded), Mega Drive (open `program.bin` raw `m68k` at `rom.bus_start`;
  8 MiB ceiling), N64 (big-endian members; not opened as MIPS), PSX EXE
  (`text.bin` `load_address`; not disassembled), Qualcomm MBN (hashes not
  recomputed), Image4 (nothing decrypted, IM4R values redacted), MetaTrader
  `.ex4`/`.ex5` (header only — say the body is not decoded), MCUboot
  (encrypted extraction refused), Android OTA payload (REPLACE/ZERO/
  REPLACE_ZSTD only), `vbmeta.img` (unverified; `AVBf` is not this image),
  sparse (expands to `image.raw`), UBI (UBIFS not decoded), Switch NSO/NRO
  (`module_id`; LZ4 hash-checked).

### ESP images

Full contracts: [embedded-and-standalone-artifacts.md](embedded-and-standalone-artifacts.md).

ESP32-family app/bootloader: `open_binary`, then `inspect_artifact` summary.
`root_format_metadata` holds header, descriptor (app vs bootloader role),
chip, checksum, appended SHA, and trailing ranges; segments carry
`load_addr` and `classification`. Unknown coverage means truncation or
undescribed trailing bytes — infer no absence. ESP8266 refused;
flash-encrypted unrecognized; segments not disassembled; RISC-V/Xtensa
segments cannot open as raw-binary.

Whole-flash dumps open as `esp-flash-image`: partition table, bootloader/app
facts, otadata, and `boot_selection` with named basis and assumptions;
`running_partition` is always `unknown`; `encrypted` partition flags are
storage flags, not proof of ciphertext. Use `flash_offset` for relocated
dumps and `partition_table_offset` for relocated tables; no table found is
unknown, often flash encryption.

Bun and Deno standalone executables: `open_binary` then `inspect_artifact`
(root formats `bun-standalone`/`deno-standalone`) inventories embedded
modules/virtual files with names, sizes, and hashes; extract stored
contents and route JavaScript to `analyze_javascript_application`. Bytecode
is retained, not decoded; unknown layouts unsupported; never run. Deno
environment values and CA bytes are retained in local Evidence.

## Detail Files

- `native-offline-inspectors.md` — Apple/desktop/release-exposure, Go/model/IL2CPP/Rust/Maven, pyc, Debian, BEAM, NuGet, VSIX, OCI, YARA, SQLite, WASM, APK contracts; open before calling one.
- `native-format-inspectors.md` — PE/Mach-O/ELF table, hardening, DWARF, kernel, IPS, recorded-crash, PE resource/export contracts; open before calling one.
- `native-targets-ghidra.md` — native paging, `binary_session`, Ghidra checkpoints/project reuse/deadlines, bridge ceiling, DOS MZ, ObjC; open before configuring Ghidra or the bridge.
- `managed-packages-extraction.md` — managed/NativeAOT, artifact graphs, extraction, iNES/DMG/DOS COM, firmware triage, raw-binary, annotations; open for opening parameters and loader addresses.
- `container-artifacts.md` — Godot, UnityFS, wxapkg, pkg, uImage, Android, ISO, bFLT, game ROM, MBN, Image4, MetaTrader, MCUboot, UBI, Switch contracts; open the format's section before citing it.
- `embedded-and-standalone-artifacts.md` — ESP, ESP flash, Bun, and Deno contracts; open before citing segments, partitions, or embedded modules.
