#!/usr/bin/env python3
"""Download a reference file and log it in reference/sources.md.

Usage: python3 fetch_ref.py <url> <dest_path> [--sources reference/sources.md]
Adds a row to the "## Downloaded Files" table (created if missing), replacing any
existing row for the same local path. Empty (0-byte) downloads fail.
Standard library only.
"""
import argparse
import datetime
import hashlib
import pathlib
import sys
import urllib.request

HEADER = "## Downloaded Files"
TABLE = "| Local path | Source URL | Downloaded | Bytes | SHA-256 |\n|---|---|---|---|---|\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("dest")
    ap.add_argument("--sources", default="reference/sources.md")
    a = ap.parse_args()

    req = urllib.request.Request(a.url, headers={"User-Agent": "Mozilla/5.0 (fetch_ref.py)"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
            ctype = r.headers.get("Content-Type", "")
    except Exception as e:  # network, 403, 404 ...
        print(f"FAIL download {a.url}: {e}", file=sys.stderr)
        return 1
    if "text/html" in ctype and not a.dest.lower().endswith((".html", ".htm")):
        print(f"FAIL {a.url} returned HTML ({ctype}), not a file. Probably a landing/login page.", file=sys.stderr)
        return 1
    if len(data) == 0:
        print(f"FAIL {a.url} returned 0 bytes; nothing saved.", file=sys.stderr)
        return 1

    dest = pathlib.Path(a.dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    today = datetime.date.today().isoformat()
    row = f"| {dest.as_posix()} | {a.url} | {today} | {len(data)} | {sha} |\n"

    src = pathlib.Path(a.sources)
    text = src.read_text() if src.exists() else "# Sources & Verified Dimensions\n"
    if HEADER not in text:
        text = text.rstrip("\n") + f"\n\n{HEADER}\n{TABLE}"
    lines = text.splitlines(keepends=True)
    i = next(n for n, l in enumerate(lines) if l.startswith(HEADER)) + 1
    while i < len(lines) and not lines[i].startswith("|"):
        i += 1
    while i < len(lines) and lines[i].startswith("|"):
        if lines[i].split("|")[1].strip() == dest.as_posix():
            del lines[i]  # re-download replaces the old row
            continue
        i += 1
    if i > 0 and not lines[i - 1].endswith("\n"):
        lines[i - 1] += "\n"
    lines.insert(i, row)
    text = "".join(lines)
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(text)
    print(f"OK {dest} ({len(data)} bytes, sha256 {sha[:12]}…) logged in {src}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
