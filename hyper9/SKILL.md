---
name: hyper9
description: Working knowledge of h9 ("Hyper9", progrium/hyper9) — the Zig namespace kernel that runs unmodified 9front (Plan 9) and Linux ELF executables as host commands on macOS, Linux, and Windows, with no VM image and no boot, sandboxed by a Plan 9 namespace. Use when the user mentions Hyper9, h9, 9front, Plan 9, running Linux binaries without a Linux kernel, hcpu, plan files, 9P mounts, or wants to sandbox a command in its own tiny machine with bind/mount semantics.
---

# Hyper9 (h9)

## What it is

`h9`, from [progrium/hyper9](https://github.com/progrium/hyper9) (Jeff Lindsay), is a Zig library plus a thin CLI. You type `h9 ls` and 9front's real `ls` binary runs in a few milliseconds — no boot, no disk image, no VM to download. Each invocation is one small, complete Plan 9 machine: its own namespace, processes, console, `/srv`, and environment, alive only as long as the program.

How it works, in one line: each guest process runs native machine code on its own vCPU from the host hypervisor, and every syscall exits to the Plan 9 kernel from drawterm running *inside* the h9 process. That kernel is also the sandbox — a program reaches only the host files and network the namespace binds. Linux ELF binaries are served by the same kernel through a translated syscall table, so 9front and Alpine binaries share one machine, one mount table, one sandbox.

Mental model stack: hardware virt (like a microVM) + user-space syscall serving (like gVisor) + Plan 9 per-process namespaces (unlike anything Linux does). Each run compiles its flags into a **plan**: namespace + policy + limits. Plans are text, `--print` emits one, `--plan FILE` runs one, and flags alone are shorthand for the same thing.

**Status (as of late 2026):** active development, no release yet, sandbox unaudited — the README says don't trust it with malicious code. MIT licensed. Requires Zig 0.17 to build.

## Engines

| Engine | Host | Notes |
| --- | --- | --- |
| `hvf` | macOS | Hypervisor.framework |
| `kvm` | Linux | the real thing |
| `whp` | Windows x86_64 | planned/draft — do not assume it works |
| `sud` | Linux x86_64 w/o KVM | explicit only; **not a security boundary** |
| `hcpu` | anywhere | h9's own CPU emulator; slow but identical semantics |

`--engine auto` (default) picks the host hypervisor and otherwise falls back to hcpu with a warning; it never picks `sud`. On most Windows hosts and CI runners today, auto lands on hcpu. Cross-arch binaries (amd64 on arm64 etc.) run on hcpu.

## Build

```sh
git clone https://github.com/progrium/hyper9 && cd hyper9
. scripts/env.sh       # dev env, zig-out/bin on PATH
./scripts/fetch.sh     # pinned 9front release + vendored sources
zig build              # builds and signs zig-out/bin/h9
h9 --check             # which engines work here, and why not
```

Fallbacks and optional extras:

```sh
zig build mkroot       # extract the full 9front tree with QEMU (~250 MB, needs qemu)
h9 --builtin ...       # built-in root: ~44 commands in one multi-call binary
```

## CLI in 20 lines

No subcommands. Long flags only (`-h` alone is `--help`). Parsing stops at the first non-flag, so `h9 ls -l` passes `-l` to ls; `--` ends h9's flags.

```sh
h9 ls                                     # 9front ls, guest namespace
h9 rc                                     # interactive rc shell; cwd is /mnt/term/cwd
h9 --rc 'ls /bin | wc -l'                 # one line in the machine
git log --format=%an | h9 sort | h9 uniq -c | h9 sort -nr | sed 5q   # host pipeline
alias 9=h9                                # then: 9 wc -l *.c
h9 man 1 bind                             # man pages inside
```

Program resolution: `./x` = host path relative to host cwd (Linux ELF runs straight); `/bin/x` = guest path; bare `x` = `$path` lookup (`. /bin`).

## Flags that matter

| Flag | Use |
| --- | --- |
| `--dir PATH[:DST[:OPTS]]` | Bind a host dir/file (`rw` to write; `contained` resolves symlinks) |
| `--url tcp://H:P` / `wss://H/p` | Mount a 9P server as root (tcp, unix, ws, wss, plain http probing) |
| `--archive FILE[:DST]` | Unpack tar/tgz/`.h9a` into an overlay before run |
| `--builtin` · `--tmp DST` | Built-in root · empty in-memory tree |
| `--bind SRC:DST[:OPTS]` | Bind guest path or device (`a`/`b` stack, `c` create, `r`) |
| `--writable P` · `--readable P` · `--read-deny P` | Policy shortcuts; deny hides paths inside a bound tree |
| `--write none\|scope\|ephemeral\|overlay` | overlay is default: writes vanish at exit |
| `--net disable\|outbound\|enable` · `--net-allow 'tcp!host!443'` | Network policy enforced in h9's kernel |
| `--profile tight` | Locked-down defaults (memory, timeout, no net by default) |
| `--sandbox DIR` | Tight profile with only DIR writable as cwd |
| `--memory 1g` · `--pids 64` · `--cpus 2` · `--timeout 10m` | Limits |
| `--children` | Binds `#μ`; guest's h9 can start child machines bounded by parent |
| `--serve unix!/tmp/h9.sock` | Export this machine's namespace over 9P (token/origin flags for ws) |
| `--print` · `--plan FILE\|-` | Emit the compiled plan · run a plan file |
| `--trace FILE` | Log namespace and refused operations |
| `--host-fs` | Expose all of host `#U` (only when you mean it) |

Exit codes follow `docker run`: 125 setup/attach failure, 126 not executable, 127 not found, 2 usage/plan error.

## Plans (the reviewable unit)

```text
# namespace
dir ro ./src /src
tmp /tmp
# policy
net outbound
netallow *.example.com:443
write overlay
deny read .env
# limits and run
memory 512M
pids 256
timeout 5m
env HOME=/root
cwd /src
run /bin/rc -c 'mk test'
```

```sh
h9 --profile=tight --timeout 10m --print mk test > ci.plan   # author a plan
h9 --plan ci.plan                                            # run it
h9 --plan ci.plan --memory 256m                              # flags may only narrow
h9 --plan <(h9 --rc 'ls /bin | wc -l' --print)               # print→plan round trip
```

Flags after `--plan` can only narrow; widening is exit 2 naming the plan line. A program after the plan replaces its `run` line.

## Recipes worth memorizing

```sh
h9 --write=ephemeral --net=disable --timeout 5m --rc 'mk test'   # untrusted build, memory-only
h9 --sandbox ./work --rc 'touch f && ls'                          # only ./work writable, no net
h9 --net-allow 'tcp!api.example.com!443' ./client                 # egress to one host
h9 --read-deny .env --read-deny secrets ./tool                    # hide secrets from a tool
h9 --trace=t.txt ./tool && grep 'permission denied' t.txt         # see what got refused
h9 ./hello                                                       # static Linux ELF, no root
h9 --dir ./alpine:#L sh                                          # Alpine minirootfs as Linux root
h9 --dir alpine:#L:rw apk add jq                                 # install into the tree (overlay)
h9 --gfx rio                                                     # Plan 9 window system
h9 --serve unix!/tmp/h9.sock --rc 'sleep 60'                     # export namespace
h9 --children --memory 1g --rc 'h9 --memory 256m --rc ''ls'''    # nested machines
```

## Plan 9 in two paragraphs

Everything is a file server. Devices hang off `#` names: `#c` console, `#e` env, `#d` fd, `#p` proc, `#s` srv, `#I` net, `#U` host fs, `#L` contained host dir, `#O` overlay, `#H` h9's own commands, `#μ` child machines, `#ℏ` WebSockets. Each process owns its namespace and rearranges it with `bind`/`mount` without privileges — that is the whole sandbox story: unbound means nonexistent. The shell is rc (not sh); "signals" are notes posted to `/proc/PID/note`; services are posted to `/srv` and mounted as 9P (also over WebSocket). Graphics: rio, acme, plumber.

Linux interop: a Linux root (e.g. Alpine via `--dir alpine:#L`) is the Linux tree, with the 9front tree at `/9`. Syscalls are a table, not a kernel — unimplemented calls return `ENOSYS`, job-control stops are missing, and Wine works only on x86_64 Linux hosts with KVM or `--engine sud` (and only console apps are tested).

## Gotchas

- One invocation = one machine. Nothing survives except writes to explicitly writable host paths; `/tmp`, env, and namespace changes die at exit.
- `--write=overlay` (default) keeps root writes in memory counted against `--memory`; running out is "file system full". A file opened for writing is copied whole.
- Hardlinks under writable paths can modify host files outside them (documented caveat); there is no `res.disk` cap on writable paths.
- `sud` shares h9's process and is not a sandbox — never use it for untrusted code, and auto never picks it.
- Cross-arch runs go through hcpu: correct, much slower; fine for tools, painful for compilers.
- Windows: WHP is a draft; expect hcpu today. Wine-in-h9 requires an x86_64 Linux host, not Windows.
- 125/126/127 exit codes mirror docker; don't misinterpret 127 as "command not found in host PATH" — it's a failed guest lookup.
- The built-in root has ~44 commands; compilers, mk, rio, acme, fonts, man need `zig build mkroot`.

## Where to go deeper

Read the repo in this order: `MANUAL.md` (user manual, with a Plan 9 primer), `docs/recipes.md` (every recipe as a plan), `docs/comparison.md` (vs Docker, gVisor, Firecracker, 9vx, plan9port, WASI), `SPEC.md` and `spec/` (as built), `design/` + `design/STATUS.md` (proposals and status), `docs/security-audit.md` (threat model, known gaps, what an audit should attack). When answering from memory, this skill describes the tree around 2026-11-30; spec and STATUS.md win over this file when they disagree.
