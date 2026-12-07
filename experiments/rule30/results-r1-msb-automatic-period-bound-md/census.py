"""Exhaustive census of N-state MSB machines against the MSB period-bound proof.

For every canonical (BFS-labelled) reachable machine with a leading-zero root
self-loop, and every binary output labelling:

  * classify eventual periodicity with the reversal + LSD checker
    (independent of the MSB theorem under test);
  * eventually periodic  -> the sharp equality u(n+P_sharp)=u(n), n>=H_sharp
    must hold exactly (LSD-side addition product), and the proof's
    intermediate claims (a+b<=M, E_k strictness, onset digit bound, residual
    states distinct mod b) are re-derived from the minimal machine;
  * aperiodic            -> the sharp equality must fail exactly.

Exact onset and least tail period are recorded for the extremal question.
"""
from __future__ import annotations

import itertools
import json
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
R1 = Path(__file__).resolve().parents[1] / "r1-isolated-column"
sys.path.insert(0, str(R1))
from automatic_period_bound import mismatch as lsd_mismatch  # noqa: E402
from msb_period_sharp_audit import differs, reverse  # noqa: E402

HERE = Path(__file__).resolve().parent


def canonical_tables(N):
    """Yield transition tables whose BFS discovery order is the identity."""
    for tail in itertools.product(range(N), repeat=2 * N - 1):
        flat = (0,) + tail
        delta = tuple(tuple(flat[2 * q:2 * q + 2]) for q in range(N))
        order, seen = [0], {0}
        for q in order:
            for r in delta[q]:
                if r not in seen:
                    seen.add(r)
                    order.append(r)
        if len(order) == N and order == sorted(order):
            yield delta


def value(delta, output, n):
    q = 0
    for bit in bin(n)[2:] if n else "":
        q = delta[q][int(bit)]
    return output[q]


def minimize(delta, output):
    n = len(delta)
    cls = list(output)
    while True:
        sig = [(cls[q], cls[delta[q][0]], cls[delta[q][1]]) for q in range(n)]
        ids = {}
        new = [ids.setdefault(s, len(ids)) for s in sig]
        if len(set(new)) == len(set(cls)):
            break
        cls = new
    k = len(set(cls))
    # relabel so root class is 0
    order, seen = [cls[0]], {cls[0]}
    md = {}
    for q in range(n):
        md.setdefault(cls[q], (cls[delta[q][0]], cls[delta[q][1]], output[q]))
    for c in order:
        for r in md[c][:2]:
            if r not in seen:
                seen.add(r)
                order.append(r)
    idx = {c: i for i, c in enumerate(order)}
    d = tuple((idx[md[c][0]], idx[md[c][1]]) for c in order)
    o = tuple(md[c][2] for c in order)
    return d, o


def tail_states(delta, k_lo=120, k_hi=240):
    """States reached by canonical words of arbitrarily large length."""
    cur = {delta[0][1]}
    out = set()
    for k in range(1, k_hi):
        if k >= k_lo:
            out |= cur
        cur = {delta[q][b] for q in cur for b in (0, 1)}
    return out


def classes_by_level(delta, states, upto):
    sig = {q: q for q in states}
    counts = [len(set(sig.values()))]
    for _ in range(upto):
        sig = {q: (sig[delta[q][0]], sig[delta[q][1]]) for q in states}
        ids = {}
        sig = {q: ids.setdefault(sig[q], len(ids)) for q in states}
        counts.append(len(set(sig.values())))
    return counts


def extremal(delta, output, H, P):
    """Exact onset and least tail period, given u(n)=u(n+P) for n>=H."""
    vals = [value(delta, output, n) for n in range(H + 2 * P + 1)]
    onset = H
    while onset > 0 and vals[onset - 1] == vals[onset - 1 + P]:
        onset -= 1
    period = next(p for p in range(1, P + 1)
                  if P % p == 0 and all(vals[n] == vals[n + p] for n in range(onset, onset + P)))
    return onset, period


def analyse(job):
    delta, output, N = job
    H = 2 ** max(0, N - 2)
    P = 2 ** (N - 1) * math.lcm(*range(1, N + 1, 2))
    rd, ro = reverse(delta, output)
    exact = lsd_mismatch(rd, ro)["eventually_periodic"]
    CTRL = os.environ.get("CTRL", "")
    Hc, Pc = (H // 2 if CTRL == "H" else H), (P // 2 if CTRL == "P" else P)
    sharp_bad, _ = differs(rd, ro, Hc, Pc)
    rec = dict(periodic=exact, sharp_equality_fails=sharp_bad, problems=[])
    if exact == sharp_bad:
        rec["problems"].append("classification mismatch")
    if not exact:
        return rec
    onset, period = extremal(delta, output, H, P)
    a = (period & -period).bit_length() - 1
    b = period >> a
    md, mo = minimize(delta, output)
    n_min = len(md)
    Q = tail_states(md)
    M = len(Q)
    counts = classes_by_level(md, sorted(Q), a + 1)
    rec.update(onset=onset, period=period, a=a, b=b, n_min=n_min, M=M, class_counts=counts)
    if not (a + b <= M <= n_min <= N):
        rec["problems"].append("a+b<=M<=n fails")
    if counts[a] != b:
        rec["problems"].append("E_a class count != b")
    if any(counts[k] <= counts[k + 1] for k in range(a)):
        rec["problems"].append("E_k not strictly decreasing up to a")
    if onset > 2 ** max(0, n_min - M + a - 1):
        rec["problems"].append("onset digit bound fails")
    # residual states: state after a long prefix x = r mod p; distinct mod b
    big = 1 << 12
    st = {}
    for r in range(period):
        x = big + (r - big) % period
        q = 0
        for bit in bin(x)[2:]:
            q = md[q][int(bit)]
        st[r] = q
    if set(st.values()) != Q:
        rec["problems"].append("residual states != tail state set")
    for r, s in itertools.combinations(range(period), 2):
        if st[r] == st[s] and (r - s) % b:
            rec["problems"].append("f_r=f_s with r!=s mod b")
            break
    return rec


def run(N, processes):
    jobs = []
    tables = list(canonical_tables(N))
    for delta in tables:
        for output in itertools.product((0, 1), repeat=N):
            jobs.append((delta, output, N))
    with Pool(processes) as pool:
        results = pool.map(analyse, jobs, chunksize=64)
    row = dict(states=N, canonical_tables=len(tables), canonical_machines=len(jobs),
               labelled_machines=len(jobs) * math.factorial(N - 1),
               eventually_periodic=0, aperiodic=0, problems=0, max_onset=0,
               period_set={}, ab_pairs={}, minimal_size_hist={})
    worst = {}
    for (delta, output, _), rec in zip(jobs, results):
        if rec["problems"]:
            row["problems"] += 1
            row.setdefault("problem_examples", []).append((delta, output, rec["problems"]))
        if rec["periodic"]:
            row["eventually_periodic"] += 1
            row["max_onset"] = max(row["max_onset"], rec["onset"])
            key = str(rec["period"])
            row["period_set"][key] = row["period_set"].get(key, 0) + 1
            ab = f"{rec['a']},{rec['b']}"
            row["ab_pairs"][ab] = row["ab_pairs"].get(ab, 0) + 1
            nm = str(rec["n_min"])
            row["minimal_size_hist"][nm] = row["minimal_size_hist"].get(nm, 0) + 1
            if rec["onset"] == row["max_onset"]:
                worst[rec["onset"]] = (delta, output)
        else:
            row["aperiodic"] += 1
    row["max_onset_example"] = worst.get(row["max_onset"])
    if "problem_examples" in row:
        row["problem_examples"] = row["problem_examples"][:10]
    return row


if __name__ == "__main__":
    sizes = [int(x) for x in sys.argv[1:]] or [1, 2, 3]
    report = []
    for N in sizes:
        row = run(N, 10)
        report.append(row)
        print(json.dumps(row), flush=True)
    out = HERE / ("census" + os.environ.get("CTRL", "") + "-N" + "-".join(map(str, sizes)) + ".json")
    out.write_text(json.dumps(report, indent=1) + "\n")
