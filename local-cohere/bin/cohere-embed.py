#!/usr/bin/env python3
"""cohere-embed.py — Cohere embeddings via the keyman-stored trial key.
Never prints the key. One API call per invocation; pass many texts.

Usage:
  cohere-embed.py --texts-json '["a","b"]' [--model embed-english-v3.0] [--out FILE]
Prints JSON: {"embeddings": [[...], ...], "model": ...} or writes to FILE.
"""
import json
import subprocess
import sys
import urllib.request
import urllib.error

API = "https://api.cohere.com/v2/embed"


def api_key():
    out = subprocess.run(
        ["/home/hatch/workspace/bin/keyman.py", "get", "COHERE_KEY"],
        capture_output=True, text=True, check=True,
    )
    return out.stdout.strip()


def main():
    texts, model, out = None, "embed-english-v3.0", None
    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == "--texts-json" and i + 1 < len(sys.argv):
            texts = json.loads(sys.argv[i + 1]); i += 2
        elif sys.argv[i] == "--model" and i + 1 < len(sys.argv):
            model = sys.argv[i + 1]; i += 2
        elif sys.argv[i] == "--out" and i + 1 < len(sys.argv):
            out = sys.argv[i + 1]; i += 2
        else:
            i += 1
    if not texts:
        sys.exit("usage: cohere-embed.py --texts-json '[...]' [--model ID] [--out FILE]")
    body = {"model": model, "texts": texts, "input_type": "search_document",
            "embedding_types": ["float"]}
    req = urllib.request.Request(
        API, data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {api_key()}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        sys.exit(f"cohere embed HTTP {e.code}: {e.read()[:300]}")
    result = {"model": model, "embeddings": data["embeddings"]["float"]}
    blob = json.dumps(result)
    if out:
        open(out, "w").write(blob)
    else:
        print(blob)


if __name__ == "__main__":
    main()
