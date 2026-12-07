from __future__ import annotations

import argparse
import hashlib
import json
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "CONTROL-210.md"
RECEIPT = ROOT / "control210_characteristic_verification.json"
TABLE = {
    "A": (0, ("A", "C")),
    "B": (1, ("A", "C")),
    "C": (0, ("B", "C")),
}


def numbered(a: int, b: int, c: int) -> int:
    return (210 >> ((a << 2) | (b << 1) | c)) & 1


def cone(word: tuple[int, ...], steps: int) -> int:
    row = word
    for _ in range(steps):
        row = tuple(numbered(*row[i : i + 3]) for i in range(len(row) - 2))
    assert len(row) == 1
    return row[0]


def scan(state: str, value: int, width: int) -> int:
    output = 0
    for i in range(width):
        bit = (value >> i) & 1
        flip, sections = TABLE[state]
        output |= (bit ^ flip) << i
        state = sections[bit]
    return output


def packed(state: str, value: int) -> int:
    output = value ^ ((value << 2) & ~(value << 1))
    if state == "B":
        output ^= 1
    elif state == "C":
        output ^= 2 * (1 - (value & 1))
    return output


def periodic_step(row: tuple[int, ...]) -> tuple[int, ...]:
    size = len(row)
    return tuple(numbered(row[i], row[(i + 1) % size], row[(i + 2) % size]) for i in range(size))


def text(word: tuple[int, ...]) -> str:
    return "".join(map(str, word))


def verify() -> dict:
    gate_cases = []
    for a, b, c in product((0, 1), repeat=3):
        output = numbered(a, b, c)
        assert output == a ^ (c & (1 ^ b))
        gate_cases.append({"word": f"{a}{b}{c}", "output": output})

    square_cases = []
    admitted_tails = set()
    zero_separated_cases = 0
    for word in product((0, 1), repeat=5):
        a, b, c, d, e = word
        output = cone(word, 2)
        residual = e & (1 ^ d) & (1 ^ b)
        assert output == a ^ residual
        if output == a:
            admitted_tails.add(text(word[1:]))
        zeros = [i for i, bit in enumerate(word) if bit == 0]
        if all(j - i >= 3 for i, j in zip(zeros, zeros[1:])):
            assert output == a
            zero_separated_cases += 1
        square_cases.append({"word": text(word), "output": output, "fixed": output == a})
    forbidden_tails = sorted({text(w) for w in product((0, 1), repeat=4)} - admitted_tails)
    assert forbidden_tails == ["0001", "0101"]

    state_for_pair = {(0, 0): "A", (0, 1): "B", (1, 0): "C", (1, 1): "C"}
    boundary_cases = []
    for near, far, bit in product((0, 1), repeat=3):
        state = state_for_pair[near, far]
        flip, sections = TABLE[state]
        assert numbered(bit, near, far) == bit ^ flip
        assert sections[bit] == state_for_pair[bit, near]
        boundary_cases.append({"boundary": f"{near}{far}", "input": bit,
                               "state": state, "output": bit ^ flip, "section": sections[bit]})

    reset_cases = []
    for state in TABLE:
        for digit in range(4):
            section = state
            for i in range(2):
                section = TABLE[section][1][(digit >> i) & 1]
            assert section == ("A", "B", "C", "C")[digit]
            reset_cases.append({"state": state, "low_bit_first_digit": digit, "section": section})

    packed_cases = []
    for state in TABLE:
        for value in range(32):
            output = scan(state, value, 9)
            assert output == packed(state, value)
            if value:
                assert output.bit_length() == value.bit_length() + 2
            packed_cases.append({"state": state, "input": value, "output": output})

    backgrounds = []
    for row in ((0,), (1,), (0, 1)):
        first = periodic_step(row)
        second = periodic_step(first)
        backgrounds.append({"input": text(row), "first": text(first), "second": text(second)})
    assert backgrounds == [
        {"input": "0", "first": "0", "second": "0"},
        {"input": "1", "first": "1", "second": "1"},
        {"input": "01", "first": "00", "second": "00"},
    ]

    perturbation_cases = []
    supports = []
    for steps in range(3):
        zero_sites = []
        for i in range(-2 * steps, 1):
            word = tuple(int(i + j != 0) for j in range(2 * steps + 1))
            output = cone(word, steps)
            if output == 0:
                zero_sites.append(i)
            perturbation_cases.append({"time": steps, "site": i, "word": text(word), "output": output})
        supports.append(zero_sites)
    assert supports == [[0], [-1, 0], [0]]

    loops = []
    for word in ("1111", "0111"):
        vertex = "111"
        vertices = [vertex]
        edges = []
        for bit in word:
            edge = vertex + bit
            assert edge in admitted_tails
            edges.append(edge)
            vertex = edge[1:]
            vertices.append(vertex)
        assert vertex == "111"
        loops.append({"appended_word": word, "vertices": vertices, "edges": edges})
    assert loops[0]["edges"][0] != loops[1]["edges"][0]

    block_cases = []
    for blocks in product(("111", "011"), repeat=2):
        row = tuple(map(int, "".join(blocks)))
        assert periodic_step(periodic_step(row)) == row
        block_cases.append(text(row))

    return {
        "scope": "Rule210 characteristic fixed-set control only; no Rule30 fixed-set classification, interaction-width proof or Lean singleton replay",
        "orientation": "(sigma x)_i=x_(i+1); H=sigma F210; past Mealy inputs are read nearest the right boundary first",
        "gate_cases": gate_cases,
        "square_cases": square_cases,
        "forbidden_four_bit_tails": forbidden_tails,
        "complete_zero_separated_five_bit_cases": zero_separated_cases,
        "boundary_cases": boundary_cases,
        "reset_cases": reset_cases,
        "packed_cases": packed_cases,
        "background_controls": backgrounds,
        "single_zero_perturbation_cases": perturbation_cases,
        "single_zero_perturbation_supports": supports,
        "outside_perturbation_cones": "all-one neighborhoods remain one under numbered Rule210",
        "recurrent_return_loops": loops,
        "two_block_controls": block_cases,
        "written_proofs": [
            "H squared factorization and fixed SFT from the complete local identity",
            "all-length positive-word degree and two-bit front growth",
            "arbitrary zero-separated rows are fixed by H squared",
            "2^m realized length-3m words give spatial entropy at least 1/3",
        ],
        "fingerprints": {
            "CONTROL-210.md": hashlib.sha256(REPORT.read_bytes()).hexdigest(),
            Path(__file__).name: hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="refresh the separate characteristic receipt")
    args = parser.parse_args()
    result = verify()
    if args.write:
        RECEIPT.write_text(json.dumps(result, indent=2) + "\n")
    else:
        assert json.loads(RECEIPT.read_text()) == result, "characteristic receipt is stale"
    print("PASS: Rule210 characteristic control; 8 gate cases, 32 square cases, 12 reset transitions, 96 packed cases")


if __name__ == "__main__":
    main()
