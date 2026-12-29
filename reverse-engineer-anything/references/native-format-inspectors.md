# PE, Mach-O, ELF, kernel, and crash inspectors

Full contracts for the offline PE, Mach-O, and ELF table inspectors and the kernel/crash artifact inspectors indexed in `native-and-artifacts.md`. Open the section for the tool you are about to call.

## PE Authenticode certificate tables

Use `inspect_pe_certificates` for an explicit local PE32/PE32+ image when the
question concerns the Authenticode certificate table, WIN_CERTIFICATE types, or
embedded PKCS#7 signer and X.509 identity fields. No `open_binary`, Windows SDK,
or target execution is required. The CLI equivalent is
`inspect-pe-certificates PATH`. Preserve artifact SHA-256, table file ranges,
payload hashes, original validity-time spellings, and
`subject_key_identifier_hex` when the signer uses that form. A missing
`IMAGE_DIRECTORY_ENTRY_SECURITY` directory is observed absence of that table,
not proof the image is unsigned in every catalog or overlay sense. Signatures,
chains, timestamps, and Authenticode digest coverage remain unobserved. See
[PE Authenticode certificate tables](https://github.com/morluto/rea/blob/main/docs/pe-certificates.md).

## PE import and delay-load tables

Use `inspect_pe_imports` for an explicit local PE32/PE32+ image when the
question concerns imported DLL and function names, ordinals, delay-load
descriptors, or the pefile import hash. No `open_binary`, Windows SDK, or
target execution is required. The CLI equivalent is `inspect-pe-imports PATH`.
Preserve artifact SHA-256, directory file ranges, original DLL spellings, and
ILT/IAT RVAs. A missing `IMAGE_DIRECTORY_ENTRY_IMPORT` directory is observed
absence of that table, not proof the image never imported APIs through another
table or overlay. Bound snapshots, loaded IAT contents, and export-forward
resolution remain unobserved. See
[PE import and delay-load tables](https://github.com/morluto/rea/blob/main/docs/pe-imports.md).

## Windows Shell Link shortcuts

Use `inspect_windows_shortcut` for an explicit local `.lnk` file when the
question concerns the recorded target path, arguments, working directory, icon
location, volume serial, network share names, ExtraData blocks, or Tracker
droid identifiers. No `open_binary`, Windows SDK, COM, or target execution is
required. The CLI equivalent is `inspect-windows-shortcut PATH`. Preserve
artifact SHA-256, FILETIME raw decimals, IDList type bytes, and ExtraData
signatures. Unknown IDList items and ExtraData signatures remain raw with
SHA-256; they are not guessed. Version-1 UUID MAC and timestamp values are
labelled derived. A missing optional section is observed absence of that
structure. See
[Windows Shell Link shortcuts](https://github.com/morluto/rea/blob/main/docs/guides/native/windows-shortcut.md).

## PE TLS callbacks and load configuration

Use `inspect_pe_load_config` for an explicit local PE32/PE32+ image when the
question concerns code that runs before the entry point through TLS callbacks,
or the security cookie, SafeSEH, CFG, EH-continuation and XFG declarations in
the load configuration. No `open_binary`, Windows SDK, or target execution is
required. The CLI equivalent is `inspect-pe-load-config PATH`. Preserve artifact
SHA-256, directory and callback-array file ranges, and callback VAs as
hexadecimal strings. Fields outside the declared `Size` are `null`. Guard-flag
mitigations carry `evidence_kind: "inferred"`; enforcement remains unobserved.
See
[PE TLS callbacks and load configuration](https://github.com/morluto/rea/blob/main/docs/pe-load-config.md).

## PE x64 exception-directory function ranges

Use `inspect_pe_unwind_ranges` for an explicit local x64 PE32+ image when the
question is where functions start and end without a PDB, or whether a
provider's procedure inventory agrees with the compiler's records. The CLI
equivalent is `inspect-pe-unwind-ranges PATH`. Primary entries start functions;
chained entries are fragments of the entry named by `primary_index`, not
separate functions. Leaf functions have no entry, so a missing entry is not
absence. Compare provider addresses minus `image_base` with the RVAs. See
[PE x64 exception-directory function ranges](https://github.com/morluto/rea/blob/main/docs/guides/native/pe-unwind-ranges.md).

## Mach-O function starts and data in code

Use `inspect_macho_function_starts` for an explicit local thin Mach-O, or one
slice of a universal Mach-O, when the question is which addresses the linker
recorded as function starts, or which bytes inside code are jump tables or
literal data. Pass `architecture` for a universal file. The CLI equivalent is
`inspect-macho-function-starts PATH`. Starts are absolute VM addresses from
`LC_FUNCTION_STARTS` (ULEB128 deltas from the `__TEXT` vmaddr). Data-in-code
entries name offset, length, kind (`DICE_KIND_DATA`, `JUMP_TABLE8`,
`JUMP_TABLE16`, `JUMP_TABLE32`, `ABS_JUMP_TABLE32`, or the numeric kind), and
the function start that owns the address. Page with `offset` and `limit`.
Counts cover every entry. A stripped image can still carry these tables. The
reader does not disassemble. See
[Mach-O function starts and data in code](https://github.com/morluto/rea/blob/main/docs/guides/native/macho-function-starts.md).

## PE overlay

Use `inspect_pe_overlay` for an explicit local PE32/PE32+ image when the
question concerns bytes appended after the image: where the image ends on
disk, whether an overlay is present, and how much of that span is the
Authenticode certificate table. No `open_binary`, Windows SDK, or target
execution is required. The CLI equivalent is `inspect-pe-overlay PATH`.
Preserve artifact SHA-256, image end, and each range's file offset and size.
`certificate_table` is the security directory when it lies entirely in the
overlay. A security directory that fails certificate-table checks, such as an
unaligned offset, or that starts inside the image and ends in the overlay,
stays in other ranges and adds a limitation. Each other range includes SHA-256, a fixed 4096-byte Shannon entropy
sample, the first 16 bytes, and a leading format only when an existing
recognizer names one. Packers are not identified. Signatures, chains, and
digest coverage are not verified. Section slack inside the image is not
reported as overlay. Image end uses each section's declared PointerToRawData
plus SizeOfRawData; the loader's 512-byte rounded pointer is recorded per
section and does not shorten that end. See
[PE overlay](https://github.com/morluto/rea/blob/main/docs/guides/native/pe-overlay.md).

## Binary hardening

Use `inspect_binary_hardening` for an explicit local ELF, PE, or Mach-O file
when the question concerns PIE or ASLR, NX, RELRO, stack-protector or FORTIFY
signs, control-flow flags, or stripped state. No `open_binary`, pwntools, or
target execution is required. The CLI equivalent is
`inspect-binary-hardening PATH`. Universal Mach-O files return one image per
slice. A missing import is `unknown`, not proof the protection was omitted.
Authenticode and Mach-O code-signature rows report presence, not validity.
`hardened_runtime` stays unknown and names `inspect_signature`. See
[binary hardening](https://github.com/morluto/rea/blob/main/docs/binary-hardening.md).

## ELF note tables

Use `inspect_elf_notes` for an explicit local ELF32/ELF64 image when the
question concerns PT_NOTE/SHT_NOTE owners or supported note metadata. Treat
FDO package and dlopen fields as producer declarations. No `open_binary` or target execution is required. The CLI equivalent
is `inspect-elf-notes PATH`. Preserve artifact SHA-256, table file ranges,
descriptor hashes, and original owner spellings. A missing table is observed
absence of those declarations, not proof the image never carried notes in
another container. See
[ELF note tables](https://github.com/morluto/rea/blob/main/docs/elf-notes.md).

## DWARF compile units

Use `inspect_dwarf_units` for an explicit local ELF, Mach-O, or PE image when
the question concerns compile-unit source file, compilation directory,
producer, language, or split-DWARF `dwo_name`. No `open_binary` or target
execution is required. The CLI equivalent is `inspect-dwarf-units PATH`. For a
`.dSYM` bundle, pass the DWARF file inside the bundle; the bundle itself is
not opened. Universal Mach-O requires `architecture`. Preserve artifact
SHA-256, section file ranges, and per-unit issues. Absent `.debug_info`
describes this file only and does not establish that a separate debug file is
absent. Partial coverage includes a declared `.debug_info` that was not read,
such as an undecodable section or a `.dwo` object. A present `.gnu_debuglink` is named and not decoded. Child DIEs,
types, line tables, and location expressions are not read. See
[DWARF compile units](https://github.com/morluto/rea/blob/main/docs/guides/native/dwarf-units.md).

## ELF debug files

Use `inspect_elf_debug_link` for an explicit local ELF32/ELF64 image when the
question concerns `.gnu_debuglink`, `.gnu_debugaltlink`, the GNU build-id, or
whether one selected file matches that linkage. No `open_binary` or target
execution is required. The CLI equivalent is `inspect-elf-debug-link PATH`,
with optional `--candidate-path`. Preserve artifact SHA-256, debuglink CRC32,
build-id hex, and the returned lookup path strings. Those strings are not
opened, and a same-directory path is not listed. Pass `candidate_path` only
for a file you already chose. The verdict compares debuglink CRC32 and GNU
build-id; the alt-file build-id is not that comparison. A missing named
section is observed absence only when section names are complete. The
`.gnu_debugdata` xz payload is not decoded. See
[ELF debug files](https://github.com/morluto/rea/blob/main/docs/guides/native/elf-debug-link.md).

## ELF dynamic dependencies

Use `inspect_elf_dependencies` for an explicit local ELF32/ELF64 `ET_EXEC` or
`ET_DYN` image when the question concerns needed libraries, SONAME, rpath /
runpath, GNU symbol versions, or undefined dynamic imports. No `open_binary`,
dynamic loader, or `ldd` is required. The CLI equivalent is
`inspect-elf-dependencies PATH`. Preserve artifact SHA-256, `DT_NEEDED` order
and duplicates, search-path tokens as written, decoded `DT_FLAGS` /
`DT_FLAGS_1`, `PT_INTERP`, GNU version names, and `library@version` joins when
`.gnu.version` names a verneed record. `$ORIGIN`, `$LIB`, and `$PLATFORM` are
not expanded. A missing `PT_DYNAMIC` is observed absence of that inventory,
not proof the image never needed libraries in another container. Relocatable
objects use `inspect_kernel_module`. Core dumps use `inspect_recorded_crash`.
See
[ELF dynamic dependencies](https://github.com/morluto/rea/blob/main/docs/elf-dependencies.md).

## ELF and Mach-O initializer functions

Use `inspect_native_initializers` for an explicit local ELF or Mach-O image
when the question is which functions run before `main` or at exit: ELF
`DT_PREINIT_ARRAY`, `DT_INIT`, `DT_INIT_ARRAY`, `DT_FINI`, `DT_FINI_ARRAY` and
legacy `.ctors`/`.dtors`, or Mach-O `__mod_init_func`, `__init_offsets` and
`__mod_term_func`. Pass `architecture` for a universal Mach-O. The CLI
equivalent is `inspect-native-initializers PATH`. PIE slots are resolved
through RELATIVE, RELR and section relocations, and Mach-O slots through
chained fixups. Keep each entry's `resolution`: `unresolved` means the value was
not established, and `unresolved_import` names an external symbol. Page with
`offset` and `limit`. See
[ELF and Mach-O initializer functions](https://github.com/morluto/rea/blob/main/docs/guides/native/native-initializers.md).

## ELF unwind function ranges

Use `inspect_elf_unwind_ranges` for an explicit local ELF32/ELF64 image when
the question concerns function starts and lengths that survive `strip`, which
functions have an LSDA, or which ranges have no exact symbol. No
`open_binary` or target execution is required. The CLI equivalent is
`inspect-elf-unwind-ranges PATH`. Preserve artifact SHA-256, FDE start and
end, containing section, exact symbol name, CIE index, LSDA, and personality.
Page later ranges with `offset` and `limit`. A missing `.eh_frame` is
observed absence of that declaration and of `PT_GNU_EH_FRAME`, not proof the
image has no functions. Header disagreement is a limitation and does not drop
decoded ranges. `.debug_frame` is reported present or absent and is not
decoded. CFA instructions are counted and not evaluated. Indirect EH pointers
are not dereferenced. See
[ELF unwind function ranges](https://github.com/morluto/rea/blob/main/docs/guides/native/elf-unwind-ranges.md).

## Offline ELF layout

Use `inspect_binary_layout` with an explicit local ELF path for file-backed
sections, symbols, relocations, linkage names, and static mitigation inferences
without opening a disassembler target. When that complete record is already
retained, call `inspect_analysis_view` for a summary, mitigations or linkage
facet, one section or symbol, or a stable page. Do not re-run the decoder to
read a single object.

## Offline PE resource inventory

Use `inspect_pe_resources` with an absolute `path`, or
`rea inspect-pe-resources ./selected.exe --json`, for portable PE32/PE32+
resource inspection without opening a native target. Preserve returned Evidence:
type/name/language IDs and UTF-16 names, original directory/data/payload ranges,
code pages, payload hashes and static icon-group references. Same-language icon
resolution is explicit; missing references and size mismatch remain visible.
Other payloads are opaque, and this operation does not decode images or simulate
Windows resource loading. Consult the budgets and supported tree profile in
[offline binary diagnostics](https://github.com/morluto/rea/blob/main/docs/guides/native/binary-diagnostics.md).

## Offline PE and ELF export tables

Use `inspect_native_exports` with an absolute `path`, or
`rea inspect-native-exports ./libexample.so --json`, to read a PE export
directory or ELF dynamic symbol table on any host without opening a native
target. Ordinal-only, forwarded and hidden-version exports stay distinct;
partial or unsupported coverage means the inventory is incomplete, not that
exports are absent. Use `inspect_macho` for Mach-O. See
[offline binary diagnostics](https://github.com/morluto/rea/blob/main/docs/guides/native/binary-diagnostics.md).

## Apple IPS crash reports

Use `inspect_apple_ips` for an explicit local Apple `.ips` file when the
question concerns crash metadata, exception and termination facts, threads,
usedImages, lossless registers, or documented crash classes. No `open_binary`,
Xcode, atos, or target execution is required. The CLI equivalent is
`inspect-apple-ips PATH`. Preserve artifact SHA-256, `bug_type` as a string,
uppercase image UUIDs, and integer literals that exceed IEEE-754 range. Only
`bug_type` `"309"` yields a crash body; other DiagnosticReports types return
no crash result. Select `join_path` for one local Mach-O or dSYM to match
report images to slices by UUID and architecture. Preserve the selected
artifact identity, slice facts and unjoined reasons; a joined static address
does not resolve function names or dSYM symbols. See
[Apple IPS crash reports](https://github.com/morluto/rea/blob/main/docs/apple-ips.md).

## Linux kernel modules

Use `inspect_kernel_module` for an explicit local ELF32/ELF64 relocatable
object when the question concerns `.modinfo` license, vermagic, alias,
depends, or parm strings, the `__versions` symbol CRCs, or an appended module
signature trailer. No `open_binary`, Linux host, or `modinfo` program is
required. The CLI equivalent is `inspect-kernel-module PATH`. Preserve
artifact SHA-256, key order, duplicate keys, CRC hex, and section file ranges.
A missing section is observed absence when section names are known, not proof
the module never carried that metadata. `.gnu.linkonce.this_module` is reported
as present or absent; `struct module` stays unknown because its layout changes
with the kernel version. `__ksymtab` records are not decoded. The PKCS#7 range
and its SHA-256 are observed; certificate, signer, and digest coverage remain
unvalidated. An absent trailer is not proof the module is unsigned in another
container. gzip, xz, and zstd whole-file containers are unsupported and name
`external_decompression` as the next probe: use an external codec utility to
decompress into a separate file, then call `inspect_kernel_module` on that file. See
[Linux kernel modules](https://github.com/morluto/rea/blob/main/docs/kernel-modules.md).

## Linux kernel build config

Use `inspect_kernel_build_config` for an explicit local kernel image (`vmlinux`
ELF, raw arm64 `Image`, x86 `bzImage`/`zImage`, or `configs.ko`) when the
question is which kernel version it is or how it was configured. No
`open_binary`, Linux host, or `extract-ikconfig` is required. The CLI
equivalent is `inspect-kernel-build-config PATH`; pass `name` for one exact
`CONFIG_*` option and `offset`/`limit` to page the rest. Preserve the banner
version, builder, and compiler, the config SHA-256 and option count, and each
entry's value kind (`y`, `m`, `string`, `number`, `not_set`). A config is
accepted only when `IKCFG_ST` is immediately followed by a valid gzip member
and `IKCFG_ED`, so an ordinary `IKCFG_ST` string is not a config. Offsets with
`space: "inflated_payload"` are positions in an inflated bzImage payload, not
file offsets. An absent config describes only the searched bytes; the kernel
may have been built without `CONFIG_IKCONFIG` or with it as a module. Truncated
payloads are incomplete, not absent. A framed blob that does not decode, has a
bad CRC, or holds non-config text is `malformed`, not absent. xz, lz4, lzma, zstd, bzip2, and lzo
payloads are unsupported and name `external_decompression`: decompress with an
external utility, then call `inspect_kernel_build_config` on the result. See
[Linux kernel build config](https://github.com/morluto/rea/blob/main/docs/guides/native/kernel-build-config.md).

## Recorded Linux crashes

Use `inspect_recorded_crash` with an explicit Linux x86-64 ELF core path to
inspect historical thread registers, signals, raw notes and original file
ranges. It is independent of the active disassembler target. Source-bound
register values and note bytes are observations; missing notes, signal-thread
association and current executable/library identity remain unknown. PIDs are
historical metadata and never authorize live attach or control.

The optional `include_debugger_context` facet adds mapping candidates through
caller-supplied GDB/pwndbg in an owned core-only session. Display names do not
establish current file identity; zero reported flags leave permissions unknown.
Requested unavailable context fails with setup guidance. See
[recorded crashes](https://github.com/morluto/rea/blob/main/docs/guides/native/recorded-crashes.md)
for exact upstream profiles, bounds and verification coverage.
