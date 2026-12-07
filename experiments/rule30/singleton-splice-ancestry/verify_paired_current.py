"""Exact paired-current control; no search, solver, or repository imports."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
LAG = 2
START = 35
END = 39
MAX_AGE = 42


def gate(left, center, right):
    return (30 >> (4 * left + 2 * center + right)) & 1


def scalar_step(row):
    return {i for i in range(min(row) - 1, max(row) + 2)
            if gate(int(i - 1 in row), int(i in row), int(i + 1 in row))}


def packed_singleton_rows():
    value = 1
    rows = []
    for t in range(MAX_AGE + 1):
        rows.append({j - t for j in range(value.bit_length())
                     if (value >> j) & 1})
        value = (value << 2) ^ ((value << 1) | value)
    return rows


def packed_predecessor(row):
    origin, right = min(row), max(row)
    width = right - origin + 1
    value = sum(1 << (i - origin) for i in row)
    center = adjacent = 0
    candidate = 0
    for j in reversed(range(width)):
        left = ((value >> j) & 1) ^ (center | adjacent)
        candidate |= left << j
        center, adjacent = left, center
    state = (center, adjacent)
    if any(state):
        return None, state
    candidate >>= 2
    assert candidate
    parent = {origin + 1 + j for j in range(candidate.bit_length())
              if (candidate >> j) & 1}
    return parent, state


def scalar_predecessor(row):
    result = set()
    for i in range(max(row), min(row) - 1, -1):
        candidates = [bit for bit in (0, 1)
                      if gate(bit, int(i in result), int(i + 1 in result))
                      == int(i in row)]
        assert len(candidates) == 1
        if candidates[0]:
            result.add(i - 1)
    state = (int(min(row) - 1 in result), int(min(row) in result))
    if any(state):
        return None, state
    assert scalar_step(result) == row
    return result, state


def ancestry(row):
    chain = [sorted(row)]
    while True:
        parent, state = packed_predecessor(row)
        scalar_parent, scalar_state = scalar_predecessor(row)
        assert (parent, state) == (scalar_parent, scalar_state)
        if parent is None:
            return chain, state
        assert (min(parent), max(parent)) == (min(row) + 1, max(row) - 1)
        assert scalar_step(parent) == row
        chain.append(sorted(parent))
        row = parent


def splice(left, right):
    return {i for i in left if i <= 0} | {i for i in right if i >= 1}


def describe(row, t, ell):
    chain, state = ancestry(row)
    depth = len(chain) - 1
    deficit = max(row) - min(row) - 2 * depth
    return {"row": sorted(row), "d_fin": depth, "J": deficit,
            "Q": deficit - t - ell, "finite_predecessor_chain": chain,
            "terminal_inverse_state": list(state)}


def verify():
    rows = packed_singleton_rows()
    scalar = {0}
    for t, row in enumerate(rows):
        assert row == scalar
        assert (min(row), max(row)) == (-t, t)
        scalar = scalar_step(scalar)

    local_cases = accepted = 0
    for al, center, ar, bl, br in itertools.product((0, 1), repeat=5):
        eta = (1 - center) * (br - ar)
        event = (1 - center) * (ar ^ br)
        assert event == abs(eta)
        old_next = gate(al, center, ar)
        new_next = gate(bl, center, br)
        h_uncorrected = gate(al, center, br)
        k_uncorrected = gate(bl, center, ar)
        assert old_next ^ h_uncorrected == event
        assert new_next ^ k_uncorrected == event
        assert old_next - h_uncorrected == (2 * old_next - 1) * abs(eta)
        assert new_next - k_uncorrected == (2 * new_next - 1) * abs(eta)
        local_cases += 1
        if old_next == new_next:
            assert old_next - h_uncorrected == new_next - k_uncorrected
            accepted += 1

    inverse_transitions = {}
    for state in range(4):
        center, right = divmod(state, 2)
        choices = [left for left in (0, 1) if gate(left, center, right) == 0]
        assert len(choices) == 1
        inverse_transitions[state] = 2 * choices[0] + center
    assert inverse_transitions == {0: 0, 1: 2, 2: 3, 3: 3}

    centers = [int(0 in rows[t]) for t in range(START, MAX_AGE + 1)]
    assert centers == [1, 0, 1, 0, 1, 0, 1, 1]
    for t in range(START, END + 1):
        assert (0 in rows[t]) == (0 in rows[t + LAG])
    assert (0 in rows[END + 1]) != (0 in rows[END + 1 + LAG])
    assert [int(1 in rows[t]) for t in (36, 38, 40)] == [0, 1, 0]

    actual_ancestry = {}
    for t in (35, 37, 39, 41):
        chain, state = ancestry(rows[t])
        assert len(chain) - 1 == t and chain[-1] == [0]
        actual_ancestry[t] = {"depth": t, "terminal_inverse_state": list(state)}

    records = []
    for t in range(START, END + 1):
        old, new = rows[t], rows[t + LAG]
        ell = min(-i for i in old ^ new if i < 0)
        record = {"t": t, "center": int(0 in old), "left_front": ell,
                  "old_neighbor": int(1 in old), "new_neighbor": int(1 in new),
                  "H": describe(splice(old, new), t, ell),
                  "K": describe(splice(new, old), t, ell)}
        for name in ("H", "K"):
            assert 2 * record[name]["d_fin"] <= t + LAG - ell
            assert record[name]["Q"] >= 0
        records.append(record)

    updates = []
    for index, record in enumerate(records[:-1]):
        t = record["t"]
        eta = (1 - record["center"]) * (record["new_neighbor"] - record["old_neighbor"])
        event = abs(eta)
        forcing = (2 * records[index + 1]["center"] - 1) * event
        for name in ("H", "K"):
            before = set(record[name]["row"])
            after = set(records[index + 1][name]["row"])
            uncorrected = scalar_step(before)
            assert uncorrected ^ after == ({0} if event else set())
            assert int(0 in after) - int(0 in uncorrected) == forcing
        updates.append({"t": t, "phase": t % LAG, "eta": eta,
                        "event": event, "H_integer_forcing": forcing,
                        "K_integer_forcing": forcing})
    assert [u["eta"] for u in updates] == [0, 1, 0, -1]
    assert [u["H_integer_forcing"] for u in updates] == [0, 1, 0, 1]
    phase_sums = {phase: sum(u["eta"] for u in updates if u["phase"] == phase)
                  for phase in range(LAG)}
    assert phase_sums == {0: 0, 1: 0}
    assert sum(u["H_integer_forcing"] for u in updates) == 2

    first, last = records[0], records[-1]
    assert first["t"] % LAG == last["t"] % LAG
    assert first["center"] == last["center"] == 1
    assert [(r["H"]["d_fin"], r["K"]["d_fin"]) for r in (first, last)] == [(4, 3), (4, 3)]
    assert [(r["H"]["J"], r["K"]["J"]) for r in (first, last)] == [(64, 66), (72, 74)]
    assert [(r["H"]["Q"], r["K"]["Q"]) for r in (first, last)] == [(27, 29), (32, 34)]
    rejected = {"balanced_current_implies_zero_splice_forcing":
                    sum(u["eta"] for u in updates) == 0
                    and sum(u["H_integer_forcing"] for u in updates) != 0,
                "paired_phase_return_makes_QH_nonincreasing": last["H"]["Q"] > first["H"]["Q"],
                "paired_phase_return_makes_QK_nonincreasing": last["K"]["Q"] > first["K"]["Q"],
                "six_matching_lag_samples": centers[5] != centers[7]}
    assert all(rejected.values())
    return {"status": "passed", "lag": LAG, "start": START, "end": END,
            "scope": "One fixed actual-singleton guarded balanced block; no infinite periodic tail, census, global minimality, or cumulative refill theorem.",
            "scalar_packed_steps": MAX_AGE, "local_gate_cases": local_cases,
            "accepted_next_center_cases": accepted,
            "zero_output_inverse_transitions": inverse_transitions,
            "center_word_35_through_42": centers,
            "actual_row_ancestry": actual_ancestry, "splices": records,
            "updates": updates, "phase_current_sums": phase_sums,
            "rejected_controls": rejected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    result = verify()
    result["sha256"] = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                        for name in ("RESULTS-PAIRED-CURRENT.md", "verify_paired_current.py")}
    result = json.loads(json.dumps(result))
    receipt = HERE / "paired_current_verification.json"
    if args.write_receipt:
        receipt.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    else:
        assert json.loads(receipt.read_text()) == result, "Saved receipt or artifact hash differs"
    print(json.dumps({"status": "passed", "lag": LAG, "guarded_block": [START, END],
                      "local_gate_cases": result["local_gate_cases"],
                      "splice_chains": len(result["splices"]) * 2,
                      "phase_current_sums": result["phase_current_sums"],
                      "residual_pair_change": [5, 5]}))


if __name__ == "__main__":
    main()
