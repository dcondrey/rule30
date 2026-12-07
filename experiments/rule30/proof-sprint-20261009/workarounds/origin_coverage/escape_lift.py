from __future__ import annotations

import argparse
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
DRIVE = (0, 0, 1, 1)


def attempt(name, births):
    import z3

    last_block = births[-1] + 2
    horizon = 4 * last_block
    width = horizon + 1
    heads = [int(any(b <= k < b + 2 for b in births)) for k in range(last_block + 1)]
    initial = [z3.Bool(f"{name}_0_{j}") for j in range(width)]
    row = initial
    solver = z3.Solver()
    solver.set(timeout=20000)
    solver.add(z3.Or(row[0], row[1]))
    for t in range(horizon + 1):
        if t % 4 == 0:
            solver.add(row[0] == bool(heads[t // 4]))
        if t < horizon:
            following = [z3.Bool(f"{name}_{t + 1}_{j}") for j in range(len(row) - 1)]
            for j, bit in enumerate(following):
                solver.add(bit == z3.Xor(
                    bool(DRIVE[t % 4]) if j == 0 else row[j - 1],
                    z3.Or(row[j], row[j + 1]),
                ))
            row = following
    status = solver.check()
    result = {
        "name": name,
        "birth_blocks": births,
        "head_prefix": heads,
        "horizon": horizon,
        "status": str(status),
        "scope": "One finite right seed for one finite head prefix; no infinite or singleton claim",
    }
    if status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    if status != z3.sat:
        return result
    model = solver.model()
    seed = sum(
        int(z3.is_true(model.eval(bit, model_completion=True))) << j
        for j, bit in enumerate(initial)
    )
    result["seed"] = str(seed)
    return replay(result)


def replay(saved):
    result = saved.copy()
    name, seed = result["name"], int(result["seed"])
    assert name in ("thue_morse_7_9", "doubling_9_18")
    horizon, heads = result["horizon"], result["head_prefix"]
    births = result["birth_blocks"]
    assert births[0] == 1
    for n, (a, b) in enumerate(zip(births, births[1:])):
        assert b - a == (7 + 2 * (n.bit_count() % 2) if name == "thue_morse_7_9" else 9 << n)
    assert horizon == 4 * (births[-1] + 2)
    assert heads == [int(any(b <= k < b + 2 for b in births)) for k in range(horizon // 4 + 1)]
    assert horizon == 4 * (len(heads) - 1)
    assert seed > 0 and seed & 3
    row = [(seed >> j) & 1 for j in range(seed.bit_length())]
    for t in range(horizon + 1):
        if t % 4 == 0:
            assert row[0] == heads[t // 4]
        padded = row + [0, 0]
        row = [
            (DRIVE[t % 4] if j == 0 else padded[j - 1]) ^ (padded[j] | padded[j + 1])
            for j in range(len(padded) - 1)
        ]
    onset = seed.bit_length()
    full = 1
    for _ in range(onset):
        full = (full << 2) ^ ((full << 1) | full)
    actual_right = full >> (onset + 1)
    difference = seed ^ actual_right
    future_births = [1]
    n = 0
    while future_births[-1] <= 256:
        gap = 7 + 2 * (n.bit_count() % 2) if name == "thue_morse_7_9" else 9 << n
        future_births.append(future_births[-1] + gap)
        n += 1
    value = seed
    first_schedule_mismatch = None
    for k in range(257):
        wanted = int(any(b <= k < b + 2 for b in future_births))
        if value & 1 != wanted:
            first_schedule_mismatch = {"block": k, "actual": value & 1, "required": wanted}
            break
        for boundary in DRIVE:
            value = ((value << 1) | boundary) ^ (value | (value >> 1))
    result.update(
        seed=str(seed),
        seed_width=onset,
        singleton_right_seed_at_only_possible_onset=str(actual_right),
        singleton_center_at_onset=(full >> onset) & 1,
        exact_singleton_right_origin=not bool(difference),
        first_right_origin_mismatch_cell=(difference & -difference).bit_length() if difference else None,
        scalar_replay_passed=True,
        first_schedule_mismatch=first_schedule_mismatch,
        schedule_checked_through_block=k,
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    path = HERE / "escape_lift.json"
    if args.verify:
        for saved in json.loads(path.read_text()):
            assert saved["status"] == "sat"
            assert replay(saved) == saved
        print("Both finite seeds, origin failures, and first schedule failures replayed.")
        raise SystemExit(0)
    results = []
    for name, births in (
        ("thue_morse_7_9", [1, 8, 17, 26, 33]),
        ("doubling_9_18", [1, 10, 28]),
    ):
        result = attempt(name, births)
        results.append(result)
        print(json.dumps(result), flush=True)
    path.write_text(json.dumps(results, indent=2) + "\n")
