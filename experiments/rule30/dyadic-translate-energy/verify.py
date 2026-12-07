"""Focused exact controls for the subquadratic dyadic translate-energy target.

Claim card: the written theorem concerns every binary sequence, with N tending
to infinity before m. Its strict separator is an existential deterministic
Bernoulli-generic sequence, not a simulated Rule 30 trace. The local sign
proposal is tested only on the first four center updates of the singleton.
This checker calibrates residue identities, independent fair-bit moments, and
literal Rule 30 gates. It neither proves the strong law nor measures singleton
correlations. Negative controls distinguish P2 from the stronger new criterion
and refute pointwise same-orbit energy dissipation. No scaling is performed.

Default: print a deterministic result without writing files.
--write-receipt: save verification.json after the report has been reviewed.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPORT = ROOT / "docs/rule30/RESULTS-p2/RESULTS-p2-sparse-difference-correlations.md"
OLD_BYTES = 15576
OLD_SHA = "27cc574a61007197e38951e073ababf41ac6ff2c48765f46ef8be413caaf1350"


def require(test: bool, message: str) -> None:
    if not test:
        raise AssertionError(message)


def gate(left: int, center: int, right: int) -> int:
    """Independent numbered ECA lookup, not the algebraic update formula."""
    return (30 >> (4 * left + 2 * center + right)) & 1


def periodic_controls() -> dict:
    words = energies = classes = 0
    for p in range(1, 7):
        v = (p & -p).bit_length() - 1
        two_v, q = 1 << v, p >> v
        for word in itertools.product((-1, 1), repeat=p):
            words += 1
            class_sums = [
                sum(word[r] for r in range(b, p, two_v))
                for b in range(two_v)
            ]
            require(all(abs(s) >= 1 and s % 2 for s in class_sums),
                    "odd-class parity failed")
            for m in range(1, 10):
                shifts = [(1 << j) - 1 for j in range(m)]
                y = [sum(word[(r + a) % p] for a in shifts) for r in range(p)]
                energy = Fraction(sum(z * z for z in y), p)
                if m >= v:
                    d = max(0, m - v * (q + 1))
                    require(energy >= Fraction(d * d, q * q),
                            "quadratic periodic lower bound failed")
                    for b in range(two_v):
                        direct = sum(y[r] for r in range(b, p, two_v))
                        predicted = (m - v) * class_sums[(b - 1) % two_v]
                        predicted += sum(class_sums[(b + shifts[j]) % two_v]
                                         for j in range(v))
                        require(direct == predicted, "ordered residue identity failed")
                        classes += 1
                energies += 1
    # Density one-half by itself does not imply the new criterion.
    for m in range(1, 10):
        y = [sum((-1) ** ((r + (1 << j) - 1) % 2) for j in range(m))
             for r in range(2)]
        require(sum(z * z for z in y) == 2 * (m - 2) ** 2,
                "balanced period-two negative control failed")
    return {"cyclic_words": words, "energies": energies,
            "residue_class_identities": classes,
            "balanced_period_two_normalized_energy": "(m-2)^2/m^2 -> 1"}


def duplicated_moment_controls() -> dict:
    """Exact finite probability calculations, without random samples."""
    moments = {}
    configurations = list(itertools.product((-1, 1), repeat=5))
    for lag in range(1, 8):
        total = sum(base[phase // 2] * base[(phase + lag) // 2]
                    for base in configurations for phase in (0, 1))
        moment = Fraction(total, 2 * len(configurations))
        require(moment == (Fraction(1, 2) if lag == 1 else 0),
                "duplicated fair-bit moment failed")
        moments[str(lag)] = str(moment)
    for m in range(2, 9):
        shifts = [(1 << j) - 1 for j in range(m)]
        pairs = list(itertools.combinations(shifts, 2))
        require(sum(b - a == 1 for a, b in pairs) == 1,
                "lag-one multiplicity failed")
        aggregate = sum((Fraction(1, 2) if b - a == 1 else Fraction(0))
                        for a, b in pairs)
        require(aggregate == Fraction(1, 2), "separator aggregate failed")
        require(Fraction(m + 2 * aggregate, m * m) == Fraction(m + 1, m * m),
                "separator normalized energy failed")
    return {"independent_fair_configurations": len(configurations),
            "phase_resolved_lag_cases": 2 * len(configurations) * 7,
            "exact_correlations": moments,
            "aggregate_translation_counts_checked": list(range(2, 9))}


def reaction_controls() -> dict:
    local_cases = 0
    for bits in itertools.product((0, 1), repeat=6):
        cones = (bits[:3], bits[3:])
        spins = [1 - 2 * c[0] for c in cones]
        flags = [c[1] | c[2] for c in cones]
        b = sum(s for s, g in zip(spins, flags) if g)
        d = sum(s for s, g in zip(spins, flags) if not g)
        output = sum(1 - 2 * gate(*c) for c in cones)
        require(output * output - sum(spins) ** 2 == -4 * b * d,
                "two-cone energy identity failed")
        local_cases += 1

    rows, packed = [{0}], 1
    for t in range(9):
        unpacked = {j - t for j in range(packed.bit_length()) if packed >> j & 1}
        require(rows[-1] == unpacked, "independent singleton evolutions differ")
        if t < 8:
            x = rows[-1]
            rows.append({i for i in range(min(x) - 1, max(x) + 2)
                         if gate(int(i - 1 in x), int(i in x), int(i + 1 in x))})
            packed = (packed << 2) ^ ((packed << 1) | packed)

    def spin(i: int, t: int) -> int:
        return 1 - 2 * int(i in rows[t])

    def energy(i: int, t: int, m: int) -> int:
        return sum(spin(i, t + (1 << j) - 1) for j in range(m)) ** 2

    def split(i: int, t: int, m: int) -> tuple[int, int]:
        b = d = 0
        for j in range(m):
            age = t + (1 << j) - 1
            if i in rows[age] or i + 1 in rows[age]:
                b += spin(i - 1, age)
            else:
                d += spin(i - 1, age)
        return b, d

    center = []
    for t in range(4):
        cones = [tuple(int(i in rows[t + a]) for i in (-1, 0, 1))
                 for a in (0, 1)]
        b, d = split(0, t, 2)
        before, after = energy(-1, t, 2), energy(0, t + 1, 2)
        require(after - before == -4 * b * d, "actual center energy mismatch")
        center.append({"t": t, "cones": cones, "B": b, "D": d,
                       "source_energy": before, "target_energy": after})
    require((center[1]["source_energy"], center[1]["target_energy"]) == (4, 0),
            "actual dissipation positive control failed")
    require((center[2]["source_energy"], center[2]["target_energy"]) == (0, 4),
            "actual singleton sign counterexample failed")
    require((energy(-2, 1, 2), energy(0, 3, 2)) == (0, 4),
            "two-step characteristic counterexample failed")
    coupled_coefficients = [
        center[t]["target_energy"] - center[t]["source_energy"] for t in (2, 3)
    ]
    require(coupled_coefficients == [4, 0],
            "constant/linear coefficients of the coupled increment failed")

    characteristic_checks = 0
    for m in (1, 2, 3):
        h = (1 << (m - 1)) - 1
        for t in (h + 1, h + 2):
            require(energy(-t, 0, m) == m * m, "entrance energy failed")
            reaction = sum(b * d for r in range(t)
                           for b, d in [split(-t + r + 1, r, m)])
            require(energy(0, t, m) == m * m - 4 * reaction,
                    "characteristic telescope failed")
            characteristic_checks += 1

    signs = [spin(0, t) for t in range(9)]
    boundary_checks = 0
    for m in (1, 2, 3):
        shifts = [(1 << j) - 1 for j in range(m)]
        h, n = shifts[-1], 6
        truncated = sum(sum(signs[r + a] for a in shifts if 0 <= r + a < n) ** 2
                        for r in range(-h, n))
        ordinary = sum(energy(0, t, m) for t in range(n))
        require(abs(truncated - ordinary) <= 2 * h * m * m,
                "finite-boundary comparison failed")
        boundary_checks += 1
    return {"local_two_cone_cases": local_cases,
            "independently_matched_singleton_rows": len(rows),
            "center_controls": center,
            "two_step_source_and_target": [energy(-2, 1, 2), energy(0, 3, 2)],
            "coupled_increment_coefficients_in_lambda": coupled_coefficients,
            "actual_center_sign_prefix": signs[:5],
            "characteristic_checks": characteristic_checks,
            "boundary_comparisons": boundary_checks}


def decimation_controls(actual_prefix: list[int]) -> dict:
    def y(word: tuple[int, ...], m: int, r: int) -> int:
        return sum(word[r + (1 << j) - 1] for j in range(m))

    identities = wrong_shift_rejections = 0
    for word in itertools.product((-1, 1), repeat=5):
        u, v = word[::2], word[1::2]
        for m in (2, 3):
            even, odd = y(word, m, 0), y(word, m, 1)
            coarse_v, coarse_u = y(v, m - 1, 0), y(u, m - 1, 1)
            require(even == u[0] + coarse_v and odd == v[0] + coarse_u,
                    "exact even/odd decimation failed")
            q = Fraction(coarse_v ** 2 + coarse_u ** 2, 2)
            r = u[0] * coarse_v + v[0] * coarse_u
            require(Fraction(even ** 2 + odd ** 2, 2) == 1 + q + r,
                    "decimation energy decomposition failed")
            wrong_shift_rejections += odd != v[0] + y(u, m - 1, 0)
            identities += 1
    require(wrong_shift_rejections > 0, "wrong odd-branch shift was not detected")
    word = tuple(actual_prefix)
    require(word == (-1, -1, 1, -1, -1), "actual decimation witness changed")
    u, v = word[::2], word[1::2]
    a, b = y(v, 2, 0), y(u, 2, 1)
    q = Fraction(a * a + b * b, 2)
    r = u[0] * a + v[0] * b
    target = Fraction(y(word, 3, 0) ** 2 + y(word, 3, 1) ** 2, 2)
    require((a, b, q, r, target) == (-2, 0, 2, 2, 5),
            "actual positive cross-term counterexample failed")
    return {"five_sign_words": 32, "two_branch_energy_identities": identities,
            "wrong_odd_shift_rejections": wrong_shift_rejections,
            "actual_witness": {"signs": word, "coarse_sums": [a, b],
                               "coarse_energy": str(q), "cross_term": r,
                               "fine_energy": str(target)}}


def controls() -> dict:
    reaction = reaction_controls()
    return {"periodic": periodic_controls(),
            "separator": duplicated_moment_controls(),
            "reaction": reaction,
            "decimation": decimation_controls(reaction["actual_center_sign_prefix"])}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    parser.add_argument("--report-sha", help="require this frozen report SHA256")
    args = parser.parse_args()
    report_bytes = REPORT.read_bytes()
    digest = hashlib.sha256(report_bytes).hexdigest()
    require(hashlib.sha256(report_bytes[:OLD_BYTES]).hexdigest() == OLD_SHA,
            "pre-existing source prefix changed")
    if args.report_sha:
        require(digest == args.report_sha, "report changed after freeze")
    result = {
        "status": "PASS",
        "scope": "Exact finite controls for written infinite proofs; no singleton asymptotic estimate.",
        "source": {"path": str(REPORT.relative_to(ROOT)), "sha256": digest,
                   "preserved_prefix_bytes": OLD_BYTES,
                   "preserved_prefix_sha256": OLD_SHA},
        "checker": {"path": str(Path(__file__).relative_to(ROOT)),
                    "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
        "controls": controls(),
    }
    encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.write_receipt:
        (HERE / "verification.json").write_text(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
