"""Exact Eisenstein-arithmetic checks for the third-frequency scale target.

Uses only the previously inspected first 2**20 cached center bits. No fit,
new frequency search, or asymptotic extrapolation is performed.
"""
from __future__ import annotations

from array import array
import hashlib
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "overnight-arms/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
MAX_K = 10
N_MAX = 4 ** MAX_K


# A pair (a,b) denotes a+b*omega, omega=exp(-2*pi*i/3).
def add(u, v):
    return u[0] + v[0], u[1] + v[1]


def scale(c, u):
    return c * u[0], c * u[1]


def rotate(u, power):
    a, b = u
    return ((a, b), (-b, a - b), (b - a, -a))[power % 3]


def norm_squared(u):
    a, b = u
    return a * a - a * b + b * b


def direct_sum(signs, n):
    residues = [0, 0, 0]
    for t in range(n):
        residues[t % 3] += signs[t]
    return residues[0] - residues[2], residues[1] - residues[2]


def weighted_defect(residual_signs, n):
    """Direct residual expression, independently of the center Fourier sums."""
    result = (0, 0)
    disagreements = 0
    for j in range(n):
        parent = residual_signs[j]
        children = residual_signs[4 * j:4 * j + 4]
        # delta_j = b_4j - omega*b_(4j+1) - omega^2*b_(4j+2)
        #           + b_(4j+3) - 3*b_j.
        delta = (children[0] + children[2] + children[3] - 3 * parent,
                 children[2] - children[1])
        tau = 1 - 2 * (j.bit_count() & 1)
        result = add(result, scale(tau, rotate(delta, j)))
        disagreements += sum(child != parent for child in children)
    assert norm_squared(result) <= 4 * disagreements * disagreements
    return result, disagreements


def encode(u, denominator=1):
    a, b = u
    return {
        "eisenstein_pair": [a, b],
        "norm_squared": norm_squared(u),
        "denominator": denominator,
        "real_approx": (a - b / 2) / denominator,
        "imag_approx": -math.sqrt(3) * b / (2 * denominator),
        "amplitude_approx": math.sqrt(norm_squared(u)) / denominator,
    }


def audit_sequence(signs, max_k):
    residual = array("b", (value * (1 - 2 * (t.bit_count() & 1))
                           for t, value in enumerate(signs)))
    sums = [direct_sum(signs, 4 ** k) for k in range(max_k + 1)]
    records = []
    accumulated = (signs[0], 0)
    for k in range(max_k + 1):
        record = {
            "k": k, "N": 4 ** k,
            "F": encode(sums[k]),
            "F_over_3_power_k": encode(sums[k], 3 ** k),
            "F_over_N": encode(sums[k], 4 ** k),
        }
        assert accumulated == sums[k]
        if k < max_k:
            defect, disagreements = weighted_defect(residual, 4 ** k)
            assert sums[k + 1] == add(scale(3, sums[k]), defect)
            record["D"] = encode(defect)
            record["parent_child_residual_disagreements"] = disagreements
            accumulated = add(scale(3, accumulated), defect)
        records.append(record)
    return records


def check_seed_prefix(signs):
    row = 1
    for t in range(8192):
        assert signs[t] == 1 - 2 * ((row >> t) & 1)
        row = (row << 2) ^ ((row << 1) | row)
    occupied = {0}
    for t in range(257):
        assert signs[t] == 1 - 2 * int(0 in occupied)
        occupied = {
            i for i in range(-t - 1, t + 2)
            if (30 >> (4 * int(i - 1 in occupied)
                       + 2 * int(i in occupied) + int(i + 1 in occupied))) & 1
        }


def main():
    with SOURCE.open("rb") as handle:
        header = handle.read(239)
        payload = handle.read(N_MAX // 8)
    assert len(header) == 239 and len(payload) == N_MAX // 8
    seed = array("b", (1 - 2 * ((byte >> shift) & 1)
                       for byte in payload for shift in range(7, -1, -1)))
    check_seed_prefix(seed)
    assert seed[0] == -1
    records = audit_sequence(seed, MAX_K)
    # The origin-based strict absolute margin is already impossible:
    # 2/3 + sqrt(28)/9 > 1, since sqrt(28)>3.
    assert records[0]["D"]["eisenstein_pair"] == [0, -2]
    assert records[1]["D"]["eisenstein_pair"] == [6, 4]
    assert records[0]["D"]["norm_squared"] == 4
    assert records[1]["D"]["norm_squared"] == 28 > 9

    control_k = 7
    control_n = 4 ** control_k
    controls = {}
    for name, signs in (
        ("negative_thue_morse", array("b", (2 * (t.bit_count() & 1) - 1
                                            for t in range(control_n)))),
        ("constant_minus_one", array("b", [-1]) * control_n),
        ("period_three_minus_plus_plus", array("b", ((-1, 1, 1)[t % 3]
                                                    for t in range(control_n)))),
    ):
        controls[name] = audit_sequence(signs, control_k)
        for record in controls[name]:
            k, n = record["k"], record["N"]
            expected = {
                "negative_thue_morse": (-3 ** k, 0),
                "constant_minus_one": (-1, 0),
                "period_three_minus_plus_plus": (-(2 * n + 1) // 3, 0),
            }[name]
            assert tuple(record["F"]["eisenstein_pair"]) == expected
            if k < control_k:
                expected_defect = {
                    "negative_thue_morse": (0, 0),
                    "constant_minus_one": (2, 0),
                    "period_three_minus_plus_plus": (-2 * (n - 1) // 3, 0),
                }[name]
                assert tuple(record["D"]["eisenstein_pair"]) == expected_defect

    report = {
        "status": "PASS",
        "sign_convention": "s_t=(-1)^c_t; opposite to 2*c_t-1, with identical amplitudes",
        "omega": "exp(-2*pi*i/3); exact pair (a,b) means a+b*omega",
        "residual_convention": "b_t=s_t*(-1)^popcount(t); b_0=-1 absorbs the time-zero exception",
        "source": {
            "path": str(SOURCE.relative_to(HERE.parent.parent)),
            "payload_offset_bytes": len(header), "used_bits": N_MAX,
            "used_payload_sha256": hashlib.sha256(payload).hexdigest(),
            "independent_packed_prefix_bits": 8192,
            "independent_scalar_prefix_bits": 257,
            "full_payload_independently_recomputed": False,
        },
        "seed_records": records,
        "controls": controls,
        "seed_exact_scale_identity_checks": MAX_K,
        "control_exact_scale_identity_checks": 3 * control_k,
        "origin_absolute_margin": {
            "status": "FAILS_ALREADY_AT_FIRST_TWO_DEFECTS",
            "first_two_weighted_norms_exact": "2/3 + 2*sqrt(7)/9 > 1 = abs(b_0)",
            "scope": "Rejects only the strict absolute perturbation margin starting at h=0.",
        },
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "Exact identities and finite controls only; no actual-seed asymptotic scale or noncancellation bound.",
    }
    output = HERE / "third-frequency-scale-audit.json"
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "seed_scales": [
        {"k": r["k"], "N": r["N"], "F": r["F"]["eisenstein_pair"],
         "scaled_amplitude": r["F_over_3_power_k"]["amplitude_approx"]}
        for r in records]}, indent=2))


if __name__ == "__main__":
    main()
