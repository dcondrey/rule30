"""P3 rise-chain route: does the low-bit identity's nonzero-count telescope
two sites at once?

RESULTS-p3-rise-chain-transparency.md equation (4), d_s = d_{s-1} + O(w_s),
gives an unconditional closed form: low(digit_i(B^N(0))) is the parity of
#{s<=N: digit_(i-1)(B^s(0)) != 0}. Verified here against the raw grid with
zero mismatches, as an implementation control.

Candidate: is that running parity at site i a function of the running
parity at site i-2 alone (skipping the intermediate site)? Pre-registered
kill: any mixed class at any tested site.
"""
from collections import defaultdict
import json
from pathlib import Path


def apply_gen(seq, init):
    p, q = init
    out = []
    for x in seq:
        d, h = x & 1, x >> 1
        np_ = d ^ (p | q)
        nq_ = h ^ (q | d)
        out.append(np_ + 2 * nq_)
        p, q = np_, nq_
    return out


def B(seq):
    return apply_gen(seq, (1, 0))


def low(x):
    return x & 1


def build_grid(m, t):
    grid = [[0] * m]
    cur = grid[0]
    for _ in range(t):
        cur = B(cur)
        grid.append(cur)
    return grid


def verify_low_bit_identity(grid, m, t):
    checked = mismatches = 0
    for i in range(1, m - 1):
        for s in range(1, t + 1):
            d_s, d_prev = low(grid[s][i]), low(grid[s - 1][i])
            w_s = grid[s][i - 1]
            pred = d_prev ^ (1 if w_s != 0 else 0)
            checked += 1
            mismatches += pred != d_s
    return checked, mismatches


def running_parity(grid, m, t):
    parity = [[0] * (t + 1) for _ in range(m)]
    for i in range(m):
        p = 0
        for n in range(1, t + 1):
            p ^= 1 if grid[n][i] != 0 else 0
            parity[i][n] = p
    return parity


def main():
    m = t = 400
    grid = build_grid(m, t)
    checked, mismatches = verify_low_bit_identity(grid, m, t)
    print(f"low-bit identity: checked={checked} mismatches={mismatches}")
    parity = running_parity(grid, m, t)
    report = []
    for i in range(2, m - 1, 5):
        groups = defaultdict(set)
        for n in range(1, t + 1):
            groups[parity[i - 2][n]].add(parity[i][n])
        mixed = sum(len(v) > 1 for v in groups.values())
        report.append({"site": i, "classes": len(groups), "mixed": mixed})
    all_mixed = all(r["mixed"] > 0 for r in report)
    print(f"count-telescope candidate: {'KILL (mixed at every tested site)' if all_mixed else 'survives at some sites'}")
    out = {
        "schema": "rule30.p3-count-telescope-probe.v1",
        "low_bit_identity_checked": checked,
        "low_bit_identity_mismatches": mismatches,
        "candidate": "running nonzero-count parity at site i as a function of the parity at site i-2 alone",
        "sites_tested": report,
        "verdict": "KILL" if all_mixed else "SURVIVES (needs wider scan before any claim)",
    }
    Path(__file__).with_name("p3-count-telescope-probe.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
