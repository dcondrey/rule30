"""Exact bounded diagnostic for phase-dependent binary block embeddings.

This is not a Rule 30/R1 theorem.  For each b<=8, a candidate assigns the
two macro symbols distinct b-bit words.  Evolving b Rule 30 steps on every
three-block word must give a word determined by a XOR c alone.  The two
output words may differ from the input code (a code-phase transition).
No phase transitions survive in the tested range.

Convention: bit zero is the leftmost cell.  Shrinking a 3b-cell cone by b
time steps leaves exactly its b middle cells.  No frozen engine is edited
or imported; the local truth table is independently checked first.
"""

from itertools import product
import json


def cone(word: int, block_size: int) -> int:
    width = 3 * block_size
    for _ in range(block_size):
        # The output bit i represents the old cell i+1.
        word = (word ^ ((word >> 1) | (word >> 2))) & ((1 << (width - 2)) - 1)
        width -= 2
    return word


def main() -> None:
    for a, b, c in product((0, 1), repeat=3):
        assert cone(a | (b << 1) | (c << 2), 1) == ((30 >> (4 * a + 2 * b + c)) & 1)
    records = []
    for size in range(1, 9):
        count = 1 << size
        edges = []
        for zero in range(count):
            for one in range(count):
                if zero == one:
                    continue
                words = (zero, one)
                target = [None, None]
                for a, middle, c in product((0, 1), repeat=3):
                    source = words[a] | (words[middle] << size) | (words[c] << (2 * size))
                    output = cone(source, size)
                    result = a ^ c
                    if target[result] is None:
                        target[result] = output
                    elif target[result] != output:
                        break
                else:
                    if target[0] != target[1]:
                        edges.append([[zero, one], target])
        records.append({
            "block_size": size,
            "ordered_distinct_codes": count * (count - 1),
            "valid_phase_edges": edges,
        })
    print(json.dumps({"evidence": "C", "scope": "block sizes 1 through 8 only", "records": records}, indent=2))


if __name__ == "__main__":
    main()
