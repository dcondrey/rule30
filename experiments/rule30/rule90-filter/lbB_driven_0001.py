"""Drive (0001)^inf on a zero-initial right half-line: invariant prefix sets and basins.

Replays r30-bc-0001-three-state-invariant and r30-ob-onset-prefix-basin-ranks on every control.
For each rule: the zero-initial trajectory's four-cell prefix at block times, the four-step
image F_4(u) of each four-cell prefix over all 16 exterior words, every invariant union of
four-cell prefix cylinders reachable by the trajectory, and the least-fixed-point basin ranks.
"""
import itertools
from lbB_common import RULES, step_half

DRIVE = (0, 0, 0, 1)


def four_step_image(rule, prefix, n):
    """set of (returned first-n cells, 4 neighbour observations) over all 16 exterior words."""
    out = set()
    for ext in itertools.product((0, 1), repeat=4):
        row = list(prefix) + list(ext)
        obs = []
        for k in range(4):
            obs.append(row[0] if row else 0)
            row = step_half(rule, row, DRIVE[k])
        row = row + [0] * n
        out.add((tuple(row[:n]), tuple(obs)))
    return out


for rule in RULES:
    print(f"=== Rule {rule}")
    row = []
    traj = []
    for t in range(0, 4 * 40):
        if t % 4 == 0:
            r = row + [0] * 8
            traj.append("".join(map(str, r[:8])))
        row = step_half(rule, row, DRIVE[t % 4])
    print("  zero-initial 8-cell prefix at block times 0..15:", traj[:16])
    print("  distinct 4-prefixes at block times 0..39:", sorted({p[:4] for p in traj}))
    img = {p: four_step_image(rule, p, 4) for p in itertools.product((0, 1), repeat=4)}
    # successor sets on 4-prefixes
    succ = {p: {q for q, _ in img[p]} for p in img}
    # forward closure of the trajectory's block-time prefixes
    start = {tuple(int(ch) for ch in p[:4]) for p in traj[2:]}
    closed = set(start)
    frontier = set(start)
    while frontier:
        nxt = set()
        for p in frontier:
            for q in succ[p]:
                if q not in closed:
                    closed.add(q); nxt.add(q)
        frontier = nxt
    print("  forward closure of trajectory 4-prefixes (all exteriors):",
          sorted("".join(map(str, p)) for p in closed), f"({len(closed)} of 16)")
    obs = {}
    for p in closed:
        obs.setdefault(p, set()).update(o for _, o in img[p])
    print("  neighbour 4-observations per closed prefix:",
          {"".join(map(str, p)): sorted("".join(map(str, o)) for o in v) for p, v in obs.items()})
    # least fixed point basin toward `closed`
    B = set(closed)
    layers = []
    while True:
        new = {p for p in img if p not in B and succ[p] <= B}
        if not new:
            break
        layers.append(len(new)); B |= new
    print("  basin toward closed set: rank layers", layers, "certified", len(B), "of 16, unresolved", 16 - len(B))
