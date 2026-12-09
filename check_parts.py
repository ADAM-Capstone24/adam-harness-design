#!/usr/bin/env python3
"""Flag parts in .harness files that are out of date with the shared library.

Parts are matched by partNumber; ids (and partId references to other parts)
are compared by part number because each file keeps its own copies. Nothing is modified. Exit code is 1 if any outdated part is found.

Usage:  python check_parts.py [harness files...]   (default: all *.harness here)
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIBRARY = os.path.join(HERE, "ADAM-Connector-Library.harnesslib")
IGNORED_FIELDS = {"id"}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def part_arrays(doc):
    return {k: v for k, v in doc.items() if k.endswith("Parts") and isinstance(v, list)}


def normalize(value, pn_by_id):
    """Swap part-id references (partId) for the referenced part number, since
    each file gives its copy of a part a different id."""
    if isinstance(value, dict):
        return {k: (pn_by_id.get(v, v) if k == "partId" else normalize(v, pn_by_id))
                for k, v in value.items()}
    if isinstance(value, list):
        return [normalize(v, pn_by_id) for v in value]
    return value


def index_parts(arrays):
    pn_by_id = {p["id"]: p.get("partNumber") for parts in arrays.values() for p in parts if "id" in p}
    return {k: [normalize(p, pn_by_id) for p in parts] for k, parts in arrays.items()}


def main(paths):
    lib = index_parts(part_arrays(load(LIBRARY)))
    outdated = 0
    for path in paths:
        print(f"== {os.path.basename(path)}")
        for kind, parts in index_parts(part_arrays(load(path))).items():
            lib_parts = {p.get("partNumber"): p for p in lib.get(kind, [])}
            for part in parts:
                pn = part.get("partNumber", "<no partNumber>")
                ref = lib_parts.get(pn)
                if ref is None:
                    print(f"  NOT IN LIBRARY  {kind}: {pn}")
                    continue
                diff = sorted(f for f in (set(part) | set(ref)) - IGNORED_FIELDS
                              if part.get(f) != ref.get(f))
                if diff:
                    outdated += 1
                    print(f"  OUTDATED        {kind}: {pn}  (differs in: {', '.join(diff)})")
    print(f"\n{outdated} outdated part(s) found." if outdated else "\nAll parts match the library.")
    return 1 if outdated else 0


if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(HERE, "*.harness")))
    sys.exit(main(files))
