

# ai-router

## Purpose
Make authenticated calls to `https://ai-router.cutecity.workers.dev` using the
user-connected `custom.ai-router` credential (bearer header).

## Tooling
`bin/router-call.py` — `router-call.py <METHOD> <PATH> [--data @file] [--header K:V] [--full]`.
Prints the response status and body (truncated at 4000 chars unless `--full`).
Auth via authd surrogate; never handles the raw key.
## Available connectors

Use `muse.connector_search` to find the current connector docs before following
recovered instructions.
