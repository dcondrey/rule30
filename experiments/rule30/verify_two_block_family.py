"""Independent exact verification of a joint two-block Z-family closure.

The producer's full columns are checked by a separate vector implementation
of chronological row recurrences. Every first-block state, transported seam,
joint reachable state, representative, guard, and growing birth cell is kept.
Frozen forward-row controls use panel/cert33.py. No original-word census or
finite rectangle in the two repetition parameters is used.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
U64 = np.uint64


class Budget:
    def __init__(self, seconds):
        self.started = time.monotonic()
        self.deadline = self.started + seconds

    def check(self):
        if time.monotonic() > self.deadline:
            raise RuntimeError("Independent verification time cap; no completed certificate")


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while block := handle.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def load_oracle():
    path = HERE / "panel" / "cert33.py"
    spec = importlib.util.spec_from_file_location("independent_two_block_cert33", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.direct_step


def row_column(word, depth, oracle):
    """Full last column of fixed-length bulk rows, using the frozen engine."""
    assert word
    aa, bb = [x >> 1 for x in word], [x & 1 for x in word]
    result = aa[-1]
    for t in range(1, depth + 1):
        aa, bb, _, _ = oracle(aa, bb, 1)
        aa.pop()
        bb.pop()
        result |= (2 * aa[-1] + bb[-1]) << (2*t - 1)
    return result


def read_word(columns, symbols, depth, budget, batch=65536):
    """Scan spatial symbols through independent chronological row bit planes.

    A[t], B[t] are the old left-column bits at time t. The arriving cell has
    newA[0],newB[0] equal to its input symbol. For t>=1, its low bit reads
    B[t], A[t-1],newB[t-1]; its high bit reads A[t],newB[t],newA[t-1].
    The producer's column_step and signature are never imported.
    """
    answer = np.empty(len(columns), dtype=U64)
    symbols = tuple(symbols)
    for start in range(0, len(columns), batch):
        budget.check()
        old = np.asarray(columns[start:start+batch], dtype=U64).copy()
        for symbol in symbols:
            new_a = np.full(len(old), symbol >> 1, dtype=np.uint8)
            new_b = np.full(len(old), symbol & 1, dtype=np.uint8)
            previous_a = (old & U64(1)).astype(np.uint8)
            following = new_a.astype(U64)
            for t in range(1, depth + 1):
                old_a = ((old >> U64(2*t)) & U64(1)).astype(np.uint8)
                old_b = ((old >> U64(2*t-1)) & U64(1)).astype(np.uint8)
                new_b = old_b ^ (previous_a | new_b)
                new_a = old_a ^ (new_b | new_a)
                following |= (2*new_a + new_b).astype(U64) << U64(2*t-1)
                previous_a = old_a
            old = following
        answer[start:start+len(old)] = old
    return answer


def memberships(sorted_states, values, label):
    indices = np.searchsorted(sorted_states, values)
    assert np.all(indices < len(sorted_states)), (label, "state beyond closed set")
    assert np.array_equal(sorted_states[indices], values), (label, "missing full state")
    return indices


def decode_guards(columns, depth, initial, budget, batch=65536):
    """Propagate every chronological guard and the full growing birth suffix."""
    count = len(columns)
    steps = np.zeros(count, dtype=np.uint16)
    codes = np.zeros(count, dtype=U64)
    repeats0 = sum(a == b for a, b in zip(initial, initial[1:]))
    repeats = np.full(count, repeats0, dtype=np.uint16)
    rows = [{"depth": t, "successful_joint_states": 0, "newly_failed_joint_states": 0}
            for t in range(1, depth+1)]
    for start in range(0, count, batch):
        budget.check()
        q = np.asarray(columns[start:start+batch], dtype=U64)
        size = len(q)
        alive = np.ones(size, dtype=bool)
        local_steps = steps[start:start+size]
        local_codes = codes[start:start+size]
        local_repeats = repeats[start:start+size]
        last = np.full(size, int(initial[-1]), dtype=np.uint8)
        births = []
        for t in range(1, depth+1):
            u = ((q >> U64(2*t)) & U64(1)).astype(np.uint8)
            v = ((q >> U64(2*t-1)) & U64(1)).astype(np.uint8)
            previous = ((q >> U64(2*t-2)) & U64(1)).astype(np.uint8)
            following_births = []
            for birth_a, birth_b in births:
                v = v ^ (previous | birth_b)
                u = u ^ (v | birth_a)
                following_births.append((u, v))
                previous = birth_a
            good = alive & (u == v)
            rows[t-1]["successful_joint_states"] += int(good.sum())
            rows[t-1]["newly_failed_joint_states"] += int((alive & ~good).sum())
            local_steps[good] += 1
            local_codes[good] |= v[good].astype(U64) << U64(t-1)
            local_repeats[good] += (v[good] == last[good])
            last[good] = v[good]
            alive = good
            if not alive.any():
                break  # Each represented trajectory has already failed a guard.
            births = following_births + [(np.ones(size, dtype=np.uint8), 1 ^ v)]
    return steps, codes, repeats, rows


def further_tape(code, steps):
    return "".join(str((int(code) >> t) & 1) for t in range(int(steps)))


def load_records(path, width, expected_count):
    assert path.stat().st_size == 8 * width * expected_count, (path, "wrong record count")
    if not expected_count:
        return np.empty((0, width), dtype="<u8")
    return np.memmap(path, dtype="<u8", mode="r", shape=(expected_count, width))


def verify_family(primary_path, verbose=False, seconds=60):
    budget = Budget(seconds)
    primary_path = Path(primary_path).resolve()
    cert = json.loads(primary_path.read_text())
    assert cert["schema"] == "rule30.two-block-column-orbit.v1"
    assert cert["complete"] and cert["uniform_family_mortality_proved"], "Capped or surviving producer run"
    assert cert["status"] == "closed_no_survivors" and cert["stop_reason"] == "exact_joint_closure"
    config = cert["config"]
    depth = int(config["depth"])
    assert 1 <= depth <= 31
    words = {key: tuple(map(int, config[key])) for key in ("prefix", "body1", "seam", "body2", "suffix")}
    assert words["prefix"] and words["prefix"][0] in (2, 3)
    assert words["body1"] and words["body2"]
    assert all(set(w) <= {0, 1, 2, 3} for w in words.values())
    initial = config["initial_tape"]
    assert initial and set(initial) <= {"0", "1"}
    assert len(initial) + depth <= 63
    first_info, joint_info, evaluation = cert["first_orbit"], cert["joint"], cert["evaluation"]
    assert first_info["closed"] and joint_info["closed"] and joint_info["all_seeds_included"]
    assert evaluation["complete"]
    first_count, joint_count = int(first_info["states"]), int(joint_info["states"])
    seed_count = int(joint_info["seeds"])
    assert 0 < first_count <= int(config["max_states"])
    assert 0 < joint_count <= int(config["max_states"])
    assert seed_count == first_count
    assert int(joint_info["successors_checked"]) == joint_count
    assert int(evaluation["states_checked"]) == joint_count
    assert int(evaluation["survivors"]) == 0
    expected_columns = {
        "first": ["state", "a", "b"],
        "seeds": ["state", "a", "b"],
        "joint": ["state", "a", "b"],
        "survivors": ["state", "a", "b", "final_state", "tape_code"],
        "tapes": ["tape_code", "successful_steps", "state_count", "state", "a", "b", "final_state", "total_repeats"],
    }
    expected_records = {"first": first_count, "seeds": seed_count, "joint": joint_count,
                        "survivors": 0, "tapes": int(evaluation["distinct_tapes"])}
    assert set(cert["files"]) == set(expected_columns)
    for key, record in cert["files"].items():
        assert record["format"] == "uint64_le" and record["columns"] == expected_columns[key]
        assert int(record["records"]) == expected_records[key]
    paths = {key: (primary_path.parent / record["path"]).resolve()
             for key, record in cert["files"].items()}
    for name, expected in cert.get("sources", {}).items():
        source = Path(name)
        if not source.is_absolute():
            source = HERE / source
        assert digest(source) == expected, ("stale source", name)
    for name, expected in cert.get("data_sha256", {}).items():
        path = paths[name] if name in paths else (primary_path.parent / name).resolve()
        assert digest(path) == expected, ("stale state sidecar", name)
    first = load_records(paths["first"], 3, first_count)
    seeds = load_records(paths["seeds"], 3, seed_count)
    joint = load_records(paths["joint"], 3, joint_count)
    survivors = load_records(paths["survivors"], 5, 0)
    tape_records = load_records(paths["tapes"], 8, int(evaluation["distinct_tapes"]))
    del survivors
    max_state = U64((1 << (2*depth+1)) - 1)
    for label, data, unique in (("first", first, True), ("seeds", seeds, False), ("joint", joint, True)):
        assert np.all(data[:, 0] <= max_state), (label, "state has unrecorded bits")
        assert np.all(data[1:, 0] > data[:-1, 0]) if unique else np.all(data[1:, 0] >= data[:-1, 0])
    assert np.all(first[:, 2] == 0) and np.all(seeds[:, 2] == 0)
    expected_a = np.arange(first_count, dtype=U64)
    assert np.array_equal(np.sort(first[:, 1]), expected_a)
    assert np.array_equal(np.sort(seeds[:, 1]), expected_a)
    first_by_a = first[np.argsort(first[:, 1]), 0]
    oracle = load_oracle()
    prefix_column = row_column(words["prefix"], depth, oracle)
    assert int(first_by_a[0]) == prefix_column
    assert int(first_info["initial_state"]) == prefix_column
    preperiod, period = int(first_info["preperiod"]), int(first_info["period"])
    assert 0 <= preperiod < first_count and period == first_count-preperiod
    assert int(first_info["repeat_state"]) == int(first_by_a[preperiod])
    first_successors = read_word(first_by_a, words["body1"], depth, budget)
    assert np.array_equal(first_successors[:-1], first_by_a[1:])
    assert first_successors[-1] == first_by_a[preperiod]
    seam_by_a = read_word(first_by_a, words["seam"], depth, budget)
    assert np.array_equal(seeds[np.argsort(seeds[:, 1]), 0], seam_by_a)
    seed_indices = memberships(joint[:, 0], seam_by_a, "all transported first-block seeds")
    following = read_word(joint[:, 0], words["body2"], depth, budget)
    next_indices = memberships(joint[:, 0], following, "second-block successor closure")
    assert np.all(joint[:, 1] < first_count)
    # Every declared representative must be reached from its actual transported
    # first-block state. Along with seed inclusion and closure this proves EXACT
    # joint reachability, excluding disconnected extra components as well.
    reached = seed_indices[joint[:, 1]]
    jump = next_indices
    maximum_b = int(joint[:, 2].max())
    assert maximum_b <= joint_count
    bit = 0
    while maximum_b >> bit:
        budget.check()
        selected = ((joint[:, 2] >> U64(bit)) & U64(1)).astype(bool)
        reached[selected] = jump[reached[selected]]
        jump = jump[jump]
        bit += 1
    assert np.array_equal(reached, np.arange(joint_count)), "unreachable or incorrectly labelled joint state"
    final_columns = read_word(joint[:, 0], words["suffix"], depth, budget)
    steps, codes, repeats, rows = decode_guards(final_columns, depth, initial, budget)
    assert not np.any(steps == depth), "A trajectory survives the certified depth"
    assert int(steps.max()) == int(evaluation["max_further_successes"])
    assert int(repeats.max()) == int(evaluation["max_total_repeats"])
    groups = np.empty(joint_count, dtype=[("steps", "<u8"), ("code", "<u8")])
    groups["steps"], groups["code"] = steps, codes
    keys, counts = np.unique(groups, return_counts=True)
    expected_groups = {(int(k["code"]), int(k["steps"])): int(count)
                       for k, count in zip(keys, counts)}
    assert len(expected_groups) == len(tape_records)
    actual_groups = {}
    histories = []
    for record in tape_records:
        code, length, count, state, a, b, final, d = map(int, record)
        key = code, length
        assert key not in actual_groups
        actual_groups[key] = count
        index = int(memberships(joint[:, 0], np.asarray([state], dtype=U64), "tape representative")[0])
        assert (int(joint[index, 1]), int(joint[index, 2])) == (a, b)
        assert int(final_columns[index]) == final
        assert (int(codes[index]), int(steps[index]), int(repeats[index])) == (code, length, d)
        tape = initial + further_tape(code, length)
        assert d == sum(x == y for x, y in zip(tape, tape[1:]))
        histories.append({"tape": tape, "N": len(tape), "D": d,
                          "joint_column_states": count, "representative": {"a": a, "b": b}})
    assert actual_groups == expected_groups
    controls = []
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 3), (7, 5)):
        budget.check()
        representative_a = a if a < first_count else preperiod + (a-preperiod) % period
        current_index = int(seed_indices[representative_a])
        for _ in range(b):
            current_index = int(next_indices[current_index])
        core = words["prefix"] + words["body1"]*a + words["seam"] + words["body2"]*b
        endpoint = core + words["suffix"]
        assert row_column(core, depth, oracle) == int(joint[current_index, 0])
        assert row_column(endpoint, depth, oracle) == int(final_columns[current_index])
        aa, bb = [x >> 1 for x in endpoint], [x & 1 for x in endpoint]
        tape = initial
        for _ in range(depth):
            aa, bb, alive, scalar = oracle(aa, bb, 1)
            if not alive:
                break
            tape += str(scalar)
        else:
            raise AssertionError("Frozen control survives final certified depth")
        assert tape == initial + further_tape(codes[current_index], steps[current_index])
        assert sum(x == y for x, y in zip(tape, tape[1:])) == int(repeats[current_index])
        controls.append({"a": a, "b": b, "complete_tape": tape,
                         "all_bulk_column_bits_and_chronological_guards_match": True})
    def witness(index):
        a, b = int(joint[index, 1]), int(joint[index, 2])
        endpoint_length = len(words["prefix"]) + len(words["body1"])*a + len(words["seam"]) + len(words["body2"])*b + len(words["suffix"])
        tape = initial + further_tape(codes[index], steps[index])
        return {"a": a, "b": b, "tape": tape, "N": len(tape), "D": int(repeats[index]),
                "full_endpoint_length": endpoint_length,
                "original_length_under_initial_history_label": endpoint_length-len(initial)}
    n_witness = witness(int(np.argmax(steps)))
    d_witness = witness(int(np.argmax(repeats)))
    source_paths = [Path(__file__).resolve(), HERE / "panel" / "cert33.py", primary_path]
    result = {
        "schema": "rule30.two-block-family-independent.v1",
        "uniform_family_mortality_verified": True,
        "family": config["prefix"] + "(" + config["body1"] + ")^a" + config["seam"] + "(" + config["body2"] + ")^b" + config["suffix"],
        "parameter_domain": "ALL independent integers a,b>=0",
        "initial_scalar_tape": initial, "depth": depth,
        "first_orbit_states": first_count, "first_preperiod": preperiod, "first_period": period,
        "transported_seeds_with_multiplicity": seed_count,
        "joint_reachable_states": joint_count,
        "all_representatives_verified": True,
        "all_chronological_guards_and_births_verified": True,
        "max_original_successful_updates": len(initial)+int(steps.max()),
        "max_original_repeats": int(repeats.max()),
        "N_witness": n_witness, "D_witness": d_witness,
        "complete_histories": histories, "guard_counts": rows,
        "frozen_forward_oracle_controls": controls,
        "sources": {str(path): digest(path) for path in source_paths},
        "data_sha256": {key: digest(path) for key, path in paths.items()},
        "seconds": time.monotonic()-budget.started,
        "scope": "Uniform mortality for this displayed endpoint family with its supplied initial-history label; no unrestricted mortality or period-two conclusion",
    }
    budget.check()
    if verbose:
        print(json.dumps({key: result[key] for key in ("uniform_family_mortality_verified", "joint_reachable_states", "max_original_successful_updates", "max_original_repeats", "seconds")}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("primary", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--seconds", type=float, default=60)
    args = parser.parse_args()
    result = verify_family(args.primary, verbose=True, seconds=args.seconds)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
