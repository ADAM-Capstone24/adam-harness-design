#!/usr/bin/env python3
"""Flag parts in .harness files that are out of date with the shared library.

Parts are matched by partNumber; ids are ignored because each harness keeps its
own copies. Nothing is modified. Exit code is 1 if any outdated part is found.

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


def main(paths):
    lib = part_arrays(load(LIBRARY))
    outdated = 0
    for path in paths:
        print(f"== {os.path.basename(path)}")
        for kind, parts in part_arrays(load(path)).items():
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
