# Offline artifact inspectors

Full per-inspector contracts indexed in `native-and-artifacts.md`. Open the section for the tool you are about to call. PE, Mach-O, and ELF table inspectors are in `native-format-inspectors.md`.

## Apple app resources

Use `open_bundle_resources` with the selected app path, then `inspect_plist`,
`decode_interface_builder`, `inspect_asset_catalog`, or `inspect_keyed_archive`.
The resource session reads the app without resolving `CFBundleExecutable` or
starting a deep provider. Preserve `resource_root` provenance, per-resource
hashes where reported, and null executable identity; a directory path is not
an executable digest. Export retained Evidence before closing or switching
roots. Binary analysis snapshots do not apply. Use `open_binary` to switch to
executable analysis, and `close_binary` to release either session kind.

The four matching CLI commands accept the app path directly. For an archive
inside the app, use `inspect-keyed-archive APP_PATH RELATIVE_ARCHIVE_PATH`.
Host requirements for plist and compiled asset/Interface Builder tooling still
apply; a resource-only session does not establish provider availability.

## Desktop installation directories

When an installation directory is supplied and its runtime is unknown, use
`inspect_desktop_application` with its absolute path. Default MCP summary
delivery retains complete Evidence. Read `files`, `omissions`, `candidates`, `components` or
`next_probes` with `inspect_analysis_view` kind `desktop-application`, selecting
exact paths, batched file/omission IDs or families and only needed fields and pages.
Summary `probe_issues` retains counts and bounded previews. Select files with
`has_issues: true` and fields `path`, `read_status`, `issues` to retrieve exact
failures directly; preview text is display data, while `file_id` selects full facts. Preserve source
coverage, read-range identity and unknowns; directory snapshot identity is not
a digest of every file's contents. Component path markers do not establish
runtime presence. For compact CLI output, use
`inspect-desktop-application PATH --detail summary --evidence_output BUNDLE`.
See [desktop installations](https://github.com/morluto/rea/blob/main/docs/desktop-applications.md).

## Release exposure

Use `audit_release_exposure` (`rea audit-release-exposure PATH`) when the question is what static analysis of a shipped `.app`, install directory, ASAR, or executable recovers. Each check has a stable id, a status, the observation behind it, and fixed remediation. Unknown and unassessed checks stay in the report. The report does not establish that the application is secure.

`text.credential_markers` reports a rule id and location only. Matched bytes, previews, lengths, and hashes of matched bytes are omitted.

`native.hardening`, `macho.hardened_runtime`, and `android.manifest` are not assessed here. Their next probes are `inspect_binary_hardening`, `inspect_signature`, and `inspect_android_package`.

See [release exposure](https://github.com/morluto/rea/blob/main/docs/release-exposure.md).

## Go build metadata

Use `inspect_go_binary` for an explicit local ELF, PE or Mach-O (universal
files need `architecture`) when the
question concerns the embedded compiler version, module/dependency versions,
local replacements, build settings, or static Go string literals packed without
NUL terminators. Pass `include_string_literals: true`
(`--include-string-literals`, optional `max_string_literals` /
`--max-string-literals`) to recover bounded inferred word-aligned `(ptr, len)`
UTF-8 string slices from read-only data and page them through `go`
`string_literals` views. No `open_binary`, Go installation or
target execution is required. The CLI equivalent is `inspect-go-binary PATH`.
Preserve artifact SHA-256, original file ranges, framed module bytes and every
unparsed module-text line. A missing record is an unknown, not proof of a
non-Go binary; observed metadata does not authenticate its claims, and static
`(ptr, len)` string recovery excludes compiler-inlined stack/immediate strings
without proving runtime reachability. Function,
source and type recovery remain a separate native-analysis question. For a
scanner, project the retained parent with `inspect_analysis_view` kind
`cyclonedx`. That document is CycloneDX 1.6, reads no target bytes, and states
`compositions` as incomplete or unknown. See
[CycloneDX dependencies](https://github.com/morluto/rea/blob/main/docs/guides/native/cyclonedx-view.md).

## Model files

Use `inspect_model_artifact` (`inspect-model-artifact PATH`) for local GGUF v2/v3
and safetensors declarations without a model runtime. Header-only mode does not
read weights or establish full-file identity. `hash: "full"` explicitly streams
all bytes. Retained `model-artifact` views page `metadata`, `tensors` and derived
`types`, with exact batch filters and selected fields. Arrays retain typed counts
and eight-element previews; omitted values, unknown types and runtime behavior
stay explicit. See [model files](https://github.com/morluto/rea/blob/main/docs/model-artifacts.md).

## IL2CPP metadata

Use `inspect_il2cpp_metadata` for an explicit local Unity `global-metadata.dat`
(versions 24, 27, 29, 31 and 39) when the question concerns assembly images,
names, member owners, string literals, namespaces or index ranges. No `open_binary`, Unity installation or target
execution is required. The CLI equivalent is `inspect-il2cpp-metadata PATH`.
MCP defaults to counts with complete retained Evidence. Query `sections`,
`images`, `types`, `methods`, `fields`, `properties`, `events`, `parameters` or
`string_literals` through `inspect_analysis_view`; use exact names,
batch indices and selected fields. Row indices are scoped by artifact SHA-256
and collection; page offsets count filtered matches. Parameters support batch
`method_indices` to read one method's parameters directly. Historical reports
without member collections retain unknown counts rather than empty inventories. Preserve
artifact SHA-256 and index widths. Unrecognized magic may mean encryption and
is unsupported, not decrypted. Linking names to `GameAssembly` or
`UnityFramework` code addresses remains a separate native-analysis question.
See [IL2CPP metadata](https://github.com/morluto/rea/blob/main/docs/il2cpp-metadata.md).

## Rust dependency metadata

Use `inspect_rust_binary` for an explicit local ELF, PE, Mach-O (universal
files need `architecture`), or WebAssembly core module when the question
concerns the cargo-auditable crate list embedded in `.dep-v0` (Mach-O:
`__DATA,.dep-v0`; WebAssembly: a custom section). No `open_binary`, Rust
installation, or target execution is required. The CLI equivalent is
`inspect-rust-binary PATH`. Preserve artifact SHA-256, package order,
dependency indices, and the section file range. A missing section is null
metadata, not proof the binary has no dependencies. An omitted package kind
stays null. WebAssembly reports `bits: null` on a `32 | 64 | null` word size;
null means the container declares no word size and must not be coerced to a
number. ELF, PE and Mach-O stay 32 or 64. Components such as
`wasm32-wasip2` output are unsupported. A rustc commit hash is inferred from a
`/rustc/<40-hex>/` path in read-only data or a WebAssembly data section and
does not by itself identify the compiler. Project the retained parent with `inspect_analysis_view`
kind `cyclonedx` for one CycloneDX 1.6 document. Build-kind packages are
`scope: excluded`. See [Rust binaries](https://github.com/morluto/rea/blob/main/docs/rust-binaries.md)
and [CycloneDX dependencies](https://github.com/morluto/rea/blob/main/docs/guides/native/cyclonedx-view.md).

## Maven POM and Gradle module metadata

Use `inspect_maven_gradle_metadata` for an explicit local Maven `pom.xml` or
Gradle `.module` file when the question concerns declared coordinates,
dependency scopes and exclusions, BOM or platform constraints, or unresolved
property and parent references. No `open_binary`, Maven, Gradle, or repository
access is required. The CLI equivalent is `inspect-maven-gradle-metadata PATH`.
Preserve artifact SHA-256, versions as spelled, and `unresolved` entries.
Interpolation and inheritance are not performed. A missing version is not a
resolved BOM selection. See
[Maven POM and Gradle module metadata](https://github.com/morluto/rea/blob/main/docs/maven-gradle-metadata.md).

## CPython pyc files

Use `inspect_python_pyc` for an explicit local CPython 3.7–3.15 `.pyc` when the
question concerns the header magic, PEP 552 source hash or timestamp, nested
code-object names, or bytecode identity. No `open_binary`, Python installation,
or target execution is required. The CLI equivalent is `inspect-python-pyc PATH`.
Preserve artifact SHA-256, the 16-byte header fields, nested code names, and
bytecode SHA-256. Bytecode is not decompiled. A decoded header does not prove
the matching `.py` is present. See [CPython pyc inspection](https://github.com/morluto/rea/blob/main/docs/python-pyc.md).

## Debian packages

Use `inspect_deb_package` for an explicit local `.deb` when the question
concerns ar members, control identity, relationship alternatives, maintainer
script presence, or the data.tar inventory. No `dpkg`, package installation,
or target execution is required. The CLI equivalent is
`inspect-deb-package PATH`. Preserve artifact SHA-256, the debian-binary
version, parsed relationship operators and architecture qualifiers, script
interpreter lines and byte lengths, and md5sums path presence. Script text is
not returned and is never executed. gzip, zstd, xz, and uncompressed members are
decoded; bzip2 and lzma members are unsupported. Package signatures are
not verified. Missing optional fields stay null. See
[Debian package inspection](https://github.com/morluto/rea/blob/main/docs/deb-package.md).

## Erlang BEAM files

Use `inspect_erlang_beam` for an explicit local `FOR1`/`BEAM` file when the
question concerns IFF chunks, atom names, exports, imports, lambdas, or the
Code header. No `open_binary`, Erlang installation, or bytecode execution is
required. The CLI equivalent is `inspect-erlang-beam PATH`. Preserve artifact
SHA-256, chunk file ranges, 1-based atom indices, and original atom spellings.
Missing optional tables stay null. For a few facts, use `detail: "summary"` with
a `beam` view selecting a collection, exact names/indices and fields; read later
pages from `parent_evidence_id` or the complete Evidence bundle. Same-name
exports retain every arity and original atom index. CLI summary delivery requires
`--evidence_output`. Null table counts remain distinct from decoded empty tables. See
[Erlang BEAM files](https://github.com/morluto/rea/blob/main/docs/erlang-beam.md).

## NuGet packages

Use `inspect_nuget_nupkg` for an explicit local `.nupkg` when the question
concerns package identity, license, repository, dependency groups, or the ZIP
contents inventory. No `open_binary`, restore, feed access, or target execution
is required. The CLI equivalent is `inspect-nuget-nupkg PATH`. Preserve artifact
SHA-256, `.nuspec` fields as present, dependency version ranges as spelled, and
path-derived member roles (`lib`, `ref`, `runtimes`, and the other NuGet folder
conventions). Missing, ambiguous, or malformed `.nuspec` members succeed with
inventory and limitations. Encrypted members are listed and not extracted.
Roles are folder conventions, not restore-time asset selection. See
[NuGet packages](https://github.com/morluto/rea/blob/main/docs/guides/managed/nuget-nupkg.md).

## VS Code extension packages

Use `inspect_vsix_package` for an explicit local `.vsix` when the question
concerns package identity from `extension.vsixmanifest` and
`extension/package.json`, engine range, activation events, contributes,
declared dependencies, native/wasm/executable members, or signature-file
presence. No `open_binary`, install, marketplace access, or target execution
is required. The CLI equivalent is `inspect-vsix-package PATH`. Preserve
artifact SHA-256, both manifests as present, identity disagreements, and
hashed interesting members with observed vs inferred classification. Missing
or malformed manifests succeed with inventory and limitations. Encrypted
members are listed and not extracted. Signature files are reported present or
absent and are not verified. See
[VS Code extension packages](https://github.com/morluto/rea/blob/main/docs/guides/managed/vsix-package.md).

## OCI image layouts

Use `inspect_oci_image_layout` for an explicit local OCI image-layout directory
(`oci-layout`, `index.json`, `blobs/<alg>/<hex>`) when the question concerns
layout version, index entries, image config, layers, or blob digest
verification. No `open_binary`, registry access, layer decompression, or
target execution is required. The CLI equivalent is
`inspect-oci-image-layout PATH`. Preserve snapshot identity, descriptor digests,
and Env names and values; set `include_env_values` to false to omit the values.
Missing blobs, digest mismatches, size mismatches, unreferenced blobs, unknown
media types, unsupported digest algorithms, and symlink blobs are findings.
Child symbolic links are not followed. Directory form only; tar image layouts
are not inspected. See
[OCI image layouts](https://github.com/morluto/rea/blob/main/docs/guides/artifacts/oci-image-layout.md).

## YARA rule matches

Use `inspect_yara_matches` when the caller supplies YARA rule files and asks
which rules match one explicit local file. It runs the installed `yara` command
(`REA_YARA_COMMAND` or `yara` on `PATH`) with an argument list, never a shell,
and needs no `open_binary`. REA ships no rules and downloads nothing; do not
write or fetch rules unless asked. The CLI equivalent is
`inspect-yara-matches PATH --rule_paths RULE`. Cite the file SHA-256 and each
rule file SHA-256 with the matched rules, tags, meta, and string offsets.
`data` is yara's display text; read `length` bytes at `file_offset` for exact
bytes. `coverage.status: "partial"` means string matches beyond `max_matches`
are counted but unlisted; raise `max_matches` to list them. A compile error is
`invalid_request` naming the rule file; fix the rule rather than retrying. A
missing command is `capability_unavailable`. Absent rules did not match; that
says nothing about why. See
[YARA rule matches](https://github.com/morluto/rea/blob/main/docs/guides/native/yara-matches.md).

## SQLite snapshots

Use `inspect_sqlite_database` with an explicit local database snapshot for its
schema and optional rows from one exact ordinary table. It needs the native
`DatabaseSync.limits` API, so it is unavailable when REA runs on Node.js 22.x. It also consumes the
existing sibling `-wal`; retain both original digests when citing its result.
Default output is a compact inventory; a selected table expands only its own
schema and samples 20 rows. Select `columns` to avoid irrelevant or large cells,
and request `schema_scope: "database"` only for complete schema details.
Choose `row_limit` when a finite sample is useful and keep truncation and
unspecified row order explicit. Virtual tables, shadow tables and views are
schema facts, not row-read targets. REA inspects private copies and leaves
the source files untouched; obtain a coherent quiescent database/WAL snapshot
before inspection. See [SQLite snapshots](https://github.com/morluto/rea/blob/main/docs/guides/data/sqlite-databases.md).

## Offline WASM

Use `inspect_wasm_artifact` with caller-supplied WABT for selected local bytes.
For counts, validation and WAT identity, select `detail: "summary"` on the first
MCP call. The complete original Evidence stays retained; use
`normalized_result.parent_evidence_id` for exact exports or text pages. Omitted
or complete detail keeps the existing complete result.
For a completed result, use `inspect_analysis_view` with its reported retained
reference for a summary or `view: {kind: "wasm", facet: "exports", offset: 0, limit: 32}`.
Facets also include sections, imports, candidates, glue, WAT, headers, details
and tool profile. Text offsets count UTF-16 code units; follow `next_offset`.
The complete source remains retained after an oversized MCP reply. No target
execution or network acquisition is implied, and WAT is decoded representation.

For exact core-module import/export differences, use `compare_wasm_interfaces`
with two complete inspection Evidence records (or current-session retained
references) and explicit scope. Preserve unknown types/duplicate names; static
interface equality is not runtime compatibility. CLI accepts complete inline
Evidence in `rea compare-wasm-interfaces input.json --json`, or exact references
with `--evidence-bundle /absolute/path/evidence.json`. Use the complete parent
ID when the inspection returned a summary.

## Offline APK signatures

Use `inspect_apk_signature` for a selected local APK/ZIP/AAB. Default MCP summaries
retain complete Evidence. Select `view.collection: signers/digests/lineage`,
with scheme or ID batches, fields and paging; use `inspect_analysis_view` kind
`apk-signature` for retained reads after deletion. IDs retain artifact/scheme
scope and signer links; `fields: []` keeps identity links. Empty pages preserve
partial decoding reasons and unknown authenticity. CLI compact delivery needs
`--evidence_output` to preserve the complete parent.
It reads the APK
Signing Block (v2/v3/v3.1) and v1 `META-INF` signing without executing anything,
and reports each signer's certificate facts (for v1, the certificate the PKCS#7
block's SignerInfo names), the declared v3 rotation lineage,
the declared source-stamp certificate and, for SHA-256/SHA-512 digests, whether
the declared content digest matches the current bytes. That match is not a
signature verification: anyone who changes the bytes can recompute the digest.
`posture` summarises v1-only signing (which cannot tell a v1-only APK from one
whose v2/v3 block was removed), observed signer agreement across schemes,
whether the v1 signer equals the block-scheme signer (`false` is notable),
whether every differing signer appears in a declared (unverified) rotation
lineage, and the strongest scheme.
It never claims authenticity: no signature or lineage is cryptographically
verified.
