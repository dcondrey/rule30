"""Kill tests for the MSB period bound, taken from mechanisms that killed
neighbouring R1 zero-set approaches.

K1  Rule 90 filter (R1 inventory): the rule-generic bound must classify the
    Rule 90 neighbour as aperiodic while the centre is periodic; an
    independent Rule 90 evolution from the seed {-1,+1} supplies both columns.
K2  Thue-Morse handle (r30-aut-residual-handle-false): aperiodic automatic
    sequences with finite kernels but no eventually constant residual must be
    classified aperiodic by both classifiers, each with a scalar witness.
K3  Power-of-two clock/mask (r30-dfm, r30-dco): u'(n)=u(2^a n + r) keeps the
    same N states, so the N-state sharp constants must classify it exactly.
    Exhaustive over canonical machines with N<=4 and all (a,r), a<=2.
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
R1 = Path(__file__).resolve().parents[1] / "r1-isolated-column"
sys.path.insert(0, str(R1))
from automatic_period_bound import mismatch as lsd_mismatch  # noqa: E402
from msb_automatic_period_bound import mismatch as msb_mismatch  # noqa: E402
from msb_period_sharp_audit import differs, reverse  # noqa: E402
from census import canonical_tables  # noqa: E402

HERE = Path(__file__).resolve().parent


def value(delta, output, n):
    q = 0
    for bit in bin(n)[2:] if n else "":
        q = delta[q][int(bit)]
    return output[q]


def rule90_columns(seed, T):
    width = 2 * T + 9
    mid = T + 4
    row = [0] * width
    for x in seed:
        row[mid + x] = 1
    cols = {0: [], 1: []}
    for _ in range(T):
        cols[0].append(row[mid])
        cols[1].append(row[mid + 1])
        row = [0] + [row[i - 1] ^ row[i + 1] for i in range(1, width - 1)] + [0]
    return cols


def k1_rule90(T=1024):
    out = {}
    cases = {
        "lone_seed": ([0], ((0, 1), (2, 1), (2, 2)), (0, 1, 0), lambda n: int(n > 0 and n & (n + 1) == 0)),
        "seed_minus1_plus1": ([-1, 1], ((0, 1), (2, 1), (3, 3), (3, 3)), (1, 0, 1, 0),
                              lambda n: int(n & (n + 2) == 0 and (n + 2) & (n + 1) == 0)),
    }
    for name, (seed, delta, output, formula) in cases.items():
        cols = rule90_columns(seed, T)
        f = [formula(n) for n in range(T)]
        res = msb_mismatch(delta, output)
        w = res["witness"]
        out[name] = dict(
            T=T, centre_column_zero_for_t_ge_1=not any(cols[0][1:]),
            centre_column_eventually_periodic=not any(cols[0][1:]) or None,
            neighbour_equals_formula=cols[1] == f,
            machine_equals_formula=[value(delta, output, k) for k in range(T)] == f,
            msb_verdict_periodic=res["eventually_periodic"], witness=w,
            witness_values=[value(delta, output, w), value(delta, output, w + res["P"])],
            lsd_verdict_periodic=lsd_mismatch(*reverse(delta, output))["eventually_periodic"])
    return out


def named_aperiodic():
    tm = ((0, 1), (1, 0)), (0, 1), lambda n: n.bit_count() & 1
    idx = {(0, 0): 0, (0, 1): 1, (1, 0): 2, (1, 1): 3}
    d = [None] * 4
    for (p, last), s in idx.items():
        d[s] = tuple(idx[(p ^ (last & bit), bit)] for bit in (0, 1))
    rs = tuple(d), (0, 0, 1, 1), lambda n: (n & (n >> 1)).bit_count() & 1
    pw = ((0, 1), (1, 2), (2, 2)), (0, 1, 0), lambda n: int(n > 0 and n & (n - 1) == 0)
    return dict(thue_morse=tm, rudin_shapiro=rs, power_of_two_indicator=pw)


def k2():
    out = {}
    for name, (delta, output, formula) in named_aperiodic().items():
        assert all(value(delta, output, n) == formula(n) for n in range(1 << 13)), name
        m = msb_mismatch(delta, output)
        l = lsd_mismatch(*reverse(delta, output))
        w = m["witness"]
        out[name] = dict(states=len(delta), msb_periodic=m["eventually_periodic"],
                         lsd_periodic=l["eventually_periodic"], witness=w,
                         scalar_differs=None if w is None else
                         value(delta, output, w) != value(delta, output, w + m["P"]))
    return out


def clocked(delta, output, a, r):
    bits = [(r >> i) & 1 for i in range(a - 1, -1, -1)]

    def run(q):
        for b in bits:
            q = delta[q][b]
        return q
    return tuple(output[run(q)] for q in range(len(delta)))


def k3_job(job):
    delta, output, a, r = job
    N = len(delta)
    H = 2 ** max(0, N - 2)
    P = 2 ** (N - 1) * math.lcm(*range(1, N + 1, 2))
    o2 = clocked(delta, output, a, r)
    assert all(value(delta, o2, n) == value(delta, output, (n << a) | r) for n in range(64))
    rd, ro = reverse(delta, o2)
    exact = lsd_mismatch(rd, ro)["eventually_periodic"]
    bad, _ = differs(rd, ro, H, P)
    return exact, bad


def k3(sizes=(2, 3, 4)):
    rows = []
    for N in sizes:
        jobs = [(delta, output, a, r)
                for delta in canonical_tables(N)
                for output in itertools.product((0, 1), repeat=N)
                for a in (1, 2) for r in range(1 << a)]
        with Pool(10) as pool:
            res = pool.map(k3_job, jobs, chunksize=256)
        rows.append(dict(states=N, subsequences=len(jobs),
                         periodic=sum(e for e, _ in res),
                         aperiodic=sum(not e for e, _ in res),
                         classification_disagreements=sum(e == b for e, b in res)))
    return rows


if __name__ == "__main__":
    report = dict(K1=k1_rule90(), K2=k2(), K3=k3())
    print(json.dumps(report, indent=1))
    (HERE / "kill-tests.json").write_text(json.dumps(report, indent=1) + "\n")
