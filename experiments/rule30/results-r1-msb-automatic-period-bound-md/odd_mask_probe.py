"""Does the N-state bound survive an odd-modulus mask u'(n)=u(q*n+r)?

The doc warns that masks need their own reachable-state count. For q=3 the
subsequence is classified exactly by composing the reversed (LSD) machine with
the multiply-by-q carry transducer; the N-state sharp constants of the ORIGINAL
machine are then tested against it. Exhaustive over canonical machines, N<=4.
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
from msb_period_sharp_audit import differs, reverse  # noqa: E402
from census import canonical_tables, value  # noqa: E402

HERE = Path(__file__).resolve().parent
WINDOW = 1 << 15


def compose(rd, ro, q, r):
    """LSD machine for n -> u(q*n+r); state (s, carry), zero-padded output."""
    def feed(s, c):
        while c:
            s = rd[s][c & 1]
            c >>= 1
        return s

    start = (0, r)
    ids = {start: 0}
    order = [start]
    delta = []
    for s, c in order:
        row = []
        for d in (0, 1):
            total = q * d + c
            nxt = (rd[s][total & 1], total >> 1)
            if nxt not in ids:
                ids[nxt] = len(order)
                order.append(nxt)
            row.append(ids[nxt])
        delta.append(tuple(row))
    return tuple(delta), tuple(ro[feed(s, c)] for s, c in order)


def job(args):
    delta, output, q, r = args
    N = len(delta)
    H = 2 ** max(0, N - 2)
    P = 2 ** (N - 1) * math.lcm(*range(1, N + 1, 2))
    rd, ro = reverse(delta, output)
    cd, co = compose(rd, ro, q, r)
    for n in range(128):
        st, m = 0, n
        while m:
            st, m = cd[st][m & 1], m >> 1
        assert co[st] == value(delta, output, q * n + r)
    exact = lsd_mismatch(cd, co)["eventually_periodic"]
    n_bad, _ = differs(cd, co, H, P)
    rec = dict(periodic=exact, sharp_fails=n_bad, composed_states=len(cd))
    if exact and n_bad:
        vals = [value(delta, output, q * n + r) for n in range(WINDOW)]
        period = next((p for p in range(1, 1 << 11)
                       if all(vals[n] == vals[n + p] for n in range(WINDOW // 2, WINDOW - p))), None)
        onset = None
        if period is not None:
            onset = WINDOW // 2
            while onset > 0 and vals[onset - 1] == vals[onset - 1 + period]:
                onset -= 1
        rec.update(window_period=period, window_onset=onset)
    return rec


def main(qs, sizes, sample):
    import random
    report = []
    for q in qs:
        for N in sizes:
            jobs = [(d, o, q, r) for d in canonical_tables(N)
                    for o in itertools.product((0, 1), repeat=N) for r in range(q)]
            total = len(jobs)
            if sample and total > sample:
                random.Random(20260919).shuffle(jobs)
                jobs = jobs[:sample]
            with Pool(10) as pool:
                res = pool.map(job, jobs, chunksize=64)
            viol = [(j, x) for j, x in zip(jobs, res) if x["periodic"] and x["sharp_fails"]]
            missed = sum(1 for x in res if not x["periodic"] and not x["sharp_fails"])
            row = dict(N=N, q=q, population=total, tested=len(jobs), exhaustive=len(jobs) == total,
                       periodic=sum(x["periodic"] for x in res),
                       max_composed_states=max(x["composed_states"] for x in res),
                       periodic_but_N_sharp_equality_fails=len(viol),
                       aperiodic_but_N_sharp_equality_holds=missed,
                       violation_examples=[dict(delta=j[0], output=j[1], r=j[3], **x) for j, x in viol[:5]])
            report.append(row)
            print(json.dumps(row), flush=True)
    return report


if __name__ == "__main__":
    qs = [int(x) for x in sys.argv[1].split(",")]
    sizes = [int(x) for x in sys.argv[2].split(",")]
    sample = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    rep = main(qs, sizes, sample)
    tag = f"q{'-'.join(map(str, qs))}-N{'-'.join(map(str, sizes))}" + (f"-sample{sample}" if sample else "")
    (HERE / f"odd-mask-probe-{tag}.json").write_text(json.dumps(rep, indent=1) + "\n")
