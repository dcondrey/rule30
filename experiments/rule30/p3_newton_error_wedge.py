"""Exact local certificate for the actual singleton Newton error wedge.

This file proves no asymptotic lower bound.  Its verify() function checks a
complete local truth table and a symbolic support induction, then reads the
existing Newton diagnostic artifact without regenerating its trajectories.
newton_center() is a correct but O(n^3)-work materialized query algorithm.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path
import time


def truth_rule(triple: tuple[int, int, int]) -> int:
    left, center, right = triple
    return (30 >> (4 * left + 2 * center + right)) & 1


def truth_newton(a: tuple[int, int, int],
                 v: tuple[int, int, int]) -> int:
    """Form every Boolean derivative by flipping a literal rule-table input."""
    value = truth_rule(a)
    result = value
    for j in range(3):
        changed = list(a)
        changed[j] ^= 1
        result ^= (value ^ truth_rule(tuple(changed))) & (a[j] ^ v[j])
    return result


def error_formula(a: tuple[int, int, int],
                  e: tuple[int, int, int],
                  d: tuple[int, int, int]) -> int:
    """Tuple entries have moving-coordinate indices j, j-1, j-2."""
    return (d[0] ^ ((1 ^ a[2]) & d[1]) ^ ((1 ^ a[1]) & d[2])
            ^ (e[1] & e[2]))


# Each pair below means [L + lower_offset, U + upper_offset], with L,U
# arbitrary.  An unrestricted reference factor A does not shrink this
# certificate; omitting it is a safe upper support bound.
ATOM_SUPPORT = {
    "D0": (2, -1), "D1": (3, 0), "D2": (4, 1),
    "E1": (1, 1), "E2": (2, 2), "A1": None, "A2": None,
}
MONOMIALS = (("D0",), ("D1",), ("D2",), ("A2", "D1"),
             ("A1", "D2"), ("E1", "E2"))


def support_certificate(atoms: dict = ATOM_SUPPORT,
                        monomials: tuple = MONOMIALS) -> list[dict]:
    """Check the universal local implication, not sampled numerical intervals."""
    certificate = []
    for monomial in monomials:
        bounded = [atoms[name] for name in monomial if atoms[name] is not None]
        assert bounded, "a monomial with no bounded factor has no certificate"
        lower = max(interval[0] for interval in bounded)
        upper = min(interval[1] for interval in bounded)
        assert lower >= 2 and upper <= 1, "the claimed output wedge is violated"
        certificate.append({"monomial": "*".join(monomial),
                            "lower_offset": lower, "upper_offset": upper})
    return certificate


def guaranteed_rounds(n: int, *, whole_row: bool = False) -> int:
    if n < 0:
        raise ValueError("time must be nonnegative")
    if n == 0:
        return 0
    return (2 * n // 3 if whole_row else n // 2) + 1


def newton_center(n: int) -> int:
    """A uniform exact algorithm, with O(n^3) charged materialized scalar work.

    This routine is not run by verify(): its all-input proof is the local
    identity, the initial singleton cone and the symbolic support induction.
    Packed integers are a representation, not constant-cost wide arithmetic.
    """
    rounds = guaranteed_rounds(n)
    if n == 0:
        return 1
    origin = n + 2
    mask = (1 << (2 * n + 5)) - 1
    seed = 1 << origin
    reference = [seed] + [0] * n
    for _ in range(rounds):
        result = [seed]
        for a in reference[:-1]:
            v = result[-1]
            result.append(((v << 1) ^ ((~(a >> 1)) & v)
                           ^ ((~a) & (v >> 1)) ^ (a & (a >> 1))) & mask)
        reference = result
    return (reference[-1] >> origin) & 1


def verify() -> dict:
    triples = list(itertools.product((0, 1), repeat=3))
    local_cases = 0
    for a, u, v in itertools.product(triples, repeat=3):
        e = tuple(x ^ y for x, y in zip(a, u))
        d = tuple(x ^ y for x, y in zip(v, u))
        assert truth_newton(a, v) ^ truth_rule(u) == error_formula(a, e, d)
        # Also certify the actual packed evaluator's physical local formula.
        direct = (v[0] ^ ((1 ^ a[2]) & v[1])
                  ^ ((1 ^ a[1]) & v[2]) ^ (a[1] & a[2]))
        assert direct == truth_newton(a, v)
        local_cases += 1

    # Ensure that the symbolic monomials used in the interval proof are
    # exactly the verified local error formula, with independent e,d values.
    polynomial_cases = 0
    names = tuple(ATOM_SUPPORT)
    for values in itertools.product((0, 1), repeat=len(names)):
        env = dict(zip(names, values))
        expansion = 0
        for monomial in MONOMIALS:
            product = 1
            for name in monomial:
                product &= env[name]
            expansion ^= product
        a = (0, env["A1"], env["A2"])
        d = (env["D0"], env["D1"], env["D2"])
        e = (0, env["E1"], env["E2"])
        assert expansion == error_formula(a, e, d)
        polynomial_cases += 1
    support = support_certificate()
    rejected = 0
    for name, wrong in (("D0", (1, -1)), ("E2", (2, 3))):
        # E2 alone stays bounded by E1 on the upper side.  To exercise the
        # source's upper endpoint, corrupt both participating old-error shifts.
        atoms = dict(ATOM_SUPPORT)
        atoms[name] = wrong
        if name == "E2":
            atoms["E1"] = (1, 2)
        try:
            support_certificate(atoms)
        except AssertionError:
            rejected += 1
        else:
            raise AssertionError("corrupted support template was accepted")
    assert rejected == 2

    assert guaranteed_rounds(0) == guaranteed_rounds(0, whole_row=True) == 0
    assert newton_center(0) == 1
    huge = 10**100
    for n in (1, 2, 3, huge, huge + 1):
        k = guaranteed_rounds(n)
        assert n < 2 * k and n >= 2 * (k - 1)
        row_k = guaranteed_rounds(n, whole_row=True)
        assert 2 * n < 3 * row_k and 2 * n >= 3 * (row_k - 1)

    root = Path(__file__).resolve().parents[2]
    saved_path = root / "experiments/rule30/p3-global-newton.json"
    saved = json.loads(saved_path.read_text())
    consistency = []
    horizon = saved["bounded_contract"]["horizon"]
    for row in saved["first_error_diagnostics"]:
        k = row["round"]
        first_row = row["first_wrong_row"]
        first_center = row["first_wrong_center"]
        row_lower = (3 * k + 1) // 2
        center_lower = 2 * k
        assert first_row is None or first_row >= row_lower
        assert first_center is None or first_center >= center_lower
        consistency.append({**row, "proved_first_wrong_row_lower_bound": row_lower,
                            "proved_first_wrong_center_lower_bound": center_lower})
    dependencies = [Path(__file__).resolve(),
                    root / "docs/rule30/RESULTS-p3-newton-error-wedge.md", saved_path]
    return {
        "schema": "rule30.p3-newton-error-wedge.v1",
        "status": "proved all-length sufficient convergence schedules; P3 open",
        "source_hashes": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in dependencies},
        "theorem": {
            "error_support": "[2*k,2*t-k] in moving coordinates",
            "center_exact_when": "n < 2*k",
            "whole_row_exact_when": "2*n < 3*k",
            "center_rounds_for_n_positive": "floor(n/2)+1",
            "whole_row_rounds_for_n_positive": "floor(2*n/3)+1",
            "n_zero": "seed bit 1 without a solve",
        },
        "verification": {
            "independent_truth_table_error_cases": local_cases,
            "symbolic_monomial_expansion_cases": polynomial_cases,
            "arbitrary_endpoint_support_certificate": support,
            "corrupted_support_templates_rejected": rejected,
            "saved_diagnostic_rows_read": len(consistency),
            "saved_horizon": horizon,
            "saved_rounds": saved["bounded_contract"]["rounds"],
            "new_trajectory_or_schedule_runs": 0,
            "saved_finite_consistency": consistency,
        },
        "cost": {"scalar_cells_per_materialized_round": "n*(2*n+5)",
                 "sufficient_center_algorithm_scalar_work": "O(n^3)",
                 "stored_bits": "O(n^2)",
                 "wide_operations_and_allocation_are_charged": True},
    }


def main() -> None:
    start = time.perf_counter()
    result = verify()
    result["verification_seconds"] = time.perf_counter() - start
    path = Path(__file__).with_name("p3-newton-error-wedge.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"],
                      "local_cases": result["verification"]["independent_truth_table_error_cases"],
                      "symbolic_cases": result["verification"]["symbolic_monomial_expansion_cases"],
                      "saved_diagnostics": result["verification"]["saved_diagnostic_rows_read"],
                      "new_orbit_runs": 0,
                      "seconds": result["verification_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
