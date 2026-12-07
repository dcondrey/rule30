"""Exact four-bond MPO for the fully guarded history transfer.

Certifies the local eight-to-four quotient, an operator-rank lower bound,
and bounded comparisons against the maintained scalar column recurrence.
It also implements exact nonnegative MPS application and a sufficient local
majorant certificate. No original-frontier census or SVD is performed.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from constant_high_history_certificate import column_step
from cumulative_history_transfer import origin, signature


def local4(bond, x):
    """Return (new physical pair, next bond), each encoded high*2+low."""
    t, z = divmod(bond, 2)
    a, b = divmod(x, 2)
    d = b ^ z
    c = a ^ (d | t)
    return 2 * c + d, 2 * c + (a | d)


def local8(bond, x):
    p, t, v = bond >> 2, (bond >> 1) & 1, bond & 1
    a, b = divmod(x, 2)
    d = b ^ (p | v)
    c = a ^ (d | t)
    return 2 * c + d, 4 * a + 2 * c + d


def quotient(bond):
    return 2 * ((bond >> 1) & 1) + ((bond >> 2) | (bond & 1))


def left_counts(old_a, new_a):
    """Unnormalized boundary; divide the entire operator by four for P."""
    values = [0] * 4
    for low in (0, 1):
        values[2 * new_a + (old_a | low)] += 1
    return values


def transition_row(q, n):
    """Contract MPO for fixed old column, producing only nonzero targets."""
    out = Counter()
    for new_a in (0, 1):
        for bond, multiplicity in enumerate(left_counts(q & 1, new_a)):
            if not multiplicity:
                continue
            target = new_a
            for j in range(n):
                y, bond = local4(bond, (q >> (2 * j + 1)) & 3)
                target |= y << (2 * j + 1)
            out[target] += multiplicity
    return out


def operator_entry(q, target, n):
    return transition_row(q, n)[target]


@dataclass
class MPS:
    # left[a] is a row vector; site[j][x] maps bond j to bond j+1.
    left: np.ndarray
    sites: list[np.ndarray]
    right: np.ndarray

    def evaluate(self, q):
        row = self.left[q & 1]
        for j, site in enumerate(self.sites):
            row = row @ site[(q >> (2 * j + 1)) & 3]
        return int(row @ self.right)


def terminal_message(tape):
    target = signature(tuple(tape))
    sites = []
    for j in range(len(tape)):
        site = np.zeros((4, 1, 1), dtype=object)
        site[(target >> (2 * j + 1)) & 3, 0, 0] = 1
        sites.append(site)
    return MPS(np.ones((2, 1), dtype=object), sites,
               np.ones(1, dtype=object))


def apply_count_transfer(message):
    """Exact T application, not P: every original-symbol choice counted once."""
    old_dim = message.left.shape[1]
    left = np.zeros((2, 4 * old_dim), dtype=object)
    for a in (0, 1):
        for c in (0, 1):
            for bond, multiplicity in enumerate(left_counts(a, c)):
                left[a, bond * old_dim:(bond + 1) * old_dim] += (
                    multiplicity * message.left[c])
    sites = []
    for original in message.sites:
        _, d_in, d_out = original.shape
        expanded = np.zeros((4, 4 * d_in, 4 * d_out), dtype=object)
        for x in range(4):
            for bond in range(4):
                y, following = local4(bond, x)
                expanded[x, bond * d_in:(bond + 1) * d_in,
                         following * d_out:(following + 1) * d_out] += original[y]
        sites.append(expanded)
    return MPS(left, sites, np.tile(message.right, 4))


def check_majorant(exact, upper, simulations):
    """Check a sufficient pointwise upper certificate in exact arithmetic.

    S_j has shape (exact bond dimension, upper bond dimension).
    E_j(x) S_(j+1) <= S_j B_j(x), r_E <= S_n r_B,
    and l_E(a) S_0 <= l_B(a). All arrays must be nonnegative.
    False means this supplied certificate fails, not that no majorant exists.
    """
    if len(exact.sites) != len(upper.sites):
        return False
    n = len(exact.sites)
    if len(simulations) != n + 1:
        return False
    def valid_message(message):
        if message.left.ndim != 2 or message.left.shape[0] != 2 or message.right.ndim != 1:
            return False
        previous = message.left.shape[1]
        for site in message.sites:
            if site.ndim != 3 or site.shape[:2] != (4, previous):
                return False
            previous = site.shape[2]
        return message.right.shape == (previous,)

    if not valid_message(exact) or not valid_message(upper):
        return False
    e_dims = [exact.left.shape[1]] + [site.shape[2] for site in exact.sites]
    b_dims = [upper.left.shape[1]] + [site.shape[2] for site in upper.sites]
    if any(s.shape != (de, db) for s, de, db in zip(simulations, e_dims, b_dims)):
        return False
    arrays = ([exact.left, exact.right, upper.left, upper.right]
              + exact.sites + upper.sites + simulations)
    if any(not isinstance(value, (int, np.integer, Fraction))
           for array in arrays for value in array.flat):
        return False  # Floating inequalities are not exact proof certificates.
    if any(np.any(x < 0) for x in arrays):
        return False
    try:
        if not np.all(exact.right <= simulations[-1] @ upper.right):
            return False
        if not np.all(exact.left @ simulations[0] <= upper.left):
            return False
        for j, (e, b) in enumerate(zip(exact.sites, upper.sites)):
            for x in range(4):
                if not np.all(e[x] @ simulations[j + 1] <= simulations[j] @ b[x]):
                    return False
    except ValueError:
        return False
    return True


def quotient_certificate():
    s = np.zeros((8, 4), dtype=object)
    for i in range(8):
        s[i, quotient(i)] = 1
    for x in range(4):
        for y in range(4):
            w8, w4 = np.zeros((8, 8), dtype=object), np.zeros((4, 4), dtype=object)
            for bond in range(8):
                output, following = local8(bond, x)
                if output == y:
                    w8[bond, following] = 1
            for bond in range(4):
                output, following = local4(bond, x)
                if output == y:
                    w4[bond, following] = 1
            assert np.array_equal(w8 @ s, s @ w4)
    boundaries = []
    for a in (0, 1):
        for c in (0, 1):
            l8 = np.zeros(8, dtype=object)
            for low in (0, 1):
                l8[4 * a + 2 * c + low] += 1
            l4 = np.array(left_counts(a, c), dtype=object)
            assert np.array_equal(l8 @ s, l4)
            boundaries.append({"old_A0": a, "new_A0": c,
                               "unnormalized_left": list(map(int, l4))})
    assert np.array_equal(np.ones(8, dtype=object), s @ np.ones(4, dtype=object))
    return {"quotient": [quotient(i) for i in range(8)],
            "local_matrix_equalities": 16, "boundary_equalities": 5,
            "boundaries": boundaries}


def rank_certificate():
    # Row = (old A0, old pair1, new A0, new pair1).
    rows = [(0, 0, 0, 0), (0, 2, 1, 0), (0, 0, 1, 2), (0, 2, 0, 2)]
    cols = [(0, 0), (1, 0), (0, 2), (1, 2)]
    minor = []
    for a, x, c, y in rows:
        line = []
        for last_x, last_y in cols:
            q = a + 2 * x + 8 * last_x
            target = c + 2 * y + 8 * last_y
            # Independent scalar recurrence, not the MPO implementation.
            line.append(sum(column_step(q, 2, z) == target for z in range(4)))
        minor.append(line)
    assert minor == np.eye(4, dtype=int).tolist()
    depth_one_minor = []
    for a, c in ((0, 0), (0, 1), (1, 0), (1, 1)):
        depth_one_minor.append([
            sum(column_step(a + 2 * x, 1, z) == c + 2 * y for z in range(4))
            for x, y in cols])
    assert depth_one_minor == [[1, 1, 0, 0], [0, 0, 1, 1],
                               [0, 2, 0, 0], [0, 0, 0, 2]]
    return {"depth": 2, "operator": "T=4P", "row_labels": rows,
            "column_labels": cols, "minor": minor, "determinant": 1,
            "depth_one_minor": depth_one_minor, "depth_one_determinant": -4,
            "conclusion": "operator Schmidt rank at this cut is exactly four"}


def verify(deadline):
    result = {"local_quotient": quotient_certificate(), "minimal_bond": rank_certificate()}
    entries = edges = 0
    for n in range(1, 4):
        for q in range(2 * 4**n):
            expected = Counter(column_step(q, n, x) for x in range(4))
            actual = transition_row(q, n)
            assert actual == expected
            assert sum(actual.values()) == 4
            entries += 2 * 4**n  # Equality of sparse rows also certifies zero entries.
            edges += 4
    result["scalar_column_controls"] = {"depths": [1, 2, 3],
                                         "operator_entries": entries, "labelled_edges": edges}
    records, comparisons = [], 0
    for text in ("0", "11", "101", "0010", "001001111"):
        tape = tuple(map(int, text))
        n = len(tape)
        message = terminal_message(tape)
        # Small depths cover every column. At depth nine use selected columns;
        # there is no claim that sampling supplies the all-depth proof.
        columns = (list(range(2 * 4**n)) if n <= 4 else
                   [origin(n, b) for b in (0, 1)]
                   + [signature(tape) + b for b in (0, 1)]
                   + [0, 1, 2 * 4**n - 1])
        for b in range(3):
            def explicit(q, remaining):
                if not remaining:
                    return int((q & ~1) == signature(tape))
                return sum(explicit(column_step(q, n, symbol), remaining - 1)
                           for symbol in range(4))

            for q in columns:
                assert message.evaluate(q) == explicit(q, b)
                comparisons += 1
            count = sum(message.evaluate(origin(n, beta)) for beta in (0, 1))
            records.append({"tape": text, "original_length": b + 1,
                            "exact_original_ancestors": count,
                            "uncompressed_mps_bond": 4**b})
            if b < 2:
                message = apply_count_transfer(message)
            if time.monotonic() > deadline:
                raise RuntimeError("Time cap: certificate incomplete")
    result["mps_application"] = {"exact_column_comparisons": comparisons, "records": records}

    # A genuine majorant of a guarded message, including strict domination,
    # exercises both boundary orientation and invalid-certificate rejection.
    exact = apply_count_transfer(terminal_message((1, 0, 1)))
    upper = MPS(exact.left.copy(), [site.copy() for site in exact.sites], exact.right * 2)
    simulations = [np.eye(4, dtype=object) for _ in range(4)]
    assert check_majorant(exact, upper, simulations)
    assert all(exact.evaluate(q) <= upper.evaluate(q) for q in range(128))
    invalid = MPS(upper.left, upper.sites, np.zeros(4, dtype=object))
    assert not check_majorant(exact, invalid, simulations)
    invalid_left = MPS(np.zeros((2, 4), dtype=object), upper.sites, upper.right)
    assert not check_majorant(exact, invalid_left, simulations)
    floating = MPS(upper.left.astype(float), upper.sites, upper.right)
    assert not check_majorant(exact, floating, simulations)
    malformed = MPS(upper.left, upper.sites[:-1] + [upper.sites[-1][:3]], upper.right)
    assert not check_majorant(exact, malformed, simulations)
    rational = MPS(upper.left * Fraction(3, 2), upper.sites, upper.right)
    assert check_majorant(exact, rational, simulations)
    result["majorant_checker_controls"] = {"valid": 2, "invalid": 4,
                                            "pointwise_comparisons": 128}
    witnesses = []
    for text, b, q, expected in (("11", 1, 25, 4), ("000", 2, 21, 6)):
        tape = tuple(map(int, text))
        target = signature(tape)
        paths = []
        for symbols in product(range(4), repeat=b):
            current = q
            for symbol in symbols:
                current = column_step(current, len(tape), symbol)
            if (current & ~1) == target:
                paths.append({"symbols": list(symbols), "final_column": current})
        assert len(paths) == expected and expected > 2**b
        witnesses.append({"tape": text, "spatial_steps": b, "column": q,
                          "exact_message_value": expected, "proposed_ceiling": 2**b,
                          "accepting_paths": paths,
                          "column_is_not_an_original_frontier": True})
    result["refuted_maximum_bound"] = {
        "claim": "max_q T_n^b g_alpha(q) <= 2^b whenever n>=b+1",
        "witnesses": witnesses,
        "does_not_refute_original_ancestor_inequality": True,
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=20)
    parser.add_argument("--output", type=Path, default=HERE / "guarded-history-mpo.json")
    args = parser.parse_args()
    started = time.monotonic()
    result = verify(started + args.seconds)
    result["scope"] = {
        "proved": "exact all-depth bond-four MPO; minimal bond at every positive depth; local upper-certificate theorem",
        "not_proved": ["positive repeat information rate", "mortality", "period-two exclusion"],
        "arithmetic": "integer transfer counts and rational certificate coefficients; P is T divided by four once per spatial step",
        "no_frontier_census": True,
    }
    result["seconds"] = round(time.monotonic() - started, 6)
    result["source_sha256"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (Path(__file__), HERE / "constant_high_history_certificate.py",
                  HERE / "cumulative_history_transfer.py")}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"output": str(args.output), "seconds": result["seconds"],
                      "bond": 4, "status": "verified"}))


if __name__ == "__main__":
    main()
