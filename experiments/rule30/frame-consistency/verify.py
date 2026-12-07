"""Independent verifier for experiments/rule30/frame-consistency.

Re-derives the frame recurrence check and the small depth-table entries with its own
list-based simulator (no code shared with frame_check.py), compares them with
frame_check.json, runs one corrupted-input control that must fail, hashes the artifacts and
writes verification.json.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

T, W, DMAX = 800, 820, 40


def simulate(seed, rule, T=T, W=W):
    row = [0] * (2 * W + 1)
    for i, b in enumerate(seed):
        row[W + i] = b
    rows = [row]
    for _ in range(T):
        new = [0] * (2 * W + 1)
        for x in range(1, 2 * W):
            p, q, r = row[x - 1], row[x], row[x + 1]
            if rule == 30:
                new[x] = p ^ (q | r)
            elif rule == 210:
                new[x] = p ^ ((1 - q) & r)
            else:
                new[x] = p ^ r
        row = new
        rows.append(row)
    return rows


def frame(rows, dmax=DMAX):
    return [[rows[t][W - t + j] for t in range(len(rows))] for j in range(dmax + 1)]


def violations(L, rule):
    bad = 0
    for j in range(len(L)):
        for t in range(1, len(L[j])):
            a = L[j - 2][t - 1] if j >= 2 else 0
            b = L[j - 1][t - 1] if j >= 1 else 0
            x = L[j][t - 1]
            pred = a ^ (b | x) if rule == 30 else (a ^ ((1 - b) & x) if rule == 210 else a ^ x)
            bad += pred != L[j][t]
    return bad


def eventual_period(seq, start):
    for g in range(1, 65):
        if all(seq[t + g] == seq[t] for t in range(start, len(seq) - g)):
            return g
    return None


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    checks = {}
    fc = json.load(open("frame_check.json"))
    by = {(c["seed"], c["rule"]): c for c in fc["cases"]}

    # 1. singleton Rule 30: recurrence, first depths 3, 8, 29 and centre prefix
    rows = simulate([1], 30)
    L = frame(rows)
    checks["singleton_recurrence_violations"] = violations(L, 30)
    per = [eventual_period(Lj, T // 2) for Lj in L]
    first = {g: next((j for j, p in enumerate(per) if p == g), None) for g in (2, 4, 8)}
    checks["singleton_first_depths_2_4_8"] = first
    checks["singleton_first_depths_expected"] = first == {2: 3, 4: 8, 8: 29}
    centre = "".join(str(rows[t][W]) for t in range(40))
    checks["singleton_centre_matches_json"] = centre == by[("1", 30)]["centre_first_40"]
    checks["json_first_depths_match"] = all(
        by[(s, 30)]["first_depth_with_eventual_minimal_period"][k] == v
        for s in ("1", "11", "101", "1001", "10001", "1_0^7_1")
        for k, v in (("2", 3), ("4", 8), ("8", 29), ("16", 400))
    )
    checks["json_recurrence_all_zero"] = all(c["recurrence_violations"] == 0 for c in fc["cases"])

    # 2. seed 11 shares the singleton's column 0 for 60 steps; 1001 departs at t = 8
    r11 = simulate([1, 1], 30, T=60, W=70)
    r1001 = simulate([1, 0, 0, 1], 30, T=60, W=70)
    r1 = simulate([1], 30, T=60, W=70)
    checks["seed_11_column0_equal_60"] = all(r11[t][70] == r1[t][70] for t in range(61))
    checks["seed_1001_first_difference"] = next(t for t in range(61) if r1001[t][70] != r1[t][70])

    # 3. Rule 210 singleton: frame is Pascal mod 2 in light-cone coordinates, centre 1 0^inf
    r210 = simulate([1], 210)
    L210 = frame(r210)
    checks["rule210_recurrence_violations"] = violations(L210, 210)
    from math import comb
    ok = all(
        L210[j][t] == ((comb(t, j // 2) % 2) if j % 2 == 0 else 0)
        for j in range(DMAX + 1) for t in range(T + 1)
    )
    checks["rule210_frame_is_pascal_mod_2"] = ok
    checks["rule210_centre_eventually_periodic"] = all(r210[t][W] == 0 for t in range(1, T + 1))
    per210 = [eventual_period(Lj, 0) for Lj in L210]
    largest = {}
    for g in (2, 4, 8, 16, 32):
        d = -1
        for j, p in enumerate(per210):
            if p is None or g % p:
                break
            d = j
        largest[g] = d
    checks["rule210_largest_depths"] = largest
    checks["rule210_largest_depths_expected"] = largest == {2: 3, 4: 7, 8: 15, 16: 31, 32: DMAX}
    # g = 32 reaches the DMAX cap (true value 63, frame_check.json)

    # 4. corrupted-input control: flip one frame cell; the recurrence check must fail
    Lc = [list(Lj) for Lj in L]
    Lc[20][400] ^= 1
    checks["control_corrupted_frame_violations"] = violations(Lc, 30)
    checks["control_failed_as_required"] = violations(Lc, 30) > 0

    passed = all([
        checks["singleton_recurrence_violations"] == 0,
        checks["singleton_first_depths_expected"],
        checks["singleton_centre_matches_json"],
        checks["json_first_depths_match"],
        checks["json_recurrence_all_zero"],
        checks["seed_11_column0_equal_60"],
        checks["seed_1001_first_difference"] == 7,
        checks["rule210_recurrence_violations"] == 0,
        checks["rule210_frame_is_pascal_mod_2"],
        checks["rule210_centre_eventually_periodic"],
        checks["rule210_largest_depths_expected"],
        checks["control_failed_as_required"],
    ])
    out = {
        "status": "PASS" if passed else "FAIL",
        "date": "2026-09-29",
        "sha256": {f: sha(f) for f in ("RESULTS.md", "SCOPE.md", "frame_check.py", "frame_check.json")},
        "checks": checks,
    }
    json.dump(out, open("verification.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
