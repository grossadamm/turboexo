"""Compare two completed solve logs."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("baseline", type=Path)
parser.add_argument("revision", type=Path)
args = parser.parse_args()

def read(path):
    contents = path.read_text()
    return json.loads(contents[contents.index("\n{") + 1:])

old, new = read(args.baseline), read(args.revision)
assert old.keys() == new.keys()
print(f"{'Load case':23} {'Baseline (mm)':>14} {'Revision (mm)':>14} {'Less deflection':>16}")
for name in old:
    before, after = (r[name]["weighted_load_patch_displacement_mm"] for r in (old, new))
    print(f"{name:23} {before:14.4f} {after:14.4f} {1-after/before:16.1%}")
