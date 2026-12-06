#!/usr/bin/env python3
"""Organelle factory lane operations: launch shape, failed-unit reset,
direct-test verification, job status.

Verified against ~/workspace/organelle/factory (scheduler/src/main.rs,
scheduler/src/dispatch.rs, real job state.json + receipt files).

Launch shape (the box's compile capacity, not provider quota, is the
binding constraint): at most 3 jobs at a time, each --parallel 6, rolling.
Env: FACTORY_PROVIDERS=deepseek,nvidia
     FACTORY_NVIDIA_MODEL=nvidia/nemotron-3-ultra-550b-a55b (dense tier)
     FACTORY_NVIDIA_FAST_MODEL=nvidia/nemotron-3.5-bolt-e4b (fast tier)
     FACTORY_NVIDIA_MEDIUM_MODEL=poolside/laguna-xs-2.1 (medium tier)
     PATH includes $HOME/.cargo/bin
The NVIDIA adapter picks per unit by size (adaptive, 2026-11-19): dense
units -> 550b, small/repair units -> bolt-e4b, the rest -> laguna-xs.
All three returned clean non-reasoning content in live probes; a single
hard-wired model is the bug pattern, not the fix. MODE=pin is the escape
hatch (every unit gets FACTORY_NVIDIA_MODEL).
Timeout: --timeout 1200 (DEFAULT_UNIT_TIMEOUT_SECS is 1200).
Input hash: sha256 of the workorder.txt file.

Reset rule: failed units are NOT re-dispatched on re-run. Read the receipt
FILE first (receipts/units/<id>.receipt.json is authoritative; state.json
carries no failure detail), diagnose, reset the unit in state.json, verify
the reset by reading state.json back BEFORE relaunching.

Verify rule: a job is done only when `cargo test` run directly in the
assembly directory passes. Never trust state.json or receipt claims alone.

Usage:
  factory_lane.py launch-cmd --job NAME [--parallel N] [--timeout SECS] [--exec]
  factory_lane.py reset-unit --job NAME --unit uN
  factory_lane.py verify --job NAME [--timeout SECS]
  factory_lane.py status --job NAME
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

FACTORY = os.path.expanduser("~/workspace/organelle/factory")
JOBS = os.path.join(FACTORY, "jobs")
BINARY = os.path.join(FACTORY, "scheduler/target/debug/organelle-factory")
MAX_JOBS_RUNNING = 3
DEFAULT_PARALLEL = 6
DEFAULT_TIMEOUT = 1200

LAUNCH_ENV = {
    "FACTORY_PROVIDERS": "deepseek,nvidia",
    # Adaptive NVIDIA tiers (2026-11-19): the adapter picks per unit by
    # size — dense -> 550b (verified: w3run-port 30/30 first attempt,
    # zero repairs), small/repair -> bolt-e4b, medium -> laguna-xs-2.1.
    # All three returned clean non-reasoning content in live probes.
    # A single hard-wired model is the bug pattern; MODE=pin is the escape hatch.
    "FACTORY_NVIDIA_MODEL": "nvidia/nemotron-3-ultra-550b-a55b",
    "FACTORY_NVIDIA_FAST_MODEL": "nvidia/nemotron-3.5-bolt-e4b",
    "FACTORY_NVIDIA_MEDIUM_MODEL": "poolside/laguna-xs-2.1",
}

TEST_RESULT_RE = re.compile(
    r"test result: (ok|FAILED)\. (\d+) passed; (\d+) failed")


def fail(msg):
    print(f"factory_lane: ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def job_dir(name):
    d = os.path.join(JOBS, name)
    if not os.path.isdir(d):
        fail(f"no such job: {name} ({d})")
    return d


def load_state(d):
    p = os.path.join(d, "state.json")
    if not os.path.exists(p):
        fail(f"job has no state.json: {p}")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def input_hash(workorder_path):
    with open(workorder_path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def count_running_factory_jobs():
    # Count only processes whose executable IS the scheduler binary.
    # pgrep -f matches cmdline substrings, so launching shells that merely
    # mention the binary inflate the count (observed 2026-11-19: 4 counted,
    # 1 real scheduler running). /proc/<pid>/exe cannot be fooled that way.
    binary = os.path.realpath(BINARY)
    try:
        pids = [p for p in os.listdir("/proc") if p.isdigit()]
    except OSError:
        return 0
    n = 0
    for pid in pids:
        try:
            if os.path.realpath(os.readlink(f"/proc/{pid}/exe")) == binary:
                n += 1
        except (OSError, ValueError):
            continue
    return n


def build_launch_cmd(d, parallel, timeout):
    workorder = os.path.join(d, "workorder.txt")
    if not os.path.exists(workorder):
        fail(f"job has no workorder.txt: {workorder}")
    if not os.path.exists(BINARY):
        fail(f"factory binary missing, build it first: cd {FACTORY}/scheduler "
             f"&& cargo build")
    ihash = input_hash(workorder)
    env = dict(os.environ)
    env.update(LAUNCH_ENV)
    cargo_bin = os.path.expanduser("~/.cargo/bin")
    env["PATH"] = cargo_bin + os.pathsep + env.get("PATH", "")
    # --workdir namespaces worktrees by the job-dir leaf (p6v21 -> p6v21-uN).
    # Without it the scheduler falls back to "job" and every concurrent job
    # shares job-uN worktrees — launch 1 of p6v21 collided with 3hop and had
    # to be aborted (2026-11-19).
    cmd = [BINARY, "--work-order", workorder, "--parallel", str(parallel),
           "--input-hash", ihash, "--timeout", str(timeout),
           "--workdir", d]
    return cmd, env, ihash


def cmd_launch_cmd(args):
    d = job_dir(args.job)
    cmd, env, ihash = build_launch_cmd(d, args.parallel, args.timeout)
    env_str = " ".join(f"{k}={v}" for k, v in LAUNCH_ENV.items())
    print(f"input-hash: {ihash}")
    print(f"command: env {env_str} PATH=$HOME/.cargo/bin:$PATH "
          f"{' '.join(cmd)}")
    if not args.exec:
        print("dry run, nothing launched")
        return 0
    running = count_running_factory_jobs()
    if running >= MAX_JOBS_RUNNING:
        fail(f"{running} factory jobs already running (max {MAX_JOBS_RUNNING}); "
             f"wait for a lane to free up")
    print(f"launching (factory jobs running before launch: {running})")
    proc = subprocess.Popen(cmd, env=env, cwd=d,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True)
    for line in proc.stdout:
        print(line, end="")
    rc = proc.wait()
    print(f"factory exit code: {rc}")
    return rc


def cmd_reset_unit(args):
    d = job_dir(args.job)
    state_path = os.path.join(d, "state.json")
    state = load_state(d)
    units = state.get("units", [])
    unit = next((u for u in units if u.get("id") == args.unit), None)
    if unit is None:
        fail(f"unit {args.unit} not in {args.job} state.json")
    before = dict(unit)
    if unit.get("status") != "failed":
        fail(f"unit {args.unit} status is {unit.get('status')!r}, not failed; "
             f"only failed units get reset")
    receipt_path = unit.get("receipt_path") or os.path.join(
        d, "receipts", "units", f"{args.unit}.receipt.json")
    if not os.path.exists(receipt_path):
        print(f"WARNING: receipt file missing: {receipt_path}")
    else:
        with open(receipt_path, encoding="utf-8") as f:
            receipt = json.load(f)
        tail = receipt.get("test_tail") or []
        print(f"receipt: provider={receipt.get('provider')} "
              f"valence={receipt.get('valence')} "
              f"exit_code={receipt.get('exit_code')} "
              f"timed_out={receipt.get('timed_out')} "
              f"repair_attempts={receipt.get('repair_attempts')}")
        if tail:
            print("last receipt lines:")
            for line in tail[-5:]:
                print(f"  {line}")
    unit["status"] = "pending"
    for key in ("receipt", "note"):
        unit.pop(key, None)
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.write("\n")
    reloaded = load_state(d)
    check = next(u for u in reloaded["units"] if u.get("id") == args.unit)
    if check.get("status") != "pending":
        fail("reset did not land on re-read, state.json still shows "
             f"{check.get('status')!r}")
    print(f"reset verified: {args.unit} {before.get('status')} -> pending "
          f"(re-read from state.json)")
    print("relaunch with the same command and a recomputed input-hash")
    return 0


def run_cargo_test(assembly_dir, timeout):
    env = dict(os.environ)
    cargo_bin = os.path.expanduser("~/.cargo/bin")
    env["PATH"] = cargo_bin + os.pathsep + env.get("PATH", "")
    try:
        proc = subprocess.run(
            ["cargo", "test"], cwd=assembly_dir, env=env,
            capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        fail(f"cargo test timed out after {timeout}s in {assembly_dir}")
    return proc


def cmd_verify(args):
    d = job_dir(args.job)
    assembly = os.path.join(d, "assembly")
    if not os.path.isdir(assembly):
        fail(f"job has no assembly directory: {assembly}")
    proc = run_cargo_test(assembly, args.timeout)
    passed = failed = 0
    for line in (proc.stdout + proc.stderr).splitlines():
        m = TEST_RESULT_RE.search(line)
        if m:
            passed += int(m.group(2))
            failed += int(m.group(3))
    print(f"assembly cargo test: {passed} passed, {failed} failed "
          f"(exit {proc.returncode})")
    if failed:
        print("FAILED: failing tests in the assembly directory")
        print(proc.stdout[-3000:])
        return 1
    if passed == 0:
        print("FAILED: no tests ran in the assembly directory")
        return 1
    print("VERIFIED: direct cargo test green")
    return 0


def cmd_status(args):
    d = job_dir(args.job)
    state = load_state(d)
    units = state.get("units", [])
    by_status = {}
    for u in units:
        by_status.setdefault(u.get("status", "?"), []).append(u.get("id"))
    print(f"job: {args.job} ({len(units)} units)")
    for status, ids in sorted(by_status.items()):
        print(f"  {status}: {len(ids)} ({', '.join(ids)})")
    failed = by_status.get("failed", [])
    for uid in failed:
        receipt = os.path.join(d, "receipts", "units", f"{uid}.receipt.json")
        print(f"  failed {uid} receipt: {receipt} "
              f"({'exists' if os.path.exists(receipt) else 'MISSING'})")
    results = os.path.join(d, "test_results.json")
    if os.path.exists(results):
        with open(results, encoding="utf-8") as f:
            r = json.load(f)
        print(f"  test_results.json: passed={r.get('passed')} "
              f"failed={r.get('failed')}")
    else:
        print("  test_results.json: absent (assembly not composed or not tested)")
    return 0


def main():
    global FACTORY, JOBS, BINARY
    p = argparse.ArgumentParser(prog="factory_lane")
    p.add_argument("--factory", default=FACTORY,
                   help="factory root (default: ~/workspace/organelle/factory)")
    sub = p.add_subparsers(dest="cmd", required=True)

    pl = sub.add_parser("launch-cmd")
    pl.add_argument("--job", required=True)
    pl.add_argument("--parallel", type=int, default=DEFAULT_PARALLEL)
    pl.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    pl.add_argument("--exec", action="store_true")
    pl.set_defaults(fn=cmd_launch_cmd)

    pr = sub.add_parser("reset-unit")
    pr.add_argument("--job", required=True)
    pr.add_argument("--unit", required=True)
    pr.set_defaults(fn=cmd_reset_unit)

    pv = sub.add_parser("verify")
    pv.add_argument("--job", required=True)
    pv.add_argument("--timeout", type=int, default=600)
    pv.set_defaults(fn=cmd_verify)

    ps = sub.add_parser("status")
    ps.add_argument("--job", required=True)
    ps.set_defaults(fn=cmd_status)

    args = p.parse_args()
    FACTORY = os.path.expanduser(args.factory)
    JOBS = os.path.join(FACTORY, "jobs")
    BINARY = os.path.join(FACTORY, "scheduler/target/debug/organelle-factory")
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
