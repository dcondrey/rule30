import argparse
import hashlib
import json
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TABLE = "00111111110000000011111111111000"
CODE = 536609788
ADDITIONS = {(1, 1, 0, 1, 0), (1, 1, 0, 1, 1), (1, 1, 1, 0, 0)}


def rule30(word):
    a, b, c = word
    return (30 >> ((a << 2) | (b << 1) | c)) & 1


def control(word):
    value = 0
    for bit in word:
        value = 2 * value + bit
    return int(TABLE[value])


def events(word):
    return int(tuple(word) == (1, 0, 0, 0)), int(tuple(word) == (0, 1, 0, 0))


def local_checks(gate, radius):
    birth_cases = 0
    continuity_cases = 0
    wrong_orientation = None
    for word in product((0, 1), repeat=2 * radius + 2):
        y = gate(word[:-1])
        z = gate(word[1:])
        old_vertical = (1 - word[radius - 1]) * word[radius]
        assert old_vertical <= y
        birth = y * (1 - z) * (1 - old_vertical)
        merger = y * z * old_vertical
        assert (birth, merger) == events(word[radius - 1 : radius + 3])
        birth_cases += 1
    for word in product((0, 1), repeat=2 * radius + 3):
        left = gate(word[:-2])
        center = gate(word[1:-1])
        right = gate(word[2:])
        vertical = (1 - left) * center
        old_vertical = (1 - word[radius]) * word[radius + 1]
        west = left * center
        east = center * right
        birth, merger = events(word[radius : radius + 4])
        assert vertical - old_vertical + west - east == birth - merger
        wrong = vertical - old_vertical - west + east
        if wrong != birth - merger and wrong_orientation is None:
            wrong_orientation = {
                "input": "".join(map(str, word)),
                "wrong_lhs": wrong,
                "right_rhs": birth - merger,
            }
        continuity_cases += 1
    assert wrong_orientation is not None
    return {
        "birth_merger_and_vertical_legality_cases": birth_cases,
        "full_continuity_cases": continuity_cases,
        "reversed_horizontal_sign_control": wrong_orientation,
    }


def advance(row, gate, radius):
    if not row:
        return set()
    return {
        i
        for i in range(min(row) - radius, max(row) + radius + 1)
        if gate(tuple(int(i + j in row) for j in range(-radius, radius + 1)))
    }


def triangle(t):
    return {i for i in range(-t, t + 1) if i == t or (i + t) % 3 != 2}


def potential(row):
    return sum(1 if i % 4 == 1 else -1 if i % 4 == 3 else 0 for i in row if i > 0)


def quarter_current(row):
    total = 0
    for i in range(0, max(row, default=0) + 1, 2):
        q = 2 * int(i in row) * int(i + 1 in row or i + 2 in row)
        q += int(i + 1 in row) * int(i + 2 in row)
        total += (1 if i % 4 == 0 else -1) * q
    return total


def vertical(row, i):
    return int(i - 1 not in row and i in row)


def horizontal(row, i):
    return int(i in row and i + 1 in row)


def cutoff_checks(gate, radius):
    row = {0}
    rows = [row]
    for _ in range(6):
        row = advance(row, gate, radius)
        rows.append(row)
    checks = 0
    for cutoff in (0, 1, 2, 4):
        total_center_twice = 0
        total_current_twice = 0
        initial = sum(vertical(rows[0], i) for i in range(cutoff + 1))
        for t in range(1, len(rows)):
            old, row = rows[t - 1], rows[t]
            source = 0
            for i in range(cutoff + 1):
                birth, merger = events(tuple(int(i + j in old) for j in (-1, 0, 1, 2)))
                source += birth - merger
            total_center_twice += 2 * int(0 in row) - 1
            total_current_twice += 2 * (vertical(row, 0) + horizontal(row, cutoff) + source) - 1
            endpoint = sum(vertical(row, i) for i in range(cutoff + 1))
            assert 0 <= endpoint <= (cutoff + 2) // 2
            assert total_center_twice == total_current_twice - 2 * endpoint + 2 * initial
            checks += 1
    for t in range(1, len(rows)):
        old, row = rows[t - 1], rows[t]
        endpoint = sum(vertical(row, i) for i in range(t + 1))
        initial = sum(vertical(old, i) for i in range(t))
        source = sum(
            b - m
            for b, m in (
                events(tuple(int(i + j in old) for j in (-1, 0, 1, 2)))
                for i in range(t + 1)
            )
        )
        assert int(0 in row) == vertical(row, 0) + source - endpoint + initial
        checks += 1
    return checks


def verify():
    for value in range(32):
        assert int(TABLE[value]) == (CODE >> value) & 1
    for word in product((0, 1), repeat=5):
        y = rule30(word[1:4])
        left = rule30(word[:3])
        right = rule30(word[2:])
        added = (1 - left) * (1 - y) * right * int(any(word[1:4]))
        assert control(word) == (y | int(word in ADDITIONS)) == (y | added)
    assert control((0, 0, 0, 0, 0)) == 0
    for outer_left, outer_right in product((0, 1), repeat=2):
        assert control((outer_left, 0, 0, 0, outer_right)) == 0
    for continuation in (0, 1):
        assert control((0, 0, 0, 1, continuation)) == 1
        assert control((continuation, 1, 0, 0, 0)) == 1

    bulk = [("10110", 1), ("01101", 0), ("11011", 1)]
    left_boundary = [("00011", 1), ("00110", 1), ("01101", 0)]
    for word, value in bulk + left_boundary:
        assert control(tuple(map(int, word))) == value
    right_boundary = [("01101000", "0111"), ("10111000", "1011"), ("11011000", "1101")]
    for word, expected in right_boundary:
        actual = "".join(str(control(tuple(map(int, word[j : j + 5])))) for j in range(4))
        assert actual == expected
    row = {0}
    bases = []
    for t in range(4):
        assert row == triangle(t)
        assert (min(row), max(row)) == (-t, t)
        bases.append("".join(str(int(i in row)) for i in range(-t, t + 1)))
        row = advance(row, control, 2)
    assert bases == ["1", "111", "11011", "1101101"]
    for length in range(10):
        q, r = divmod(length, 3)
        count = sum(int(0 in triangle(t)) for t in range(length))
        assert count == 2 * q + r

    row = {-1, 0, 1}
    original = advance(row, rule30, 1)
    changed = advance(row, control, 2)
    assert original == {-2, -1, 2}
    assert changed == {-2, -1, 1, 2}
    original_rhs = potential(original) - potential(row) + quarter_current(row)
    changed_rhs = potential(changed) - potential(row) + quarter_current(row)
    assert original_rhs == 1
    assert changed_rhs == 2
    inverse_words = [tuple(map(int, word)) for word in ("10010", "11010")]
    inverse_control = [control(word) for word in inverse_words]
    inverse_original = [rule30(word[1:4]) for word in inverse_words]
    assert inverse_control == [1, 1]
    assert inverse_original == [1, 0]

    return {
        "status": "PASS",
        "rule_number": CODE,
        "increasing_index_table": TABLE,
        "rule_definition_cases": 32,
        "support_edge_and_quiescence_cases": 9,
        "rule30": local_checks(rule30, 1),
        "control": local_checks(control, 2),
        "bulk_templates": bulk,
        "left_boundary_templates": left_boundary,
        "right_boundary_templates": right_boundary,
        "singleton_bases": bases,
        "rule30_cutoff_checks": cutoff_checks(rule30, 1),
        "control_cutoff_checks": cutoff_checks(control, 2),
        "quarter_wave_rhs": {"original": original_rhs, "control": changed_rhs, "center_bit": 1},
        "local_left_inverse_control": {"inputs": ["10010", "11010"], "original": inverse_original, "control": inverse_control},
        "scope": {
            "all_time_orbit": "written induction from complete finite templates",
            "original_rule30_prize_conclusion": False,
            "preserves_original_quarter_wave_identity": False,
            "lean_formalized": False,
        },
        "sha256": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in ("RESULTS.md", "verify.py")
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    report = verify()
    encoded = json.dumps(report, indent=2) + "\n"
    receipt = ROOT / "verification.json"
    if args.write_receipt:
        receipt.write_text(encoded)
    elif receipt.exists():
        assert json.loads(receipt.read_text()) == json.loads(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
