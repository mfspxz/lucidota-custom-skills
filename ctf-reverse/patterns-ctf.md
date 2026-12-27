# CTF Reverse — Competition-Specific Patterns

Recognition and attack for 23 competition patterns, grouped by how they fall. Every pattern's full section — code, worked constants, solver scripts — is in one of the three detail files listed at the end; open it when a pattern matches.

Recurring wins, in order to check them:

- **Extract, don't defeat.** Expected pixels, embedded ZIPs, S-box tables, round keys, and license bytes are often already in `.rodata`/data — pull them out instead of satisfying the checker.
- **Uninitialized VM memory stays zero.** In both VM cases below this turned memory-dependent operations into constants and collapsed the constraint/hash.
- **Decomposition oracles.** If one output byte/hash depends on one input byte/prefix, recover position by position (256 or charset tries each) — no key needed.
- **Script the repetitive.** Hundreds of generated functions, layers, or threads are one pattern repeated; extract with Ghidra/GDB/JIT, never reverse each by hand.
- **Emulate sequentially what runs in parallel.** GPU/thread parallelism loses writes; a sequential Python trace recovers the full output.

## Extract It From the Binary

### Hidden Emulator Opcodes + LD_PRELOAD Key Extraction (0xFun 2026)
CHIP-8: non-standard opcode `FxFF` triggers hidden `superChipRendrer()` → AES-256-CBC, key derived from binary constants. Check every dispatch branch for non-standard opcodes; hidden ones may call crypto (OpenSSL). Capture the key at runtime with an `LD_PRELOAD` hook on `EVP_DecryptInit_ex` that logs key/IV then calls the original via `dlsym(RTLD_NEXT, ...)`.

### Spectre-RSB SPN Cipher — Static Parameter Extraction (0xFun 2026)
Cache side-channel S-boxes, but all parameters are in the data section: 8 S-boxes × 8 output bits × 256 entries (`0x340` = bit 1, `0x100` = bit 0), 64-byte permutation, 8 round keys. Don't run it on special hardware — extract statically. Side-channel implementations embed lookup tables in memory.

### Windows PE XOR Bitmap Extraction + OCR (srdnlenCTF 2026)
Artistic Warmup: binary renders input text and compares the bitmap to expected pixels XOR'd with a constant (e.g. `0xAA`) in `.rdata`. The expected blob *is* the flag rendered as an image: find the large block referenced near the comparison, XOR, reshape as BGRA (worked case 50×450×4), save one channel, OCR with a flag-charset whitelist (`tessedit_char_whitelist=...{}_`). No need to understand the renderer.

### Embedded ZIP + XOR License Decryption (MetaCTF 2026)
License To Rev: not stripped; `strings`/`readelf -s` show `EMBEDDED_ZIP` and `ENCRYPTED_MESSAGE` in `.rodata`. Extract the ZIP (find `PK\x03\x04`; worked case 384 bytes at `0x2220`, message 35 bytes at `0x21e0`), unzip `license.txt`, XOR message with license bytes. Skip execution and the expiry check (`sscanf("%d-%d-%d")` on `EXPIRY_DATE=`, `memcmp` against decompressed ZIP) entirely. Named `EMBEDDED_*`/`ENCRYPTED_*` symbols = extract offline.

### Stack String Deobfuscation from .rodata XOR Blob (Nullcon 2026)
stack_strings_1/2: binary mmaps a `.rodata` blob, XOR-deobfuscates it, validates input against it. Signals: mmap + XOR loop; running state (`eax`/`ebx`/`r9`) with `0x9E3779B9`, `0x85EBCA6B`, `0xA97288ED`; `rol32()` with shift `i & 7`. Extract blob with pyelftools, recover embedded length/magic by XOR with disassembly keys, reimplement the loop: two hash-like values from state, XOR together and with expected byte → input byte, update state. Variant 2 adds a position permutation (`byte i → pos[i]`) and previous-char dependency (`need = (expected - rol8(prev_char, 1)) & 0xFF`); track state = current char each iteration.

### Shellcode in Data Section via mmap RWX (VuwCTF 2025)
Missing Function: binary relocates data to RWX memory (`mmap` with `PROT_READ|PROT_WRITE|PROT_EXEC`) and jumps to it. Detection is the `PROT_EXEC` mmap. Extract the data section, undo XOR (try a 3-byte rotating key), disassemble.

### Recursive execve Subtraction (VuwCTF 2025)
String Inspector: binary recursively `execve`s itself, subtracting constants each time. Find the base case and work backward; usually a relation like `N * M + remainder`.

### Image XOR Mask Recovery via Smoothness (VuwCTF 2025)
Trianglification: image split into triangle regions, each XOR'd with `key = (mask * x - y) & 0xFF`, mask unknown 0–255. Brute-force all 256 masks per region, score decrypted pixels by neighbor differences — natural images are smooth, so minimum total absolute difference wins. 256 × N regions is trivial.

## VMs, Loaders, and Systems

### Two-Stage Loader: RC4 Gate + VM Constraints (srdnlenCTF 2026)
Cornflake v3.5: stage 1 is an RC4 username gate — key from strings, ciphertext stored hex; decrypt offline. Stage 2: downloaded from C2 (e.g. `/updates/check.php`), custom VM (15–20 opcodes) validating the password. Reverse the interpreter, extract linear equality constraints over flag characters, solve with Z3 or manually. Uninitialized VM memory (all zeros) makes memory-dependent ops constants.

### GBA ROM VM Hash Inversion via Meet-in-the-Middle (srdnlenCTF 2026)
Dante's Trial: GBA ROM custom VM; FNV-1a-variant hash (`P = 0x100000001b3`, golden-ratio `CUP = 0x9e3779b185ebca87`, `fmix64` finalizer) with zero uninitialized memory. If the output side is invertible (undo `fmix64` and final multiply), meet-in-the-middle: enumerate first half forward from seed, last half backward from inverted target, match states. Worked case: 6 printable chars, `95^6 ≈ 7.4×10^11` → `2×95^3 ≈ 1.7×10^6`.

### Multi-Threaded VM with Channel Synchronization (DiceCTF 2026)
locked-in: stack VM, 16 threads, futex channels, 30-char flag; pipeline input → XOR scramble → transform → base-4 state machine → check. Identify each thread's role (input/transform/validate/output) by tracing channel reads/writes in GDB; extract scramble values/lookup tables via breakpoints on opcodes. Traps: validity returns 0 for valid (inverted); constants can come from unexpected sources — `unlock_pi` on an unowned mutex returns `EPERM=1` and changes all computation. Solve the state machine by BFS over positions (known `dice{...}` affixes fixed), tracing back from the target state.

### Multi-Layer Self-Decrypting Binary (DiceCTF 2026)
another-onion: N layers (worked case 256), each reads 2 key bytes, derives a keystream with SHA-256 NI, XOR-decrypts the next layer, jumps to it, under a time limit. Oracle: correct key → next layer contains exactly 2 `call read@plt`; wrong key → garbage. Brute-force 65536 candidates/layer with JIT execution — map the binary at its original VAs into the solver (compile solver at `-Wl,-Ttext-segment=0x10000000`), patch `read@plt` to inject candidates, patch the tail jump/call to `ret`, fork per candidate for COW isolation. Speeds: Python subprocess ~2/s, ptrace ~119/s, JIT+fork ~1000/s, JIT + shared BSS in `/dev/shm` (`MAP_SHARED` parent, `MAP_PRIVATE` children) + 32 workers ~3500/s (~17 min for 256 layers). Gotchas: layer transition may be `call` (0xe8) not `jmp` (0xe9); BSS may extend past ELF MemSiz via brk — map extra; SHA-NI works even if absent from `/proc/cpuinfo`.

### GLSL Shader VM with Self-Modifying Code (ApoorvCTF 2026)
Draw Me: WebGL2 fragment shader is a Turing-complete VM on a 256×256 RGBA texture: row 0 registers (pixel 0 = IP, 1–32 GPRs), rows 1–127 program (RGBA = opcode, arg1–3), rows 128–255 VRAM. Opcodes NOP 0, SET 1, ADD 2, SUB 3, XOR 4, JMP 5, JNZ 6, VRAM-write 7, STORE 8, LOAD 9; 16 steps/frame. Phase 1 STORE-patches program memory (self-modifying) that phase 2 drawing executes. GPU parallelism keeps only one write per pixel per frame, losing 75%+ of VRAM writes and conflicting STOREs — "nothing renders" is the tell. Emulate sequentially in Python; the program PNG *is* the bytecode.

### Kernel Module Maze Solving (DiceCTF 2026)
Explorer: Rust kernel module, 3D maze via `/dev/challenge` ioctls. Probe dynamically (inject test binaries into initramfs) rather than statically reversing a stripped module. Worked ioctls: `0x80046481-83` dimensions (8–16/axis), `0x80046485` status (0 playing, 1 WIN, 2 decoy), `0x80046486` wall bitfield (6 directions), `0x80406487` flag (64 bytes, status=1 only), `0x40046488` move (0–5), `0x6489` reset. DFS with visited + persistent bad (decoy) sets; on decoy, reset, clear visited, re-run keeping bad marks. Deploy minimal: raw syscalls, no libc (`gcc -nostdlib -static -Os`), base64 chunks over netcat.

### Sprague-Grundy Game Theory Binary (DiceCTF 2026)
Bedtime: stripped Rust binary, N rounds of bounded Nim (remove 1..k from a pile). Grundy per pile = `pile % (k+1)`; XOR non-zero = N-position (computer wins, returns 0), zero = P-position (computer uses PRNG, may move invalidly, returns 1); sum of returns must hit a target. Dump game data from GDB, classify P vs N, then simulate the full feedback loop: PRNG state word `state[2]` is updated only by user moves (XOR of pile_idx, amount, new value), never by PRNG moves. Use GDB hardware watchpoints to learn which state user vs computer moves touch. Encode moves as 4-digit decimal pairs, reversed order.

## Solve It as Math

### Byte-at-a-Time Block Cipher Attack (UTCTF 2024)
PES-128: first output byte depends only on first input byte (no diffusion). Detection: change one input byte, only the corresponding output byte changes. For each position try all 256 values and match the target ciphertext byte — full plaintext, no key.

### Prefix Hash Brute-Force (Nullcon 2026)
Hashinator: binary hashes every input prefix independently, one digest per prefix; N digests ⇒ N−1 flag chars. Detection: multiple hash lines; changing the last char changes only the last hash; output line count tracks input length. Recover one char at a time: `N × |charset|` executions. Hash equivalent of byte-at-a-time above.

### Mathematical Convergence Bitmap (EHAX 2026)
Compute It: binary classifies complex-plane coordinates by Newton's-method convergence (e.g. z³−1=0, exactly 12 steps to z=1); pass/fail on a grid spells the flag in ASCII art. Signals: coordinate-pair input file; point count factors into grid dimensions (2600 = 130×20); 5-pixel-high font is common. The binary is a classifier, not a checker — reverse the math, classify all points, render the bitmap.

### CVP/LLL Lattice for Constrained Integer Validation (HTB ShadowLabyrinth)
Input grouped (e.g. 4 chars), multiplied by coefficient matrices, checked against 64-bit constants; solutions must be printable ASCII (32–126), so plain algebra fails and brute force (256⁴/group) is too big. This is a lattice problem: LLL reduction + CVP (Babai) in SageMath, lattice `[coeff | I*scale]` with target offset by the range midpoint. Two-phase form: phase 1 recovers chars that become an AES key (XOR last 16 bytes + AES-256-CBC + zlib) decrypting `file.bin`; phase 2 is a custom VM validating the rest via a linear system mod 2³². For LLL/CVP fundamentals see ctf-crypto advanced-math.md.

### Decision Tree Function Obfuscation (HTB WonderSMS)
~200+ auto-generated functions (`f315732804`-style names), each computing a polynomial over specific input positions, comparing to a constant, branching left/right to another tree function or a common leaf. Script mass extraction (Ghidra headless: walk functions, collect CMP immediates) instead of reversing each. Then constraint propagation: known output format (e.g. `http://HTB{...}`) fixes positions, cascades through arithmetic, root equation pins the rest; recognizable English disambiguates.

### GF(2^8) Gaussian Elimination for Flag Recovery (ApoorvCTF 2026)
Forge: matrix + augmentation in `.rodata` (N² bytes, N = flag length; worked case 56), XOR-based row ops, constants `0x1b`/`0x11b`. Arithmetic is GF(2^8) with the AES polynomial x⁸+x⁴+x³+x+1: addition is XOR, multiplication is polynomial reduction (`a ^= 0x1b` on carry), inverse by brute force over 256 elements. Gaussian-eliminate; the solution vector is the flag — even if the binary then AES-GCM-encrypts it, take the pre-encryption vector.

### Z3 for Single-Line Python Boolean Circuit (BearCatCTF 2026)
Captain Morgan: single-line Python (2000+ semicolons), walrus chains decomposing input as a big-endian integer, bitwise ops forming a boolean circuit; XOR obfuscated as `(x | i) & ~(x & i)`. Split on semicolons, translate each assignment to Z3 (`BitVec` of flag_bits, walrus chains as `LShR`), assert final variable == 0; solves in under a second, `val.to_bytes(n, 'big')` is the flag. Look for `__builtins__`/`ord()`/`chr()` marking the input→integer conversion.

### Sliding Window Popcount Differential Propagation (BearCatCTF 2026)
Treasure Hunt 4: expected popcount for each position of a 16-bit sliding window over input bits (array of small ints 0–16, length ≈ input_bits − 15; worked case 337 values, 352 bits). Sliding by 1 gives a recurrence: `bit[i+16] = bit[i] + (data[i+1] - data[i])`. Only the first 16 bits are free, constrained by `popcount = expected[0]` (~4000–8000 candidates); each candidate deterministically generates the whole sequence — reject when a generated bit ∉ {0,1}, check flag prefix. Under a second.

## Detail Files

- `~/workspace/custom-skills/ctf-reverse/patterns-ctf-extraction.md` — detail file 1: full sections and code for hidden opcodes/LD_PRELOAD hook, Spectre SPN extraction, PE bitmap OCR, embedded ZIP, stack-string deobfuscation, shellcode mmap, recursive execve, image XOR smoothness. Open with `muse.read` when one of those patterns matches and you need the code.
- `~/workspace/custom-skills/ctf-reverse/patterns-ctf-vm-and-systems.md` — detail file 2: full sections and code for two-stage RC4+VM loader, GBA meet-in-the-middle, multi-threaded VM BFS, multi-layer JIT brute-force, GLSL shader emulation, kernel maze DFS, Sprague-Grundy PRNG. Open with `muse.read` when one of those patterns matches and you need the code.
- `~/workspace/custom-skills/ctf-reverse/patterns-ctf-math-solvers.md` — detail file 3: full sections and code for byte-at-a-time cipher, prefix hash, convergence bitmap, CVP/LLL lattice, decision-tree extraction, GF(2^8) elimination, Z3 circuit, popcount recurrence. Open with `muse.read` when one of those patterns matches and you need the code.
