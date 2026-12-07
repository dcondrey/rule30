"""Exploratory: is the one-step lift outcome a function of cycle monodromy and guard mask?"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path("experiments/rule30")
sys.path.insert(0, str(HERE))
from guarded_two_block_lift_statistics import IDENTITY, accepts, compose, permutation_order  # noqa: E402

primary = json.loads((HERE / "capacity18-guarded-15.json").read_text())
suffix = primary["config"]["suffix"]
for layer in primary["layers"]:
    D, n = layer["depth"], layer["old_depth"]
    routes = np.fromfile(HERE / layer["files"]["routes"]["path"], dtype="<u8").reshape(-1, 6)
    cover = np.fromfile(HERE / layer["files"]["cover"]["path"], dtype="<u8").reshape(-1, 8)
    terminal = routes[routes[:, 2] == 0]
    old = [int(q) for q in terminal[:, 0]]
    pos = {q: i for i, q in enumerate(old)}
    succ, perm = [], []
    for row in terminal:
        _, _, _, _, nxt, local = map(int, row)
        k = int(np.searchsorted(routes[:, 0], np.uint64(nxt)))
        tail = routes[k]
        perm.append(compose(int(tail[3]), local))
        succ.append(pos[int(tail[1])])
    # Monodromy seen from each state: product around its cycle starting there.
    mono = [None] * len(old)
    for i in range(len(old)):
        p, j = IDENTITY, i
        while True:
            p = compose(perm[j], p)
            j = succ[j]
            if j == i:
                break
        mono[i] = p
    shift, low = 2*n+1, (1 << (2*n+1)) - 1
    reach = defaultdict(dict)
    for row in cover:
        s = int(row[0])
        reach[s & low][s >> shift] = int(row[6]) == D
    mask = [sum(1 << s for s in range(4) if accepts(q | (s << shift), D, suffix)) for q in old]
    outcome = [(tuple(sorted(reach[q])), tuple(sorted(s for s, v in reach[q].items() if v))) for q in old]
    for name, key in (
        ("order(mono)", lambda i: permutation_order(mono[i])),
        ("mono", lambda i: mono[i]),
        ("mask", lambda i: mask[i]),
        ("mono,mask", lambda i: (mono[i], mask[i])),
    ):
        groups = defaultdict(set)
        for i in range(len(old)):
            groups[key(i)].add(outcome[i])
        mixed = sum(len(v) > 1 for v in groups.values())
        print(f"depth {D} key {name:12s} classes={len(groups):3d} mixed={mixed}")
    # Given reachable set, is live = reachable & mask exactly?
    live_rule = all(set(o[1]) == {s for s in o[0] if mask[i] >> s & 1} for i, o in enumerate(outcome))
    # Is reachable set an orbit of the monodromy group acting on one sheet?
    def orbit(p, s):
        out, x = set(), s
        while x not in out:
            out.add(x)
            x = (p >> (2*x)) & 3
        return out
    orbit_rule = sum(set(o[0]) == orbit(mono[i], min(o[0])) for i, o in enumerate(outcome))
    print(f"depth {D} live==reach&mask: {live_rule}; reach is a single monodromy orbit: {orbit_rule}/{len(old)}; distinct outcomes {len(set(outcome))}")
