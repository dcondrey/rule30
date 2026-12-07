"""Verify the finite return-language certificate independently of its builder."""

from __future__ import annotations

import argparse
from copy import deepcopy
from fractions import Fraction
import hashlib
from itertools import combinations, product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def numbered_gate(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def inverse_maps(rule: int) -> list[list[int]]:
    maps = []
    for output in range(2):
        row = []
        for pair in range(4):
            center, right = divmod(pair, 2)
            choices = [left for left in range(2)
                       if numbered_gate(rule, left, center, right) == output]
            assert len(choices) == 1
            row.append(2 * choices[0] + center)
        maps.append(row)
    return maps


def inverse_subset_graph(size: int, rule: int = 30):
    states = list(combinations(range(4), size))
    maps = inverse_maps(rule)
    edges = [[] for _ in states]
    for source, target, bit in product(range(len(states)), range(len(states)), range(2)):
        image = tuple(sorted({maps[bit][value] for value in states[target]}))
        if image == states[source]:
            edges[source].append((bit, target))
    return states, edges


def productive_vertices(edges):
    active = set(range(len(edges)))
    while True:
        retained = {source for source in active
                    if any(target in active for _, target in edges[source])}
        if retained == active:
            return active
        active = retained


def recurrent_vertices(edges):
    reach = [{target for _, target in row} for row in edges]
    for middle in range(len(edges)):
        for source in range(len(edges)):
            if middle in reach[source]:
                reach[source].update(reach[middle])
    return {state for state in range(len(edges)) if state in reach[state]}


def ambiguity_core():
    states, graph = inverse_subset_graph(2)
    recurrent = sorted(recurrent_vertices(graph))
    core = [states[state] for state in recurrent]
    indices = {state: index for index, state in enumerate(recurrent)}
    edges = [sorted((bit, indices[target]) for bit, target in graph[state]
                    if target in indices) for state in recurrent]
    assert core == [(0, 1), (0, 2), (0, 3), (1, 2)]
    assert len(productive_vertices(graph)) == 5
    return core, edges


def shrink(bits, steps: int, rule: int = 30) -> int:
    row = list(bits)
    assert len(row) == 2 * steps + 1
    for _ in range(steps):
        row = [numbered_gate(rule, row[i], row[i + 1], row[i + 2])
               for i in range(len(row) - 2)]
    assert len(row) == 1
    return row[0]


def return_graph(lag: int, core_edges, rule: int = 30):
    buffers = list(product(range(2), repeat=2 * lag))
    states = list(product(range(4), range(4), range(len(buffers))))
    index = {state: number for number, state in enumerate(states)}
    buffer_index = {bits: number for number, bits in enumerate(buffers)}
    result = []
    for source_input, source_output, memory in states:
        outgoing = []
        for bit, next_input in core_edges[source_input]:
            cone = buffers[memory] + (bit,)
            output = shrink(cone, lag, rule)
            for label, next_output in core_edges[source_output]:
                if label == output:
                    next_memory = buffer_index[cone[1:]]
                    target = index[next_input, next_output, next_memory]
                    outgoing.append([target, bit, output])
        result.append(sorted(outgoing))
    return result


def weighted_inequality(edges, weights):
    assert len(edges) == len(weights)
    assert all(type(value) is int and value > 0 for value in weights)
    images = [sum(weights[target] for target, _, _ in row) for row in edges]
    margins = [7 * value - 5 * image for value, image in zip(weights, images)]
    assert min(margins) > 0
    return images, margins


def expect_rejection(operation):
    try:
        operation()
    except AssertionError:
        return True
    raise AssertionError("A negative control was unexpectedly accepted")


def same_edges(actual, expected):
    assert actual == expected


def cyclic_word_accepted(word, core_edges):
    for initial in range(4):
        states = {initial}
        for bit in word:
            states = {target for state in states for label, target in core_edges[state]
                      if label == bit}
        if initial in states:
            return True
    return False


def periodic_step(word):
    length = len(word)
    return tuple(numbered_gate(30, word[(i - 1) % length], word[i],
                               word[(i + 1) % length]) for i in range(length))


def verify(certificate):
    assert certificate["rule"] == 30
    assert certificate["bound_numerator"] == 7
    assert certificate["bound_denominator"] == 5
    core, core_edges = ambiguity_core()
    assert certificate["core_pair_states"] == [list(state) for state in core]
    assert certificate["core_edges"] == [[list(edge) for edge in row] for row in core_edges]
    assert [entry["lag"] for entry in certificate["graphs"]] == [1, 2]

    triples, triple_edges = inverse_subset_graph(3)
    productive = productive_vertices(triple_edges)
    triple_transitions = sorted(
        (triples[source], bit, triples[target]) for source in productive
        for bit, target in triple_edges[source] if target in productive)
    assert triple_transitions == [((0, 1, 2), 1, (0, 1, 2)),
                                  ((0, 2, 3), 0, (0, 1, 2))]
    assert all(len(set(row)) == 3 for row in inverse_maps(30))
    assert all(len(set(row)) == 4 for row in inverse_maps(90))
    _, rule90_triples = inverse_subset_graph(3, 90)
    rule90_active = productive_vertices(rule90_triples)
    assert any(bit == 0 and target in rule90_active for state in rule90_active
               for bit, target in rule90_triples[state])

    graph_receipts = []
    negative_controls = []
    for entry in certificate["graphs"]:
        lag = entry["lag"]
        edges = return_graph(lag, core_edges)
        assert entry["states"] == 16 * 2 ** (2 * lag) == len(edges)
        same_edges(entry["edges"], edges)
        weights = entry["positive_weights"]
        images, margins = weighted_inequality(edges, weights)
        constructed = [1] * len(edges)
        for _ in range(entry["construction_power"]):
            constructed = [constructed[source] + sum(constructed[target]
                           for target, _, _ in row) for source, row in enumerate(edges)]
        assert weights == constructed
        zero_state = (4 * 2 + 2) * 2 ** (2 * lag)
        assert [zero_state, 0, 0] in edges[zero_state]

        altered = deepcopy(edges)
        changed_row = next(row for row in altered if row)
        changed_row[0][0] = (changed_row[0][0] + 1) % len(edges)
        assert expect_rejection(lambda: same_edges(altered, edges))
        assert expect_rejection(lambda: weighted_inequality(edges, [1] * len(edges)))
        wrong_rule_edges = return_graph(lag, core_edges, 150)
        assert expect_rejection(lambda: same_edges(wrong_rule_edges, edges))
        ratio = max(Fraction(image, value) for image, value in zip(images, weights))
        graph_receipts.append({
            "lag": lag,
            "states": len(edges),
            "edges": sum(map(len, edges)),
            "inequalities_checked": len(edges),
            "minimum_integer_margin": min(margins),
            "maximum_weight_bits": max(weights).bit_length(),
            "maximum_exact_weighted_ratio": str(ratio),
            "construction_power_checked": entry["construction_power"],
            "constant_zero_cycle": True,
        })
        negative_controls.append({"lag": lag, "corrupted_edge_rejected": True,
                                  "unit_weights_rejected": True, "wrong_rule_150_rejected": True})

    return_controls = 0
    for data in product(range(2), repeat=4):
        word = tuple(bit for datum in data for bit in (1, 1, datum))
        assert cyclic_word_accepted(word, core_edges)
        assert cyclic_word_accepted(periodic_step(periodic_step(word)), core_edges)
        return_controls += 1

    return {
        "status": "passed",
        "graphs": graph_receipts,
        "inverse_pair_maps": inverse_maps(30),
        "productive_triple_transitions": triple_transitions,
        "negative_controls": negative_controls,
        "rule90_inverse_rank_control": True,
        "periodic_two_step_return_controls": return_controls,
        "proof_scope": {
            "certificate": "Every independently reconstructed graph row satisfies the exact positive-weight inequality 5 A v < 7 v. This certifies all-length path-count bounds for these two finite graphs.",
            "inverse_graphs": "The complete finite inverse graphs supply the pair-core and eventual-one triple language used by the written fiber argument.",
            "periodic_controls": "Sixteen finite periodic examples check that the two-step return language is nonempty; no general return classification follows from them.",
            "measure_reduction": "The tail-event partition, entropy mixture and invariant-law reduction are written proofs, not consequences of bounded trajectory measurements.",
            "singleton": "No entropy lower bound for an actual singleton empirical accumulation law is proved by this verifier.",
        },
    }


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    if args.write and not args.report_sha:
        parser.error("--write requires the frozen --report-sha")
    report = HERE / "RESULTS.md"
    if args.report_sha and digest(report) != args.report_sha:
        parser.error("RESULTS.md differs from --report-sha")
    certificate = json.loads((HERE / "certificate.json").read_text())
    assert certificate["generator_sha256"] == digest(HERE / "build_certificate.py")
    receipt = verify(certificate)
    receipt["artifacts"] = {name: digest(HERE / name) for name in
                            ("certificate.json", "build_certificate.py", "verify_certificate.py")}
    if args.report_sha:
        receipt["artifacts"]["RESULTS.md"] = args.report_sha
    if args.write:
        (HERE / "verification.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "passed", "graphs": len(receipt["graphs"]),
                      "states": sum(item["states"] for item in receipt["graphs"]),
                      "edges": sum(item["edges"] for item in receipt["graphs"]),
                      "periodic_controls": receipt["periodic_two_step_return_controls"],
                      "receipt_written": args.write}))


if __name__ == "__main__":
    main()
