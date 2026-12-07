from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


CORE_EDGES = (
    ((1, 3),),
    ((0, 0), (1, 0)),
    ((0, 1), (0, 2)),
    ((1, 1), (1, 2)),
)


def local_iterate(word: int, steps: int) -> int:
    row = [(word >> j) & 1 for j in range(2 * steps, -1, -1)]
    for _ in range(steps):
        row = [a ^ (b | c) for a, b, c in zip(row, row[1:], row[2:])]
    assert len(row) == 1
    return row[0]


def graph(steps: int) -> list[list[list[int]]]:
    width = 1 << (2 * steps)
    result = []
    for p in range(4):
        for q in range(4):
            for word in range(width):
                outgoing = []
                for bit, next_p in CORE_EDGES[p]:
                    extended = (word << 1) | bit
                    output = local_iterate(extended, steps)
                    for label, next_q in CORE_EDGES[q]:
                        if output == label:
                            target = (4 * next_p + next_q) * width + extended % width
                            outgoing.append([target, bit, output])
                result.append(sorted(outgoing))
    return result


def positive_weights(edges: list[list[list[int]]]) -> tuple[list[int], int]:
    weights = [1] * len(edges)
    for power in range(20_001):
        image = [sum(weights[e[0]] for e in row) for row in edges]
        if all(7 * w > 5 * a for w, a in zip(weights, image)):
            return weights, power
        weights = [w + a for w, a in zip(weights, image)]
    raise RuntimeError("No exact positive-weight certificate within the construction bound")


def build() -> dict:
    graphs = []
    for steps in (1, 2):
        edges = graph(steps)
        weights, power = positive_weights(edges)
        graphs.append(
            {
                "lag": steps,
                "states": len(edges),
                "edges": edges,
                "positive_weights": weights,
                "construction_power": power,
            }
        )
    return {
        "rule": 30,
        "bound_numerator": 7,
        "bound_denominator": 5,
        "state_encoding": "(4 * input_core_state + output_core_state) * 2^(2*lag) + input_buffer",
        "buffer_order": "leftmost input bit is most significant",
        "core_pair_states": [[0, 1], [0, 2], [0, 3], [1, 2]],
        "core_edges": [[list(edge) for edge in row] for row in CORE_EDGES],
        "graphs": graphs,
        "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "Exact weighted path-count certificates for the first and second inverse-ambiguity return languages; the invariant-law and singleton consequences require the accompanying written reduction.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("certificate.json"))
    args = parser.parse_args()
    certificate = build()
    args.output.write_text(json.dumps(certificate, indent=2) + "\n")
    for item in certificate["graphs"]:
        print(
            f"lag={item['lag']} states={item['states']} "
            f"edges={sum(map(len, item['edges']))} power={item['construction_power']} "
            f"max_weight_bits={max(item['positive_weights']).bit_length()}"
        )
    print(f"certificate_sha256={hashlib.sha256(args.output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
