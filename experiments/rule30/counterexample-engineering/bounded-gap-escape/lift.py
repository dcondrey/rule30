from __future__ import annotations

import argparse
import json
from pathlib import Path

from construction import inverse_digits, schedule


HERE = Path(__file__).resolve().parent
DRIVE = (0, 0, 1, 1)


def choose_right_seed():
    import z3

    heads, _ = schedule(18)
    horizon = 4 * (len(heads) - 1)
    initial = [z3.Bool(f"x_0_{j}") for j in range(horizon + 1)]
    row = initial
    solver = z3.Solver()
    solver.set(timeout=30000)
    for j in range(11):
        solver.add(initial[j] == bool((455 >> j) & 1))
    for t in range(horizon + 1):
        if t % 4 == 0:
            solver.add(row[0] == bool(heads[t // 4]))
        if t < horizon:
            following = [z3.Bool(f"x_{t + 1}_{j}") for j in range(len(row) - 1)]
            for j, bit in enumerate(following):
                solver.add(bit == z3.Xor(bool(DRIVE[t % 4]) if j == 0 else row[j - 1], z3.Or(row[j], row[j + 1])))
            row = following
    status = solver.check()
    if status != z3.sat:
        raise RuntimeError(f"Initial finite right-row construction: {status}")
    model = solver.model()
    seed = sum(int(z3.is_true(model.eval(bit, model_completion=True))) << j for j, bit in enumerate(initial))
    return {"right_seed": str(seed), "initial_prefix": 455, "initial_prefix_width": 11,
            "solver_head_constraints_through_block": 17,
            "initial_exterior": "zero", "rule": "one initial row; never replace or extend its tail"}


def left_update(value, center):
    return (value >> 1) ^ (value | ((value << 1) | center))


def scalar_full_step(row):
    low, high = min(row), max(row)
    return {j: row.get(j - 1, 0) ^ (row.get(j, 0) | row.get(j + 1, 0)) for j in range(low - 1, high + 2)}


def encode_full(row):
    low, high = min(row), max(row)
    return {"low_cell": low, "high_cell": high, "hex": hex(sum(bit << (j - low) for j, bit in row.items())),
            "bits_left_to_right": "".join(str(row[j]) for j in range(low, high + 1))}


def replay(seed_data):
    heads, _ = schedule(2001)
    digits = inverse_digits(heads)
    cut = 7
    left = sum(digits[n] << (4 * n) for n in range(cut))
    alternatives = []
    for next_head in (0, 1):
        word = heads[:cut] + [next_head]
        alternatives.append({"head": next_head, "forced_digit": inverse_digits(word)[-1]})
    assert [a["forced_digit"] for a in alternatives] == [14, 9]
    right = int(seed_data["right_seed"])
    assert right & 2047 == 455
    value = right
    right_rows = []
    mismatch = None
    for k, head in enumerate(heads):
        if value & 1 != head:
            mismatch = {"block": k, "actual_head": value & 1, "required_head": head}
            break
        if k == cut:
            right_rows.append(value)
        for boundary in DRIVE:
            value = ((value << 1) | boundary) ^ (value | (value >> 1))
            if k == cut:
                right_rows.append(value)
    assert mismatch is None or mismatch["block"] > 17
    full = {-j: (left >> (j - 1)) & 1 for j in range(1, 4 * cut + 1)}
    full[0] = 0
    full.update({j: (right >> (j - 1)) & 1 for j in range(1, right.bit_length() + 1)})
    history = [full]
    for _ in range(4 * (cut + 1)):
        history.append(scalar_full_step(history[-1]))
    first_center_mismatch = next(t for t, row in enumerate(history) if row[0] != DRIVE[t % 4])
    assert first_center_mismatch == 29
    assert all(history[4 * k][1] == heads[k] for k in range(cut + 1))
    packed_left = left
    for t in range(4 * cut):
        assert packed_left & 1 == (heads[t // 4] if t % 4 == 0 else int(t % 4 == 3))
        packed_left = left_update(packed_left, DRIVE[t % 4])
    left_rows = [packed_left]
    for boundary in DRIVE:
        packed_left = left_update(packed_left, boundary)
        left_rows.append(packed_left)
    assert [value & 1 for value in left_rows[:4]] == [0, 1, 1, 1]
    local_cells = []
    for t in range(28, 32):
        before, after = history[t], history[t + 1]
        local_cells.append({"time": t, "equations": [
            {"cell": j, "inputs": [before.get(j - 1, 0), before.get(j, 0), before.get(j + 1, 0)], "output": after[j]}
            for j in range(min(after), max(after) + 1)
        ]})
    forced_initial_cells = [
        {"cell": -(4 * cut + j + 1), "required_if_head_0": (14 >> j) & 1,
         "required_if_head_1": (9 >> j) & 1, "chosen_zero_exterior": 0}
        for j in range(4)
    ]
    return {**seed_data, "cut_block": cut, "left_seed": str(left), "left_width": 28,
            "left_digits": digits[:cut], "next_digit": digits[cut],
            "all_head_alternatives": alternatives, "forced_initial_cells": forced_initial_cells,
            "first_center_mismatch": first_center_mismatch,
            "incoming_and_four_full_updates": [{"time": t, **encode_full(history[t])} for t in range(28, 33)],
            "bit_equations": local_cells,
            "driven_left_rows_at_28_through_32": [str(v) for v in left_rows],
            "driven_right_rows_at_28_through_32": [str(v) for v in right_rows],
            "committed_right_seed_first_head_mismatch": mismatch}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    path = HERE / "lift.json"
    if args.verify:
        saved = json.loads(path.read_text())
        keys = ("right_seed", "initial_prefix", "initial_prefix_width", "solver_head_constraints_through_block", "initial_exterior", "rule")
        assert replay({key: saved[key] for key in keys}) == saved
        print("One initial full row replayed; first center failure t=29, four updates checked.")
    else:
        seed_path = HERE / "committed_seed.json"
        if seed_path.exists():
            seed = json.loads(seed_path.read_text())
        else:
            seed = choose_right_seed()
            seed_path.write_text(json.dumps(seed, indent=2) + "\n")
        result = replay(seed)
        path.write_text(json.dumps(result, indent=2) + "\n")
        equations = ["time\tcell\tleft\tcenter\tright\toutput"]
        for step in result["bit_equations"]:
            for equation in step["equations"]:
                values = [step["time"], equation["cell"], *equation["inputs"], equation["output"]]
                equations.append("\t".join(map(str, values)))
        (HERE / "four_updates.tsv").write_text("\n".join(equations) + "\n")
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
