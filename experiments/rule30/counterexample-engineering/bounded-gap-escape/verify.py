from __future__ import annotations

import csv
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "proof-sprint-20261009/workarounds/origin_coverage"))
from escape_audit import independent_graph, independent_returns


def fixed_heads(count):
    result = [0] * count
    stage = 1
    while True:
        start = 7 * (stage - 1) + 9 * (stage - 1) * stage // 2
        if start >= count:
            break
        births = [start] + [start + 7 + 9 * j for j in range(stage)]
        for birth in births:
            for k in (birth, birth + 1):
                if k < count:
                    result[k] = 1
        stage += 1
    return result


def scalar_inverse(heads):
    depth = 4 * len(heads)
    center = [int(t % 4 >= 2) for t in range(depth + 1)]
    response = [heads[t // 4] if t % 4 == 0 else int(t % 4 == 1) for t in range(depth)]
    current = [center[t + 1] ^ center[t] ^ response[t] for t in range(depth)]
    previous = center
    result = [current[0]]
    for _ in range(1, depth):
        current, previous = [current[t + 1] ^ (current[t] | previous[t]) for t in range(len(current) - 1)], current
        result.append(current[0])
    return [sum(result[4 * n + j] << j for j in range(4)) for n in range(len(heads))]


def verify_cycles():
    saved = json.loads((HERE / "cycles.json").read_text())
    assert saved["bound"] == 9
    graph, births = independent_graph()
    assert saved["birth_vertices"] == len(births) == 105
    edges = independent_returns(graph, births, 9)
    following = {s: set() for s in births}
    for s, t, g, d in edges:
        following[s].add(t)
    reachable = {}
    for source in births:
        seen, pending = set(), list(following[source])
        while pending:
            target = pending.pop()
            if target not in seen:
                seen.add(target)
                pending.extend(following[target] - seen)
        reachable[source] = seen
    actual_groups = {frozenset(t for t in births if t in reachable[s] and s in reachable[t]) for s in births if s in reachable[s]}
    assert actual_groups == {frozenset(group["vertices"]) for group in saved["live_components"]}
    for group in saved["live_components"]:
        vertices = set(group["vertices"])
        assert {tuple(label) for label in group["labels"]} == {(g, d) for s, t, g, d in edges if s in vertices and t in vertices}
        for cycle in group["cycle_witnesses"]:
            assert cycle[0][0] == cycle[-1][1]
            assert all(tuple(edge) in edges for edge in cycle)
            assert all(a[1] == b[0] for a, b in zip(cycle, cycle[1:]))
    for name, cycle in saved["selected_cycles"].items():
        word = [1, 1] + [0] * (5 if name == "P" else 7)
        assert cycle["word"] == word
        states = cycle["vertices"]
        assert states[0] == states[-1] == 455
        assert [s & 1 for s in states[:-1]] == word
        for s, t, extension in zip(states, states[1:], cycle["extensions"]):
            row = [((s + 2048 * extension) >> j) & 1 for j in range(15)]
            for boundary in (0, 0, 1, 1):
                row = [(boundary if j == 0 else row[j - 1]) ^ (row[j] | row[j + 1]) for j in range(len(row) - 1)]
            assert sum(bit << j for j, bit in enumerate(row)) == t
    return len(edges)


def verify_lift(digits):
    saved = json.loads((HERE / "lift.json").read_text())
    left, right = int(saved["left_seed"]), int(saved["right_seed"])
    assert left == sum(digits[n] << (4 * n) for n in range(7)) == 220968127
    assert right & 2047 == 455
    assert json.loads((HERE / "committed_seed.json").read_text())["right_seed"] == str(right)
    first = sum(((left >> j) & 1) << (27 - j) for j in range(28)) | (right << 29)
    value = first
    snapshots = {row["time"]: row for row in saved["incoming_and_four_full_updates"]}
    center_trace = []
    for t in range(33):
        low = -28 - t
        center_trace.append((value >> -low) & 1)
        if t in snapshots:
            row = snapshots[t]
            assert row["low_cell"] == low
            assert row["high_cell"] == right.bit_length() + t
            assert int(row["hex"], 16) == value
            assert row["bits_left_to_right"] == "".join(str((value >> j) & 1) for j in range(row["high_cell"] - low + 1))
        value = (value << 2) ^ ((value << 1) | value)
    assert next(t for t, bit in enumerate(center_trace) if bit != int(t % 4 >= 2)) == 29
    count = 0
    for step in saved["bit_equations"]:
        before, after = snapshots[step["time"]], snapshots[step["time"] + 1]
        for equation in step["equations"]:
            j = equation["cell"]
            expected = [((int(before["hex"], 16) >> (k - before["low_cell"])) & 1) if before["low_cell"] <= k <= before["high_cell"] else 0 for k in (j - 1, j, j + 1)]
            assert equation["inputs"] == expected
            assert equation["output"] == (expected[0] ^ (expected[1] | expected[2]))
            assert equation["output"] == ((int(after["hex"], 16) >> (j - after["low_cell"])) & 1)
            count += 1
    assert count == sum(snapshots[t]["high_cell"] - snapshots[t]["low_cell"] + 1 for t in range(29, 33))
    assert scalar_inverse([1, 1, 0, 0, 0, 0, 0, 0])[-1] == 14
    assert scalar_inverse([1, 1, 0, 0, 0, 0, 0, 1])[-1] == 9
    return count


def main():
    edges = verify_cycles()
    saved = json.loads((HERE / "digits.json").read_text())
    heads = fixed_heads(2001)
    assert saved["heads"] == heads
    digits = scalar_inverse(heads)
    assert saved["digits"] == digits
    printed = "".join(line.split()[1] for line in (HERE / "digits.txt").read_text().splitlines())
    assert printed == "".join(format(digit, "x") for digit in digits)
    with (HERE / "choices.csv").open() as source:
        choices = list(csv.DictReader(source))
    assert len(choices) == len(saved["choices"]) == 227
    assert choices[0]["first_effective_P_digit"] == "9"
    assert choices[0]["first_effective_Q_digit"] == "14"
    assert choices[0]["greedy_zero_options"] == "NONE"
    prefixes = [0]
    for n, digit in enumerate(digits):
        prefixes.append(prefixes[-1] + (digit << (4 * n)))
    branch_checks = 0
    for row, original in zip(choices, saved["choices"]):
        assert all(row[key] == str(original[key]) for key in row)
        n = int(row["block"])
        assert int(row["next_digit_P"]) == int(row["next_digit_Q"]) == digits[n]
        m = int(row["first_effective_block"])
        assert m == n + 7
        if m >= len(digits):
            assert row["greedy_zero_options"] == "outside table"
            continue
        zero_options = []
        for name, head in (("P", 1), ("Q", 0)):
            digit = int(row[f"first_effective_{name}_digit"])
            assert 0 <= digit < 16
            state = prefixes[m] + (digit << (4 * m))
            for t in range(4 * m):
                center = int(t % 4 >= 2)
                state = (state >> 1) ^ (state | (state << 1) | center)
            for phase, expected in enumerate((head, 0, 0, 1)):
                assert state & 1 == expected
                state = (state >> 1) ^ (state | (state << 1) | int(phase >= 2))
            if digit == 0:
                zero_options.append(name)
            branch_checks += 1
        assert row["greedy_zero_options"] == ("/".join(zero_options) if zero_options else "NONE")
    bits = verify_lift(digits)
    summary = {"bound": 9, "return_edges": edges, "digits_checked": len(digits),
               "nonzero_digits": sum(d != 0 for d in digits), "choices_recorded": len(choices),
               "choice_branches_forward_replayed": branch_checks,
               "full_update_bit_equations": bits, "first_center_failure": 29, "outcome": "B: zero-extension at C_7 collapses"}
    (HERE / "verification.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
