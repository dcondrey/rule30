"""Control replays for route p3-scope (Rule 30 against Rules 90, 150, 210).

Everything is built from the rule table g(q, r) alone so that the same code
runs for every rule of the form p XOR g(q, r).  Bit conventions follow
RESULTS-p3-itinerary-conjugacy.md: low bits first, G(x)_j = x_j XOR g(x_(j-1),
x_(j-2)), H = G >> 2, Phi(x) = sum_t (H^t x mod 4) 4^t.

Run: uv run --no-project python experiments/rule30/rule90-filter/p3_control_mealy.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

RULES = {
    30: lambda q, r: q | r,
    90: lambda q, r: r,
    150: lambda q, r: q ^ r,
    210: lambda q, r: (1 - q) & r,
}
CONTROL_LABEL = {30: "target", 90: "linear", 150: "linear", 210: "nonlinear"}
PREC = 96  # bits kept for 2-adic maps (enough for 40 base-four digits)
MASK = (1 << PREC) - 1


def bit(x: int, j: int) -> int:
    return (x >> j) & 1 if j >= 0 else 0


def G(rule: int, x: int) -> int:
    g = RULES[rule]
    out = 0
    for j in range(PREC):
        out |= (bit(x, j) ^ g(bit(x, j - 1), bit(x, j - 2))) << j
    return out


def H(rule: int, x: int) -> int:
    g = RULES[rule]
    out = 0
    for j in range(PREC - 2):
        out |= (bit(x, j + 2) ^ g(bit(x, j + 1), bit(x, j))) << j
    return out


def phi(rule: int, x: int, digits: int) -> list[int]:
    out = []
    for _ in range(digits):
        out.append(x & 3)
        x = H(rule, x)
    return out


def singleton_rows(rule: int, steps: int) -> list[list[int]]:
    """rows[t][t + i] = s(t, i) for |i| <= t."""
    g = RULES[rule]
    rows = [[1]]
    for t in range(steps):
        r = [0, 0] + rows[-1] + [0, 0]
        nxt = [r[k - 1] ^ g(r[k], r[k + 1]) for k in range(1, len(r) - 1)]
        rows.append(nxt)
    return rows


def cell(rows, t: int, i: int) -> int:
    return rows[t][t + i] if -t <= i <= t else 0


def state_map(rule: int, e: int):
    """The map y -> H(4y + e), as a function on PREC-bit integers.

    Every K state is of this form (state = emitted digit e); e = 0 is A = G.
    """
    g = RULES[rule]
    e0, e1 = e & 1, (e >> 1) & 1

    def s(y: int) -> int:
        out = G(rule, y)
        out ^= g(e1, e0)  # bit 0 correction
        out ^= (g(bit(y, 0), e1) ^ g(bit(y, 0), 0)) << 1  # bit 1 correction
        return out

    return s


def state_signature(rule: int, e: int) -> tuple[int, int, int]:
    """(bit0 constant, bit1 correction at y0=0, at y0=1)."""
    g = RULES[rule]
    e0, e1 = e & 1, (e >> 1) & 1
    return (g(e1, e0), g(0, e1) ^ g(0, 0), g(1, e1) ^ g(1, 0))


def run_mealy(rule: int, start_e: int, digits: list[int]) -> tuple[list[int], list[int]]:
    """Output-driven Mealy machine: state e, read d, emit P_e(d) = s_e(d) mod 4,
    next state = emitted digit.  Returns (outputs, states visited)."""
    e = start_e
    outs, states = [], [e]
    for d in digits:
        out = state_map(rule, e)(d) & 3
        outs.append(out)
        e = out
        states.append(e)
    return outs, states


def main() -> None:
    rng = random.Random(20260929)
    report: dict = {}
    steps = 2100  # 32 << 6 residual samples for the ARM6 replay
    for rule in (30, 90, 150, 210):
        R: dict = {"label": CONTROL_LABEL[rule]}
        rows = singleton_rows(rule, steps)
        center = [cell(rows, t, 0) for t in range(steps + 1)]
        R["center_prefix"] = "".join(map(str, center[:40]))

        # (a) G^L(1) is the exact comoving row: bit j = s(L, L-j).
        x = 1
        ok = True
        for L in range(0, 44):  # width 2L+1 < PREC
            for j in range(0, 2 * L + 1):
                if bit(x, j) != cell(rows, L, L - j):
                    ok = False
            x = G(rule, x)
        R["G_power_is_exact_row"] = ok

        # (b) right-edge digit d(L) = s(L,L) + 2 s(L,L-1): the generator at time L.
        dseq = [cell(rows, L, L) + 2 * cell(rows, L, L - 1) for L in range(0, 64)]
        R["edge_digit_sequence"] = dseq[:16]
        R["edge_digits_used"] = sorted(set(dseq))

        # (c) digit correspondence c_(2h+e) = bit_e(digit_(h-1)(Phi(sigma^2 G^(h+1+e)(1)))).
        mism = 0
        checked = 0
        for h in range(1, 41):
            for e in (0, 1):
                L = h + 1 + e
                y = 1
                for _ in range(L):
                    y = G(rule, y)
                y >>= 2
                d = phi(rule, y, h)[h - 1]
                if ((d >> e) & 1) != center[2 * h + e]:
                    mism += 1
                checked += 1
        R["digit_correspondence"] = {"checked": checked, "mismatches": mism}

        # (d) single-generator form: is sigma^2 G^L(1) == B0^L(0) with B0 = G XOR 1?
        b = 0
        y = 1
        single = True
        first_fail = None
        for L in range(1, 44):
            b = G(rule, b) ^ 1
            y = G(rule, y)
            if (b & MASK) != ((y >> 2) & MASK):
                single = False
                first_fail = first_fail or L
        R["single_generator_B0_equals_truncated_orbit"] = single
        R["single_generator_first_failure_L"] = first_fail

        # (e) F-duplication identity H F = R B0, F(x)=2x+(x mod 2).
        g = RULES[rule]
        R["F_duplication_identity_HF_eq_RB0"] = g(1, 1) == g(1, 0) and g(0, 0) == g(0, 0)
        fails = 0
        for _ in range(200):
            xx = rng.getrandbits(60)
            F = 2 * xx + (xx & 1)
            if (H(rule, F) & ((1 << 58) - 1)) != (((G(rule, xx) ^ 1) >> 1) & ((1 << 58) - 1)):
                fails += 1
        R["F_duplication_random_failures"] = fails

        # (f) the output-driven Mealy machine: verify Phi(s_e(x)) == K_e(Phi(x)).
        fails = 0
        reach: set[int] = set()
        for _ in range(60):
            xx = rng.getrandbits(PREC)
            for e in range(4):
                lhs = phi(rule, state_map(rule, e)(xx), 30)
                rhs, st = run_mealy(rule, e, phi(rule, xx, 30))
                reach.update(st)
                if lhs != rhs:
                    fails += 1
        sigs = {e: state_signature(rule, e) for e in range(4)}
        distinct_states = len(set(sigs.values()))
        affine = {e: sigs[e][1] == sigs[e][2] for e in range(4)}
        R["mealy"] = {
            "conjugacy_failures": fails,
            "state_signatures(bit0const,bit1corr@y0=0,bit1corr@y0=1)": sigs,
            "distinct_states": distinct_states,
            "all_states_affine": all(affine.values()),
            "nonaffine_states": [e for e in range(4) if not affine[e]],
        }
        # states actually entered along the truncated singleton orbit
        y = 1
        orbit_states = set()
        for L in range(0, 200):
            orbit_states.add(cell(rows, L, L) + 2 * cell(rows, L, L - 1))
        R["states_entered_on_singleton_orbit"] = sorted(orbit_states)
        R["orbit_enters_nonaffine_state"] = any(not affine[e] for e in orbit_states)

        # (g) where the OR is read on the orbit: counts of (q,r) reads by class.
        counts = {"(1,0)": 0, "(1,1)": 0, "(0,1)": 0, "(0,0)": 0}
        for t in range(1, 200):
            r = [0, 0] + rows[t - 1] + [0, 0]  # reads feeding row t
            for k in range(1, len(r) - 1):
                counts[f"({r[k]},{r[k+1]})"] += 1
        R["qr_reads_on_orbit_t<200"] = counts

        # (h) ARM6 2-kernel replay on the control centre (LSD-first residual prefixes).
        seq = bytes(center)
        cum: set[bytes] = set()
        res = []
        for depth in range(0, 7):
            stride = 1 << depth
            pref = 32
            rs = {bytes(seq[res_ + stride * i] for i in range(pref)) for res_ in range(stride)}
            cum |= rs
            res.append(len(cum))
        R["arm6_cumulative_residuals_depth0_6"] = res

        # (i) state-transition semigroup: max transient/cycle of s -> F_W(s) over words.
        canon = {e: min(f for f in range(4) if sigs[f] == sigs[e]) for e in range(4)}

        def F_W(W, s):
            _, st = run_mealy(rule, s, W)
            return canon[st[-1]]

        maxmu, maxp = 0, 0
        for n in range(1, 6):
            for w in range(4 ** n):
                W = [(w >> (2 * k)) & 3 for k in range(n)]
                for s in sorted(set(canon.values())):
                    seen = []
                    cur = s
                    while cur not in seen:
                        seen.append(cur)
                        cur = F_W(W, cur)
                    mu = seen.index(cur)
                    p = len(seen) - mu
                    maxmu, maxp = max(maxmu, mu), max(maxp, p)
        R["repeat_transduction_max_transient_cycle"] = [maxmu, maxp]

        # (j) H finite cycles: positive cycles and periods for widths <= 14.
        periods = {}
        for w in range(1, 15):
            best = 0
            for v in range(1 << (w - 1), 1 << w):
                seen = {}
                cur = v
                k = 0
                while cur not in seen:
                    seen[cur] = k
                    cur = H(rule, cur)
                    k += 1
                if cur != 0:
                    best = max(best, k - seen[cur])
            periods[w] = best  # 0 means every orbit of that width dies at 0
        R["H_positive_cycle_max_period_by_width"] = periods
        report[rule] = R

    # Rule 210 vs Rule 90 singleton orbits coincide (no adjacent ones ever).
    r90 = singleton_rows(90, 2000)
    r210 = singleton_rows(210, 2000)
    report["rule210_orbit_equals_rule90_orbit_t<=2000"] = r90 == r210
    report["rule30_first_row_with_11"] = next(
        t for t, row in enumerate(singleton_rows(30, 10)) if "11" in "".join(map(str, row))
    )

    out = Path(__file__).with_name("p3_control_mealy.json")
    out.write_text(json.dumps(report, indent=1, default=str) + "\n")
    for rule, R in report.items():
        print(f"== {rule}")
        if isinstance(R, dict):
            for k, v in R.items():
                print(f"  {k}: {v}")
        else:
            print(f"  {R}")
    print("wrote", out)


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
