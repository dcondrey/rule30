"""Radix-k tightness families for H_sharp(k,N)=k^(N-2), P_sharp(k,N)=k^(N-1)*L_k(N).

Machines (N states, root loop on digit 0):
  onset:   [n < k^(N-2)]         digit counter then sink
  power:   [k^(N-1) | n]         trailing-zero counter saturating at N-1
  residue: [d | n]               d<=N, gcd(d,k)=1, d states
Exact checks: LSD product on the reversed machine (radix_census.differs).
Also: minimal DFAO size of [p | n] versus a+d (a least with e | k^a, p=e*d).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from radix_census import differs, sharp, split_period  # noqa: E402
from radix_census import reverse, value  # noqa: E402

HERE = Path(__file__).resolve().parent
RANGE = 1 << 14


def onset_machine(k, N):
    sink = N - 1
    delta = [None] * N
    delta[0] = (0,) + (1 if N > 2 else sink,) * (k - 1)
    for j in range(1, N - 1):
        delta[j] = ((j + 1) if j < N - 2 else sink,) * k
    delta[sink] = (sink,) * k
    return tuple(delta), tuple([1] * (N - 1) + [0]), lambda n: int(n < k ** (N - 2))


def power_machine(k, N):
    top = N - 1

    def idx(t):
        return 0 if t == top else t + 1
    delta = [None] * N
    for t in range(N):
        delta[idx(t)] = (idx(min(t + 1, top)),) + (idx(0),) * (k - 1)
    out = [0] * N
    out[0] = 1
    return tuple(delta), tuple(out), lambda n: int(n % k ** (N - 1) == 0)


def residue_machine(k, m):
    delta = tuple(tuple((k * r + d) % m for d in range(k)) for r in range(m))
    return delta, tuple(int(r == 0) for r in range(m)), lambda n: int(n % m == 0)


def is_period(vals, p):
    return all(vals[n] == vals[n + p] for n in range(1, RANGE - p))


def check(delta, output, formula):
    assert delta[0][0] == 0
    assert all(value(delta, output, n) == formula(n) for n in range(RANGE))


def primes(m):
    return [p for p in range(2, m + 1) if m % p == 0 and all(p % q for q in range(2, p))]


def minimal_size(k, p):
    delta = [tuple((k * r + d) % p for d in range(k)) for r in range(p)]
    cls = [int(r == 0) for r in range(p)]
    while True:
        ids = {}
        new = [ids.setdefault((cls[r],) + tuple(cls[delta[r][d]] for d in range(k)), len(ids))
               for r in range(p)]
        if len(set(new)) == len(set(cls)):
            return len(set(cls))
        cls = new


def main(bases=(3, 4, 5, 6, 7), top=8):
    rows = []
    for k in bases:
        for N in range(2, top + 1):
            H, P = sharp(k, N)
            ex = max(0, N - 2)
            row = dict(base=k, N=N, H_sharp=H, P_sharp=P)
            d, o, f = onset_machine(k, N)
            check(d, o, f)
            rd, ro = reverse(d, o)
            m = k ** (N - 2) - 1
            row["onset"] = dict(states=len(d), equality_holds_from_H_sharp=not differs(rd, ro, k, ex, P),
                                violates_below=value(d, o, m) != value(d, o, m + P))
            per = {}
            machines = [("k^(N-1)", *power_machine(k, N))]
            for q in primes(P):
                if math.gcd(q, k) == 1:
                    qk = 1
                    while qk * q <= N:
                        qk *= q
                    machines.append((f"{q}^j={qk}", *residue_machine(k, qk)))
            for name, dl, ou, fo in machines:
                check(dl, ou, fo)
                assert len(dl) <= N
                r, rr = reverse(dl, ou)
                least = k ** (N - 1) if name == "k^(N-1)" else int(name.split("=")[1])
                vals = [value(dl, ou, n) for n in range(RANGE)]
                if least * 4 <= RANGE:
                    assert is_period(vals, least) and all(not is_period(vals, least // q) for q in primes(least))
                fails = {}
                for q in primes(P):
                    fails[str(q)] = differs(r, rr, k, ex, P // q)
                per[name] = dict(states=len(dl), least_tail_period=least,
                                 holds_at_P_sharp=not differs(r, rr, k, ex, P), fails_at_P_over_q=fails)
            # every prime q | P_sharp must be hit by some machine that fails at P/q
            covered = {q for q in primes(P)
                       if any(v["fails_at_P_over_q"][str(q)] for v in per.values())}
            row["period_machines"] = per
            row["all_primes_of_P_covered"] = covered == set(primes(P))
            row["ok"] = (row["onset"]["equality_holds_from_H_sharp"] and row["onset"]["violates_below"]
                         and row["all_primes_of_P_covered"]
                         and all(v["holds_at_P_sharp"] for v in per.values()))
            rows.append(row)
            print(json.dumps({x: row[x] for x in ("base", "N", "H_sharp", "P_sharp", "ok")}), flush=True)
    assert all(r["ok"] for r in rows)
    (HERE / "radix-families.json").write_text(json.dumps(rows, indent=1) + "\n")

    pairs = []
    for k in (3, 4, 5, 6, 10):
        for p in range(1, 1201):
            E, D, a = split_period(p, k)
            pairs.append(dict(base=k, p=p, e=E, d=D, a=a, minimal_states=minimal_size(k, p)))
    lo = [r for r in pairs if r["minimal_states"] < r["a"] + r["d"]]
    eq = [r for r in pairs if r["minimal_states"] == r["a"] + r["d"]]
    gt = [r for r in pairs if r["minimal_states"] > r["a"] + r["d"]]
    (HERE / "radix-pair-sizes.json").write_text(json.dumps(pairs, indent=1) + "\n")
    print(json.dumps(dict(periods=len(pairs), below_bound=len(lo), equal=len(eq), above=len(gt),
                          above_examples=gt[:12])))


if __name__ == "__main__":
    main()
