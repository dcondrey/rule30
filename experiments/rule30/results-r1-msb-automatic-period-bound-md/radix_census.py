"""Radix-k sharp constants: census, and the tightness families.

Conjectured sharp pair for radix k and N states (derived from the radix proof's
M>=a+d, d coprime to k, e | k^a):
    H_sharp(k,N) = k^max(0,N-2)
    P_sharp(k,N) = k^(N-1) * lcm{ d<=N : gcd(d,k)=1 }
Classification of eventual periodicity: reversal + the repo's radix LSD checker
(independent of the MSB proof). The sharp equality is tested by an LSD addition
product with the sharp onset and period.
"""
from __future__ import annotations

import itertools
import json
import math
import random
import sys
from collections import deque
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
R1 = Path(__file__).resolve().parents[1] / "r1-isolated-column"
sys.path.insert(0, str(R1))
from radix_automatic_period_bound import digits, lsd_classification, reverse, value  # noqa: E402

HERE = Path(__file__).resolve().parent


def sharp(k, N):
    coprime = [d for d in range(1, N + 1) if math.gcd(d, k) == 1]
    return k ** max(0, N - 2), k ** (N - 1) * math.lcm(*coprime)


def differs(rd, ro, k, onset_exp, period):
    """Exact: exists n>=k^onset_exp with u(n)!=u(n+period)? (LSD, padded)."""
    fixed = tuple(reversed(digits(period, k)))
    cap = max(onset_exp + 1, len(fixed))
    initial = (0, 0, 0, 0, False)
    seen, todo = {initial}, deque([initial])
    while todo:
        q, r, carry, pos, large = todo.popleft()
        if pos == cap and carry == 0 and large and ro[q] != ro[r]:
            return True
        const = fixed[pos] if pos < len(fixed) else 0
        for d in range(k):
            total = d + const + carry
            nxt = (rd[q][d], rd[r][total % k], total // k, min(pos + 1, cap),
                   large or (d != 0 and pos >= onset_exp))
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return False


def minimize(delta, output):
    n, k = len(delta), len(delta[0])
    cls = list(output)
    while True:
        ids = {}
        new = [ids.setdefault((cls[q],) + tuple(cls[delta[q][d]] for d in range(k)), len(ids))
               for q in range(n)]
        if len(set(new)) == len(set(cls)):
            break
        cls = new
    md = {}
    for q in range(n):
        md.setdefault(cls[q], (tuple(cls[delta[q][d]] for d in range(k)), output[q]))
    order, seen = [cls[0]], {cls[0]}
    for c in order:
        for r in md[c][0]:
            if r not in seen:
                seen.add(r)
                order.append(r)
    idx = {c: i for i, c in enumerate(order)}
    return tuple(tuple(idx[r] for r in md[c][0]) for c in order)


def tail_states(delta, lo=120, hi=240):
    k = len(delta[0])
    cur = {delta[0][d] for d in range(1, k)}
    out = set()
    for i in range(1, hi):
        if i >= lo:
            out |= cur
        cur = {delta[q][d] for q in cur for d in range(k)}
    return out


def split_period(p, k):
    """p = e*d, e made of primes dividing k, gcd(d,k)=1; a = least a with e | k^a."""
    e, d = 1, p
    g = math.gcd(d, k)
    while g > 1:
        d //= g
        e *= g
        g = math.gcd(d, k)
    a = 0
    while (k ** a) % e:
        a += 1
    return e, d, a


def analyse(job):
    delta, output = job
    N, k = len(delta), len(delta[0])
    H, P = sharp(k, N)
    onset_exp = max(0, N - 2)
    rd, ro = reverse(delta, output)
    exact = lsd_classification(rd, ro)
    bad = differs(rd, ro, k, onset_exp, P)
    rec = dict(periodic=exact, problems=[])
    if exact == bad:
        rec["problems"].append("classification mismatch")
    if not exact:
        return rec
    vals = [value(delta, output, n) for n in range(H + 2 * P + 1)]
    onset = H
    while onset > 0 and vals[onset - 1] == vals[onset - 1 + P]:
        onset -= 1
    period = next(p for p in range(1, P + 1)
                  if P % p == 0 and all(vals[n] == vals[n + p] for n in range(onset, onset + P)))
    e, d, a = split_period(period, k)
    md = minimize(delta, output)
    M = len(tail_states(md))
    rec.update(onset=onset, period=period, e=e, d=d, a=a, n_min=len(md), M=M)
    if not (a + d <= M <= len(md) <= N):
        rec["problems"].append("a+d<=M<=n fails")
    if P % period:
        rec["problems"].append("period does not divide P_sharp")
    return rec


def tables(k, N, sample, seed):
    rng = random.Random(seed)
    if not sample:
        for rest in itertools.product(range(N), repeat=k * N - 1):
            flat = (0,) + rest
            delta = tuple(tuple(flat[k * q:k * q + k]) for q in range(N))
            order, seen = [0], {0}
            for q in order:
                for r in delta[q]:
                    if r not in seen:
                        seen.add(r)
                        order.append(r)
            if len(order) == N and order == sorted(order):
                yield delta
    else:
        while sample:
            flat = (0,) + tuple(rng.randrange(N) for _ in range(k * N - 1))
            delta = tuple(tuple(flat[k * q:k * q + k]) for q in range(N))
            seen, order = {0}, [0]
            for q in order:
                for r in delta[q]:
                    if r not in seen:
                        seen.add(r)
                        order.append(r)
            if len(order) == N:
                sample -= 1
                yield delta


def run(k, N, sample=0, seed=20260919):
    jobs = [(delta, out) for delta in tables(k, N, (sample + 2 ** N - 1) // 2 ** N, seed)
            for out in itertools.product((0, 1), repeat=N)]
    if sample:
        jobs = jobs[:sample]
    with Pool(10) as pool:
        res = pool.map(analyse, jobs, chunksize=64)
    H, P = sharp(k, N)
    row = dict(base=k, N=N, H_sharp=H, P_sharp=P, tested=len(jobs), exhaustive=not sample,
               periodic=sum(r["periodic"] for r in res), problems=sum(bool(r["problems"]) for r in res),
               max_onset=max((r["onset"] for r in res if r["periodic"]), default=0),
               periods=sorted({r["period"] for r in res if r["periodic"]}))
    row["lcm_periods"] = math.lcm(*row["periods"]) if row["periods"] else 1
    row["examples"] = [(j, r["problems"]) for j, r in zip(jobs, res) if r["problems"]][:5]
    return row


if __name__ == "__main__":
    k, N = int(sys.argv[1]), int(sys.argv[2])
    sample = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    row = run(k, N, sample)
    print(json.dumps(row), flush=True)
    tag = f"k{k}-N{N}" + (f"-sample{sample}" if sample else "")
    (HERE / f"radix-census-{tag}.json").write_text(json.dumps(row, indent=1) + "\n")
