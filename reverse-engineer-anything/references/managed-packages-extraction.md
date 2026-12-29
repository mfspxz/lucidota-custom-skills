# Managed artifacts, packages, extraction, and raw images

Full contracts indexed in `native-and-artifacts.md`. Open for exact opening parameters, loader addresses, and annotation persistence rules.

## Managed PE/CLI

Start with `inspect_managed_artifact`. REA's canonical managed inspection is
execution-free: do not claim it loaded, reflected, executed, or resolved the
assembly. Keep managed/native boundaries and unavailable reconstruction facts
explicit. A bring-your-own reconstruction oracle is separate from the canonical
parser and must not become an implicit setup dependency.

For identity/classification questions, `inspect_managed_artifact` can explicitly
select `detail: "summary"` on the first MCP call. It retains complete metadata
and returns a linked overview with full classification/evidence, nullable
module/MVID, frameworks, metadata coverage/issues/limitations and returned-row
counts. Default complete requests remain unchanged. Read original rows with
`inspect_analysis_view`, source `normalized_result.parent_evidence_id`, and
`view: {kind: "managed", collection: "attributes", offset: 0, limit: 16}`.
Collections are `references`, `resources` and `attributes`. Paging does not
repeat parsing. Returned-row exhaustion
does not prove complete metadata or absence under partial/unavailable coverage;
preserve build-local tokens and their artifact/MVID scope.

`inspect_managed_members` always returns the assembly-wide `member_refs`, even
for one selected type. For questions about a selected type, select
`detail: "summary"` with `type_names`; it returns the selection (with unmatched
names), coverage and per-collection counts. Page rows with
`view: {kind: "managed-members", collection: "call_edges", offset: 0, limit: 64}`
over `types`, `exported_types`, `fields`, `methods`, `member_refs`, `call_edges`,
`field_accesses`, `user_strings` or `unresolved_definitions`. The last collection
pages checked TypeDef and MethodDef coordinates with failed name columns.
Use exact `names` and `declaring_types` filters before paging supported
collections. For a compact method lookup, request `fields: ["name",
"declaring_type", "signature"]`; omit `body` to avoid anchors. Identity tokens,
original `source_index`, module/MVID and source coverage remain. Check
`unresolved_filter_rows` before interpreting an empty match as absence.

### .NET NativeAOT

NativeAOT binaries contain native machine code, so ordinary CIL decompilers
cannot recover the original method bodies. When managed metadata/CIL is absent,
classify that as a native-analysis route rather than claiming source recovery.
Open the native image with the selected deep provider and inspect functions,
strings, calls, and references; describe decompiler output as pseudocode and
inference.

NativeAOT images can be PE/COFF, ELF, or Mach-O executables and shared
libraries. Use file bytes and loader metadata rather than suffixes to identify
them. For packaged apps, inventory/extract with REA's artifact tools and retain
the exact contained image identity. PDB, ELF debug, or dSYM sidecars are
additional evidence only when the provider accepts and matches them.

REA has a built-in read-only snapshot parser for x64 PE targets with .NET 8 RTR
9.1 metadata. An optional headless Ghidra adapter adds database annotations and
broader metadata recovery on Linux; it requires an explicitly configured
NativeAOT JAR. These are separate routes. The built-in parser also runs on
Windows Ghidra P0; read frozen literals from its report, because
`search_strings` does not include them. See the
[NativeAOT guide](https://github.com/morluto/rea/blob/main/docs/providers/ghidra-nativeaot.md)
for setup, supported layouts, and host restrictions. Preserve binary identity
and distinguish derived metadata from Ghidra database observations. Recovered
types and native pseudocode are not original C# source. Windows Ghidra P0 has
no database mutation authority.

## Packages and extraction

Use `inspect_artifact` for application bundles, archives, ZIP/APK/IPA/MSIX/AppX,
ASAR, or DMG inputs when the artifact graph and findings help answer the
question. It returns the complete artifact graph inline. Cite graph manifest
IDs when using them.

For an IPA or a macOS `.app`, ZIP, or DMG, pass the inventory Evidence to
`project_apple_application_graph`. It reports application roots and nested
bundles by path convention: app extensions, XPC services, frameworks, login
items, system and driver extensions, and plug-ins. It also lists privileged
helpers, launchd plists, symlinks, and each bundle's `info_plist_path` and
executable candidates. Roles are path conventions, not parsed plists; read the
listed plists with `inspect_plist`.

After `open_binary` on a `.app` or Mach-O, use `trace_dylib_resolution` to see
which file each `@rpath`, `@loader_path` and `@executable_path` load reaches for
every executable in the bundle. It also lists missing or weak loads and earlier
`@rpath` candidates that are absent. Narrow large bundles with `roots` or
`architecture`. System paths stay undetermined because the dyld shared cache
provides them.

Use `extract_artifact` when materialized files from a supported format are needed.
It extracts the active target and accepts optional `integrity_policy`; see the [MCP contracts](https://github.com/morluto/rea/blob/main/docs/reference/mcp-contracts.md).
It materializes all regular files into a fresh temporary directory chosen by
REA. Symlinks and encrypted entries are inventory facts, not extractable files.
The result reports the materialized directory; callers do not choose the
destination. No separate permission grant is needed.

### iNES and NES 2.0 cartridges

For iNES and NES 2.0 cartridges, `open_binary` recognizes the byte signature
without an executable architecture. `inspect_artifact` retains header facts and
each PRG/CHR file unit's offset, length and SHA-256; its nested inventory's
`ines.reconstruction` verifies the actual ordered region bytes against the
whole-file digest. Extraction includes the original header, optional trainer,
NES 2.0 miscellaneous ROM bytes and uninterpreted trailing bytes. These file
units are not mapper/CPU bank maps; NES 2.0 RAM, timing and console values are
header declarations. UNIF, dirty legacy headers, malformed NES 2.0 declarations
and truncated payloads are explicitly refused. No emulator or 6502 analysis is
performed. See the
[iNES guide](https://github.com/morluto/rea/blob/main/docs/ines-containers.md).

### DMG images

Native DMG traversal automatically uses a read-only mount on supported macOS
hosts, with an owned temporary mount directory and cleanup. It needs no approval
flag. Unsupported hosts or mount failures remain explicit limitations; do not
claim child inventory when only root identity is available. DMG extraction is
unavailable through `extract_artifact`. To access DMG files on macOS, create a
read-only mount with your own tools, select files from that mount for analysis,
and detach the mount you created when finished. REA's inspection mount is
temporary, not a retained export of the image's contents.

### DOS COM

For headerless DOS COM, explicitly open with `format: "dos-com"` (CLI
`--target-format dos-com`). Do not pass a loader or base. Inspect the load
image before trusting function analysis. A Ghidra ComLoader import records
`loader: "ComLoader"` and `load_address: "0000:0100"` (linear entry `0x100`,
file offset zero) plus a zero-filled PSP placeholder at `0000:0000`. An image
ComLoader rejects records `loader: "BinaryLoader"`, `load_address: "1000:0100"`
(linear `0x10100`), and `loader_fallback.reason`. Segment context is imposed for
analysis. PSP contents, stack, and device state remain unmodeled. See [DOS guide](https://github.com/morluto/rea/blob/main/docs/providers/ghidra-dos.md).

### Firmware triage tools

Use `inspect_byte_entropy` to triage high- and low-entropy ranges before extraction,
and `inspect_firmware_architecture_candidates` (`rea inspect-firmware-architecture-candidates PATH`)
when a firmware blob's CPU family, endianness, or Cortex-M `base_address` is
unknown: it checks CRC-verified uImage headers, embedded ELF `e_machine`
consensus (`mixed` without a strict majority), 128-byte aligned M-profile vector
tables, and aligned prologue/return opcode margins without opening a session.
See [firmware CPU candidates](https://github.com/morluto/rea/blob/main/docs/guides/firmware/firmware-architecture-candidates.md).
Also use `inspect_firmware_vector_table` (`rea inspect-firmware-vector-table PATH --architecture ARCH --base-address HEX`)
to decode ARM M-profile exception/IRQ tables for the raw-image variant names
(`armv6-m` through `armv8.1-m.main`)
or RISC-V `mtvec` jump slots, flag clear Thumb bit-0 anomalies and shared dummy
handlers, and optionally bind CMSIS-SVD `<interrupt>` names via `svd_xml`.
See [firmware vector tables](https://github.com/morluto/rea/blob/main/docs/guides/firmware/firmware-vector-tables.md).
For raw firmware at a known `base_address`, use `inspect_firmware_mmio`
(`rea inspect-firmware-mmio PATH --architecture ARCH --base-address HEX [--svd-xml XML] [--detail summary]`)
to find the peripheral addresses the code accesses: literal-pool loads for
`arm-thumb`, `arm-a32` and `xtensa`, and split-immediate pairs for `riscv32`/`riscv64`,
`mips32le`/`mips32be`, `ppc32be` and `arm64`, attributed to optional CMSIS-SVD
peripherals and registers or architectural blocks. Page retained `accesses` and
`peripheral_groups` with `inspect_analysis_view` kind `firmware-mmio`.
See [firmware MMIO access disassembly](https://github.com/morluto/rea/blob/main/docs/guides/firmware/firmware-mmio.md).
For ESP32/ESP8266 flash dumps or carved `partitions/nvs.bin` files (`esp-nvs`), use
`inspect_esp_nvs` (`rea inspect-esp-nvs PATH [--partition-offset N] [--partition-bytes N]`)
to decode ESP-IDF v1/v2 Non-Volatile Storage pages, CRC32 checksums, namespaces,
strings, integers, floats, and multi-chunk v2 blobs, marking older copies of a
key `superseded`; encrypted NVS entries are not decrypted. See [ESP-IDF NVS partitions](https://github.com/morluto/rea/blob/main/docs/guides/firmware/esp-nvs.md).
When analyzing disassembled bootloaders, RTOS handlers, kernels, or BIOS/UEFI
functions in an open target, use `inspect_procedure_hardware_instructions`
(`rea inspect-procedure-hardware-instructions TARGET PROCEDURE --hardware-architecture ARCH`)
to extract non-MMIO hardware channels (`MRS`/`MSR`, `CPSID`, `MCR`/`MRC`,
RISC-V `csrr*`, Xtensa `rsr`/`wsr`, MIPS `mfc0`/`mtc0`, x86 `in`/`out` and
`rdmsr`/`wrmsr`/`cr*`). See [hardware instruction channels](https://github.com/morluto/rea/blob/main/docs/guides/firmware/hardware-instruction-channels.md).

### Raw binary images

For other headerless images (embedded firmware without ELF/Mach-O/PE/MZ
headers), open with `format: "raw-binary"`, `architecture` (`x86`, `x86_64`,
`arm`, `arm64`, `6502`, `m68k`, or `8051`), and `entry_point` (`0x` hex). File offset 0 is mapped at
that address. Hopper and IDA refuse this interpretation; Ghidra uses
`BinaryLoader` with a generic language: big-endian for `m68k` and `8051`,
little-endian otherwise. For a Cortex-M dump, add `architecture_variant` (`armv6-m`,
`armv7-m`, `armv7e-m`, `armv8-m.base`, `armv8-m.main` or `armv8.1-m.main`)
and `base_address`, which maps file offset 0 separately; each requires the
other. Omit `entry_point` to take Reset from the vector table, adding
`vector_table_address` when a header precedes it. An odd entry is refused.
Results report canonical addresses (`0x08000000` as `0x8000000`) and treat an
omitted `vector_table_address` as one at the base; when your exact spelling
matters, save your request beside the Evidence, together with its
`evidence_id`. Big-endian ARM is unsupported.
`6502` selects NMOS 6502; the entry and complete file mapping must fit within
`0x0000..0xffff`. 65C02, 65816, cartridge containers, bank switching, and mapper
semantics are unsupported. `m68k` requires an even entry and decodes the 68040
superset of the 68000 family; Amiga/Atari containers and vector-table entry
discovery are unsupported. A Mega Drive or Genesis ROM is a container:
`inspect_artifact` reads its header, and an `.smd` dump is de-interleaved to
`program.bin`. Open that file as raw-binary `m68k` with `entry_point` set to
`rom.bus_start`, the 24-bit ROM start, usually `0x0`. `8051` maps one image of at most 64 KiB into `CODE` (`8051:BE:16:default`);
split a banked image into bank files and open each at its code address (`0x0`
for complete 64 KiB banks, the window address for paged banks). The entry byte
must decode as an instruction. Bank-switch thunks and Keil `?C?CCASE` switch
arms are not followed by auto-analysis; supply their targets as function seeds
through `REA_GHIDRA_SEED_FILE`. The seed path is fixed when the CLI or MCP
server starts and applies to every Ghidra target it opens; its contents are
read when a target is opened and must not change while that session is open
(`seed_changed`). Prefer one CLI call per bank (`rea decompile`, `rea function`)
over a shared MCP server. Seeds derived from byte patterns are inferences;
confirm each in the disassembly before citing it. Windows Ghidra P0 admits raw images only for `6502`. See [raw binary guide](https://github.com/morluto/rea/blob/main/docs/providers/raw-binary.md).

### Intel HEX, S-record, UF2, and DfuSe containers

Intel HEX, S-record, UF2 and DfuSe files are containers, not raw images:
`inspect_artifact` lists address regions (UF2 per familyID, DfuSe per element
with its alternate setting), and `extract_artifact` writes each region. Open an
extracted region as `raw-binary` with its start address as `entry_point`. UF2
numbering gaps leave coverage unknown; a DfuSe suffix CRC mismatch follows
`integrity_policy`. See [UF2 and DfuSe](https://github.com/morluto/rea/blob/main/docs/uf2-dfuse.md).

### Function annotations in Ghidra

Fresh-import sessions admit annotations; existing-project reuse is read-only.
Use `annotate_native_function` for one function name, C prototype (`signature`) and/or entry comments, with at least one explicit change. When pseudocode for a target without debug information reads fixed offsets from one pointer, assert the layout with `define_native_data_types` and set the prototype; treat the resulting field names as your hypothesis (`signature_source: user_defined`, type `source: caller-defined`), not as recovered facts, and confirm each offset against the instructions. Review its annotation readback and refreshed dossier inline. Changes are atomic; empty comments clear them, omitted fields preserve them. Later MCP calls observe edits. Normal close saves them when owned Program checkpoint mode is enabled; ephemeral mode discards them. CLI `annotate-native-function` follows the same setting when closing after its updated result. Select the [checkpoint workflow](native-and-artifacts.md#continue-editable-ghidra-analysis-across-processes) before edits that must survive a later process. Original executable bytes are unchanged; edits invalidate immutable snapshots. Windows P0 does not admit database mutations. For naming only, `set_address_name` / `set_addresses_names` also work with Ghidra: they name function entries or data addresses (primary labels) and return compact per-address success booleans instead of a dossier. Ghidra rejects batch addresses that request the same name or a name another selected address holds; `raw_result.failures` gives each failure's reason.

A provider switch or different target can retire the active Ghidra database and discard
its edits, even if the new provider fails on a later call. Same-target,
same-profile reopen keeps the active database. Retained annotation Evidence
records what happened; it does not restore the edits.

For `compare_functions`, obtain `analyze_function` Evidence before and after the
edit while the MCP session is open; annotation Evidence is not a comparison
input. Export the needed Evidence before close if comparison will happen later.
Authenticated same-artifact coordinates preserve renamed entries as
`matched / same-entry`, with the canonical `entry_address` inline; name and
exact-text changes remain separate dimensions. This requires compatible
architecture, provider-owned mapping and selected-image commitments. Equal
numeric addresses alone cannot establish correspondence; inspect retained
source Evidence and coverage when the match remains ambiguous.
