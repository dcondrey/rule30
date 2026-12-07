"""Exact, bounded test of global Newton iteration for a Rule 30 query.

This is a candidate discriminator, not a sublinear algorithm.  Newton solves
the complete finite triangular space-time system, with Boolean derivatives
over F_2.  Its local residual is exactly the product of two adjacent
corrections.  The implementation charges its materialized scalar cell work;
Python's packed operations are not constant-cost arithmetic in the P3 model.

Run: uv run --offline --no-project python experiments/rule30/p3_global_newton.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def local(l: int, c: int, r: int) -> int:
    return l ^ (c | r)


def newton_local(a: tuple[int, int, int], v: tuple[int, int, int]) -> int:
    _, c, r = a
    vl, vc, vr = v
    return vl ^ ((1 ^ r) & vc) ^ ((1 ^ c) & vr) ^ (c & r)


def truth_controls() -> int:
    count = 0
    for a in range(8):
        aa = tuple((a >> j) & 1 for j in (2, 1, 0))
        for v in range(8):
            vv = tuple((v >> j) & 1 for j in (2, 1, 0))
            correction = tuple(x ^ y for x, y in zip(aa, vv))
            assert newton_local(aa, vv) ^ local(*vv) == (
                correction[1] & correction[2]
            )
            count += 1
    return count


def packed_rows(horizon: int) -> tuple[list[int], int, int]:
    center = horizon + 2
    mask = (1 << (2 * horizon + 5)) - 1
    rows = [1 << center]
    for _ in range(horizon):
        x = rows[-1]
        rows.append(((x << 1) ^ (x | (x >> 1))) & mask)
    return rows, center, mask


def newton_packed(reference: list[int], mask: int) -> list[int]:
    result = [reference[0]]
    for a in reference[:-1]:
        v = result[-1]
        result.append(
            ((v << 1) ^ ((~(a >> 1)) & v) ^ ((~a) & (v >> 1))
             ^ (a & (a >> 1))) & mask
        )
    return result


def independent_rows(horizon: int) -> list[list[int]]:
    """Literal lookup oracle; it does not call the packed recurrence."""
    width = 2 * horizon + 5
    row = [int(x == horizon + 2) for x in range(width)]
    result = [row]
    for _ in range(horizon):
        row = [
            (30 >> ((4 * row[x - 1] if x else 0) + 2 * row[x]
                    + (row[x + 1] if x + 1 < width else 0))) & 1
            for x in range(width)
        ]
        result.append(row)
    return result


def independent_newton(reference: list[list[int]]) -> list[list[int]]:
    """Linearization from truth-table differences, rather than its formula."""
    result = [reference[0][:]]
    width = len(reference[0])
    for a in reference[:-1]:
        v = result[-1]
        row = []
        for x in range(width):
            aa = [a[x - 1] if x else 0, a[x],
                  a[x + 1] if x + 1 < width else 0]
            vv = [v[x - 1] if x else 0, v[x],
                  v[x + 1] if x + 1 < width else 0]
            value = (30 >> (4 * aa[0] + 2 * aa[1] + aa[2])) & 1
            answer = value
            for j in range(3):
                changed = aa[:]
                changed[j] ^= 1
                derivative = value ^ (
                    (30 >> (4 * changed[0] + 2 * changed[1] + changed[2])) & 1
                )
                answer ^= derivative & (vv[j] ^ aa[j])
            row.append(answer)
        result.append(row)
    return result


def pack(row: list[int]) -> int:
    return sum(value << x for x, value in enumerate(row))


def certified_cone(rows: list[int], center: int, n: int) -> bool:
    """Check all causal residuals and the known initial data, without an oracle."""
    if rows[0] != 1 << center:
        return False
    for t in range(n):
        x = rows[t]
        residual = rows[t + 1] ^ ((x << 1) ^ (x | (x >> 1)))
        radius = n - t - 1
        cone_mask = ((1 << (2 * radius + 1)) - 1) << (center - radius)
        if residual & cone_mask:
            return False
    return True


def main() -> None:
    # A fixed bounded contract, not an expanding search or a prefix data product.
    horizon, rounds, independent_horizon = 128, 32, 24
    true, center, mask = packed_rows(horizon)
    independent = independent_rows(independent_horizon)
    small_true, small_center, small_mask = packed_rows(independent_horizon)
    assert [pack(row) for row in independent] == small_true
    a = [true[0]] + [0] * horizon
    small = [independent[0]] + [[0] * len(independent[0])
                                 for _ in range(independent_horizon)]
    small_packed = [small_true[0]] + [0] * independent_horizon
    diagnostics, approximations = [], []
    residual_rows_checked = 0
    for k in range(rounds + 1):
        first = next((t for t in range(horizon + 1) if a[t] != true[t]), None)
        first_center = next((t for t in range(horizon + 1)
                             if ((a[t] ^ true[t]) >> center) & 1), None)
        diagnostics.append({"round": k, "first_wrong_row": first,
                            "first_wrong_center": first_center})
        approximations.append([(x >> center) & 1 for x in a])
        # The induction guarantees at least the first k time layers.
        assert a[:min(k, horizon) + 1] == true[:min(k, horizon) + 1]
        if k <= independent_horizon:
            assert [pack(row) for row in small] == small_packed
            small = independent_newton(small)
            small_packed = newton_packed(small_packed, small_mask)
        if k == rounds:
            break
        v = newton_packed(a, mask)
        for t in range(horizon):
            delta = a[t] ^ v[t]
            x = v[t]
            residual = v[t + 1] ^ (((x << 1) ^ (x | (x >> 1))) & mask)
            assert residual == ((delta & (delta >> 1)) & mask)
            residual_rows_checked += 1
        a = v
    assert diagnostics[:5] == [
        {"round": 0, "first_wrong_row": 1, "first_wrong_center": 1},
        {"round": 1, "first_wrong_row": 2, "first_wrong_center": 2},
        {"round": 2, "first_wrong_row": 3, "first_wrong_center": 4},
        {"round": 3, "first_wrong_row": 6, "first_wrong_center": 6},
        {"round": 4, "first_wrong_row": 7, "first_wrong_center": 8},
    ]
    schedule_failures = []
    for multiplier in (1, 2, 3, 4):
        n = next(t for t in range(1, horizon + 1)
                 if approximations[multiplier * t.bit_length()][t]
                 != ((true[t] >> center) & 1))
        schedule_failures.append({
            "schedule": f"{multiplier} * ceil(log2(n+1))",
            "first_failure_in_checked_range": n,
            "rounds": multiplier * n.bit_length(),
            "predicted": approximations[multiplier * n.bit_length()][n],
            "actual": (true[n] >> center) & 1,
        })
    assert [x["first_failure_in_checked_range"] for x in schedule_failures] == [6, 21, 40, 50]
    assert certified_cone(true, center, horizon)
    corrupt = true[:]
    corrupt[horizon] ^= 1 << center
    assert not certified_cone(corrupt, center, horizon)
    wrong_seed = true[:]
    wrong_seed[0] ^= 1 << center
    assert not certified_cone(wrong_seed, center, horizon)
    assert certified_cone(small_packed, small_center, independent_horizon)
    # An all-length counterexample family to *uniform* temporal precision
    # doubling.  Corrupt two adjacent cells only at time m.  Newton fixes that
    # row but its product residual creates an error at time m+1.
    for m in range(1, 9):
        reference = true[:]
        reference[m] ^= (1 << center) | (1 << (center + 1))
        updated = newton_packed(reference, mask)
        assert updated[:m + 1] == true[:m + 1]
        assert updated[m + 1] ^ true[m + 1] == 1 << center
    out = {
        "schema": "rule30.p3-global-newton.v1",
        "status": "exact identities; four finite algorithm counterexamples; P3 open",
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "bounded_contract": {"horizon": horizon, "rounds": rounds,
                             "independent_horizon": independent_horizon},
        "truth_identity_cases": truth_controls(),
        "packed_residual_rows_checked": residual_rows_checked,
        "independent_newton_iterates_checked": independent_horizon + 1,
        "invalid_cone_certificates_rejected": 2,
        "adjacent_error_precision_controls": 8,
        "schedule_failures": schedule_failures,
        "first_error_diagnostics": diagnostics,
        "cost": {"scalar_cell_visits_per_materialized_round": horizon * (2 * horizon + 5),
                 "description": "Theta(n^2) scalar work per full round; wide bit operations are charged"},
    }
    path = Path(__file__).with_name("p3-global-newton.json")
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "first_error_diagnostics"}, indent=2))


if __name__ == "__main__":
    main()
