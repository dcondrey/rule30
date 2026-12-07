"""Section 4 part 3: single-defect family 2^a 1 2^(p-a-1): shared reduced states and shortest separators."""
from __future__ import annotations

import sys
import time
from collections import defaultdict
from itertools import combinations

import numpy as np

SCR = "experiments/rule30/p1-period2-invariant/crosscheck/source-residuals"
sys.path.insert(0, SCR)
import kernel_np as K  # noqa: E402
from psi_kernel import Endpoint  # noqa: E402

Q = int(sys.argv[1]) if len(sys.argv) > 1 else 12
PS = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [12, 20, 28]
t0 = time.time()


def family_states(p):
    cols, diags = [], []
    for a in range(p):
        e = Endpoint()
        for k in range(p):
            e.append(1 if k == a else 2)
        cols.append(e.column)
        diags.append(e.diagonal)
    col = np.array(cols, dtype=np.uint8).T
    diag = np.array(diags, dtype=np.uint8).T
    return col, diag


for p in PS:
    col, diag = family_states(p)
    rc, rd = K.reduce_key(col, diag, "both")
    raw_groups = defaultdict(list)
    red_groups = defaultdict(list)
    for a in range(p):
        raw_groups[(col[:, a].tobytes(), diag[:, a].tobytes())].append(a)
        red_groups[(rc[:, a].tobytes(), rd[:, a].tobytes())].append(a)
    shared_red = [g for g in red_groups.values() if len(g) > 1]
    shared_raw = [g for g in raw_groups.values() if len(g) > 1]
    n_pairs_red = sum(len(g) * (len(g) - 1) // 2 for g in shared_red)
    print(f"p={p}: reduced-state groups with >1 member: {shared_red} ({n_pairs_red} pairs); raw-state groups with >1 member: {shared_raw}")
    # separation: membership of (2^a 1 2^(p-a-1)) v over all v with 1 <= |v| <= Q, run at scale p+|v|
    # batch index = a * 2^l + v
    mem = {}
    ccol, cdiag = col, diag
    for l in range(1, Q + 1):
        ccol, cdiag = K.extend_level(ccol, cdiag)
        cells, blocked, _ = K.forced_run(ccol, cdiag, p + l, 3)
        for c in (2, 3):
            r = K.rho_from(cells, blocked, c).reshape(p, 1 << l)
            for m in (1, 2, 3):
                mem[(l, m, c)] = (r >= m)
    red_id = {}
    for gid, g in enumerate(red_groups.values()):
        for a in g:
            red_id[a] = gid
    for c in (2, 3):
        for m in (1, 2, 3):
            shortest = {}
            same_state_violations = 0
            for a, b in combinations(range(p), 2):
                sep = None
                for l in range(1, Q + 1):
                    if np.any(mem[(l, m, c)][a] != mem[(l, m, c)][b]):
                        sep = l
                        break
                if red_id[a] == red_id[b]:
                    if sep is not None:
                        same_state_violations += 1
                else:
                    shortest[(a, b)] = sep
            unsep = [k for k, v in shortest.items() if v is None]
            maxsep = max((v for v in shortest.values() if v is not None), default=None)
            print(f"  m={m} c={c}: distinct-reduced pairs {len(shortest)}, unseparated within Q={Q}: {len(unsep)} {unsep[:10]}, max shortest separator {maxsep}, same-reduced-state pairs that separate (lemma violation): {same_state_violations}")
    print(f"  t={time.time() - t0:.1f}s", flush=True)

# threshold a_max(p) sharing the reduced state of a=0, for a range of p
print("\nlargest a such that 2^a 1 2^(p-a-1) shares the reduced state of a=0 (and of the raw state):")
for p in range(6, 41):
    col, diag = family_states(p)
    rc, rd = K.reduce_key(col, diag, "both")
    k0 = (rc[:, 0].tobytes(), rd[:, 0].tobytes())
    r0 = (col[:, 0].tobytes(), diag[:, 0].tobytes())
    amax_red = max(a for a in range(p) if (rc[:, a].tobytes(), rd[:, a].tobytes()) == k0)
    amax_raw = max(a for a in range(p) if (col[:, a].tobytes(), diag[:, a].tobytes()) == r0)
    shared_set = [a for a in range(p) if (rc[:, a].tobytes(), rd[:, a].tobytes()) == k0]
    print(f"p={p:2d}: a_max(reduced)={amax_red} ratio={amax_red / p:.3f} a_max(raw)={amax_raw} shared set={shared_set}")
