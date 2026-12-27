#!/usr/bin/env python3
"""Check README.md and BOM.md before publishing. Stdlib only.

Usage: python3 check_docs.py [--readme README.md] [--bom BOM.md] [--online]
- README: every local link/image target exists; Print Settings rows say tested/suggested.
- BOM: every purchasable row has a URL or "Search:" term, a valid tag, a YYYY-MM-DD
  "Checked" date when it has a URL, a URL when tagged VERIFIED, and a date next to any price.
- --online: fetch each URL and report HTTP status (shops often block bots: a 403
  means "check by hand", not "broken").
Exit 1 on any FAIL.
"""
import argparse
import os
import re
import sys
import urllib.request

TAGS = {"VERIFIED", "MEASURED", "ESTIMATED", "ASSUMED", "UNKNOWN"}
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
fails = 0


def report(level, msg):
    global fails
    fails += level == "FAIL"
    print(f"{level:4} {msg}")


def tables(text):
    hdr = None
    for n, line in enumerate(text.splitlines(), 1):
        if not line.lstrip().startswith("|"):
            hdr = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if hdr is None:
            hdr = [c.lower() for c in cells]
            continue
        if set(line.strip()) <= set("|-: "):
            continue
        yield n, dict(zip(hdr, cells))


def check_readme(path):
    text = open(path, encoding="utf-8").read()
    base = os.path.dirname(os.path.abspath(path))
    for target in re.findall(r"!?\[[^\]]*\]\(([^)\s]+)", text):
        if re.match(r"(https?:|mailto:|#)", target):
            continue
        if not os.path.exists(os.path.join(base, target.split("#")[0])):
            report("FAIL", f"{path}: link target missing: {target}")
    sect = re.search(r"^#+\s*Print Settings.*?(?=^#+\s|\Z)", text, re.S | re.M | re.I)
    if sect:
        for n, row in tables(sect.group(0)):
            status = row.get("status", "").lower()
            if status not in ("tested", "suggested"):
                report("FAIL", f"{path}: print-settings row '{next(iter(row.values()))}' needs Status tested|suggested")
    else:
        report("WARN", f"{path}: no 'Print Settings' section")


def check_bom(path, online):
    text = open(path, encoding="utf-8").read()
    urls = []
    for n, row in tables(text):
        src_key = next((k for k in row if k.startswith("source")), None)
        if src_key is None:
            continue  # e.g. printed-parts table
        code = row.get("code", f"line {n}")
        src = row[src_key]
        url = re.search(r"https?://[^\s)>\]]+", src)
        term = re.search(r"search:\s*(\S.*)", src, re.I)
        if not url and not term:
            report("FAIL", f"{path}:{n} {code}: no verified URL or non-empty 'Search:' term")
        tag = row.get("tag", "").upper()
        if tag not in TAGS:
            report("FAIL", f"{path}:{n} {code}: tag '{row.get('tag', '')}' not one of {sorted(TAGS)}")
        if url:
            urls.append((n, code, url.group(0)))
            if not DATE.search(row.get("checked", "")):
                report("FAIL", f"{path}:{n} {code}: URL without a YYYY-MM-DD 'Checked' date")
        elif tag == "VERIFIED":
            report("FAIL", f"{path}:{n} {code}: VERIFIED needs an opened URL, not a search term")
        price = next((v for k, v in row.items() if k.startswith("price")), "")
        if re.search(r"\d", price) and not DATE.search(price):
            report("FAIL", f"{path}:{n} {code}: price without the date it was seen")
        if tag in ("ESTIMATED", "ASSUMED", "UNKNOWN"):
            report("WARN", f"{path}:{n} {code}: {tag} — confirm before ordering")
    if online:
        for n, code, u in urls:
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (check_docs.py)"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    report("OK", f"{code}: {r.status} {u}")
            except Exception as e:
                code_ = getattr(e, "code", None)
                report("WARN" if code_ in (401, 403, 429) else "FAIL", f"{path}:{n} {code}: {e} {u}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readme", default="README.md")
    ap.add_argument("--bom", default="BOM.md")
    ap.add_argument("--online", action="store_true")
    a = ap.parse_args()
    for p, fn in ((a.readme, check_readme), (a.bom, lambda p: check_bom(p, a.online))):
        if os.path.exists(p):
            fn(p)
        else:
            report("FAIL", f"{p} not found")
    print(f"\nRESULT: {'FAIL (' + str(fails) + ')' if fails else 'PASS'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
