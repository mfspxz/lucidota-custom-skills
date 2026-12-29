# Container artifact formats

Full per-format contracts indexed in `native-and-artifacts.md`. Unless a section says otherwise, each format uses the `inspect_artifact` / `extract_artifact` workflows, detection is by bytes, and nothing is executed. Open the format's section before citing its members, coverage, or extraction route.

## Godot PCK

For a standalone PCK, `open_binary` then `inspect_artifact` with
`detail: "summary"` retains the complete static inventory. Use the returned
`parent_evidence_id` with `inspect_analysis_view` inventory occurrences filtered
by exact `logical_paths` or `occurrence_ids`, and join `artifact_id` to nodes
filtered by `artifact_ids`. Select only needed fields; identity links remain.
Prefer `inspect-artifact --detail summary --evidence_output PATH` for CLI tasks;
the same CLI discovers embedded packs via their EOF trailer without opening a
native analysis provider. Normal native opening remains unchanged.

Distinguish declared MD5 from observed SHA-256 and graph/page completeness from
`source_coverage`. Encrypted directories and sparse bundles have unknown entry
coverage; encrypted members have unknown content identity. An empty filtered
page cannot prove absence in unknown coverage. Retained views are historical,
not fresh filesystem checks. No decryption, Godot resource decoding, GDScript
decompilation or target execution is provided. See
[Godot PCK](https://github.com/morluto/rea/blob/main/docs/godot-pck.md).

## UnityFS AssetBundles

UnityFS AssetBundle containers (`.bundle`, `.ab`, YooAsset packages and other
byte-identified files) list `CAB-*` SerializedFiles and `.resS` members with
header and node facts; none/LZ4/LZ4HC member blocks stream on demand. Bundles
declaring asset-bundle encryption keep header facts with unknown directory
coverage; LZMA member bytes retain named occurrences with unavailable hashes.
Virtual member offsets are not physical carrier locations. Format 6–8 readers
cache one decoded block and support retained filtered/paged views. No
decryption or SerializedFile object decoding is provided. See
[UnityFS](https://github.com/morluto/rea/blob/main/docs/unityfs.md).

## WeChat mini-program packages

WeChat mini-program packages (`.wxapkg` files with `0xBE`/`0xED` marks) list
members with declared names and absolute carrier offsets; member bytes are
stored verbatim. `V1MMWX` PC-client packages report `encrypted` directory
status with unknown coverage and are refused on extraction; no decryption is
attempted. See
[wxapkg](https://github.com/morluto/rea/blob/main/docs/wxapkg.md).

## macOS flat installer packages

macOS flat installer packages (`.pkg` files beginning with `xar!`) use the
same inspection/extraction workflows on every host. Prefer a retained summary
for XAR header/TOC facts, Distribution `pkg-ref` and choices, PackageInfo
identity, Scripts `preinstall`/`postinstall` presence, and gzip cpio Payload
paths, including each component's Scripts/Payload until the expansion budget
is exhausted. XAR signatures are named and not verified. `pbzx` payloads keep
the stored member with an unsupported-compression refusal; Bom is presence
and size only; installer JavaScript is never executed. See
[macOS flat installer packages](https://github.com/morluto/rea/blob/main/docs/macos-pkg.md).

## U-Boot legacy uImages

U-Boot legacy uImages use the same inspection/extraction workflows. Prefer a
retained summary and selected inventory views for header facts or component
IDs. Header addresses/CPU/OS are declarations; payloads remain as stored.
Multi-file components retain their aligned physical ranges; the full payload
is also materialized. Unknown name text retains its original 32 bytes. See
[U-Boot uImage](https://github.com/morluto/rea/blob/main/docs/uimage.md).

## Android boot images

Android boot, init_boot, recovery, and vendor_boot images use the same
inspection and extraction workflows. `ANDROID!` versions 0-4 and `VNDRBOOT`
versions 3-4 expose header facts and stored component bytes. The header does
not record whether an `ANDROID!` image is boot, init_boot, or recovery.
Command lines and names are target-derived. gzip, lz4, and zstd payloads stay
stored. The v4 signature and any AVB footer are reported with sizes and are
not verified. Extract `dtb` and pass that file to `inspect_devicetree`. See
[Android boot images](https://github.com/morluto/rea/blob/main/docs/android-boot-image.md).

## Android DTBO images

Android DTBO partition table images (`0xd7b7ab1e`, table versions `0` and `1`)
expose child `dtbo-<index>.dtbo` blobs with `id`, `rev`, version-1 compression
flags (`none`, `zlib`, `gzip`, `unknown`), `custom` words, and leading
`0xd00dfeed` FDT magic checks. Compressed entries remain stored with explicit
limitations; extract uncompressed `0xd00dfeed` entries and pass them to
`inspect_devicetree`. Entry count and entry-table bytes are bounded via
`artifact_limits.android_dtbo`. See
[Android DTBO partition images](https://github.com/morluto/rea/blob/main/docs/android-dtbo.md).

## ISO 9660 disc images

ISO 9660 disc images (`CD001` at sector 16, any filename, even `.hop`) use
the same inspection and extraction workflows on every host, without mounting.
Volume identifiers and dates are target-derived. One tree is walked: an
eligible Joliet tree when present, else the primary tree (`name_source`).
Files only in an unwalked tree are not listed, so coverage is `unknown`
whenever the image has another tree. Unsafe names become `entry-<index>`
with the stored identifier in `source_path`. Separated multi-extent and interleaved files are listed with
unavailable hashes, so extract other files by `occurrence_ids`. Rock Ridge,
UDF, and El Torito boot images are not decoded. See
[ISO 9660 disc images](https://github.com/morluto/rea/blob/main/docs/guides/firmware/iso9660-images.md).

## uClinux bFLT executables

uClinux bFLT flat executables (`bFLT` magic, any filename) use the same
inspection and extraction workflows. The header does not name a CPU, so the
root architecture stays unknown. Header facts are big-endian declarations;
relocations are listed, not applied. `text.bin` (header included), `data.bin`
and `relocations.bin` are extractable. gzip and gzdata bodies are inflated
under `artifact_limits.expanded_bytes`; revision 2 bodies are read as stored.
Open `text.bin` as a raw binary with a chosen architecture. See
[uClinux bFLT flat executables](https://github.com/morluto/rea/blob/main/docs/bflt-executables.md).

## Game Boy and Game Boy Advance ROMs

Game Boy and Game Boy Color ROMs (`game-boy-rom`) are detected from the boot
logo at `0x104` (at least its first 24 bytes), not the filename. Game Boy
Advance ROMs (`gba-rom`) are detected from an ARM branch at `0x00`, the fixed
value `0x96` at `0xB2`, and the boot logo or a matching complement check.
Both use the same inspection and extraction workflows. `root_format_metadata`
holds the header facts: for Game Boy the entry code, logo match, title, CGB
and SGB flags, mapper and features, declared ROM and RAM sizes, licensee
codes, version, and declared and computed header and global checksums; for
GBA the entry branch target, logo match, title, game and maker codes, fixed
value, unit and device type, version, complement check, and whether the
multiboot fields could apply. Members are `header.bin` and `program.bin`,
both stored ranges. A checksum, logo or size disagreement leaves coverage
`unknown`; nothing is executed or patched. A header cut short is refused as
truncated with the offset where the file ends. See
[Game Boy ROMs](https://github.com/morluto/rea/blob/main/docs/guides/firmware/game-boy-roms.md)
and
[Game Boy Advance ROMs](https://github.com/morluto/rea/blob/main/docs/guides/firmware/gba-roms.md).

## Nintendo DS ROMs

Nintendo DS ROMs (`nds`) are detected from the header (logo CRC `0xCF56`,
unit code, ARM9 offset, and a matching logo or header CRC), not the filename,
and use the same inspection and extraction workflows. `root_format_metadata`
holds the cartridge header facts; members are `arm9.bin`, `arm7.bin`,
`overlays/<cpu>/overlay_<id>.bin`, FNT-named `data/<path>` files, and
unnamed `fat/<id>.bin` files. A CRC mismatch, a partial table, or a range past
the file end leaves coverage `unknown`. Secure-area encryption, compressed
overlays, and NitroARC archives are not decoded. See
[Nintendo DS ROMs](https://github.com/morluto/rea/blob/main/docs/guides/firmware/nds-roms.md).

## Sega Mega Drive and Genesis ROMs

Sega Mega Drive and Genesis ROMs (plain `.bin`, `.md`, `.gen`, or an
interleaved `.smd` copier dump) use the same inspection and extraction
workflows. Recognition is `SEGA` at file offset `0x100`, or the SMD copier
mark `0xAA 0xBB` at bytes 8 and 9 with a block count whose de-interleaved
bytes carry `SEGA`. Root metadata holds the vector table, header strings,
declared and computed checksum, ROM and RAM ranges, external RAM and region
codes. Members are `vectors.bin`, `header.bin` and `program.bin`. An SMD
member has no file offset because its bytes are de-interleaved. A checksum
mismatch or a ROM range that disagrees with the file leaves coverage
`unknown`. 32X and Sega CD system strings are reported and not decoded.
Extract `program.bin` and open it as raw-binary `m68k` with `entry_point`
set to `rom.bus_start` (usually `0x0`), so file offset 0 maps at that
address. Raw m68k does not apply the console's 24-bit address aliases, so use
the bus values, not the stored `rom.start`. `reset_pc_bus` is where code
begins; raw-binary does not discover
vectors, and analysis at `entry_point` `0x0` starts on the vector table.
Windows Ghidra P0 does not admit `m68k`. The image ceiling is 8 MiB, and an
SMD dump is at most 512 blocks; this release has no runtime override. See
[Sega Mega Drive ROMs](https://github.com/morluto/rea/blob/main/docs/guides/firmware/mega-drive-roms.md).

## Nintendo 64 ROMs

Nintendo 64 ROMs (`n64-rom`) are detected from the first word in z64
(`80 37 12 40`), v64 (`37 80 40 12`) or n64 (`40 12 37 80`) order, plus a
plausible boot address, and use the same inspection and extraction workflows.
`root_format_metadata` holds the cartridge header, the IPL3/CIC variant and
the CRC pair when that variant is known. Members are `header.bin`, `ipl3.bin`
and `program.z64`. v64 and n64 dumps serve those members in big-endian order
through a decoder; `decoded` records that swap. A CRC mismatch, an unknown
CIC, a short checksum window or reserved header bytes leave coverage
`unknown`. Nothing is executed or patched. `program.z64` is the big-endian
image. `boot_address` is the address IPL3 jumps to, not the address of file
offset 0. The MIPS lane admits ELF, and `raw-binary` does not admit
big-endian MIPS, so REA does not open this image as MIPS. See
[Nintendo 64 ROMs](https://github.com/morluto/rea/blob/main/docs/guides/firmware/n64-roms.md).

## PlayStation executables

PlayStation executables (`psx-exe`) are detected from the `PS-X EXE` magic,
not the filename (`SLUS_000.01`, `PSX.EXE`), and use the same inspection and
extraction workflows. `root_format_metadata` holds the initial PC and GP,
the text, data and BSS ranges, the stack base and offset with the initial SP,
the region marker string and its region, and whether the file length agrees
with `0x800` plus the declared text size. Members are `header.bin` and
`text.bin`; `text.bin` carries `load_address`, the RAM address of its first
byte, and holds only the bytes the file has. A size disagreement leaves
coverage `unknown`; a file that ends inside the 2048-byte header is refused as
truncated with the offset where it ends. Nothing is executed. `raw-binary`
does not admit MIPS, so REA does not disassemble `text.bin`. See
[PlayStation executables](https://github.com/morluto/rea/blob/main/docs/guides/firmware/psx-exe.md).

## Legacy Qualcomm MBN images

Legacy Qualcomm MBN boot images (`sbl1.mbn`, `aboot.mbn`, `tz.mbn`) use the
same inspection and extraction workflows. The header has no magic; REA claims
it only when version 3, 5 or 6 sizes and pointers are self-consistent.
MBN headers are 40 bytes for v3 and v5, and 48 for v6. Inventory lists stored
code, signature, certificate-chain and v6 metadata regions;
ranges past the file end are limitations with `unknown` coverage. ELF images
with a Qualcomm hash segment inventory as `qualcomm-mbn` (hash table and per
program header hash offsets) but still resolve as ELF for native analysis.
Signatures and certificates are located, not verified; hashes are not
recomputed. See
[Qualcomm MBN images](https://github.com/morluto/rea/blob/main/docs/guides/firmware/qualcomm-mbn-images.md).

## Image4 containers

Image4 firmware containers (`IMG4`, `IM4P`, `IM4M`) use the same inspection
and extraction workflows. Recognition is the DER SEQUENCE magic, not the
filename. `payload` is the stored octet string. `manifest.der` and
`restore-info.der` are the embedded IM4M and IM4R sequences. Keybags are
reported as a count and key types; nothing is decrypted, and an encrypted
payload is refused on open. Signatures and certificates are sized and not
checked. LZFSE (`bvx2`, `bvx1`, `bvxn`, `bvx-`) and `complzss` payloads stay compressed. IM4R property names
such as `BNCN` are listed and their values stay redacted. See
[Image4 containers](https://github.com/morluto/rea/blob/main/docs/guides/apple/image4-containers.md).

## MetaTrader compiled programs

MetaTrader compiled programs (`.ex4` magic `EX-`, `.ex5` magic `EX5`) use
`inspect_artifact` and `extract_artifact` (`mql-program`). Root metadata
reports `container`, `program_type`, `build`, the `copyright`, `link` and
`version` property slots, the opaque `body` range and the resource section;
unknown header values stay raw. `body.stored` and `resources/NNNN.stored` are
stored bytes: nothing is decrypted, decompressed or decompiled, and
`#property description` and other source facts are not readable. When asked to
recover MQL source, report these header facts and say the body is not decoded.
See
[MetaTrader compiled programs](https://github.com/morluto/rea/blob/main/docs/guides/artifacts/mql-programs.md).

## MCUboot images

MCUboot firmware images (`0x96f3b83d` at offset 0; legacy `0x96f3b83c` v1 is
refused) use `inspect_artifact` and `extract_artifact` (`mcuboot`). Root
metadata records `load_address`, `header_size`, `protected_tlv_size`,
`image_size`, decoded `flag_names` and `unknown_flags`, `version`,
`security_counter`, `dependencies`, bounded `tlv_records`, `unverified`
signature summaries, and plaintext SHA-256/384/512 digest verdicts over
`header + payload + protected_tlv` (governed by `integrity_policy`). Entries
are `payload.bin` and optional `protected-tlv.bin` / `tlv.bin`. Encrypted
images (`encrypted-aes128`/`256` or `ENC_*` TLVs) mark `payload.bin` encrypted
without exporting wrapped keys and refuse payload extraction; compressed flags
leave `payload.bin` stored. Extract an unencrypted `payload.bin` and open it as
`raw-binary` at the post-header slot address. See
[MCUboot images](https://github.com/morluto/rea/blob/main/docs/guides/firmware/mcuboot-images.md).

## Android A/B OTA payloads

Android A/B OTA `payload.bin` files (CrAU v2) use the same
inspection/extraction workflows. Prefer a retained summary for header,
partition table, dynamic groups and signature counts. Signatures are not
verified. Reconstruct REPLACE, ZERO and REPLACE_ZSTD images only; delta
operations stay inventoried with unavailable content. See
[Android OTA update payloads](https://github.com/morluto/rea/blob/main/docs/guides/firmware/android-ota-payload.md).

## Android Verified Boot vbmeta images

Standalone Android Verified Boot `vbmeta.img` files (`AVB0` at offset 0) use
the same inspection and extraction workflows. The root records the header,
rollback index, flags, release string, and each property, hashtree, hash,
kernel command-line, and chain-partition descriptor. Unknown tags are
retained. `public_key_sha256` is the auxiliary public key; a chain descriptor
reports the SHA-256 of its own key bytes. Extract `authentication_block`,
`public_key`, and `public_key_metadata` when those ranges are non-empty.
Signatures and digests are recorded and not verified. An `AVBf` footer is not
this image. See
[Android Verified Boot vbmeta images](https://github.com/morluto/rea/blob/main/docs/guides/firmware/android-vbmeta.md).

## Android sparse images

Android sparse images (`system.img`, `vendor.img`, `super.img` with magic
`0xED26FF3A`) expand to one `image.raw` child without `simg2img`. Header,
chunk counts and stored checksums are root facts; checksums are not verified
and DONT_CARE blocks are written as zeros. The expanded child is classified
again. See
[Android sparse images](https://github.com/morluto/rea/blob/main/docs/guides/firmware/android-sparse-image.md).

## UBI images

UBI images (`UBI#` at offset 0, from `ubinize` or a NAND dump) use the same
inspection/extraction workflows. Prefer a retained summary for eraseblock
layout, PEB counts and volume counts. Each volume is `volumes/<name>`,
reassembled from its LEBs by highest sqnum. A volume with a missing LEB
stays inventoried with unavailable content. UBIFS inside a volume is not
decoded. See
[UBI images](https://github.com/morluto/rea/blob/main/docs/guides/firmware/ubi-images.md).

## Nintendo Switch NSO and NRO executables

Nintendo Switch NSO modules (`NSO0`) and NRO executables (`NRO0` at `0x10`)
use the same inspection and extraction workflows, without running or
disassembling them. Root metadata holds the `module_id` build id and MOD0
offset for matching crash logs. Entries are the text, rodata and data
segments, plus NRO `ASET` icon, NACP and RomFS. Compressed NSO segments are
LZ4-decoded within `artifact_limits.expanded_bytes` and their SHA-256 compared
with the header (`hash_status`). Truncated or over-budget segments stay listed
with unavailable content. See
[Switch executables](https://github.com/morluto/rea/blob/main/docs/guides/firmware/switch-executables.md).
