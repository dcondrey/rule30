from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
TABLE = (0, 1, 1, 1, 1, 0, 0, 0)
DRIVE = (0, 0, 1, 1)
CAP_PATH = ROOT / "experiments/rule30/safe-invariant-multi/caps.json"
CAPS = {c["name"]: c for c in json.loads(CAP_PATH.read_text())}


def cells(value, length):
    return [(value >> i) & 1 for i in range(length)]


def integer(xs):
    return sum(bit * 2**i for i, bit in enumerate(xs))


def local(left, center, right):
    return TABLE[4 * left + 2 * center + right]


def shrink(xs, boundary):
    padded = [boundary] + xs
    return [local(*padded[i:i + 3]) for i in range(len(xs) - 1)]


def finite_step(xs, boundary):
    padded = [boundary] + xs + [0, 0]
    return [local(*padded[i:i + 3]) for i in range(len(xs) + 1)]


def scalar_block(value):
    row = cells(value, max(1, value.bit_length()))
    history, trace = [value], []
    for boundary in DRIVE:
        trace.append(row[0])
        row = finite_step(row, boundary)
        history.append(integer(row))
    return history, trace


def full_step(value, clock):
    xs = [0, 0] + cells(value, 2 * clock + 1) + [0, 0]
    return integer([local(*xs[i:i + 3]) for i in range(2 * clock + 3)])


def transition(u, v, data):
    p, q = data["transitions"][u * 256 + v % 256]
    return p, scalar_block(v)[0][-1] ^ q


def check_rewrite(data):
    assert data["drive"] == list(DRIVE)
    assert data["elapsed_blocks"] == 1
    assert len(data["transitions"]) == 128 * 256
    for u in range(128):
        for r in range(256):
            xs, trace = cells(u, 7) + cells(r, 8), []
            tail = cells(r, 8)
            for boundary in DRIVE:
                trace.append(xs[0])
                xs = shrink(xs, boundary)
                tail = shrink(tail, boundary)
            p, q = data["transitions"][u * 256 + r]
            assert type(p) is int and 0 <= p < 128
            assert type(q) is int and 0 <= q < 16
            assert p == integer(xs[:7])
            assert q == integer(xs[7:]) ^ integer(tail)
            assert trace[:2] == [u & 1, int(bool(u & 3))]
            if u & 3:
                assert trace == [u & 1, 1, 1, 0] and p & 3
                e, a, b, c, d = cells(u, 5)
                change = (c | d) & (((1 - e) & b) | (e & (1 - a) & (1 - b)))
                assert (p & 1) ^ e == change
    witnesses = []
    for name, relay, wanted in (("A", 2, "01"), ("B", 63, "11")):
        table = data["tables"][name]
        assert table["initial_relay"] == relay
        assert len(table["entries"]) == 256
        increasing = []
        for r, entry in enumerate(table["entries"]):
            p, q = data["transitions"][relay * 256 + r]
            assert entry == {"tail_prefix": r, "prefix": p, "tail_fault": q}
            history, trace = scalar_block(r)
            masked = "".join(str(x) for x in trace[:2])
            if masked == wanted:
                assert (p, q) == (relay, 0)
            if q and (history[-1] ^ q) > history[-1]:
                increasing.append(r)
        witness = table["integer_rank_counterexample"]
        assert witness == table["entries"][min(increasing)]
        r = witness["tail_prefix"]
        combined, _ = scalar_block(relay + 128 * r)
        tail, _ = scalar_block(r)
        assert combined[-1] == witness["prefix"] + 128 * (tail[-1] ^ witness["tail_fault"])
        witnesses.append({"relay": name, "tail": r, "combined_rows": combined,
                          "tail_rows": tail, "corrected_tail": tail[-1] ^ witness["tail_fault"]})
    return witnesses


def check_caps_and_relays():
    for name, pattern in (("X", "01"), ("Y", "11")):
        cap = CAPS[name]
        for state in cap["states"]:
            for exterior in range(16):
                xs, trace = cells(state, cap["window"]) + cells(exterior, 4), []
                for boundary in DRIVE:
                    trace.append(xs[0])
                    xs = shrink(xs, boundary)
                assert "".join(str(x) for x in trace[:2]) == pattern
                assert integer(xs) in cap["states"]
    for word, incoming, own in ((cells(2, 7), "01", "01"),
                                (cells(63, 7), "11", "11"),
                                ([0, 0, 0], "01", "00")):
        for exterior in range(4):
            xs, terminal, emitted = word.copy(), [], []
            inputs = [int(incoming[0]), int(incoming[1]), exterior & 1, exterior >> 1]
            for phase, boundary in enumerate(DRIVE):
                terminal.append(xs[-1])
                emitted.append(xs[0])
                padded = [boundary] + xs + [inputs[phase]]
                xs = [local(*padded[i:i + 3]) for i in range(len(xs))]
            assert xs == word and terminal == list(DRIVE)
            assert "".join(str(x) for x in emitted[:2]) == own


def check_closed_prefix(row, cap):
    leading = cap["leading_zeros"]
    assert leading in (0, 3)
    assert type(cap["repetitions"]) is int and cap["repetitions"] >= 0
    expected = [0] * leading + cells(cap["relay"], 7) * cap["repetitions"]
    target = CAPS[cap["cap"]]
    assert cap["cap_state"] in target["states"]
    expected += cells(cap["cap_state"], target["window"])
    assert (cap["relay"], cap["cap"], leading) in ((2, "X", 0), (2, "X", 3), (63, "Y", 0))
    assert row % 2**len(expected) == integer(expected)
    assert cap["mask"] == ("00" if leading else ("01" if cap["cap"] == "X" else "11"))


def check_bridge(case):
    onset = case["onset"]
    assert type(onset) is int and onset >= 0
    assert case["drive"] == list(DRIVE)
    saved = [int(row, 16) for row in case["origin_encoding"]["full_rows_hex"]]
    assert case["origin_encoding"]["initial"] == "delta_0"
    assert case["origin_encoding"]["row_bit_zero_position"] == "-t"
    assert len(saved) == onset + 1 and saved[0] == 1
    for t in range(onset):
        assert saved[t + 1] == full_step(saved[t], t)
    assert int(case["right_seed"]) == saved[-1] // 2**(onset + 1)
    row = int(case["right_seed"])
    for _ in range(case["capture_block"]):
        row = scalar_block(row)[0][-1]
    assert row == int(case["capture_row"])
    check_closed_prefix(row, case["closed_prefix"])
    t0, period = case["response_onset"], case["response_period"]
    assert t0 == onset + 4 * case["capture_block"]
    assert period == 4
    upper = 2 * t0 + 2 * period
    assert upper == case["sufficient_center_compatibility_through"]
    actual, first = saved[-1], None
    for t in range(onset, upper + 1):
        if (actual // 2**t) % 2 != DRIVE[(t - onset) % 4]:
            first = t
            break
        actual = full_step(actual, t)
    assert first == case["actual_first_mismatch"] and first is not None
    return {"onset": onset, "capture_block": case["capture_block"], "upper": upper,
            "first_actual_mismatch": first, "full_origin_rows": len(saved)}


def check_legal_returns(data):
    cases = ((94, 3), (4681631423956387762265986, 209))
    summaries = []
    for seed, duration in cases:
        control, tail = seed % 128, seed // 128
        physical = cells(seed, seed.bit_length())
        changes, emitted, e_values = [], [], [physical[0]]
        for k in range(duration):
            emitted.append([control & 1, int(bool(control & 3)), 0, 0])
            trace = []
            for boundary in DRIVE:
                trace.append(physical[0])
                physical = finite_step(physical, boundary)
            control, tail = transition(control, tail, data)
            assert control + 128 * tail == integer(physical)
            assert emitted[-1] == [trace[0], trace[1], 0, 0]
            if physical[0] != e_values[-1]:
                changes.append(k + 1)
            e_values.append(physical[0])
        if seed == 94:
            assert e_values == [0, 1, 1, 0] and changes == [1, 3]
        else:
            assert len(changes) == 36 and changes[-1] == 208
            cap = {"leading_zeros": 0, "relay": 2, "repetitions": 0,
                   "cap": "X", "cap_state": 4770, "mask": "01"}
            check_closed_prefix(integer(physical), cap)
        summaries.append({"finite_seed": str(seed), "blocks": duration,
                          "changes": changes, "scope": "Finite seed, not asserted actual origin"})
    return summaries


def inverse_cell(output, center, right):
    candidates = [left for left in (0, 1) if local(left, center, right) == output]
    assert len(candidates) == 1
    return candidates[0]


def inverse_columns(e, depth):
    n = 4 * len(e)
    columns = [[DRIVE[t % 4] for t in range(n)],
               [e[t // 4] if t % 4 == 0 else int(t % 4 == 3) for t in range(n - 1)]]
    for _ in range(2, depth + 1):
        current, right = columns[-1], columns[-2]
        columns.append([inverse_cell(current[t + 1], current[t], right[t])
                        for t in range(len(current) - 1)])
    return columns


def check_completion(data):
    assert data["seven_column_identity_inputs"] == list(range(8))
    for word in range(8):
        e, f, g = cells(word, 3)
        columns = inverse_columns([e, f, g, 0, 0], 7)
        expected = [(e, 0, 0, 1), (e, 0, 0, 1 - f),
                    (e, 0, 1 - f, 1 - f), (e, 1 - f, 0, 1),
                    (1 ^ e ^ f, 1 - f, f, 1 - f), (e & f, 1, 1, f ^ g),
                    (e ^ f, 0, 1 ^ f ^ g, 1)]
        assert [tuple(c[:4]) for c in columns[1:]] == expected
    assert len(data["depth_14_table"]) == 32
    for word, entry in enumerate(data["depth_14_table"]):
        e = cells(word, 5)
        assert entry["e"] == e
        columns = inverse_columns(e, 14)
        assert entry["column_minus_14_phase_3"] == columns[14][3]
        d1, d2, d3 = [e[i] ^ e[i + 1] for i in range(1, 4)]
        assert columns[14][3] == 1 ^ local(d3, d2, d1)
    assert inverse_columns([0] * 5, 14)[14][3] == 1
    assert inverse_columns([1] * 5, 14)[14][3] == 1
    assert inverse_columns(data["arbitrary_e_counterexample"], 14)[14][3] == 0
    seed = data["legal_right_seed"]
    assert seed == 94
    row, values = cells(seed, seed.bit_length()), []
    for _ in data["legal_e"]:
        assert row[0] or row[1]
        values.append(row[0])
        for boundary in DRIVE:
            row = finite_step(row, boundary)
    assert values == data["legal_e"]
    assert inverse_columns(values, 20)[14][3] == 0
    saved = data["finite_full_row"]
    assert saved["initial_bit_zero_position"] == -20 and saved["initial_window"] == 28
    history = [int(row, 16) for row in saved["rows_hex"]]
    assert len(history) == 21
    assert (history[0] // 2**21) == seed
    assert history[0] != 1 and history[0] % 2**21
    physical = cells(history[0], 28)
    for t in range(21):
        assert integer(physical) == history[t]
        assert physical[20 + t] == DRIVE[t % 4]
        if t < 20:
            padded = [0, 0] + physical + [0, 0]
            physical = [local(*padded[i:i + 3]) for i in range(len(physical) + 2)]
    assert saved["center_matching_through"] == 20
    assert (saved["zero_witness_position"], saved["zero_witness_time"]) == (-14, 3)
    assert (history[3] // 2**9) % 2 == 0
    return {"seven_column_identity_assignments": 8, "depth_14_truth_assignments": 32,
            "legal_right_seed": seed, "legal_e_prefix": values[:5],
            "finite_full_initial_integer": str(history[0]), "full_rows_replayed": 21,
            "center_matches_through": 20,
            "scope": "Finite nonsingleton row; no infinite compatibility assertion"}


def reject(function, malformed):
    try:
        function(malformed)
    except AssertionError:
        return
    raise AssertionError("accepted a substantive negative control")


def main():
    rewrite = json.loads((HERE / "relay_rewrite.json").read_text())
    bridge = json.loads((HERE / "finite_bridge.json").read_text())
    witnesses = check_rewrite(rewrite)
    check_caps_and_relays()
    bridge_results = [check_bridge(c) for c in bridge["cases"]]
    returns = check_legal_returns(rewrite)
    completion = json.loads((HERE / "left_completion.json").read_text())
    completion_result = check_completion(completion)
    negative = copy.deepcopy(rewrite)
    negative["transitions"][63 * 256][1] ^= 1
    reject(check_rewrite, negative)
    negative = copy.deepcopy(bridge["cases"][0])
    negative["origin_encoding"]["full_rows_hex"][5] = hex(int(negative["origin_encoding"]["full_rows_hex"][5], 16) ^ 1)
    reject(check_bridge, negative)
    negative = copy.deepcopy(bridge["cases"][0])
    negative["capture_row"] = str(int(negative["capture_row"]) ^ 1)
    reject(check_bridge, negative)
    negative = copy.deepcopy(bridge["cases"][0])
    negative["response_period"] = 2
    reject(check_bridge, negative)
    negative = copy.deepcopy(bridge["cases"][0])
    negative["drive"] = [0, 1, 1, 0]
    reject(check_bridge, negative)
    negative = copy.deepcopy(completion)
    negative["depth_14_table"][2]["column_minus_14_phase_3"] ^= 1
    reject(check_completion, negative)
    negative = copy.deepcopy(completion)
    negative["finite_full_row"]["rows_hex"][3] = hex(int(negative["finite_full_row"]["rows_hex"][3], 16) ^ 2**9)
    reject(check_completion, negative)
    sources = [CAP_PATH] + [HERE / name for name in (
        "relay_rewrite.py", "finite_bridge.py", "left_completion.py", "verify_coverage.py", "RESULTS.md", "PREREGISTRATION.md")]
    artifacts = [HERE / name for name in ("relay_rewrite.json", "finite_bridge.json", "left_completion.json")]
    receipt = {"verified": True, "method": "independent scalar truth table and shrinking exact cones",
               "local_transitions": len(rewrite["transitions"]),
               "rank_counterexamples": witnesses, "finite_bridge_cases": bridge_results,
               "legal_return_controls": returns, "restricted_pin_check": completion_result,
               "negative_controls_rejected": 7,
               "unbounded_claims": ["radius-four full-tail rewrite", "finite exclusion horizon conditional on a response certificate"],
               "open": "0011 coverage for every origin-compatible singleton history; no period-four class closed",
               "source_sha256": {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in artifacts}}
    (HERE / "verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: value for key, value in receipt.items()
                      if key not in ("source_sha256", "artifact_sha256", "legal_return_controls")}))


if __name__ == "__main__":
    main()
