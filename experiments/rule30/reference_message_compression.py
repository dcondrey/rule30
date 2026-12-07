"""Exact controls for reference-exact nonnegative upper MPS compression.

Uses only the standard library. No original-frontier census, fitted model,
mixing experiment, or large transfer matrix is constructed. The all-length
theorems are proved in RESULTS-reference-message-compression.md.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def mv(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


@dataclass
class MPS:
    left: list
    sites: list
    right: list

    def suffix(self, j, word):
        value = self.right[:]
        for h in range(len(self.sites) - 1, j - 1, -1):
            value = mv(self.sites[h][word[h - j]], value)
        return value

    def evaluate(self, word):
        return dot(self.left, self.suffix(0, word))

    def words(self):
        return product(*(range(len(site)) for site in self.sites))


def reference_upper(exact, references):
    """Construct F>=exact, exact on references, with bond <=len(refs)+1.

    Returns the upper MPS, its exact nonnegative simulation matrices, and
    the distinct reference suffixes at each cut. Total suffix mass is
    contracted dynamically; no enumeration of nonreference words is used.
    """
    n = len(exact.sites)
    refs = sorted(set(tuple(w) for w in references))
    if not refs or any(len(w) != n for w in refs):
        raise ValueError("Expected a nonempty set of complete reference words")
    if any(not 0 <= x < len(exact.sites[j]) for w in refs
           for j, x in enumerate(w)):
        raise ValueError("Reference symbol is outside its physical alphabet")
    tails = [sorted({w[j:] for w in refs}) for j in range(n + 1)]
    totals = [None] * (n + 1)
    totals[n] = exact.right[:]
    for j in range(n - 1, -1, -1):
        rows = [mv(matrix, totals[j + 1]) for matrix in exact.sites[j]]
        totals[j] = [sum(values) for values in zip(*rows)]
    simulations = []
    for j in range(n + 1):
        columns = [exact.suffix(j, v) for v in tails[j]]
        complement = [a - sum(col[i] for col in columns)
                      for i, a in enumerate(totals[j])]
        assert all(x >= 0 for x in complement)
        columns.append(complement)
        simulations.append(list(map(list, zip(*columns))))
    sites = []
    for j, site in enumerate(exact.sites):
        compressed = []
        for x in range(len(site)):
            matrix = [[0] * (len(tails[j + 1]) + 1)
                      for _ in range(len(tails[j]) + 1)]
            for i, u in enumerate(tails[j]):
                if u[0] == x:
                    matrix[i][tails[j + 1].index(u[1:])] = 1
            for h, v in enumerate(tails[j + 1]):
                matrix[-1][h] = int((x,) + v not in tails[j])
            matrix[-1][-1] = 1
            compressed.append(matrix)
        sites.append(compressed)
    left = [sum(exact.left[i] * simulations[0][i][h]
                for i in range(len(exact.left)))
            for h in range(len(tails[0]) + 1)]
    return MPS(left, sites, [1, 0]), simulations, tails


def check_certificate(exact, upper, simulations):
    """Return validity and the number of componentwise inequalities checked."""
    count = 0
    if any(not isinstance(v, (int, Fraction)) or v < 0
           for message in (exact, upper)
           for vector in [message.left, message.right]
           for v in vector):
        return False, count
    arrays = [matrix for message in (exact, upper)
              for site in message.sites for matrix in site] + simulations
    if any(not isinstance(v, (int, Fraction)) or v < 0
           for matrix in arrays for row in matrix for v in row):
        return False, count
    for j, site in enumerate(exact.sites):
        for x, matrix in enumerate(site):
            for i in range(len(matrix)):
                for h in range(len(simulations[j + 1][0])):
                    lhs = sum(matrix[i][a] * simulations[j + 1][a][h]
                              for a in range(len(matrix[i])))
                    rhs = sum(simulations[j][i][a] * upper.sites[j][x][a][h]
                              for a in range(len(simulations[j][i])))
                    count += 1
                    if lhs > rhs:
                        return False, count
    for i, value in enumerate(exact.right):
        count += 1
        if value > dot(simulations[-1][i], upper.right):
            return False, count
    for h, value in enumerate(upper.left):
        count += 1
        if sum(exact.left[i] * simulations[0][i][h]
               for i in range(len(exact.left))) > value:
            return False, count
    return True, count


def compression_controls():
    rng = random.Random(303013)
    records = []
    inequalities = words_checked = rejected = 0
    for alphabets in [(2, 4, 4), (2, 4, 4, 4), (3, 2, 3, 2), (2, 2)]:
        sites = [[[[rng.randrange(3) for _ in range(3)] for _ in range(3)]
                  for _ in range(size)] for size in alphabets]
        exact = MPS([1, 2, 0], sites, [2, 0, 1])
        words = list(exact.words())
        if alphabets == (2, 2):
            cases = [tuple(words)]  # Empty complement at the full-word cut.
        else:
            shared_tail = (1,) + words[0][1:]
            cases = [(words[0],), (words[0], words[-1]),
                     (words[0], shared_tail, words[-1])]
        for references in cases:
            upper, simulations, tails = reference_upper(exact, references)
            valid, checks = check_certificate(exact, upper, simulations)
            assert valid
            inequalities += checks
            assert max(len(row) for matrix in simulations for row in matrix) <= len(references) + 1
            complement = sum(exact.evaluate(w) for w in words if w not in references)
            for word in words:
                value, bound = exact.evaluate(word), upper.evaluate(word)
                assert bound >= value
                assert bound == (value if word in references else complement)
                words_checked += 1
            invalid = deepcopy(upper)
            assert any(x > 0 for x in invalid.left)
            invalid.left = [0] * len(invalid.left)
            assert not check_certificate(exact, invalid, simulations)[0]
            rejected += 1
            records.append({"alphabets": list(alphabets),
                            "references": [list(w) for w in references],
                            "bond_dimensions": [len(t) + 1 for t in tails],
                            "root_complement_mass": complement,
                            "reference_values": [exact.evaluate(w) for w in references],
                            "inequalities_checked": checks,
                            "word_comparisons": len(words)})
    return {"instances": len(records), "inequalities_checked": inequalities,
            "word_comparisons": words_checked,
            "invalid_boundary_certificates_rejected": rejected,
            "records": records}


def channel(q, symbol, n):
    """Exact spatial cascade, preserving all four labeled choices."""
    previous = q & 1
    u, v = symbol >> 1, symbol & 1
    result = u
    for j in range(n):
        pair = (q >> (2 * j + 1)) & 3
        a, b = pair >> 1, pair & 1
        v = b ^ (previous | v)
        u = a ^ (v | u)
        result |= (2 * u + v) << (2 * j + 1)
        previous = a
    return result


def pull(values, edges):
    return [sum(values[v] for v in row) / 4 for row in edges]


def push(measure, edges):
    result = [Fraction(0)] * len(measure)
    for q, weight in enumerate(measure):
        for v in edges[q]:
            result[v] += weight / 4
    return result


def error_controls():
    records = []
    vector_comparisons = root_comparisons = successor_controls = 0
    for n in (1, 2, 3):
        size = 2 * 4 ** n
        edges = [[channel(q, x, n) for x in range(4)] for q in range(size)]
        mu = [Fraction(0)] * size
        for beta in (0, 1):
            origin = 1 + sum((2 + beta) << (2 * j + 1) for j in range(n))
            mu[origin] = Fraction(1, 2)
        # The complete constant-zero guarded signature has pairs 0,3,0,... .
        target = sum((3 if j % 2 else 0) << (2 * j + 1) for j in range(n))
        leaf = [Fraction(int(q in (target, target + 1))) for q in range(size)]
        exact = leaf[:]
        upper = leaf[:]
        errors = []
        B = 4
        for j in range(1, B + 1):
            error = [Fraction(0)] * size
            error[(7 * j + n) % size] = Fraction(1, j + 3)
            error[(11 * j + 2 * n) % size] += Fraction(1, 2 * j + 5)
            errors.append(error)
            exact = pull(exact, edges)
            upper = [a + b for a, b in zip(pull(upper, edges), error)]
        accumulated = [Fraction(0)] * size
        terms = []
        for j, error in enumerate(errors, 1):
            remaining = error[:]
            distribution = mu[:]
            for _ in range(B - j):
                remaining = pull(remaining, edges)
                distribution = push(distribution, edges)
            assert dot(mu, remaining) == dot(distribution, error)
            root_comparisons += 1
            terms.append(dot(distribution, error))
            accumulated = [a + b for a, b in zip(accumulated, remaining)]
        assert [a - b for a, b in zip(upper, exact)] == accumulated
        vector_comparisons += size
        root_error = dot(mu, upper) - dot(mu, exact)
        assert root_error == sum(terms)
        root_comparisons += 1
        equality_cases = []
        distribution = mu[:]
        for m in range(4):
            inside = next(q for q, p in enumerate(distribution) if p > 0)
            outside = next((q for q, p in enumerate(distribution) if not p), None)
            for label, q in [("reachable_positive_error", inside),
                             ("unreachable_error", outside)]:
                if q is None:
                    continue
                error = [Fraction(0)] * size
                error[q] = Fraction(2, 7)
                propagated = error[:]
                for _ in range(m):
                    propagated = pull(propagated, edges)
                observed = dot(mu, propagated)
                expected = distribution[q] * error[q]
                assert observed == expected
                assert (observed == 0) == (distribution[q] == 0)
                successor_controls += 1
                equality_cases.append({"remaining_steps": m, "case": label,
                                       "column": q, "path_mass": str(distribution[q]),
                                       "root_error": str(observed)})
            distribution = push(distribution, edges)
        records.append({"depth": n, "states": size, "spatial_transfers": B,
                        "root_error": str(root_error),
                        "weighted_error_terms": list(map(str, terms)),
                        "successor_controls": equality_cases})
    return {"function_identity_components": vector_comparisons,
            "root_identity_checks": root_comparisons,
            "successor_equality_checks": successor_controls, "records": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=HERE / "reference-message-compression.json")
    args = parser.parse_args()
    start = time.monotonic()
    artifact = {"scope": "Exact finite algebra controls for proved all-length message theorems; no new counting bound or frontier census.",
                "compression": compression_controls(), "error_propagation": error_controls()}
    inputs = [Path(__file__), ROOT / "docs/rule30/RESULTS-reference-message-compression.md",
              ROOT / "docs/rule30/RESULTS-history-transfer-mixing.md"]
    artifact["source_sha256"] = {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in inputs}
    artifact["elapsed_seconds"] = round(time.monotonic() - start, 6)
    args.output.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output),
                      "compression_instances": artifact["compression"]["instances"],
                      "inequalities": artifact["compression"]["inequalities_checked"],
                      "word_comparisons": artifact["compression"]["word_comparisons"],
                      "error_identity_components": artifact["error_propagation"]["function_identity_components"],
                      "successor_equality_checks": artifact["error_propagation"]["successor_equality_checks"]}, sort_keys=True))


if __name__ == "__main__":
    main()
