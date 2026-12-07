"""D_N(h)/(N-h) at dyadic lags h = 2^a - 2^b on the actual Rule 30 centre trace.

Pre-registered in PREREGISTRATION-p2-dyadic-lag-seed-estimate.md.

r30-sdc-dyadic-hypothesis-suffices needs liminf_N D_N(h)/(N-h) >= 1/2 for every h in
D = {2^a - 2^b}. p2-sparse-difference-correlations-audit.json says in its own status field
"no Rule 30 seed estimate"; this supplies it. It can only KILL: no finite N establishes a
liminf, so ratios at or above 1/2 confirm nothing.

The same pass also evaluates the source document's weaker aggregate alternative (3),
limsup_N (1/N) sum_(0<=i<j<m) C_N(2^j-2^i) <= 0 for an unbounded set of m, from the same
D_N(h) via C_N(h) = (N-h) - 2 D_N(h). Every threshold here carries the sampling floor it is
read against, which the registered per-lag kill did not.

Thin companion; p2_sparse_difference_correlations_audit.py is not edited and its artifact's
recorded source_sha256 does not move.
"""
import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TRACE = ROOT / "experiments/rule30-subword-extended/rule30_center_8388608.bin"
PREFIXES = (1 << 20, 1 << 21, 1 << 22, 1 << 23)


def rule30_centre(n):
    """Centre column of the lone seed, computed here, used to validate the stored trace."""
    w = 2 * n + 3
    row = np.zeros(w, dtype=np.uint8)
    row[w // 2] = 1
    out = np.empty(n, dtype=np.uint8)
    for t in range(n):
        out[t] = row[w // 2]
        l, c, r = np.roll(row, 1), row, np.roll(row, -1)
        row = l ^ (c | r)
    return out


def rule90_centre(n):
    w = 2 * n + 3
    row = np.zeros(w, dtype=np.uint8)
    row[w // 2] = 1
    out = np.empty(n, dtype=np.uint8)
    for t in range(n):
        out[t] = row[w // 2]
        row = np.roll(row, 1) ^ np.roll(row, -1)
    return out


def ratios(bits, lags, prefixes):
    out = {}
    for h in lags:
        row = {}
        for N in prefixes:
            if h > N // 2:
                continue
            d = int(np.count_nonzero(bits[:N - h] != bits[h:N]))
            row[N] = Fraction(d, N - h)
        out[h] = row
    return out


def fibonacci_word(n):
    """Sturmian control: aperiodic, uniquely ergodic, exact letter frequencies to infinity.

    The periodic and Rule 90 controls are both degenerate in h -- Rule 90's centre column is 1
    at t=0 and 0 after, so D_n(h) = 1 at EVERY lag and the control cannot detect a lag-indexing
    error. This one can: its D-ratio varies with h, which is asserted below. It is also the only
    control that is aperiodic while still having exact uniform averages, which is the regime P2
    itself lives in.
    """
    s = [0]
    while len(s) < n:
        s = [x for c in s for x in ((0, 1) if c == 0 else (0,))]
    return np.array(s[:n], dtype=np.int8)


def aggregate(bits, N, m_max):
    """The source document's alternative (3), read off the same D_N(h).

    C_N(h) = (N-h) - 2 D_N(h). Under a Bernoulli(1/2) null D_N(h) is Binomial(N-h, 1/2), so
    each C_N(h)/N has sd sqrt(N-h)/N and a sum of k of them has sd sqrt(sum_h (N-h))/N: the
    cross-covariances vanish exactly, since E[z_t z_(t+h) z_s z_(s+h')] = 0 unless h = h' and
    t = s. The floor is reported beside every partial sum because (3) is a limsup: a single N
    cannot confirm it, and the sum's own resolution is the only honest statement about what it
    failed to see.
    """
    # The per-lag table restricts to h <= N/2, since a liminf test wants two prefixes per lag.
    # (3) has no such requirement: its only constraint is h < N, the document's section 1 making
    # C_N(h) identically zero at h >= N. Reusing the table's filtered lags silently dropped 22 of
    # the 276 pairs at m = 24, and those 22 carried 55 percent of the sum. C_N is computed here
    # over the correct set instead of being read off a dict built for a different question.
    cache = {}

    def corr(h):
        if h not in cache:
            d = int(np.count_nonzero(bits[:N - h] != bits[h:N]))
            cache[h] = (N - h) - 2 * d
        return cache[h]

    rows = []
    for m in range(2, m_max + 1):
        pairs = sorted({(1 << j) - (1 << i) for i in range(m) for j in range(i + 1, m)})
        pairs = [h for h in pairs if 0 < h < N]
        if not pairs:
            continue
        total = Fraction(sum(corr(h) for h in pairs), N)
        var = sum(N - h for h in pairs)
        floor = math.sqrt(var) / N
        rows.append({"m": m, "pairs": len(pairs), "sum_over_N": float(total),
                     "null_sd_of_sum_over_N": floor, "z": float(total) / floor,
                     "max_abs_correlation": max(abs(corr(h)) for h in pairs),
                     # The common-mode gain is sqrt(sum_P (N-h) / (N-h0)) and so depends on which
                     # lag it is referenced against; a single number for it is not well defined.
                     "common_mode_gain_vs_smallest_lag": math.sqrt(var / (N - min(pairs))),
                     "common_mode_gain_vs_largest_lag": math.sqrt(var / (N - max(pairs))),
                     "eps_detectable_3sigma_aggregate": 3 / (2 * math.sqrt(var)),
                     "eps_detectable_3sigma_smallest_lag": 3 / (2 * math.sqrt(N - min(pairs)))})
    return rows


def main():
    raw = np.unpackbits(np.fromfile(TRACE, dtype=np.uint8))
    ref = rule30_centre(4096)
    order = "big" if np.array_equal(raw[:4096], ref) else None
    if order is None:
        alt = np.unpackbits(np.fromfile(TRACE, dtype=np.uint8), bitorder="little")
        if np.array_equal(alt[:4096], ref):
            raw, order = alt, "little"
    assert order, "stored trace matches the recomputed Rule 30 centre column under neither bit order"
    bits = raw[:PREFIXES[-1]].astype(np.int8)

    # a must reach 23 for h = 2^22 = 2^23 - 2^22 to be in the set; `range(1, 23)` silently
    # dropped it and the Rule 90 control could not catch the omission (see below).
    lags = sorted({(1 << a) - (1 << b) for a in range(1, 24) for b in range(a)})
    lags = [h for h in lags if 0 < h <= PREFIXES[-1] // 2]
    assert len(lags) == 254, f"the dyadic lag set in [1, 2^22] has 254 elements, not {len(lags)}"

    # Controls: all three must FAIL the hypothesis, or the statistic is not implemented.
    per = np.array(list(map(int, "110100010000")) * (1 << 16), dtype=np.int8)
    per_r = ratios(per, [6, 12], (len(per),))
    r90 = rule90_centre(1 << 18).astype(np.int8)
    r90_lags = [h for h in lags if h <= (1 << 17)]
    r90_r = ratios(r90, r90_lags, (1 << 18,))
    fib = fibonacci_word(1 << 20)
    fib_lags = [h for h in lags if h <= (1 << 19)]
    fib_r = ratios(fib, fib_lags, (1 << 20,))
    fib_vals = [v[1 << 20] for v in fib_r.values()]
    controls = {
        "periodic_110100010000": {str(h): str(v[len(per)]) for h, v in per_r.items()},
        "rule90_max_ratio": str(max(max(v.values()) for v in r90_r.values())),
        "rule90_distinct_mismatch_counts": sorted({int(v[1 << 18] * ((1 << 18) - h))
                                                   for h, v in r90_r.items()}),
        "rule90_is_blind_to_the_lag_set": "D_n(h) = 1 at every one of these lags, so this control "
                                          "cannot detect a wrong lag set; only the Sturmian one can",
        "sturmian_fibonacci": {
            "lags": len(fib_lags), "min": str(min(fib_vals)), "max": str(max(fib_vals)),
            "spread": float(max(fib_vals) - min(fib_vals)),
            "lags_below_one_half": sum(1 for v in fib_vals if v < Fraction(1, 2)),
            "density_of_ones": float(fib.mean()),
            "note": "Aperiodic, uniquely ergodic, exact frequencies to infinity: the density of "
                    "ones is 1/phi^2 = 0.381966 and D(1)/(N-1) = 2/phi^2 = 0.763932 exactly, "
                    "since the word has no 11 factor. It is the only control here that is "
                    "aperiodic while having uniform averages, which is the regime P2 occupies, "
                    "and the only one whose answer moves with h.",
        },
    }
    # (2) quantifies over EVERY h, so a control fails the hypothesis as soon as ONE lag drops
    # below 1/2. Requiring every lag to drop is a stronger and wrong predicate.
    assert all(min(v.values()) < Fraction(1, 2) for v in per_r.values()), "periodic control did not fail"
    assert min(min(v.values()) for v in r90_r.values()) < Fraction(1, 2), "Rule 90 control did not fail"
    assert min(fib_vals) < Fraction(1, 2), "Sturmian control did not fail"
    # The lag-indexing guard the other two controls cannot provide. Rule 90's centre column is 1
    # at t=0 and 0 after, so D_n(h) = 1 at every lag and its ratio is independent of h; the
    # periodic control is evaluated at two lags only. A control whose answer does not move with h
    # cannot detect a wrong lag set, which is how h = 2^22 went missing.
    assert max(fib_vals) - min(fib_vals) > Fraction(1, 20), \
        "the Sturmian control's ratio barely varies with h, so it cannot detect a lag-indexing error"

    rule30 = ratios(bits, lags, PREFIXES)
    killed, eligible = [], 0
    for h, row in rule30.items():
        ns = sorted(row)
        if len(ns) < 2:
            continue
        eligible += 1
        a, b = row[ns[-2]], row[ns[-1]]
        if b < Fraction(1, 2) and a < Fraction(1, 2) and b <= a:
            killed.append(h)
    top = PREFIXES[-1]
    vals = [float(row[max(row)]) for row in rule30.values()]
    # The floor the registered kill lacked: D_N(h) is Binomial(N-h,1/2) under the null, so the
    # ratio has sd 1/(2 sqrt(N-h)) and the kill's "below 1/2" is a coin flip per lag.
    z = {h: (float(row[top]) - 0.5) * 2 * math.sqrt(top - h) for h, row in rule30.items() if top in row}
    below = sum(v < 0 for v in z.values())
    # m reaches 24 so every pair with h < N is covered: 276 of them, not the 254 the per-lag
    # table holds. Beyond m = 24 the pair set is unchanged at this N, every further pair having
    # h >= N and hence C_N(h) = 0, so the statistic is frozen and reporting more rows would
    # suggest a growth that is not there.
    agg = aggregate(bits, top, 24)
    last = agg[-1]
    result = {
        "schema": "rule30.p2-dyadic-lag-seed-estimate.v3",
        "preregistration": "PREREGISTRATION-p2-dyadic-lag-seed-estimate.md",
        "trace": str(TRACE.relative_to(ROOT)), "bit_order": order,
        "validated_against_recomputed_centre_column_bits": 4096,
        "controls_that_must_fail_the_hypothesis": controls,
        "lags_tested": len(lags), "prefixes": list(PREFIXES),
        "killed_lags": killed,
        "registered_kill_is_uncalibrated": {
            "fired_at_lags": len(killed), "of_eligible": eligible, "of_all_lags": len(lags),
            "eligibility": "the kill compares the two largest prefixes, so a lag needs h <= N/2 at "
                           "two of them; lags above 2^21 are reported at N = 2^23 only and can "
                           "never fire it",
            "per_lag_null_sd_of_ratio": 0.5 / math.sqrt(top - max(lags)),
            "z_min": min(z.values()), "z_max": max(z.values()),
            "expected_max_abs_z_two_sided": math.sqrt(2 * math.log(2 * len(z))),
            "lags_with_ratio_below_one_half": below, "expected_below_one_half": len(z) / 2,
            "note": "The kill named no magnitude, so it fires on the sign of a mean-zero "
                    "statistic. Every observed z is inside the range these null samples produce, "
                    "and the below-half count is at chance. Recorded as a design error in the "
                    "registration, not rescoped after the fact.",
        },
        "registered_control_deviation": {
            "registered": "preregistration section 4 control 1 requires reproducing {6: 1/3, 12: 1}",
            "reported": {str(h): str(v[len(per)]) for h, v in per_r.items()},
            "note": "The h=12 half is not reproduced and the difference is a statistic mismatch, "
                    "not a disagreement: the prior audit records C-densities and this script "
                    "reports D-ratios, linked by C = (n-h) - 2D. At h=6 the two agree only "
                    "because 1/3 is the fixed point of x -> 1 - 2x, so that agreement was a "
                    "coincidence and not the cross-check the registration intended. Disclosed "
                    "here; the registration is left as written.",
        },
        "largest_prefix_ratio_min": min(vals), "largest_prefix_ratio_max": max(vals),
        "aggregate_alternative_3": {
            "statement": "limsup_N (1/N) sum_(0<=i<j<m) C_N(2^j-2^i) <= 0 for an unbounded set of m",
            "at_prefix": top, "partial_sums": agg,
            "max_abs_sum_over_N": max(abs(r["sum_over_N"]) for r in agg),
            "max_abs_z": max(abs(r["z"]) for r in agg),
            "power_against_common_mode_bias": {
                "model": "D_N(h)/(N-h) = 1/2 - eps at EVERY lag of the pair set simultaneously",
                "per_lag_abs_z": "2 eps sqrt(N-h)",
                "aggregate_abs_z": "2 eps sqrt(sum_pairs (N-h))",
                "gain_is_lag_dependent": "sqrt(sum_pairs (N-h) / (N-h0)) varies with the reference "
                                         "lag h0; see the per-m gain range, and note it is NOT "
                                         "sqrt(k), which would need every N-h equal",
                "at_m_24": {k: last[k] for k in (
                    "pairs", "common_mode_gain_vs_smallest_lag", "common_mode_gain_vs_largest_lag",
                    "eps_detectable_3sigma_aggregate", "eps_detectable_3sigma_smallest_lag",
                    "max_abs_correlation")},
            },
            "note": "Two directions, and they are opposite. Against a COMMON-MODE bias present at "
                    "every lag, the aggregate pools the signals linearly while the null sd grows "
                    "only in quadrature, so it is more sensitive than any single lag by "
                    "sqrt(sum_pairs (N-h)/(N-h0)), a factor that depends on the reference lag. "
                    "Against a bias localized to ONE lag it is LESS sensitive by exactly the same "
                    "factor, that lag's signal being pooled with the others' noise. Hypothesis (2) "
                    "fails if a single h fails, so the per-lag test is the correct instrument for "
                    "(2) and this aggregate for (3); a single lag failing does NOT refute (3), "
                    "since other lags may cancel it. A clean aggregate therefore does not certify "
                    "(2) UNIFORMLY over alternatives, though against the common-mode class "
                    "specifically it is the sharper of the two tests. Neither constrains a limsup "
                    "at any finite N. A sign-agnostic triangle bound k max|C_N|/N is available but "
                    "is the wrong tool, (3) being one-sided: it discards the signs the statement is "
                    "about. At fixed m that bound tends to 0 anyway, k being constant in N.",
        },
        "ratios": {str(h): {str(N): str(v) for N, v in row.items()} for h, row in rule30.items()},
        "scope": "One trace, one statistic, four prefixes. Can only kill; ratios at or above 1/2 "
                 "confirm nothing, since no finite N establishes a liminf. The per-lag resolution "
                 "floor is 1/(2 sqrt(N-h)), so a liminf below 1/2 by less than that is invisible "
                 "here and this run does not distinguish the hypothesis from its negation.",
    }
    (Path(__file__).parent / "p2-dyadic-lag-seed-estimate.json").write_text(json.dumps(result, indent=2) + "\n")
    print("bit order:", order, "| lags:", len(lags), "| controls:", controls)
    print("KILLED LAGS:", len(killed), "of", eligible, "eligible (%d total) ->" % len(lags), killed if killed else "none")
    print("ratio range at N=2^23: %.6f .. %.6f  (null sd %.2e)" % (
        min(vals), max(vals), 0.5 / math.sqrt(top - max(lags))))
    print("per-lag z in [%.2f, %.2f]; two-sided expected max |z| %.2f; %d/%d below 1/2" % (
        min(z.values()), max(z.values()), math.sqrt(2 * math.log(2 * len(z))), below, len(z)))
    print("aggregate (3) at N=2^%d:" % (top.bit_length() - 1))
    for r in agg:
        print("  m=%2d pairs=%3d sum/N=%+.6f  null sd=%.6f  z=%+.2f" % (
            r["m"], r["pairs"], r["sum_over_N"], r["null_sd_of_sum_over_N"], r["z"]))
    for h in lags[:4] + lags[-3:]:
        print("  h=%-9d" % h, " ".join("%d:%.6f" % (N.bit_length() - 1, float(v)) for N, v in sorted(rule30[h].items())))


if __name__ == "__main__":
    main()
