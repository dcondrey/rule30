"""True onset of an eventually periodic q-mask, against the SAT encoding's floor.

`sat_mask_search.py` pins `u(qn+r)=v[n mod p]` only from `n0=2^N`, so an UNSAT
result excludes a violating mask only when that mask's onset is at most `2^N`.
The a priori bound is far larger (the composed LSD machine reaches 96 states at
N=5). This measures the onsets that actually occur, to say whether the floor is
binding in the enumerable range.
"""
from __future__ import annotations

import itertools
import json
import random
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "r1-isolated-column"))
from automatic_period_bound import mismatch as lsd_mismatch  # noqa: E402
from msb_period_sharp_audit import reverse  # noqa: E402
from odd_mask_probe import compose  # noqa: E402
from census import canonical_tables, value  # noqa: E402

WINDOW = 1 << 15


def job(args):
    """(tag, onset, period). `unresolved` is kept distinct from `aperiodic`: a
    classifier-positive case whose period exceeds the search ceiling must not be
    silently dropped into the aperiodic pile, or the reported maximum onset would
    be a maximum over the resolvable cases only."""
    delta, output, q, r = args
    rd, ro = reverse(delta, output)
    cd, co = compose(rd, ro, q, r)
    if not lsd_mismatch(cd, co)["eventually_periodic"]:
        return ("aperiodic", None, None)
    vals = [value(delta, output, q * n + r) for n in range(WINDOW)]
    period = next((p for p in range(1, 1 << 11)
                   if all(vals[n] == vals[n + p] for n in range(WINDOW // 2, WINDOW - p))), None)
    if period is None:
        return ("unresolved", None, None)
    onset = WINDOW // 2
    while onset > 0 and vals[onset - 1] == vals[onset - 1 + period]:
        onset -= 1
    return ("resolved", onset, period)


def main(q, sizes, sample):
    report = []
    for N in sizes:
        jobs = [(d, o, q, r) for d in canonical_tables(N)
                for o in itertools.product((0, 1), repeat=N) for r in range(q)]
        total = len(jobs)
        if sample and total > sample:
            random.Random(20260919).shuffle(jobs)
            jobs = jobs[:sample]
        with Pool(10) as pool:
            out = pool.map(job, jobs, chunksize=16)
        res = [(o, p) for tag, o, p in out if tag == "resolved"]
        tags = Counter(tag for tag, _, _ in out)
        onsets = Counter(o for o, _ in res)
        n0 = 2 ** N
        row = dict(N=N, q=q, population=total, tested=len(jobs), exhaustive=len(jobs) == total,
                   eventually_periodic=tags["resolved"] + tags["unresolved"],
                   window_resolved=tags["resolved"], window_unresolved=tags["unresolved"],
                   sat_window_floor_n0=n0,
                   max_onset=max(onsets) if onsets else None,
                   onset_exceeds_n0=sum(c for o, c in onsets.items() if o > n0),
                   onset_histogram={str(k): v for k, v in sorted(onsets.items())},
                   max_period=max((p for _, p in res), default=None))
        report.append(row)
        print(json.dumps(row), flush=True)
    return report


if __name__ == "__main__":
    q = int(sys.argv[1])
    sizes = [int(x) for x in sys.argv[2].split(",")]
    sample = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    rep = main(q, sizes, sample)
    tag = f"q{q}-N{'-'.join(map(str, sizes))}" + (f"-sample{sample}" if sample else "")
    (HERE / f"mask-onset-{tag}.json").write_text(json.dumps(rep, indent=1) + "\n")
