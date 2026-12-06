

# trufflepig

## Purpose
Local search engine for coding agents working in large repositories. Returns one
ranked, token-budgeted page of hits with stable handles instead of grep output
flooding the context window. Use it for all code search inside lanes — never
`grep -r` / `rg` a repo when trufflepig is available.

## Tooling
Binary: `~/workspace/bin/trufflepig` (v0.1.0, pre-alpha, Linux-only).
License: GPLv3 — run it as a subprocess only, never link it into our code.

```sh
# Index once per repo (cached on disk; re-run after big changes)
trufflepig --root <repo> --no-daemon index

# Text search
trufflepig --root <repo> --no-daemon search 'fuse-ld'

# Symbol search (Rust, TypeScript/JavaScript, C#, PHP, Luau, DreamMaker)
trufflepig --root <repo> --no-daemon search 'sym:TokenBucket'

# Follow up with stable handles (survive restarts, never drift)
trufflepig --root <repo> --no-daemon show <handle>
```

## Rules
- Every response fits a token budget (600 `o200k_base` tokens default, ranked
  file-first, one representative hit per file). Truncation and partial coverage
  are reported, never silent.
- `show <handle>` returns source verified against the bytes on disk — trust it
  over re-searching.
- Git history without a checkout: `hist`, `since`, `diff`, `blame` over local
  git objects.
- Lane containment: always pass `--root` scoped to the lane's worktree. Never
  point it outside the lane's assigned repo.
- If it returns no hits, fall back to `rg` and note why in the lane receipt.
## Available connectors

Use `muse.connector_search` to find the current connector docs before following
recovered instructions.
