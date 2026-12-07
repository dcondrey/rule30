"""Control 4: replay every extremal witness in data/census_w*.json with direct_center_trace."""
import glob
import json
import sys

sys.path.insert(0, "..")
from eventual_period_probe import direct_center_trace

checked = mismatched = unresolved = 0
for path in sorted(glob.glob("data/census_w*.json")):
    census = json.load(open(path))
    horizon = census["N"]
    for entry in census["periods"]:
        p = entry["p"]
        unresolved += entry["unresolved"]
        for key, row_key in (("A", "A_row"), ("A_nonconst", "A_nonconst_row")):
            row = entry[row_key]
            if row is None:
                continue
            c = direct_center_trace(census["rule"], row, horizon + 1)
            a = next((t for t in range(horizon - p + 1) if c[t] != c[t + p]), None)
            checked += 1
            if a != entry[key]:
                mismatched += 1
                print(f"MISMATCH {path} p={p} {key}: census={entry[key]} replay={a}")
print(f"checked={checked} mismatched={mismatched} unresolved_total={unresolved}")
