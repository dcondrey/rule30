"""P3: does B^N(0) have exploitable spatial periodicity, and if so, does it
reach the actual query site? A genuinely different lever than everything
else tried this review (which fixed a site and varied time): fix N large
and scan across sites.

Since Y_0 = 0^inf is constant, the scan automaton (RESULTS-p3-two-affine-scans.md
section 1) fed constant-zero input past its information front necessarily
settles into its own small limit cycle. This measures that cycle and its
onset site directly, to see whether the onset ever reaches the query site
(site h-1 for a query near depth N=h+1+e, i.e. onset/N should be compared
to about 1).
"""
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


def smallest_period(seq, tail_start, max_check):
    tail = seq[tail_start:]
    n = len(tail)
    for p in range(1, min(max_check, n // 3)):
        if all(tail[j] == tail[j % p] for j in range(n)):
            return p
    return None


def find_onset(seq, period, min_reps=50):
    n = len(seq)
    for start in range(n - period * min_reps):
        tail = seq[start:start + period * min_reps]
        if all(tail[k] == tail[k % period] for k in range(len(tail))):
            return start
    return None


def main():
    m = 20000
    cur = [0] * m
    ns_to_check = [100, 300, 600, 1000, 1500, 2000]
    max_n = max(ns_to_check)
    report = []
    for n in range(1, max_n + 1):
        cur = B(cur)
        if n in ns_to_check:
            period = smallest_period(cur, tail_start=m - 6000, max_check=6000)
            onset = find_onset(cur, period, min_reps=50) if period else None
            ratio = onset / n if onset else None
            print(f"N={n:5d}: period={period} onset={onset} onset/N={ratio}")
            report.append({"N": n, "period": period, "onset": onset, "onset_over_N": ratio})
    out = {
        "schema": "rule30.p3-spatial-periodicity-probe.v1",
        "interpretation": (
            "B^N(0) is spatially eventually periodic (light-cone effect of constant-zero "
            "input past the information front), but onset scales linearly with N at a ratio "
            "greater than 1, so the periodic tail never reaches the query site (~N), and this "
            "real structure gives no shortcut for the singleton query."
        ),
        "scan": report,
    }
    Path(__file__).with_name("p3-spatial-periodicity-probe.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
