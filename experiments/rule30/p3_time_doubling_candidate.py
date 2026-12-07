"""P3 rise-chain route: validate the bitplane-scan oracle against the saved
B-power rays and the time-0/time-4 collision, then falsify one candidate
for the missing sublinear constructor (RESULTS-p3-rise-chain-transparency.md
section 4 / RESULTS-p3-session-limits-supplement.md section 4).

Oracle: the bitplane scan of RESULTS-p3-two-affine-scans.md section 1,
P_i = D_i xor (P_{i-1} or Q_{i-1}), Q_i = H_i xor (Q_{i-1} or D_i),
digit_i = P_i + 2*Q_i, B virtual (P_-1,Q_-1)=(1,0). Validated against:
  - the four saved rays B^2,4,6,8(0) and the site-1 high-bit collision
    (rise-chain-transparency.md section 4).
  - the Y_r=0^r 3 0^inf rise/fall identity (session-limits-supplement.md
    section 2).

Candidate (pre-registered kill: any mismatch in the scan below): digit_i of
B^(2t)(0) is a function of digit_(i//2) of B^t(0) alone, i.e. B-power
doubling in t coarsens the site index the way integer-power doubling
coarsens k in the alternating-guard H-shift argument. This is the
cheapest test of a self-similar recursive constructor before attempting
one symbolically.
"""
from collections import defaultdict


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


def validate_saved_controls():
    N = 40
    rays = {0: [0] * N}
    cur = rays[0]
    for k in range(1, 9):
        cur = B(cur)
        rays[k] = cur
    assert rays[2][:20] == [2] * 20
    assert rays[4][:20] == [0, 3] * 10
    assert rays[6][:20] == [2, 3, 3, 2] * 5
    assert rays[8][:20] == ([0, 0, 3] + [0, 3, 3, 2] * 10)[:20]
    collision = {t: (rays[t + 2][1] >> 1, rays[t + 4][1] >> 1) for t in (0, 4)}
    assert collision[0] == (1, 1)
    assert collision[4] == (1, 0)
    return rays, collision


def validate_yr_identity():
    ok = True
    for r in (1, 2, 3, 5):
        n2 = r + 20
        yr = [0] * r + [3] + [0] * (n2 - r - 1)
        byr = B(yr)
        b2yr = B(byr)
        exp_b2 = [2] * r + [3] * (n2 - r)
        ok &= b2yr[: n2 - 5] == exp_b2[: n2 - 5]
    return ok


def test_time_doubling_candidate(t_max=18, n=80):
    rays = {0: [0] * n}
    cur = rays[0]
    for t in range(1, 2 * t_max + 2):
        cur = B(cur)
        rays[t] = cur
    report = []
    for t in range(1, t_max + 1):
        r2t, rt = rays[2 * t], rays[t]
        groups = defaultdict(set)
        for i in range(2, n // 2 - 2):
            groups[rt[i // 2]].add(r2t[i])
        mixed = sum(len(v) > 1 for v in groups.values())
        report.append({"t": t, "classes": len(groups), "mixed": mixed})
    return report


def main():
    rays, collision = validate_saved_controls()
    print("Saved rays and collision: reproduced exactly.")
    yr_ok = validate_yr_identity()
    print(f"Y_r identity (session-limits-supplement section 2): {'reproduced' if yr_ok else 'MISMATCH'}")
    report = test_time_doubling_candidate()
    first_mixed = next((r for r in report if r["mixed"] > 0), None)
    verdict = "KILL" if first_mixed else "SURVIVES (needs wider scan before any claim)"
    print(f"Time-doubling candidate: {verdict}", f"(first mismatch at t={first_mixed['t']})" if first_mixed else "")
    import json
    from pathlib import Path

    out = {
        "schema": "rule30.p3-time-doubling-candidate.v1",
        "oracle_validated_against": [
            "RESULTS-p3-rise-chain-transparency.md#4 (four saved B-power rays + site-1 collision)",
            "RESULTS-p3-session-limits-supplement.md#2 (Y_r rise/fall identity)",
        ],
        "yr_identity_reproduced": yr_ok,
        "candidate": "digit_i(B^(2t)(0)) as a function of digit_(i//2)(B^t(0)) alone",
        "scan": report,
        "verdict": verdict,
    }
    Path(__file__).with_name("p3-time-doubling-candidate.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
