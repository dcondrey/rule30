"""Check the exact three-visit ambiguity code using numbered Rule 30."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPORT = HERE / "RESULTS.md"
CORE = {"A": (0, 1), "B": (0, 2), "C": (0, 3), "D": (1, 2)}
BASE = ("DAB", "10111011")
LOOPS = {
    "u": [
        ("DAB", "10111011", "111"),
        ("CDA", "01110111", "011"),
        ("BCD", "11101110", "101"),
        ("ABC", "11011101", "110"),
    ],
    "v": [
        ("DAB", "10111011", "111"),
        ("BDA", "01110111", "011"),
        ("ACD", "11101110", "101"),
        ("DBC", "11011101", "110"),
        ("CAB", "10111011", "011"),
        ("BDA", "01110110", "111"),
        ("ABD", "11101101", "111"),
        ("DAC", "11011011", "110"),
        ("CDC", "10110111", "010"),
        ("BCC", "01101110", "100"),
        ("ABC", "11011101", "110"),
    ],
}
CODE = ("101110110111011", "101101110111011")


def gate(a: int, b: int, c: int) -> int:
    return (30 >> (4 * a + 2 * b + c)) & 1


def shrink(row: list[int]) -> list[int]:
    return [gate(*row[i:i + 3]) for i in range(len(row) - 2)]


def inverse_pair(label: int, pair: int) -> int:
    middle, right = divmod(pair, 2)
    roots = [left for left in (0, 1) if gate(left, middle, right) == label]
    assert len(roots) == 1
    return 2 * roots[0] + middle


def check_path(path: list[tuple[str, str, str]]) -> None:
    assert path and path[0][:2] == BASE
    for index, (states, buffer, labels) in enumerate(path):
        next_states, next_buffer = path[(index + 1) % len(path)][:2]
        assert len(states) == len(labels) == 3 and len(buffer) == 8
        assert set(buffer + labels) <= {"0", "1"}
        assert next_buffer == buffer[1:] + labels[0]
        for source, target, label in zip(states, next_states, map(int, labels)):
            reconstructed = sorted(inverse_pair(label, pair) for pair in CORE[target])
            assert tuple(reconstructed) == CORE[source]
        row = list(map(int, buffer + labels[0]))
        for time in range(1, 5):
            row = shrink(row)
            if time == 2:
                assert row[-1] == int(labels[1])
            if time == 4:
                assert row[0] == int(labels[2])


def rejected(path: list[tuple[str, str, str]]) -> bool:
    try:
        check_path(path)
    except AssertionError:
        return True
    return False


def check() -> dict:
    paths = [LOOPS["u"] + LOOPS["v"], LOOPS["v"] + LOOPS["u"]]
    for path, word in zip(paths, CODE):
        check_path(path)
        assert "".join(row[2][0] for row in path) == word
        assert len(word) == 15
    assert CODE[0] != CODE[1]
    one_counts = [sum(int(row[2][j]) for row in paths[0]) for j in range(3)]
    assert one_counts == [11, 12, 9]
    assert [sum(int(row[2][j]) for row in paths[1]) for j in range(3)] == one_counts

    comparisons = 0
    reset_cones = 0
    seams = []
    for first, second in product(range(2), repeat=2):
        path = paths[first] + paths[second]
        rows = [list(map(int, CODE[first] + CODE[second]))]
        for _ in range(6):
            old = rows[-1]
            rows.append([gate(old[(i - 1) % 30], old[i], old[(i + 1) % 30])
                         for i in range(30)])
        for time, coordinate in ((0, 0), (2, 1), (4, 2)):
            for index, (_, _, labels) in enumerate(path):
                assert rows[time][(index - time) % 30] == int(labels[coordinate])
                comparisons += 1
        for offset, code in ((0, first), (15, second)):
            end_v = offset + (15 if code == 0 else 11)
            start = (end_v - 2 - 4) % 30
            assert "".join(str(rows[4][(start + j) % 30]) for j in range(7)) == "0011101"
            assert "".join(str(rows[6][(start + j) % 30]) for j in (2, 3, 4)) == "010"
            reset_cones += 1
        seams.append([first, second])

    fourth_labels = {name: "".join(row[2][2] for row in path)
                     for name, path in LOOPS.items()}
    for first, second in product(("u", "v"), repeat=2):
        following = fourth_labels[first] + fourth_labels[second]
        assert fourth_labels["v"][-2:] + following[:5] == "0011101"
    cone = list(map(int, "0011101"))
    assert "".join(map(str, shrink(cone))) == "11000"
    assert "".join(map(str, shrink(shrink(cone)))) == "010"

    corrupted_label = copy.deepcopy(paths[0])
    states, buffer, labels = corrupted_label[0]
    corrupted_label[0] = (states, buffer, labels[:2] + str(1 - int(labels[2])))
    assert rejected(corrupted_label)
    corrupted_seam = copy.deepcopy(paths[0])
    states, buffer, labels = corrupted_seam[len(LOOPS["u"])]
    corrupted_seam[len(LOOPS["u"])] = (
        states, str(1 - int(buffer[0])) + buffer[1:], labels)
    assert rejected(corrupted_seam)
    corrupted_input = copy.deepcopy(paths[1])
    states, buffer, labels = corrupted_input[5]
    corrupted_input[5] = (states, buffer, str(1 - int(labels[0])) + labels[1:])
    assert rejected(corrupted_input)

    return {
        "status": "passed",
        "rule": 30,
        "core_states": CORE,
        "base_state": BASE,
        "loops": LOOPS,
        "loop_track_labels": {
            name: ["".join(row[2][j] for row in path) for j in range(3)]
            for name, path in LOOPS.items()
        },
        "codewords": CODE,
        "code_length": 15,
        "code_edges_checked": sum(map(len, paths)),
        "ordered_seams_checked": seams,
        "numbered_rule_output_comparisons": comparisons,
        "following_token_seams_checked": 4,
        "time_six_reset_cones_checked": reset_cones,
        "reset_cone": ["0011101", "11000", "010"],
        "negative_controls": ["corrupted_fourth_time_label", "corrupted_seam_buffer",
                              "corrupted_input_label"],
        "entropy_lower_bound": "1/15 bits per spatial site",
        "one_site_marginals_at_times_0_2_4": ["11/15", "12/15", "9/15"],
        "scope": {
            "finite_certificate": "Two complete return words preserve three exact inverse-core paths and the eight-bit input buffer; all four code seams are checked.",
            "all_length_proof": "The written concatenation argument covers arbitrary bi-infinite code sequences and membership at times 0, 2, 4.",
            "noninvariance": "The spatially stationary coded law has one-site marginals 11/15 and 12/15 at times zero and two, so it is not F-squared invariant or F-invariant.",
            "fourth_visit_exclusion": "Every coded row has recurrent 010 at time six and therefore lies outside the exact ambiguity event at its fourth equally spaced observation.",
            "excluded_claims": "No infinite return schedule, conclusion for larger fixed K, or prize solution is asserted.",
        },
    }


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    if args.write and not args.report_sha:
        parser.error("--write requires the frozen --report-sha")
    if args.report_sha and digest(REPORT) != args.report_sha:
        parser.error("report differs from --report-sha")
    receipt = check()
    receipt["artifacts"] = {
        REPORT.name: digest(REPORT),
        Path(__file__).name: digest(Path(__file__)),
    }
    if args.write:
        (HERE / "triple_return_verification.json").write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "status": receipt["status"],
        "code_edges": receipt["code_edges_checked"],
        "ordered_seams": len(receipt["ordered_seams_checked"]),
        "literal_outputs": receipt["numbered_rule_output_comparisons"],
        "time_six_reset_cones": receipt["time_six_reset_cones_checked"],
        "negative_controls": len(receipt["negative_controls"]),
        "receipt_written": args.write,
    }))


if __name__ == "__main__":
    main()
