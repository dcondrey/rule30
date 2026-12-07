"""Exact obstruction to signed local-pattern ranks at quiet clean returns."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from functools import cache
import hashlib
import json
from math import gcd
from pathlib import Path

from quiet_returns import first_return
from survivors import CAP_PATH, cap_language, macro, word
from verify import numbered_block, numbered_rows


HERE = Path(__file__).resolve().parent


def edge_output(edge: int, order: int, independent: bool = False) -> int:
    if independent:
        width = order + 4
        row, _ = numbered_block(edge & ((1 << width) - 1), edge >> width, width, (0, 0, 1, 1))
    else:
        row = macro(edge)
    return (row >> 4) & ((1 << order) - 1)


def relation(edge: int, order: int, independent: bool = False) -> tuple[int, ...]:
    dimension = 1 << order
    length = order + 7
    mask = dimension - 1

    @cache
    def cost(encoded: int) -> tuple[int, int]:
        return edge_output(encoded, order, independent), (encoded >> 4) & mask

    def path(vertex: int) -> Counter:
        result = Counter()
        state = 0
        for i in range(length):
            encoded = state | (((vertex >> i) & 1) << length)
            emitted, original = cost(encoded)
            result[emitted] += 1
            result[original] -= 1
            state = encoded >> 1
        assert state == vertex
        return result

    source = edge & ((1 << length) - 1)
    target = edge >> 1
    before, after = path(source), path(target)
    result = [before[i] - after[i] for i in range(dimension)]
    emitted, original = cost(edge)
    result[emitted] += 1
    result[original] -= 1
    return tuple(result)


def insert_integer_basis(vector: tuple[int, ...], basis: dict[int, tuple[int, ...]]) -> bool:
    reduced = list(vector)
    for pivot, row in sorted(basis.items()):
        if reduced[pivot]:
            factor, scale = reduced[pivot], row[pivot]
            reduced = [scale * x - factor * y for x, y in zip(reduced, row)]
            common = 0
            for value in reduced:
                common = gcd(common, value)
            if common > 1:
                reduced = [value // common for value in reduced]
    pivot = next((i for i, value in enumerate(reduced) if value), None)
    if pivot is None:
        return False
    if reduced[pivot] < 0:
        reduced = [-value for value in reduced]
    basis[pivot] = tuple(reduced)
    return True


def rank_fraction(rows: list[tuple[int, ...]]) -> int:
    basis = {}
    for row in rows:
        vector = {i: Fraction(value) for i, value in enumerate(row) if value}
        for pivot in sorted(basis):
            if pivot in vector:
                factor = vector[pivot]
                for i, value in basis[pivot].items():
                    updated = vector.get(i, Fraction(0)) - factor * value
                    if updated:
                        vector[i] = updated
                    else:
                        vector.pop(i, None)
        if vector:
            pivot = min(vector)
            scale = vector[pivot]
            basis[pivot] = {i: value / scale for i, value in vector.items()}
    return len(basis)


def certificate(order: int) -> dict:
    if type(order) is not int or not 1 <= order <= 8:
        raise ValueError("order must be an integer from one through eight")
    target_rank = 1 << (order - 1)
    basis = {}
    selected = []
    for edge in range(1 << (order + 8)):
        vector = relation(edge, order)
        if insert_integer_basis(vector, basis):
            selected.append({"edge": edge, "row": {str(i): value for i, value in enumerate(vector) if value}})
            if len(basis) == target_rank:
                break
    assert len(basis) == target_rank
    return {"order": order, "features": 1 << order, "rank": len(basis),
            "kernel_dimension": (1 << order) - len(basis), "relations": selected}


def verify_certificate(saved: dict) -> dict:
    order = saved["order"]
    if type(order) is not int or not 1 <= order <= 8:
        raise ValueError("invalid certificate order")
    dimension = 1 << order
    rows = []
    edges = set()
    for item in saved["relations"]:
        edge = item["edge"]
        assert type(edge) is int and 0 <= edge < (1 << (order + 8)) and edge not in edges
        edges.add(edge)
        expected = relation(edge, order, independent=True)
        sparse = {str(i): value for i, value in enumerate(expected) if value}
        assert sparse == item["row"]
        assert sum(expected) == 0
        divergence = [0] * (dimension // 2)
        for pattern, value in enumerate(expected):
            divergence[pattern >> 1] += value
            divergence[pattern & (dimension // 2 - 1)] -= value
        assert not any(divergence)
        rows.append(expected)
    exact_rank = rank_fraction(rows)
    assert exact_rank == dimension // 2 == saved["rank"]
    assert saved["features"] == dimension and saved["kernel_dimension"] == dimension // 2
    balanced = Counter(edge_output(edge, order) for edge in range(1 << (order + 8)))
    assert len(balanced) == dimension and set(balanced.values()) == {256}
    return {"order": order, "rank": exact_rank, "kernel_dimension": dimension - exact_rank,
            "independent_relations": len(rows), "balanced_preimages_per_output": 256}


def edge_step(state: int, width: int) -> int:
    return (state ^ ((state << 1) | (state << 2))) & ((1 << width) - 1)


def edge_block(state: int, width: int) -> int:
    for _ in range(4):
        state = edge_step(state, width)
    return state


def reverse_bits(state: int, width: int) -> int:
    return sum(((state >> i) & 1) << (width - i - 1) for i in range(width))


def verify_edge_permutation() -> dict:
    cases = 0
    for width in range(1, 10):
        states = set(range(1, 1 << width, 2))
        assert {edge_block(state, width) for state in states} == states
        for state in states:
            seed = reverse_bits(state, width) << 24
            final = list(numbered_rows(seed, 4, (0, 0, 1, 1)))[-1]
            right_edge = sum(final[-1 - i] << i for i in range(width))
            assert right_edge == edge_block(state, width)
            cases += 1
    return {"widths": list(range(1, 10)), "numbered_rule_cases": cases,
            "scope": "Finite checks of the triangular permutation proved for every width in RESULTS.md."}


def relay_seed(layers: int, remote: int = 0, guard: int = 22) -> int:
    if type(layers) is not int or layers < 0 or type(remote) is not int or remote < 0:
        raise ValueError("layers and remote must be nonnegative integers")
    if type(guard) is not int or guard < 22:
        raise ValueError("guard must be an integer at least 22")
    return sum(2 << (7 * j) for j in range(layers + 1)) | (remote << (7 * layers + guard))


def verify_quiet_embeddings() -> dict:
    capture = cap_language()
    for tail in range(2, 256, 4):
        combined, _ = numbered_block(2 | ((tail & 15) << 7), tail >> 4, 11, (0, 0, 1, 1))
        inner, _ = numbered_block(tail & 15, tail >> 4, 4, (0, 0, 1, 1))
        assert combined == 2 | (inner << 7)
    checked = 0
    for layers in (0, 1, 2, 4, 8):
        stable = sum(2 << (7 * j) for j in range(layers))
        for remote in (0, 1, 3, 85, 255):
            seed = relay_seed(layers, remote)
            rows = list(numbered_rows(seed, 8, (0, 0, 1, 1)))
            next_row = sum(bit << i for i, bit in enumerate(rows[4]))
            final = sum(bit << i for i, bit in enumerate(rows[8]))
            assert first_return(seed) == ("clean_return", 1, next_row)
            assert not capture.accepts(word(seed)) and not capture.accepts(word(next_row))
            assert (next_row & ((1 << (7 * layers + 18)) - 1)) == stable | (34 << (7 * layers))
            assert (final & ((1 << (7 * layers + 14)) - 1)) == stable | (522 << (7 * layers))
            assert capture.accepts(word(final))
            assert seed & ((1 << (7 * layers)) - 1) == next_row & ((1 << (7 * layers)) - 1)
            checked += 1
    return {"cases": checked, "relay_commutation_cones": 64,
            "first_return_blocks": 1, "cap_block": 2,
            "guard_bits_after_relays": 22, "stable_head_bits": "7 * layers",
            "scope": "Arbitrary remote finite words by the relay identity and radius-one locality."}


def main() -> None:
    saved = [certificate(order) for order in range(1, 9)]
    artifact = json.dumps({"drive": [0, 0, 1, 1], "certificates": saved}, indent=2) + "\n"
    (HERE / "additive-rank-certificate.json").write_text(artifact)
    checked = [verify_certificate(item) for item in saved]
    report = {"status": "passed", "scope": "No bounded-below signed additive rank using spatial patterns through eight cells plus arbitrary fixed head/right-edge corrections can strictly decrease at every uncaptured quiet clean return. Other rank classes remain open.",
              "bulk_conservation": checked, "quiet_embeddings": verify_quiet_embeddings(),
              "right_edge_permutation": verify_edge_permutation(),
              "certificate_sha256": hashlib.sha256(artifact.encode()).hexdigest(),
              "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("RESULTS.md", "additive_rank.py", "quiet_returns.py", "survivors.py", "verify.py", "test_additive_rank.py")},
              "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}
    (HERE / "additive-rank-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "bulk_conservation": checked,
                      "quiet_embeddings": report["quiet_embeddings"]["cases"],
                      "right_edge_cases": report["right_edge_permutation"]["numbered_rule_cases"]}, indent=2))


if __name__ == "__main__":
    main()
