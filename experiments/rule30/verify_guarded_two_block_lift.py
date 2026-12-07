"""Independent guarded first-return lift checks for two-star endpoint families.

This verifier keeps the previous full-depth survivor graph and checks every
skipped spatial path through exact one-pair transport maps. A projected phase
alone is never substituted for a full column or a chronological guard.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import tempfile
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from verify_two_block_family import (Budget, U64, decode_guards, digest,
                                    further_tape,
                                    load_oracle, load_records, memberships,
                                    read_word, row_column)

SENTINEL = (1 << 64) - 1
IDENTITY = 228


def source_hashes(record, directory):
    for name, expected in record.get("sources", {}).items():
        path = Path(name)
        if not path.is_absolute():
            path = HERE / path
        assert digest(path) == expected, ("stale source", name)
    paths = {name: (directory / data["path"]).resolve()
             for name, data in record["files"].items()}
    for name, expected in record.get("data_sha256", {}).items():
        assert digest(paths[name]) == expected, ("stale sidecar", name)
    return paths


def verify_base(primary_path, budget):
    """Verify a full closed base graph, allowing explicitly retained survivors."""
    path = Path(primary_path).resolve()
    cert = json.loads(path.read_text())
    assert cert["schema"] == "rule30.two-block-column-orbit.v1"
    assert cert["complete"] and cert["stop_reason"] == "exact_joint_closure"
    first_info, joint_info, evaluation = cert["first_orbit"], cert["joint"], cert["evaluation"]
    assert first_info["closed"] and joint_info["closed"] and joint_info["all_seeds_included"]
    assert evaluation["complete"]
    config = cert["config"]
    depth = int(config["depth"])
    assert 1 <= depth < 31
    words = {key: tuple(map(int, config[key]))
             for key in ("prefix", "body1", "seam", "body2", "suffix")}
    assert words["prefix"] and words["prefix"][0] in (2, 3)
    assert words["body1"] and words["body2"]
    assert all(set(w) <= {0, 1, 2, 3} for w in words.values())
    initial = config["initial_tape"]
    assert initial and set(initial) <= {"0", "1"}
    count, first_count = int(joint_info["states"]), int(first_info["states"])
    assert count > 0 and first_count > 0
    assert int(joint_info["seeds"]) == first_count
    assert int(joint_info["successors_checked"]) == int(evaluation["states_checked"]) == count
    paths = source_hashes(cert, path.parent)
    first = load_records(paths["first"], 3, first_count)
    seeds = load_records(paths["seeds"], 3, first_count)
    joint = load_records(paths["joint"], 3, count)
    for label, data, unique in (("first", first, True), ("seeds", seeds, False), ("joint", joint, True)):
        assert np.all(data[:, 0] < U64(1 << (2*depth+1))), label
        assert np.all(data[1:, 0] > data[:-1, 0]) if unique else np.all(data[1:, 0] >= data[:-1, 0])
    labels = np.arange(first_count, dtype=U64)
    assert np.array_equal(np.sort(first[:, 1]), labels)
    assert np.array_equal(np.sort(seeds[:, 1]), labels)
    assert np.all(first[:, 2] == 0) and np.all(seeds[:, 2] == 0)
    first_by_a = np.asarray(first[np.argsort(first[:, 1]), 0]).copy()
    oracle = load_oracle()
    root = row_column(words["prefix"], depth, oracle)
    assert int(first_by_a[0]) == int(first_info["initial_state"]) == root
    preperiod, period = int(first_info["preperiod"]), int(first_info["period"])
    assert 0 <= preperiod < first_count and period == first_count-preperiod
    assert int(first_info["repeat_state"]) == int(first_by_a[preperiod])
    first_next = read_word(first_by_a, words["body1"], depth, budget)
    assert np.array_equal(first_next[:-1], first_by_a[1:])
    assert first_next[-1] == first_by_a[preperiod]
    seed_states = read_word(first_by_a, words["seam"], depth, budget)
    assert np.array_equal(seeds[np.argsort(seeds[:, 1]), 0], seed_states)
    seed_indices = memberships(joint[:, 0], seed_states, "base seed coverage")
    successors = read_word(joint[:, 0], words["body2"], depth, budget)
    next_indices = memberships(joint[:, 0], successors, "base full graph closure")
    assert np.all(joint[:, 1] < first_count) and np.all(joint[:, 2] <= count)
    reached, jump = seed_indices[joint[:, 1]].copy(), next_indices.copy()
    bit = 0
    maximum_b = int(joint[:, 2].max())
    while maximum_b >> bit:
        budget.check()
        selected = ((joint[:, 2] >> U64(bit)) & U64(1)).astype(bool)
        reached[selected] = jump[reached[selected]]
        jump = jump[jump]
        bit += 1
    assert np.array_equal(reached, np.arange(count)), "Base contains an unreachable or mislabelled state"
    final = read_word(joint[:, 0], words["suffix"], depth, budget)
    steps, codes, repeats, guards = decode_guards(final, depth, initial, budget)
    alive = steps == depth
    assert int(alive.sum()) == int(evaluation["survivors"])
    assert int(steps.max()) == int(evaluation["max_further_successes"])
    assert int(repeats.max()) == int(evaluation["max_total_repeats"])
    declared = load_records(paths["survivors"], 5, int(alive.sum()))
    expected = np.column_stack((joint[alive, :], final[alive], codes[alive]))
    assert np.array_equal(declared, expected), "Base survivor set is not the exact all-guard filter"
    # The producer's tape partition is checked for all base states, including
    # failed histories. Counts here are column states, never original ancestors.
    tapes = load_records(paths["tapes"], 8, int(evaluation["distinct_tapes"]))
    keys = np.empty(count, dtype=[("steps", "<u8"), ("code", "<u8")])
    keys["steps"], keys["code"] = steps, codes
    unique, counts = np.unique(keys, return_counts=True)
    actual = {(int(k["code"]), int(k["steps"])): int(c) for k, c in zip(unique, counts)}
    saved = {}
    for code, length, number, state, a, b, endpoint, d in tapes:
        key = int(code), int(length)
        assert key not in saved
        saved[key] = int(number)
        index = int(memberships(joint[:, 0], np.asarray([state], dtype=U64), "base tape witness")[0])
        assert np.array_equal(joint[index, 1:], (a, b))
        assert final[index] == endpoint and codes[index] == code and steps[index] == length and repeats[index] == d
    assert actual == saved
    return {"depth": depth, "config": config, "words": words,
            "first": first_by_a, "first_preperiod": preperiod, "first_period": period,
            "seeds": seed_states, "joint": joint, "next_indices": next_indices,
            "survivor_states": np.asarray(joint[alive, 0]).copy(),
            "steps": steps, "codes": codes, "repeats": repeats, "guard_counts": guards,
            "primary_path": path, "data_paths": paths}


def one_pair_maps(states, body, old_depth, budget):
    """Independently compute each exact next column and its four-sheet map."""
    states = np.asarray(states, dtype=U64)
    shift = 2*old_depth+1
    assert old_depth < 31 and np.all(states < U64(1 << shift))
    low_next = read_word(states, body, old_depth, budget)
    packed = np.zeros(len(states), dtype=U64)
    for sheet in range(4):
        lifted = states | (U64(sheet) << U64(shift))
        result = read_word(lifted, body, old_depth+1, budget)
        assert np.array_equal(result & U64((1 << shift)-1), low_next)
        image = result >> U64(shift)
        assert np.all(image < 4)
        packed |= image << U64(2*sheet)
    # One-cell maps are triangular permutations; retain this explicit check
    # instead of silently treating an arbitrary four-sheet map as invertible.
    images = np.column_stack([(packed >> U64(2*s)) & U64(3) for s in range(4)])
    assert np.all(np.sort(images, axis=1) == np.arange(4))
    return low_next, packed


def compose_maps(after, before):
    """Packed map for after(before(sheet)), including array broadcasting."""
    after, before = np.asarray(after, dtype=U64), np.asarray(before, dtype=U64)
    result = np.zeros(np.broadcast_shapes(after.shape, before.shape), dtype=U64)
    for sheet in range(4):
        middle = (before >> U64(2*sheet)) & U64(3)
        output = (after >> (U64(2)*middle)) & U64(3)
        result |= output << U64(2*sheet)
    return result


def verify_routes(records, old_survivors, old_depth, body, budget):
    """Check an exact first-hit route forest and any marked-free dead basins.

    Columns are state,target,distance,packed_map,next_state,local_map. The old
    survivor states are zero-distance terminals. Every other finite route has
    a strictly smaller remaining distance at its *actual* B2 successor. Dead
    rows instead form a finite successor-closed set disjoint from the marks.
    Terminal next/local fields are unused: we compute their real local maps
    independently for the outgoing positive-length first-return edges.
    """
    records = np.asarray(records, dtype=U64)
    assert records.ndim == 2 and records.shape[1] == 6
    order = np.argsort(records[:, 0])
    rows = records[order]
    q, target, distance, packed, declared_next, declared_local = rows.T
    assert np.all(q[1:] > q[:-1])
    old_survivors = np.sort(np.asarray(old_survivors, dtype=U64))
    assert len(old_survivors) and np.all(old_survivors[1:] > old_survivors[:-1])
    terminal_indices = memberships(q, old_survivors, "route terminals cover every old survivor")
    terminal = np.zeros(len(q), dtype=bool)
    terminal[terminal_indices] = True
    assert np.array_equal(target[terminal], q[terminal])
    assert np.all(distance[terminal] == 0) and np.all(packed[terminal] == IDENTITY)
    assert np.all(distance[~terminal] != 0)
    actual_next, local = one_pair_maps(q, body, old_depth, budget)
    assert np.array_equal(declared_next, actual_next)
    assert np.array_equal(declared_local, local)
    following = memberships(q, actual_next[~terminal], "every route successor is supplied")
    finite = (~terminal) & (target != U64(SENTINEL))
    dead = (~terminal) & ~finite
    assert np.all(distance[finite] < U64(SENTINEL))
    assert np.all(distance[dead] == U64(SENTINEL))
    successor_index = np.full(len(q), -1, dtype=np.int64)
    successor_index[~terminal] = following
    if finite.any():
        nxt = successor_index[finite]
        assert np.array_equal(target[nxt], target[finite])
        assert np.all(distance[nxt] < U64(SENTINEL))
        assert np.array_equal(distance[finite], distance[nxt] + U64(1))
        assert np.all(packed[finite] < 256)
        assert np.array_equal(packed[finite], compose_maps(packed[nxt], local[finite]))
        memberships(old_survivors, target[finite], "every finite route ends at a marked state")
    if dead.any():
        assert np.all(dead[successor_index[dead]]), "A purported dead basin escapes to an unverified or marked state"
    return {"rows": rows, "states": q, "target": target, "distance": distance,
            "packed": packed, "actual_next": actual_next, "local": local,
            "terminal_indices": terminal_indices,
            "finite_routes": int(finite.sum()), "dead_routes": int(dead.sum())}


def lifted_route(route, full_states, old_depth, label):
    """Apply a verified first-hit transport to actual one-layer-higher seeds."""
    full_states = np.asarray(full_states, dtype=U64)
    shift = 2*old_depth+1
    low = full_states & U64((1 << shift)-1)
    sheet = full_states >> U64(shift)
    assert np.all(sheet < 4)
    indices = memberships(route["states"], low, label)
    target, distance, packed = (route[key][indices] for key in ("target", "distance", "packed"))
    alive = target != U64(SENTINEL)
    result = np.full(len(full_states), U64(SENTINEL), dtype=U64)
    lifted_sheet = (packed[alive] >> (U64(2)*sheet[alive])) & U64(3)
    result[alive] = target[alive] | (lifted_sheet << U64(shift))
    return result, distance.copy()


def compress_permutation(states, following, lengths, alive, budget):
    """Derive exact first hits by walking backwards from every marked vertex.

    This uses predecessors, rather than the producer's forward-cycle offset
    algorithm. Unreached components are checked to be closed and marked-free.
    All distances count actual repetitions of body2, including skipped paths.
    """
    count = len(states)
    following = np.asarray(following, dtype=np.int64)
    lengths = np.asarray(lengths, dtype=U64)
    alive = np.asarray(alive, dtype=bool)
    assert np.array_equal(np.sort(following), np.arange(count)), "The supplied slice is not a permutation"
    assert len(lengths) == count and np.all(lengths > 0) and np.all(lengths < U64(SENTINEL))
    predecessor = np.empty(count, dtype=np.int64)
    predecessor[following] = np.arange(count)
    marked = np.flatnonzero(alive)
    new_index = np.full(count, -1, dtype=np.int64)
    new_index[marked] = np.arange(len(marked))
    target = np.full(count, -1, dtype=np.int64)
    distance = np.full(count, U64(SENTINEL), dtype=U64)
    new_next = np.full(len(marked), -1, dtype=np.int64)
    new_length = np.zeros(len(marked), dtype=U64)
    for endpoint in marked:
        budget.check()
        dest = int(new_index[endpoint])
        target[endpoint], distance[endpoint] = dest, 0
        q = int(predecessor[endpoint])
        steps = int(lengths[q])
        while not alive[q]:
            assert target[q] == -1
            assert steps < SENTINEL
            target[q], distance[q] = dest, steps
            q = int(predecessor[q])
            steps += int(lengths[q])
        assert steps < SENTINEL
        new_next[new_index[q]], new_length[new_index[q]] = dest, steps
    dead = target < 0
    assert np.all(dead[following[dead]]) and not np.any(alive & dead)
    assert np.all(new_next >= 0)
    return {"states": np.asarray(states[marked], dtype=U64).copy(),
            "next": new_next, "length": new_length,
            "route_target": target, "route_distance": distance,
            "dead_vertices": int(dead.sum())}


def verify_cover_representatives(cover, following, entries, budget):
    """Exact weighted-cycle membership for every stored original (a,b) label."""
    count = len(cover)
    assert np.array_equal(np.sort(following), np.arange(count))
    component = np.full(count, -1, dtype=np.int64)
    offset = [0]*count
    periods = []
    for first in range(count):
        if component[first] >= 0:
            continue
        budget.check()
        ident, total, q = len(periods), 0, first
        while component[q] < 0:
            component[q], offset[q] = ident, total
            total += int(cover[q, 4])
            assert total < SENTINEL
            q = int(following[q])
        assert q == first and total > 0
        periods.append(total)
    valid = entries[:, 3] != U64(SENTINEL)
    entry_indices = np.full(len(entries), -1, dtype=np.int64)
    entry_indices[valid] = memberships(cover[:, 0], entries[valid, 3], "every live lifted entry lies in cover")
    represented_components = set(map(int, component[entry_indices[valid]]))
    assert represented_components == set(range(len(periods))), "Disconnected extra cover component"
    for i, row in enumerate(cover):
        if not (i & 4095):
            budget.check()
        a, b = int(row[1]), int(row[2])
        assert a < len(entries) and valid[a]
        entry = int(entry_indices[a])
        assert component[i] == component[entry]
        period = periods[int(component[i])]
        first_distance = (offset[i]-offset[entry]) % period
        extra = b-int(entries[a, 4])
        assert extra >= first_distance and (extra-first_distance) % period == 0, "False weighted (a,b) representative"
    return entry_indices


def verify_layer(layer, directory, state, budget):
    depth, old_depth = int(layer["depth"]), int(layer["old_depth"])
    assert layer["complete"] and old_depth == state["depth"] and depth == old_depth+1
    assert depth <= 31 and int(layer["old_survivors"]) == len(state["graph"]["states"])
    expected_columns = {
        "first": ["state", "a", "b"],
        "routes": ["state", "target_state", "distance", "packed_perm", "next_state", "local_perm"],
        "cover": ["state", "a", "b", "next_state", "body2_length", "tape_code", "successful_steps", "total_repeats"],
        "entries": ["a", "old_a", "seed_state", "entry_state", "entry_b"],
    }
    counts = {"first": int(layer["first_count"]), "routes": int(layer["route_count"]),
              "cover": int(layer["cover_count"]), "entries": int(layer["entry_count"])}
    paths = source_hashes(layer, directory)
    assert set(paths) == set(expected_columns)
    data = {}
    for key, columns in expected_columns.items():
        record = layer["files"][key]
        assert record["format"] == "uint64_le" and record["columns"] == columns
        assert int(record["records"]) == counts[key]
        data[key] = load_records(paths[key], len(columns), counts[key])
    first_raw = data["first"]
    first_count = len(first_raw)
    assert first_count and first_count <= 4*len(state["first"])
    assert first_count % len(state["first"]) == 0 and counts["entries"] == first_count
    assert np.all(first_raw[1:, 0] > first_raw[:-1, 0]) and np.all(first_raw[:, 2] == 0)
    assert np.array_equal(np.sort(first_raw[:, 1]), np.arange(first_count, dtype=U64))
    first = np.asarray(first_raw[np.argsort(first_raw[:, 1]), 0]).copy()
    words = state["words"]
    assert int(first[0]) == row_column(words["prefix"], depth, load_oracle())
    assert np.array_equal(read_word(first, words["body1"], depth, budget), np.roll(first, -1))
    mask = U64((1 << (2*old_depth+1))-1)
    old_a = np.arange(first_count) % len(state["first"])
    assert np.array_equal(first & mask, state["first"][old_a])
    graph = state["graph"]
    routes = verify_routes(data["routes"], graph["states"], old_depth, words["body2"], budget)
    entries = data["entries"]
    assert np.array_equal(entries[:, 0], np.arange(first_count, dtype=U64))
    assert np.array_equal(entries[:, 1], old_a)
    seeds = read_word(first, words["seam"], depth, budget)
    assert np.array_equal(entries[:, 2], seeds)
    assert np.array_equal(seeds & mask, state["seeds"][old_a])
    prior_targets = state["entry_target"][old_a]
    live = prior_targets >= 0
    assert np.all(entries[~live, 3:] == U64(SENTINEL))
    if live.any():
        expected_entry, distances = lifted_route(routes, seeds[live], old_depth, "all live first-phase routes")
        assert np.all(expected_entry != U64(SENTINEL))
        assert np.array_equal(expected_entry & mask, graph["states"][prior_targets[live]])
        assert np.array_equal(distances, state["entry_distance"][old_a[live]])
        assert np.array_equal(entries[live, 3], expected_entry)
        assert np.array_equal(entries[live, 4], distances)
    cover = data["cover"]
    assert len(cover) and len(cover) <= 4*len(graph["states"])
    assert np.all(cover[1:, 0] > cover[:-1, 0])
    low = cover[:, 0] & mask
    old_index = memberships(graph["states"], low, "all lifted vertices project to old marked columns")
    assert np.array_equal(np.unique(low), graph["states"]), "An old reachable marked column has no reachable lift"
    terminal_index = memberships(routes["states"], low, "all outgoing old marked columns have local maps")
    tail_index = memberships(routes["states"], routes["actual_next"][terminal_index], "all outgoing first-return tails are supplied")
    target = routes["target"][tail_index]
    lengths = routes["distance"][tail_index]+U64(1)
    assert np.array_equal(target, graph["states"][graph["next"][old_index]])
    assert np.array_equal(lengths, graph["length"][old_index])
    transport = compose_maps(routes["packed"][tail_index], routes["local"][terminal_index])
    shift = U64(2*old_depth+1)
    sheet = cover[:, 0] >> shift
    assert np.all(sheet < 4)
    next_sheet = (transport >> (U64(2)*sheet)) & U64(3)
    next_states = target | (next_sheet << shift)
    assert np.array_equal(cover[:, 3], next_states) and np.array_equal(cover[:, 4], lengths)
    following = memberships(cover[:, 0], next_states, "complete lifted return closure")
    entry_indices = verify_cover_representatives(cover, following, entries, budget)
    final = read_word(cover[:, 0], words["suffix"], depth, budget)
    steps, codes, repeats, guards = decode_guards(final, depth, state["config"]["initial_tape"], budget)
    assert np.all(steps >= old_depth), "A retained lift fails an earlier guard"
    assert np.array_equal(steps, cover[:, 6]) and np.array_equal(codes, cover[:, 5]) and np.array_equal(repeats, cover[:, 7])
    alive = steps == depth
    assert int(alive.sum()) == int(layer["survivors"])
    reduced = compress_permutation(cover[:, 0], following, lengths, alive, budget)
    new_entry_target = np.full(first_count, -1, dtype=np.int64)
    new_entry_distance = np.full(first_count, U64(SENTINEL), dtype=U64)
    for a, index in enumerate(entry_indices):
        if index < 0 or reduced["route_target"][index] < 0:
            continue
        distance = int(entries[a, 4])+int(reduced["route_distance"][index])
        assert distance < SENTINEL
        new_entry_target[a], new_entry_distance[a] = reduced["route_target"][index], distance
    result = dict(state)
    result.update(depth=depth, first=first, seeds=seeds, graph=reduced,
                  entry_target=new_entry_target, entry_distance=new_entry_distance)
    summary = {"depth": depth, "first_phases": first_count, "routes_verified": len(routes["states"]),
               "four_sheet_local_maps_verified": 4*len(routes["states"]),
               "cover_vertices": len(cover), "survivors": int(alive.sum()),
               "dead_first_phases_after_filter": int((new_entry_target < 0).sum()),
               "guard_counts": guards, "max_further_successes": int(steps.max()),
               "max_total_repeats": int(repeats.max()),
               "data_sha256": {key: digest(path) for key, path in paths.items()}}
    for name, index in (("N_witness", int(np.argmax(steps))), ("D_witness", int(np.argmax(repeats)))):
        summary[name] = {"a": int(cover[index, 1]), "b": int(cover[index, 2]),
                         "tape": state["config"]["initial_tape"]+further_tape(codes[index], steps[index]),
                         "further_successes": int(steps[index]), "D": int(repeats[index]),
                         "survives_certified_depth": bool(alive[index])}
    return result, summary


def verify_lift(primary_path, verbose=False, seconds=60, require_mortality=True):
    budget = Budget(seconds)
    primary_path = Path(primary_path).resolve()
    cert = json.loads(primary_path.read_text())
    assert cert["schema"] == "rule30.two-block-guarded-lift.v1"
    for name, expected in cert.get("sources", {}).items():
        source = Path(name)
        if not source.is_absolute():
            source = HERE/source
        assert digest(source) == expected, ("stale lift source", name)
    if require_mortality:
        assert cert["uniform_family_mortality_proved"], "Capped or surviving lift is not a mortality certificate"
    base_path = (primary_path.parent / cert["base_manifest"]).resolve()
    if "base_manifest_sha256" in cert:
        assert digest(base_path) == cert["base_manifest_sha256"], "Stale base manifest"
    base = verify_base(base_path, budget)
    config = cert["config"]
    assert int(config["base_depth"]) == base["depth"]
    for key in ("prefix", "body1", "seam", "body2", "suffix", "initial_tape"):
        assert config[key] == base["config"][key], ("Family differs from base", key)
    assert base["first_preperiod"] == 0, "The compressed producer assumes a pure first cycle"
    assert ((base["words"]["prefix"][-1] >> 1) == (base["words"]["body1"][-1] >> 1))
    assert base["words"]["seam"] and ((base["words"]["seam"][-1] >> 1) == (base["words"]["body2"][-1] >> 1))
    graph = compress_permutation(base["joint"][:, 0], base["next_indices"],
                                np.ones(len(base["joint"]), dtype=U64),
                                base["steps"] == base["depth"], budget)
    assert np.array_equal(graph["states"], base["survivor_states"])
    seed_indices = memberships(base["joint"][:, 0], base["seeds"], "base first-phase entries")
    state = {"depth": base["depth"], "config": config, "words": base["words"],
             "first": base["first"], "seeds": base["seeds"], "graph": graph,
             "entry_target": graph["route_target"][seed_indices],
             "entry_distance": graph["route_distance"][seed_indices]}
    assert int(cert["base"]["first_count"]) == len(base["first"])
    assert int(cert["base"]["joint_count"]) == len(base["joint"])
    assert int(cert["base"]["survivors"]) == len(graph["states"])
    summaries = []
    observed_n, observed_d = int(base["steps"].max()), int(base["repeats"].max())
    for layer in cert["layers"]:
        budget.check()
        assert len(state["graph"]["states"]), "A layer follows an already empty survivor set"
        state, summary = verify_layer(layer, primary_path.parent, state, budget)
        observed_n = max(observed_n, summary["max_further_successes"])
        observed_d = max(observed_d, summary["max_total_repeats"])
        assert observed_n == int(layer["observed_max_further_successes"])
        assert observed_d == int(layer["observed_max_total_repeats"])
        summaries.append(summary)
        if verbose:
            print(json.dumps({key: summary[key] for key in ("depth", "first_phases", "routes_verified", "cover_vertices", "survivors")}), flush=True)
    assert state["depth"] == int(cert["last_completed_depth"])
    mortality = not len(state["graph"]["states"])
    assert bool(cert["uniform_family_mortality_proved"]) == mortality
    assert (cert["stop_reason"] == "closed_empty_guarded_cover") == mortality
    if require_mortality:
        assert mortality, "The verified layer prefix still has surviving columns"
    assert int(cert["observed_max_original_successes"]) == observed_n+len(config["initial_tape"])
    assert int(cert["observed_max_original_repeats"]) == observed_d
    sources = [Path(__file__).resolve(), HERE/"verify_two_block_family.py", HERE/"panel/cert33.py",
               HERE/"two_block_guarded_lift.cpp", HERE/"two_block_column_orbit.cpp", primary_path, base_path]
    output = {"schema": "rule30.guarded-two-block-lift-independent.v1",
              "all_saved_layers_verified": True,
              "uniform_family_mortality_verified": mortality,
              "continuation_complete": mortality,
              "last_completed_depth": state["depth"],
              "remaining_surviving_columns": len(state["graph"]["states"]),
              "producer_stop_reason": cert["stop_reason"],
              "family": {key: config[key] for key in ("prefix", "body1", "seam", "body2", "suffix", "initial_tape")},
              "parameter_domain": "All independent integers a,b>=0 at every verified temporal depth",
              "base": {"depth": base["depth"], "first_phases": len(base["first"]),
                       "joint_columns": len(base["joint"]), "survivors": len(base["survivor_states"]),
                       "all_guards_and_births_verified": True,
                       "data_sha256": {key: digest(path) for key, path in base["data_paths"].items()}},
              "layers": summaries,
              "observed_max_original_successes": observed_n+len(config["initial_tape"]),
              "observed_max_original_repeats": observed_d,
              "source_sha256": {str(path): digest(path) for path in sources},
              "seconds": time.monotonic()-budget.started,
              "scope": "Exact full-family survivor sets through the last verified depth. A capped continuation gives no mortality conclusion or global N/D bound. Initial-history ancestry is supplied by the capacity-language theorem; joint columns are not ancestor counts."}
    budget.check()
    return output


def run_negative_controls(primary_path, seconds=30):
    """Reject a capped theorem and copied corruptions, without new orbit runs."""
    primary_path = Path(primary_path).resolve()
    cert = json.loads(primary_path.read_text())
    assert not cert["uniform_family_mortality_proved"] and cert["layers"]
    results = []
    try:
        verify_lift(primary_path)
    except AssertionError as error:
        assert "Capped or surviving" in str(error)
        results.append({"control": "actual capped continuation offered as mortality certificate",
                        "rejected": True, "reason": str(error)})
    else:
        raise AssertionError("Capped mortality certificate was accepted")
    budget = Budget(seconds)
    base = verify_base(primary_path.parent/cert["base_manifest"], budget)
    graph = compress_permutation(base["joint"][:, 0], base["next_indices"],
                                np.ones(len(base["joint"]), dtype=U64),
                                base["steps"] == base["depth"], budget)
    indices = memberships(base["joint"][:, 0], base["seeds"], "negative-control base entries")
    state = {"depth": base["depth"], "config": cert["config"], "words": base["words"],
             "first": base["first"], "seeds": base["seeds"], "graph": graph,
             "entry_target": graph["route_target"][indices],
             "entry_distance": graph["route_distance"][indices]}
    changes = [("routes", 3, "corrupted composed transport map"),
               ("routes", 2, "corrupted route remaining distance"),
               ("cover", 3, "corrupted lifted return endpoint"),
               ("entries", 4, "corrupted first-phase entry distance"),
               ("cover", None, "omitted reachable cover vertex"),
               ("entries", None, "omitted first-phase seed")]
    with tempfile.TemporaryDirectory(prefix="rule30-lift-negative-controls-") as temporary:
        for role, column, label in changes:
            budget.check()
            layer = json.loads(json.dumps(cert["layers"][0]))
            # Disable copied-file digests deliberately: these controls exercise
            # the mathematical coverage/transport checks, not hash detection.
            layer.pop("data_sha256", None)
            for record in layer["files"].values():
                record["path"] = str((primary_path.parent/record["path"]).resolve())
            record = layer["files"][role]
            data = np.fromfile(record["path"], dtype="<u8").reshape(-1, len(record["columns"]))
            if column is None:
                data = data[1:]
                record["records"] -= 1
                layer["cover_count" if role == "cover" else "entry_count"] -= 1
            else:
                row = int(np.flatnonzero(data[:, 2] > 0)[0]) if role == "routes" else 0
                if role == "entries":
                    row = int(np.flatnonzero(data[:, 3] != U64(SENTINEL))[0])
                data[row, column] ^= U64(1)
            target = Path(temporary)/(role+str(column)+".bin")
            data.tofile(target)
            record["path"] = str(target)
            try:
                verify_layer(layer, primary_path.parent, state, budget)
            except AssertionError as error:
                results.append({"control": label, "rejected": True,
                                "copied_hashes_removed_to_exercise_mathematical_checks": True,
                                "reason": str(error)})
            else:
                raise AssertionError(label+" was accepted")
    return {"all_negative_controls_rejected": True, "controls": results,
            "source_sha256": {str(Path(__file__).resolve()): digest(__file__),
                              str(primary_path): digest(primary_path)},
            "seconds": time.monotonic()-budget.started}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("primary", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--negative-controls-output", type=Path)
    parser.add_argument("--allow-incomplete", action="store_true",
                        help="Verify saved completed layers while leaving mortality false if survivors remain")
    args = parser.parse_args()
    result = verify_lift(args.primary, verbose=True, seconds=args.seconds,
                         require_mortality=not args.allow_incomplete)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2)+"\n")
    if args.negative_controls_output:
        controls = run_negative_controls(args.primary)
        args.negative_controls_output.write_text(json.dumps(controls, indent=2)+"\n")
    print(json.dumps({key: result[key] for key in ("all_saved_layers_verified", "uniform_family_mortality_verified", "last_completed_depth", "remaining_surviving_columns", "seconds")}), flush=True)


if __name__ == "__main__":
    main()
