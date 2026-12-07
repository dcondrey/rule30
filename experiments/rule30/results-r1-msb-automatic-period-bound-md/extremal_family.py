"""Explicit N-state MSB machines that attain the sharp onset and period.

Exact checks use the LSD addition product from msb_period_sharp_audit.differs
on the reversed machine; formulas are compared with the machine directly.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
R1 = Path(__file__).resolve().parents[1] / "r1-isolated-column"
sys.path.insert(0, str(R1))
from msb_period_sharp_audit import differs, reverse  # noqa: E402

HERE = Path(__file__).resolve().parent
FORMULA_RANGE = 1 << 16


def value(delta, output, n):
    q = 0
    for bit in bin(n)[2:] if n else "":
        q = delta[q][int(bit)]
    return output[q]


def onset_machine(N):
    """[n < 2^(N-2)] with N states (N>=2): counts digits, then a sink."""
    sink = N - 1
    delta = [None] * N
    delta[0] = (0, 1 if N > 2 else sink)
    for j in range(1, N - 1):
        delta[j] = (j + 1 if j < N - 2 else sink,) * 2
    delta[sink] = (sink, sink)
    output = tuple([1] * (N - 1) + [0])
    return tuple(delta), output, lambda n: int(n < 2 ** (N - 2))


def pow2_machine(N):
    """[2^(N-1) | n] with N states: trailing-zero count, root = saturated."""
    top = N - 1
    # state index: root 0 = saturated; k in 1..N-1 = trailing zeros k-1
    def idx(t):
        return 0 if t == top else t + 1
    delta = [None] * N
    for t in range(N):
        delta[idx(t)] = (idx(min(t + 1, top)), idx(0))
    output = [0] * N
    output[0] = 1
    return tuple(delta), tuple(output), lambda n: int(n % 2 ** (N - 1) == 0)


def odd_machine(b):
    """[b | n] with b states."""
    delta = tuple(((2 * r) % b, (2 * r + 1) % b) for r in range(b))
    output = tuple(int(r == 0) for r in range(b))
    return delta, output, lambda n: int(n % b == 0)


def sharp(N):
    return 2 ** max(0, N - 2), 2 ** (N - 1) * math.lcm(*range(1, N + 1, 2))


def window_period(delta, output, claimed):
    """claimed is a period and no proper divisor is, on n in [1, FORMULA_RANGE)."""
    vals = [value(delta, output, n) for n in range(FORMULA_RANGE)]
    def is_period(p):
        return all(vals[n] == vals[n + p] for n in range(1, FORMULA_RANGE - p))
    assert is_period(claimed)
    return all(not is_period(claimed // q) for q in primes(claimed))


def primes(m):
    return [p for p in range(2, m + 1) if m % p == 0 and all(p % q for q in range(2, p))]


def check_machine(name, N, delta, output, formula):
    assert len(delta) <= N and delta[0][0] == 0
    assert all(value(delta, output, n) == formula(n) for n in range(FORMULA_RANGE))
    return reverse(delta, output)


def main(top=14):
    rows = []
    for N in range(2, top + 1):
        H, P = sharp(N)
        row = dict(N=N, H_sharp=H, P_sharp=P)
        # onset optimality
        delta, output, f = onset_machine(N)
        rd, ro = check_machine("onset", N, delta, output, f)
        m = 2 ** (N - 2) - 1
        row["onset_machine"] = dict(
            states=len(delta),
            equality_from_H_sharp_fails=differs(rd, ro, H, P)[0],
            last_violation=m,
            u_at_last=value(delta, output, m),
            u_at_last_plus_P=value(delta, output, m + P),
            below_H_sharp_fails=value(delta, output, m) != value(delta, output, m + P),
        )
        # period optimality: every prime power of P_sharp is a tail period
        periods = {}
        dp, op, fp = pow2_machine(N)
        rdp, rop = check_machine("pow2", N, dp, op, fp)
        assert not differs(rdp, rop, H, P)[0]
        assert window_period(dp, op, 2 ** (N - 1))
        periods["2^(N-1)"] = dict(states=len(dp), least_tail_period=2 ** (N - 1),
                                  shift_P_over_2_fails=differs(rdp, rop, H, P // 2)[0])
        odd = P // 2 ** (N - 1)
        for q in primes(odd):
            qk = 1
            while qk * q <= N:
                qk *= q
            d, o, fq = odd_machine(qk)
            r, ro2 = check_machine("odd", N, d, o, fq)
            assert not differs(r, ro2, H, P)[0]
            assert window_period(d, o, qk)
            periods[f"{q}^k={qk}"] = dict(
                states=len(d), least_tail_period=qk,
                shift_P_over_q_fails=differs(r, ro2, H, P // q)[0])
        row["period_machines"] = periods
        ok = (row["onset_machine"]["equality_from_H_sharp_fails"] is False
              and row["onset_machine"]["below_H_sharp_fails"]
              and all(v.get("shift_P_over_2_fails", v.get("shift_P_over_q_fails")) for v in periods.values()))
        row["all_claims_hold"] = ok
        rows.append(row)
        print(json.dumps(row), flush=True)
    assert all(r["all_claims_hold"] for r in rows)
    (HERE / "extremal-family.json").write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 14)
