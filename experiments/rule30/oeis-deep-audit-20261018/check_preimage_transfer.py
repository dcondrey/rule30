"""Check the two stated obstructions to a forward preimage-state update."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def forward(row):
    return (row >> 1) ^ (row | (row << 1))


def scalar_forward(row):
    return sum(
        (30 >> (4 * ((row >> i) & 1)
                + 2 * ((row >> (i - 1)) & 1)
                + ((row >> (i - 2)) & 1 if i > 1 else 0)) & 1) << (i - 1)
        for i in range(1, row.bit_length() + 2)
    )


def inverse_candidates(row):
    result, pairs = [], []
    for first in (0, 1):
        left, current, candidate = 0, first, first
        for index in range(row.bit_length() - 1):
            following = ((row >> index) & 1) ^ (left | current)
            candidate |= following << (index + 1)
            left, current = current, following
        pairs.extend((left, current))
        if (left, current) == (1, 0):
            require(forward(candidate) == row, "Constructed inverse fails")
            require(scalar_forward(candidate) == row, "Numbered-rule inverse fails")
            result.append(candidate)
    return pairs, result


def main():
    observations = []
    for row, expected_next, expected_state in (
        (193, 419, [1, 0, 1, 0]),
        (207, 440, [0, 1, 1, 0]),
    ):
        state, preimages = inverse_candidates(row)
        successor = forward(row)
        next_state, next_preimages = inverse_candidates(successor)
        require(row.bit_length() == 8 and row & 1 == 1, "Initial observations differ")
        require(state == [1, 0, 1, 0] and len(preimages) == 2, "Initial observer differs")
        require(successor == expected_next == scalar_forward(row), "Successor differs")
        require(next_state == expected_state, "Next observer differs")
        observations.append(dict(row=row, observer=state, preimages=preimages,
                                 successor=successor, next_observer=next_state,
                                 next_preimages=next_preimages,
                                 next_boundary_bit=successor & 1))
    require(observations[0]["next_boundary_bit"] != observations[1]["next_boundary_bit"],
            "Boundary separation fails")
    receipt = dict(status="PASS", scope="Two fixed counterexamples; no state-space search",
                   observations=observations,
                   source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in (HERE / "PREIMAGE-TRANSFER.md", Path(__file__).resolve())})
    (HERE / "preimage-transfer-verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
