"""Exact bounded controls for the fixed-column Fibonacci interpolation audit.

No old support census, old verifier, or long singleton trajectory is run.
The all-length statements and computational model are proved in the report.
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import itertools
import json
from math import comb, prod
from pathlib import Path


def fibonacci(index: int) -> int:
    a, b = 0, 1
    for _ in range(index):
        a, b = b, a + b
    return a


def trim(poly):
    answer = list(map(Fraction, poly))
    while len(answer) > 1 and answer[-1] == 0:
        answer.pop()
    return answer


def add(*polys):
    result = [Fraction(0)] * max(map(len, polys))
    for poly in polys:
        for i, value in enumerate(poly):
            result[i] += value
    return trim(result)


def multiply(left, right):
    result = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return trim(result)


def finite_difference(poly):
    result = [Fraction(0)] * max(1, len(poly) - 1)
    for degree, coefficient in enumerate(poly):
        for j in range(degree):
            result[j] += coefficient * comb(degree, j)
    return trim(result)


def integrate_zero(poly):
    """Solve P(n+1)-P(n)=poly(n), P(0)=0 by triangular coefficients."""
    residual = list(map(Fraction, poly))
    result = [Fraction(0)] * (len(poly) + 1)
    for degree in range(len(poly) - 1, -1, -1):
        coefficient = residual[degree] / (degree + 1)
        result[degree + 1] = coefficient
        for j in range(degree + 1):
            residual[j] -= coefficient * comb(degree + 1, j)
    assert not any(residual)
    return trim(result)


def evaluate(poly, value):
    result = Fraction(0)
    for coefficient in reversed(poly):
        result = result * value + coefficient
    return result


def zeta(bits):
    """In-place subset-zeta; also its inverse over F2."""
    width = len(bits)
    if width < 1 or width & (width - 1):
        raise ValueError("table length must be a positive power of two")
    stride = 1
    while stride < width:
        for start in range(0, width, 2 * stride):
            for offset in range(stride):
                bits[start + stride + offset] ^= bits[start + offset]
        stride *= 2


def cutoff_center(n: int):
    """Exact general algorithm; verification calls it ONLY at n=4.

    Counts are scalar table work, not an uncharged Python bit-time claim.
    The function does not construct coefficients above n.
    """
    if n < 0:
        raise ValueError("time must be nonnegative")
    width = 1 << n.bit_length()  # smallest power of two >= n+1
    older = bytearray(width)
    older[0] = 1
    if n == 0:
        return 1, {"table_width": width, "support_advances": 0}
    newer = bytearray(width)
    newer[1] = 1
    advances = 0
    for _ in range(3, n + 2):
        left, right = bytearray(newer), bytearray(older)
        zeta(left)
        zeta(right)
        kernel = bytearray((a & b) ^ a ^ b for a, b in zip(left, right))
        zeta(kernel)
        output = bytearray(width)
        output[1:n + 1] = kernel[:n]
        older, newer = newer, output
        advances += 1
    answer = 0
    for r in range(n + 1):
        if r & ~n == 0:
            answer ^= newer[r]
    return answer, {"table_width": width, "support_advances": advances,
                    "zeta_transforms": 3 * advances,
                    "zeta_xor_operations": 3 * advances * (width // 2) * (width.bit_length() - 1),
                    "pointwise_and_operations": advances * width,
                    "pointwise_xor_operations": 2 * advances * width,
                    "logical_tables_have_boolean_entries": True}


def literal_supports(last_row, keep=lambda r: True):
    rows = [{0}, {1}]
    rows = [{r for r in row if keep(r)} for row in rows]
    while len(rows) < last_row:
        left, right = rows[-1], rows[-2]
        kernel = left ^ right
        for a in left:
            for b in right:
                kernel ^= {a | b}
        rows.append({r + 1 for r in kernel if keep(r + 1)})
    return rows[:last_row]


def physical_rows_four_steps():
    """Independent physical-coordinate truth-table oracle, precisely four steps."""
    rows = [{0: 1}]
    for time in range(1, 5):
        old = rows[-1]
        row = {}
        for site in range(-time, time + 1):
            neighborhood = (4 * old.get(site - 1, 0)
                            + 2 * old.get(site, 0) + old.get(site + 1, 0))
            row[site] = (30 >> neighborhood) & 1
        rows.append(row)
    return rows


def verify():
    local_truth = 0
    for a, b, c in itertools.product((0, 1), repeat=3):
        assert ((30 >> (4 * a + 2 * b + c)) & 1) == (a ^ b ^ c ^ (b & c))
        local_truth += 1

    # Bounded exact polynomial controls for the all-length degree induction.
    polys = [[Fraction(1)], [Fraction(0), Fraction(1)]]
    degree_controls = []
    for k in range(2, 7):
        rhs = add(polys[-1], polys[-2], multiply(polys[-1], polys[-2]))
        current = integrate_zero(rhs)
        assert finite_difference(current) == rhs
        assert current[0] == 0 and current[-1] > 0
        assert len(current) - 1 == fibonacci(k + 2) - 1
        assert len(rhs) - 1 == (len(polys[-1]) - 1) + (len(polys[-2]) - 1)
        polys.append(current)
        degree_controls.append({"edge_column": k, "degree": len(current) - 1,
                                "leading_coefficient": str(current[-1])})

    weight_checks = reconstruction_checks = 0
    for k, poly in enumerate(polys):
        size = fibonacci(k + 2)
        samples = [evaluate(poly, r) for r in range(size)]
        assert all(value.denominator == 1 for value in samples)
        for n in (size, size + 1, 2 * size + 3):
            reconstructed = parity = 0
            for r, sample in enumerate(samples):
                p = size - r
                displayed = Fraction(comb(n - 1, size - 1) * comb(size, p)
                                     * (-1) ** (p + 1) * n * p,
                                     size * (n - size + p))
                cardinal = (-1) ** (size - 1 - r) * comb(n, r) * comb(n - r - 1, size - 1 - r)
                direct = prod(Fraction(n - j, r - j) for j in range(size) if j != r)
                assert displayed == cardinal == direct and displayed.denominator == 1
                reconstructed += cardinal * sample
                parity ^= (cardinal & 1) & (sample.numerator & 1)
                weight_checks += 1
            assert reconstructed == evaluate(poly, n)
            assert parity == (reconstructed.numerator & 1)
            reconstruction_checks += 1
        # Interpolation on its initial nodes returns that very sample.
        for target in range(size):
            for r in range(size):
                direct = prod(Fraction(target - j, r - j) for j in range(size) if j != r)
                assert direct == int(target == r)

    # Basis checks suffice for these linear/bilinear identities; no input census.
    or_basis = cutoff_basis = 0
    for a, b in itertools.product(range(8), repeat=2):
        assert a | b >= max(a, b)
        assert ((a | b) + 1 <= 4) == (a <= 4 and b <= 4 and (a | b) + 1 <= 4)
        cutoff_basis += 1
    for a, b in itertools.product(range(4), repeat=2):
        za, zb, zprod = bytearray(4), bytearray(4), bytearray(4)
        za[a] = zb[b] = zprod[a | b] = 1
        zeta(za)
        zeta(zb)
        zeta(zprod)
        assert zprod == bytearray(x & y for x, y in zip(za, zb))
        or_basis += 1
    inverse_basis = 0
    for a in range(4):
        e = bytearray(4)
        e[a] = 1
        original = bytearray(e)
        zeta(e)
        zeta(e)
        assert e == original
        inverse_basis += 1

    full = literal_supports(5)
    cut = literal_supports(5, lambda r: r <= 4)
    wrong = literal_supports(5, lambda r: r & ~4 == 0)
    assert full == cut == [{0}, {1}, {1}, {2}, {2, 3, 4}]
    assert wrong == [{0}, set(), set(), set(), set()]
    answer, work = cutoff_center(4)
    rows = physical_rows_four_steps()
    for time, row in enumerate(rows):
        for k, poly in enumerate(polys):
            value = evaluate(poly, time)
            assert value.denominator == 1
            assert value.numerator & 1 == row.get(time - k, 0)
    assert answer == rows[4][0] == 1
    assert sum(r & ~4 == 0 for r in wrong[-1]) % 2 == 0

    root = Path(__file__).resolve().parents[2]
    sources = [Path(__file__).resolve(),
               root / "docs/rule30/RESULTS-p3-fibonacci-interpolation-audit.md",
               root / "docs/rule30/REFUTATION-nersissian-log-query.md"]
    return {
        "status": "PASS", "date": "2026-09-14",
        "scope": "Fixed-column interpolation audit and exact finite cutoff; no improved P3 algorithm or computational lower bound",
        "local_rule_truth_cases": local_truth,
        "degree_induction_controls": degree_controls,
        "integer_lagrange_weight_checks": weight_checks,
        "polynomial_reconstruction_checks": reconstruction_checks,
        "or_zeta_bilinear_basis_cases": or_basis,
        "zeta_inverse_linear_basis_cases": inverse_basis,
        "cutoff_index_basis_cases": cutoff_basis,
        "all_length_center_domain_obstruction": "center k=t, but Fibonacci(t+2)>t for all t>=0; the target is an initial sample",
        "carry_witness": {"n": 4, "full_rows": list(map(sorted, full)),
                          "cutoff_rows": list(map(sorted, cut)),
                          "incorrect_submask_filtered_rows": list(map(sorted, wrong)),
                          "independent_physical_final_row_left_to_right": [rows[4][i] for i in range(-4, 5)],
                          "correct_center": answer, "incorrect_filter_center": 0,
                          "independent_physical_updates": 4, "cutoff_algorithm_work": work},
        "primary_sources": {
            "notebook": "https://www.wolframcloud.com/obj/90ec1460-afdd-4dfe-a2d4-90cd535694ae",
            "notebook_download": "https://www.wolframcloud.com/download/90ec1460-afdd-4dfe-a2d4-90cd535694ae",
            "retrieved_notebook_sha256": "a863d44377c2782b5d1dc0fad3bfaa8238a3a547c925b2564093bd756264de2f",
            "support_recurrence": "https://mathematica.stackexchange.com/questions/318912/rule-30-finding-a-closed-formula-for-the-s-m-subset-recurrence",
            "retrieved": "2026-09-14"},
        "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in sources}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-fibonacci-interpolation-audit.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "integer_lagrange_weight_checks": result["integer_lagrange_weight_checks"],
                      "independent_physical_updates": 4}))
