"""A finite exact obstruction to charging one high-row bit per repeat.

Construct 1,664 distinct originals with one fixed low row, then replay every
one through all 20 guards using the unchanged independent Boolean oracle.
This refutes a conditional row bound, not the unconditional counting target.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import graph, origin, signature, load_oracle

LOW = "110110101010111001111101"
TAPE = "00011100001111111100"
ENDPOINT_AT_NINE = "321021321030322121310303203030303"


def main():
    started = time.monotonic()
    r, n = len(LOW), 9
    delta, _ = graph(n)
    q0 = origin(n, int(LOW[0]))
    states, edges = {q0}, []
    for i in range(1, r):
        local, following = {}, set()
        for q in states:
            outgoing = []
            for high in (0, 1):
                symbol = 2 * high + int(LOW[i])
                p = int(delta[q, symbol])
                if (p >> (2 * n - 1)) & 3 == int(ENDPOINT_AT_NINE[i]):
                    outgoing.append((symbol, p))
                    following.add(p)
            local[q] = outgoing
        edges.append(local)
        states = following
    target = signature(tuple(map(int, TAPE[:n])))
    remaining = [None] * r
    remaining[-1] = {target: 1, target + 1: 1}
    for i in range(r - 2, -1, -1):
        counts = Counter()
        for q, outgoing in edges[i].items():
            counts[q] = sum(remaining[i + 1].get(p, 0) for _, p in outgoing)
        remaining[i] = counts
    assert remaining[0][q0] == 1664

    originals = []
    stack = [(q0, (2 + int(LOW[0]),))]
    while stack:
        q, word = stack.pop()
        if len(word) == r:
            assert q in (target, target + 1)
            originals.append(word)
            continue
        for symbol, p in edges[len(word) - 1].get(q, ()):
            if remaining[len(word)].get(p, 0):
                stack.append((p, word + (symbol,)))
    assert len(originals) == len(set(originals)) == 1664

    oracle = load_oracle()
    comparisons = 0
    for word in originals:
        if time.monotonic() - started > 60:
            raise RuntimeError("Verification time cap reached")
        assert len(word) == 24 and word[0] >> 1 == 1
        assert "".join(str(x & 1) for x in word) == LOW
        a, b = [x >> 1 for x in word], [x & 1 for x in word]
        for i, scalar in enumerate(map(int, TAPE), 1):
            a, b, alive, actual = oracle(a, b, 1)
            comparisons += 1
            assert alive and actual == scalar
            if i == n:
                assert "".join(str(2 * x + y) for x, y in zip(a, b)) == ENDPOINT_AT_NINE
        _, _, alive, _ = oracle(a, b, 1)
        comparisons += 1
        assert not alive
    d = sum(a == b for a, b in zip(TAPE, TAPE[1:]))
    denominator = 2 ** (r - 1)
    ratio = Fraction(len(originals) * 2**d, denominator)
    assert d == 15 and ratio == Fraction(13, 2)
    serialized = ["".join(map(str, word)) for word in sorted(originals)]
    sources = (Path(__file__).resolve(), HERE / "cumulative_history_transfer.py", HERE / "panel/cert33.py")
    result = {"schema": "rule30.fixed-low-history-obstruction.v1", "complete": True,
              "scope": {"conditional_fixed_low_one_bit_bound_refuted": True,
                        "unconditional_one_bit_bound_refuted": False,
                        "arbitrary_prefactor_positive_rate_refuted": False,
                        "seed_reachability_claimed": False},
              "initial_length": r, "fixed_original_low_row": LOW, "successful_tape": TAPE,
              "repeats": d, "all_high_rows_with_legal_origin": denominator,
              "certified_distinct_original_ancestors": len(originals),
              "interpretation": "A directly replayed lower bound suffices for the conditional counterexample.",
              "conditional_one_bit_weighted_ratio_lower_bound": str(ratio),
              "attempted_oracle_updates": comparisons, "original_words": serialized,
              "original_words_sha256": hashlib.sha256(("\n".join(serialized) + "\n").encode()).hexdigest(),
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    output = HERE / "fixed-low-history-obstruction.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "independently_replayed_originals": len(originals),
                      "conditional_weighted_ratio": str(ratio),
                      "elapsed_seconds": round(time.monotonic() - started, 3),
                      "output": str(output)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
