"""Independent exact controls for the singleton splice-ancestry argument.

No solver, repository module, floating point, or precomputed trajectory is used.
Default mode reconstructs the evidence and checks its saved receipt.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def gate(a: int, b: int, c: int) -> int:
    return (30 >> (4 * a + 2 * b + c)) & 1


def scalar_step(row: set[int]) -> set[int]:
    assert row
    return {
        i
        for i in range(min(row) - 1, max(row) + 2)
        if gate(int(i - 1 in row), int(i in row), int(i + 1 in row))
    }


def packed_rows(n: int) -> list[set[int]]:
    word = 1
    result = []
    for t in range(n + 1):
        result.append({j - t for j in range(word.bit_length()) if word >> j & 1})
        word = (word << 2) ^ ((word << 1) | word)
    return result


def predecessor(row: set[int]) -> tuple[set[int] | None, tuple[int, int]]:
    """Solve each inverse gate from the numbered truth table, right to left."""
    b = c = 0
    result = set()
    for j in range(max(row), min(row) - 1, -1):
        choices = [a for a in (0, 1) if gate(a, b, c) == int(j in row)]
        assert len(choices) == 1
        a = choices[0]
        if a:
            result.add(j - 1)
        b, c = a, b
    if b or c:
        return None, (b, c)
    assert result and scalar_step(result) == row
    return result, (0, 0)


def ancestry(row: set[int]) -> tuple[list[list[int]], tuple[int, int]]:
    chain = [sorted(row)]
    while True:
        parent, state = predecessor(set(chain[-1]))
        if parent is None:
            return chain, state
        chain.append(sorted(parent))


def splice(left: set[int], right: set[int]) -> set[int]:
    return {i for i in left if i <= 0} | {i for i in right if i >= 1}


def describe(row: set[int], t: int, ell: int) -> dict:
    chain, state = ancestry(row)
    depth = len(chain) - 1
    deficit = max(row) - min(row) - 2 * depth
    return {
        "row": sorted(row),
        "depth": depth,
        "J": deficit,
        "Q": deficit - t - ell,
        "finite_predecessor_chain": chain,
        "core_inverse_failure_state": list(state),
    }


def verify() -> dict:
    rows = packed_rows(24)
    for t, row in enumerate(rows):
        assert (min(row), max(row)) == (-t, t)
    for left, right in zip(rows, rows[1:]):
        assert scalar_step(left) == right

    # These four zero-output inverse transitions prove that a nonzero
    # terminal inverse state cannot later close to a finite predecessor.
    zero_inverse = {}
    for state in range(4):
        b, c = divmod(state, 2)
        choices = [a for a in (0, 1) if gate(a, b, c) == 0]
        assert len(choices) == 1
        zero_inverse[state] = 2 * choices[0] + b
    assert zero_inverse == {0: 0, 1: 2, 2: 3, 3: 3}

    local_cases = accepted_cases = 0
    for al, center, ar, bl, br in itertools.product((0, 1), repeat=5):
        impulse = (1 - center) * (ar ^ br)
        assert gate(al, center, ar) ^ gate(al, center, br) == impulse
        assert gate(bl, center, br) ^ gate(bl, center, ar) == impulse
        local_cases += 1
        if gate(al, center, ar) == gate(bl, center, br):
            assert al ^ bl == impulse
            accepted_cases += 1

    actual_ages = (6, 7, 8, 11, 12, 13, 14, 15, 16, 21, 22, 23)
    for age in actual_ages:
        chain, _ = ancestry(rows[age])
        assert len(chain) - 1 == age and chain[-1] == [0]

    witnesses = []
    for t, lag in ((6, 5), (14, 7)):
        old_word = [int(0 in rows[t + j]) for j in range(4)]
        new_word = [int(0 in rows[t + lag + j]) for j in range(4)]
        expected = {6: ([0, 0, 1, 1], [0, 0, 1, 0]), 14: ([0, 1, 1, 0], [0, 1, 1, 1])}
        assert (old_word, new_word) == expected[t]
        assert old_word[:3] == new_word[:3] and old_word[3] != new_word[3]
        assert old_word[0] == 0
        pair_records = []
        for s in (t, t + 1, t + 2):
            difference = rows[s] ^ rows[s + lag]
            ell = min(-i for i in difference if i < 0)
            right = min(i for i in difference if i > 0)
            H = splice(rows[s], rows[s + lag])
            K = splice(rows[s + lag], rows[s])
            record = {
                "t": s,
                "left_front": ell,
                "right_front": right,
                "front_advantage": ell - right,
                "H": describe(H, s, ell),
                "K": describe(K, s, ell),
            }
            assert 2 * record["H"]["depth"] <= s + lag - ell
            assert record["H"]["Q"] >= 0
            assert s + ell > lag
            assert 2 * record["K"]["depth"] <= s + lag - ell
            assert record["K"]["Q"] >= 0
            pair_records.append(record)
        for j in (0, 1):
            s = t + j
            a, b = rows[s], rows[s + lag]
            impulse = (1 - int(0 in a)) * int((1 in a) != (1 in b))
            assert impulse == int((-1 in a) != (-1 in b))
            source = {0} if impulse else set()
            for label in ("H", "K"):
                before = set(pair_records[j][label]["row"])
                after = set(pair_records[j + 1][label]["row"])
                assert scalar_step(before) ^ after == source
                if not impulse:
                    assert pair_records[j][label]["J"] == pair_records[j + 1][label]["J"]
                    assert pair_records[j][label]["Q"] == pair_records[j + 1][label]["Q"]
        witnesses.append({
            "t": t,
            "lag": lag,
            "old_center_word": old_word,
            "new_center_word": new_word,
            "first_center_separation": 3,
            "pairs": pair_records,
        })

    first = witnesses[0]["pairs"]
    assert [(r["H"]["J"], r["K"]["J"]) for r in first[:2]] == [(15, 13), (17, 17)]
    assert [(r["H"]["Q"], r["K"]["Q"]) for r in first[:2]] == [(8, 6), (9, 9)]
    assert [(r["left_front"], r["right_front"]) for r in first[:2]] == [(1, 1), (1, 1)]
    second = witnesses[1]["pairs"]
    assert [r["front_advantage"] for r in second[:2]] == [0, 1]

    # Explicit incorrect claims are rejected rather than silently recorded.
    rejected_controls = {
        "both_raw_deficits_nonincreasing": not all(first[1][k]["J"] <= first[0][k]["J"] for k in ("H", "K")),
        "both_corrected_residuals_nonincreasing": not all(first[1][k]["Q"] <= first[0][k]["Q"] for k in ("H", "K")),
        "front_advantage_nonincreasing": second[1]["front_advantage"] > second[0]["front_advantage"],
        "four_matching_center_samples": all(w["old_center_word"][3] != w["new_center_word"][3] for w in witnesses),
    }
    assert all(rejected_controls.values())
    return {
        "status": "PASS",
        "scope": "Two exact singleton-orbit finite-prefix counterexamples; universal source and ancestry bounds have written proofs.",
        "scalar_packed_updates": 24,
        "local_impulse_cases": local_cases,
        "accepted_center_gate_cases": accepted_cases,
        "actual_ancestry_ages": list(actual_ages),
        "zero_output_inverse_transitions": zero_inverse,
        "rejected_controls": rejected_controls,
        "witnesses": witnesses,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    result = verify()
    result["artifact_sha256"] = {
        name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
        for name in ("RESULTS.md", "SCOPE.md", Path(__file__).name)
    }
    # Round-trip so integer dictionary keys have their JSON representation.
    result = json.loads(json.dumps(result))
    receipt = HERE / "verification.json"
    if args.write_receipt:
        receipt.write_text(json.dumps(result, indent=2) + "\n")
    else:
        assert json.loads(receipt.read_text()) == result, "Saved evidence or artifact digest differs"
    print("PASS: two actual-origin controls, 32 impulse gates, 12 exact ancestry chains; no trajectory census")


if __name__ == "__main__":
    main()
