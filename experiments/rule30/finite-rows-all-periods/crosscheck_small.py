"""Independent recomputation of A(W,p), A_nonconst(W,p) and unresolved counts
with the finite-set evaluator of eventual_period_probe.py, compared with the
C census output (JSON on argv[1..])."""
import json
import sys

sys.path.insert(0, "..")
from eventual_period_probe import direct_center_trace

bad = 0
for path in sys.argv[1:]:
    d = json.load(open(path))
    rule, W, P, N = d["rule"], d["W"], d["P"], d["N"]
    A = {p: -1 for p in range(1, P + 1)}
    Anc = dict(A)
    unres = {p: 0 for p in range(1, P + 1)}
    for s in range(1, 1 << (2 * W + 1)):
        y = [i - W for i in range(2 * W + 1) if s >> i & 1]
        c = direct_center_trace(rule, y, N)
        for p in range(1, P + 1):
            a = next((t for t in range(N - p + 1) if c[t] != c[t + p]), None)
            if a is None:
                unres[p] += 1
                continue
            A[p] = max(A[p], a)
            if len(set(c[:p])) == 2:
                Anc[p] = max(Anc[p], a)
    for q in d["periods"]:
        p = q["p"]
        got = (q["A"], q["A_nonconst"], q["unresolved"])
        want = (A[p], Anc[p], unres[p])
        if got != want:
            bad += 1
            print("MISMATCH", path, p, got, want)
        for key in ("A_row", "A_nonconst_row"):
            row = q[key]
            if row is None:
                continue
            c = direct_center_trace(rule, row, N)
            a = next((t for t in range(N - p + 1) if c[t] != c[t + p]), None)
            target = q["A"] if key == "A_row" else q["A_nonconst"]
            if a != target:
                bad += 1
                print("WITNESS MISMATCH", path, p, key, row, a, target)
    print(path, "checked", (1 << (2 * W + 1)) - 1, "rows")
print("mismatches", bad)
sys.exit(1 if bad else 0)
