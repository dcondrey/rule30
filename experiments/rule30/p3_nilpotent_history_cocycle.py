"""Exact all-block inverse signatures and adjacent-history correlation.

The inverse block routine shares the actual middle row and all digit
probes, while retaining its O(N*m) construction cost. No generic Repeat
compiler or new singleton census is included.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


IDENTITY = (0, 0, 0)


def compose(first, second):
    """Chronological first then second."""
    c, d, e = first
    C, D, E = second
    return c ^ C, d ^ D, e ^ E ^ (D & c)


def action(signature, digit):
    c, d, e = signature
    p, q = digit & 1, digit >> 1
    return (p ^ c) + 2 * (q ^ (d & p) ^ e)


def local_signature(previous):
    low, high = previous & 1, previous >> 1
    c = low | high
    return c, 1 ^ high, c


def inverse_digit(previous, current):
    """Independent arithmetic inverse permutations."""
    return ((-current) if previous == 0 else current - 1 if previous == 1
            else 3 - current) % 4


def inverse_row(row):
    return [inverse_digit(1 if j == 0 else row[j - 1], digit)
            for j, digit in enumerate(row)]


def signature(drivers):
    result = IDENTITY
    for previous in drivers:
        result = compose(result, local_signature(previous))
    return result


def inverse_block(row, steps, counters=None):
    """Return one exact transformed row and the shared coefficient field.

    The routine implements actual transformed-history doubling, not a
    repeated power of the signature evaluated on the original history.
    """
    if steps < 0 or (steps and steps & (steps - 1)):
        raise ValueError("Expected zero or a power-of-two inverse block length")
    if counters is None:
        counters = {"local_digit_updates": 0, "group_compositions": 0,
                    "recursive_calls": 0}
    counters["recursive_calls"] += 1
    if steps == 0:
        return list(row), [IDENTITY] * len(row), counters
    if steps == 1:
        field = [local_signature(1 if j == 0 else row[j - 1]) for j in range(len(row))]
        output = [action(g, digit) for g, digit in zip(field, row)]
        counters["local_digit_updates"] += len(row)
        return output, field, counters
    middle, first, _ = inverse_block(row, steps // 2, counters)
    output, second, _ = inverse_block(middle, steps // 2, counters)
    combined = []
    for g, h in zip(first, second):
        result = compose(g, h)
        dc, dd, de = (a ^ b for a, b in zip(g, h))
        corrected = dc, dd, (g[1] & g[0]) ^ de ^ (dd & g[0])
        assert result == corrected
        combined.append(result)
    counters["group_compositions"] += len(row)
    assert output == [action(g, digit) for g, digit in zip(combined, row)]
    return output, combined, counters


def correlation_record(drivers, entering):
    history = [entering]
    for previous in drivers:
        history.append(inverse_digit(previous, history[-1]))
    ps = [digit & 1 for digit in history]
    qs = [digit >> 1 for digit in history]
    vs = [digit >> 1 for digit in drivers]
    cs = [(digit & 1) | (digit >> 1) for digit in drivers]
    ds = [1 ^ value for value in vs]
    C = sum(cs) % 2
    D = sum(ds) % 2
    area = sum(ds[t] * cs[s] for t in range(len(drivers)) for s in range(t)) % 2
    g = signature(drivers)
    assert g == (C, D, C ^ area)
    assert C == ps[0] ^ ps[-1]
    assert D == (len(drivers) & 1) ^ (sum(vs) & 1)
    correlation = sum(v * p for v, p in zip(vs, ps)) & 1
    remaining = sum(int(digit == 1) * p for digit, p in zip(drivers, ps)) & 1
    flip_contribution = ((sum(cs) + ps[0]) // 2) & 1
    assert correlation == flip_contribution ^ remaining
    telescoped_e = C ^ (ps[0] & D) ^ (sum((1 ^ v) * p for v, p in zip(vs, ps)) & 1)
    assert telescoped_e == g[2]
    without_correlation = qs[0] ^ ps[0] ^ ps[-1] ^ (sum(ps[:-1]) & 1)
    assert qs[-1] == without_correlation ^ correlation
    assert action(g, entering) == history[-1]
    return {"drivers": list(drivers), "entering_digit": entering,
            "current_digits": history, "low_history": ps, "high_history": qs,
            "neighbor_high_history": vs, "signature": list(g),
            "ordered_area": area, "neighbor_correlation": correlation,
            "ordinary_flip_count": sum(cs), "digit_one_residual": remaining,
            "high_output_without_correlation": without_correlation}


def shrinking_window_record(window):
    """Correlation from a finite dependency window, without an origin rule.

    Each step deletes the first site and applies only the local inverse
    to adjacent supplied digits. The final site keeps its physical index.
    """
    if len(window) < 2:
        raise ValueError("Expected a nonempty predecessor window")
    rows = [list(window)]
    drivers = []
    while len(rows[-1]) > 1:
        row = rows[-1]
        drivers.append(row[-2])
        rows.append([inverse_digit(previous, current)
                     for previous, current in zip(row, row[1:])])
    record = correlation_record(drivers, window[-1])
    assert record["current_digits"] == [row[-1] for row in rows]
    record.update({"input_window": list(window), "shrinking_rows": rows})
    return record


def verify():
    group = list(itertools.product(range(2), repeat=3))
    action_checks = associativity_checks = 0
    for a, b in itertools.product(group, repeat=2):
        for digit in range(4):
            assert action(compose(a, b), digit) == action(b, action(a, digit))
            action_checks += 1
    for a, b, c in itertools.product(group, repeat=3):
        assert compose(compose(a, b), c) == compose(a, compose(b, c))
        associativity_checks += 1
    for g in group:
        square = compose(g, g)
        assert square == (0, 0, g[0] & g[1])
        assert compose(square, square) == IDENTITY
    local = []
    for previous, digit in itertools.product(range(4), repeat=2):
        result = action(local_signature(previous), digit)
        assert result == inverse_digit(previous, digit)
        low, high = previous & 1, previous >> 1
        c = low | high
        assert high ^ ((1 ^ high) & c) == c
        local.append([previous, digit, result])
    histories = []
    for drivers in ((), (0,), (1,), (2,), (3,), (0, 1), (1, 0),
                    (2, 0, 3, 1), (0, 1, 1, 2, 3, 0, 0, 1)):
        for entering in range(4):
            record = correlation_record(drivers, entering)
            for split in range(len(drivers) + 1):
                assert signature(drivers) == compose(signature(drivers[:split]), signature(drivers[split:]))
            histories.append(record)
    blocks = []
    for row in ([], [0], [3, 1, 0, 2, 2], [0, 0, 3, 0, 3, 3, 2]):
        for steps in (1, 2, 4, 8):
            result, field, costs = inverse_block(row, steps)
            independent = list(row)
            for _ in range(steps):
                independent = inverse_row(independent)
            assert result == independent
            assert costs["local_digit_updates"] == steps * len(row)
            assert costs["group_compositions"] == (steps - 1) * len(row)
            blocks.append({"input": row, "steps": steps, "output": result,
                           "field": field, "costs": costs})

    # Reuse the previously proved actual ray; do not rebuild that orbit.
    source = Path(__file__).with_name("p3-bitplane-temporal-squaring.json")
    saved = json.loads(source.read_text())["actual_witness"]
    assert saved["H_preperiod"] == 3 and saved["H_period"] == 4
    assert saved["digits"] == [0, 0, 3, 0, 3, 3, 2]
    rows = [list(saved["digits"])]
    for _ in range(4):
        rows.append(inverse_row(rows[-1]))
    assert rows[-1] == [0, 3, 0, 3, 0, 3, 0]
    actual = correlation_record([row[3] for row in rows[:-1]], rows[0][4])
    assert actual["current_digits"] == [row[4] for row in rows]
    assert actual["neighbor_correlation"] == 1
    assert actual["high_output_without_correlation"] != actual["high_history"][-1]
    actual.update({"source_ray": "B^8(0)=003(0332)^infinity", "site": 4,
                   "inverse_steps": 4, "retained_prefix_rows": rows})
    # The four cyclic five-digit windows exhaust the already certified
    # periodic tail; no larger prefix or new orbit is generated.
    period = saved["digits"][saved["H_preperiod"]:]
    periodic = []
    for phase in range(4):
        window = [period[(phase + offset) % 4] for offset in range(5)]
        record = shrinking_window_record(window)
        record.update({"period_phase": phase, "first_terminal_site": 7 + phase})
        periodic.append(record)
    assert [record["input_window"] for record in periodic] == [
        [0, 3, 3, 2, 0], [3, 3, 2, 0, 3],
        [3, 2, 0, 3, 3], [2, 0, 3, 3, 2]]
    assert [record["neighbor_correlation"] for record in periodic] == [0, 1, 0, 1]
    assert [record["current_digits"][-1] for record in periodic] == [3, 0, 3, 0]
    return {"group_action_checks": action_checks, "group_associativity_checks": associativity_checks,
            "local_inverse_rows": local, "directed_temporal_histories": histories,
            "shared_inverse_block_controls": blocks, "actual_correlation_control": actual,
            "actual_periodic_correlation_windows": periodic}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    dependencies = (here, root / "docs/rule30/RESULTS-p3-nilpotent-history-cocycle.md",
                    here.with_name("p3-bitplane-temporal-squaring.json"))
    result = {"schema": "rule30.p3-nilpotent-history-cocycle.v1", "verification": verify(),
              "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in dependencies},
              "scope": "All-N exact skew cocycle and telescoped adjacent-history correlation. Shared explicit doubling remains O(N*m); no all-scale fast singleton query proved."}
    here.with_name("p3-nilpotent-history-cocycle.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "group_action_checks": result["verification"]["group_action_checks"],
                      "group_associativity_checks": result["verification"]["group_associativity_checks"],
                      "local_inverse_rows": len(result["verification"]["local_inverse_rows"]),
                      "actual_neighbor_correlation": result["verification"]["actual_correlation_control"]["neighbor_correlation"]}, indent=2))


if __name__ == "__main__":
    main()
