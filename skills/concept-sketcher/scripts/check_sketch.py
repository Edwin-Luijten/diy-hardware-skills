#!/usr/bin/env python3
"""Sanity-check concept sketch SVGs. Stdlib only.

Usage: python3 check_sketch.py reference/concept_sketch.svg [more.svg ...]
FAIL: not valid XML, root is not <svg>, no viewBox, no visible "NOT TO SCALE" text,
or a metric dimension callout (e.g. "120 mm") in the text: concept sketches stay
schematic; measured facts belong in reference/sources.md. Exit 1 on any FAIL.
"""
import re
import sys
import xml.etree.ElementTree as ET

DIM = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?\s*(?:mm|cm|m)\b", re.I)


def check(path):
    fails = []
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as e:
        return [f"not readable XML ({e})"]
    if root.tag.rsplit("}", 1)[-1] != "svg":
        fails.append(f"root element is <{root.tag}>, not <svg>")
    if not root.get("viewBox"):
        fails.append("no viewBox (needed to scale in previews)")
    texts = [t.strip() for el in root.iter() if el.tag.rsplit("}", 1)[-1] in ("text", "tspan")
             for t in [el.text or ""] if t.strip()]
    joined = re.sub(r"[\s\-–—_]+", " ", " ".join(texts).upper())
    if "NOT TO SCALE" not in joined:
        fails.append('no visible "NOT TO SCALE" label')
    for t in texts:
        for m in DIM.finditer(t):
            fails.append(f'dimension callout "{m.group(0)}" in "{t}": keep sketches schematic')
    return fails


def main():
    paths = sys.argv[1:] or ["reference/concept_sketch.svg"]
    bad = 0
    for p in paths:
        fails = check(p)
        for f in fails:
            print(f"FAIL {p}: {f}")
        if not fails:
            print(f"OK   {p}")
        bad += bool(fails)
    print(f"\nRESULT: {'FAIL' if bad else 'PASS'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
