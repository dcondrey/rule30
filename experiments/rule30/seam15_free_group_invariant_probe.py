"""Exploratory: does the reduced-word free-group invariant on temporal pairs
determine the one-step lift outcome? Same survivor/outcome data and loading
as seam15_outcome_mechanism.py; the only new thing is the candidate key.

Candidate: decode each old column into (high_bit, pairs[0..n-1]) exactly as
guarded_two_block_lift_statistics.accepts does (state & 1, then
(state >> (2*j+1)) & 3 per pair), then reduce the pair sequence in a free
monoid where adjacent pairs 1 and 2 cancel. The invariant is
(residue length, XOR parity of the residue, high_bit).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path("experiments/rule30")
sys.path.insert(0, str(HERE))
from guarded_two_block_lift_statistics import accepts  # noqa: E402


def decode_column(col_int, depth):
    high_bit = col_int & 1
    pairs = [(col_int >> (2 * j + 1)) & 3 for j in range(depth)]
    return high_bit, pairs


def free_group_invariant(col_int, depth):
    high_bit, pairs = decode_column(col_int, depth)
    stack = []
    for pair in pairs:
        if stack and ((stack[-1] == 1 and pair == 2) or (stack[-1] == 2 and pair == 1)):
            stack.pop()
        else:
            stack.append(pair)
    parity = 0
    for p in stack:
        parity ^= p
    return (len(stack), parity, high_bit)


def main():
    primary = json.loads((HERE / "capacity18-guarded-15.json").read_text())
    suffix = primary["config"]["suffix"]
    results = []
    for layer in primary["layers"]:
        D, n = layer["depth"], layer["old_depth"]
        routes = np.fromfile(HERE / layer["files"]["routes"]["path"], dtype="<u8").reshape(-1, 6)
        cover = np.fromfile(HERE / layer["files"]["cover"]["path"], dtype="<u8").reshape(-1, 8)
        terminal = routes[routes[:, 2] == 0]
        old = [int(q) for q in terminal[:, 0]]
        shift, low = 2 * n + 1, (1 << (2 * n + 1)) - 1
        reach = defaultdict(dict)
        for row in cover:
            s = int(row[0])
            reach[s & low][s >> shift] = int(row[6]) == D
        mask = [sum(1 << s for s in range(4) if accepts(q | (s << shift), D, suffix)) for q in old]
        outcome = [
            (tuple(sorted(reach[q])), tuple(sorted(s for s, v in reach[q].items() if v)))
            for q in old
        ]
        groups = defaultdict(set)
        for i, q in enumerate(old):
            groups[free_group_invariant(q, n)].add(outcome[i])
        mixed = sum(len(v) > 1 for v in groups.values())
        print(f"depth {D} key free_group_invariant classes={len(groups):3d} mixed={mixed} columns={len(old)}")
        results.append({
            "depth": D,
            "old_depth": n,
            "columns": len(old),
            "classes": len(groups),
            "mixed": mixed,
        })
    verdict = "KILL" if any(r["mixed"] > 0 for r in results) else "SURVIVES (needs independent recheck before any claim)"
    print(verdict)
    out = {
        "schema": "rule30.seam15-free-group-invariant-probe.v1",
        "layers": results,
        "verdict": verdict,
    }
    (HERE / "seam15-free-group-invariant-probe.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
