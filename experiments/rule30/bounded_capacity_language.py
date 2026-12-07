"""Exact small two-step capacity language, with one completed family certificate.

Counts original length-r ancestors retaining both guards. The capped automaton
is finite for every chosen cap; its closed K=8 graph is classified at all lengths.
One spatial family dies uniformly; another is left explicitly unresolved.
"""
from __future__ import annotations

from collections import deque
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from aperiodic_mortality_audit import load_oracle, oracle_step, repeats, step
from canonical_ancestry_certificate import column
from constant_high_history_certificate import column_step
from cumulative_history_transfer import origin, signature

OUT = HERE / "bounded-capacity-language.json"
MEMORIES = tuple(product((0, 1), repeat=3))  # original p; first u,v
INDEX = {q: i for i, q in enumerate(MEMORIES)}
K, PERIOD_CAP, DEPTH_CAP, WALL_SECONDS = 8, 262144, 20, 30
PREFIXES = tuple(tuple(map(int, w)) for w in
                 ("20001", "20020", "20021", "21001", "21020", "21021"))


def capped_edge(state, y, cap=K):
    U, V, weights = state
    UU, VV = y >> 1, y & 1
    following = [0] * 8
    for j, (p, u, v) in enumerate(MEMORIES):
        if not weights[j]:
            continue
        for a, b in product((0, 1), repeat=2):
            vv = v ^ (p | b)
            uu = u ^ (vv | a)
            if V ^ (u | vv) != VV or U ^ (VV | uu) != UU:
                continue
            i = INDEX[a, uu, vv]
            following[i] = min(cap + 1, following[i] + weights[j])
    return (UU, VV, tuple(following)) if any(following) else None


def root(beta):
    weights = [0] * 8
    weights[INDEX[1, 1, beta]] = 1
    return 1, beta, tuple(weights)


def terminal(state, cap=K):
    if state is None:
        return ()
    U, V, weights = state
    if U != V:
        return ()
    answer = []
    for s0 in (0, 1):
        count = sum(weights[INDEX[p, s0, s0]] for p in (0, 1))
        if 0 < count <= cap:
            answer.append((s0, 1-U, count))
    return tuple(answer)


def capacity_graph():
    states = [root(0), root(1)]
    ids = {s: i for i, s in enumerate(states)}
    edges = []
    for state in states:
        for y in range(4):
            following = capped_edge(state, y)
            if following is not None:
                if following not in ids:
                    ids[following] = len(states)
                    states.append(following)
                edges.append((ids[state], ids[following], y))
    assert len(states) == 47 and len(edges) == 99
    return states, edges


# Exact second BULK output languages, with (first scalar, second scalar, count).
# An empty period means a singleton, not an arbitrary suffix.
PATTERNS = (
    ("3", "", (1, 0, 1)),
    ("213", "13", (0, 0, 6)),
    ("303", "", (0, 0, 2)),
    ("30313", "13", (0, 0, 6)),
    ("21213", "13", (0, 0, 6)),
    ("21210", "", (0, 1, 6)),
)


def pattern_edge(states, y):
    answer = []
    for i, position in states:
        prefix, period, _ = PATTERNS[i]
        if position < len(prefix):
            if int(prefix[position]) == y:
                answer.append((i, position + 1))
        elif period:
            j = position - len(prefix)
            if int(period[j]) == y:
                answer.append((i, len(prefix) + (j + 1) % len(period)))
    return tuple(answer)


def pattern_terminal(states):
    return tuple(sorted({PATTERNS[i][2] for i, position in states
                         if position == len(PATTERNS[i][0])}))


def classify():
    initial = tuple((i, 0) for i in range(len(PATTERNS)))
    start = ("start", initial)
    states, ids, edges = [start], {start: 0}, []
    for state, expected in states:
        actual_terminal = () if state == "start" else terminal(state)
        assert actual_terminal == pattern_terminal(expected)
        for y in range(4):
            following = (root(y-2) if y >= 2 else None) if state == "start" else (
                None if state is None else capped_edge(state, y))
            target = following, pattern_edge(expected, y)
            if target not in ids:
                ids[target] = len(states)
                states.append(target)
            edges.append((ids[state, expected], ids[target], y))
    return {"closed_product_states": len(states), "closed_product_edges": len(edges),
            "patterns": PATTERNS, "all_lengths": True}


def family_loop():
    q0 = (0, 0, 0, 1, 1)
    for word in PREFIXES:
        q, emitted = (0, 0, 0, 0, 0), []
        for x in word:
            q, y = column(q, x)
            emitted.append(y)
        assert q == q0 and emitted == [2, 1, 2, 1, 3]
    q, first = column(q0, 0)
    q, second = column(q, 0)
    assert q == q0 and (first, second) == (1, 3)
    # The complete capped language says the guarded count is six. The six
    # explicit paths therefore exhaust every fiber, at every repetition count.
    return {"original_prefixes": ["".join(map(str, w)) for w in PREFIXES],
            "original_suffix": "00 repeated k times", "first_two_scalars": "00",
            "second_image": "21213 (13)^k 03", "exact_fiber_size": 6}


def spatial_family(prefix, depth_cap, period_cap, deadline):
    """Close actual full columns after blocks13; preserve every temporal guard."""
    prefix = tuple(map(int, prefix))
    old_period, accepted, rows = 1, {0: ""}, []
    incomplete = None
    orbits = []
    for n in range(1, depth_cap + 1):
        q = origin(n, prefix[0] & 1)
        for x in prefix[1:]:
            q = column_step(q, n, x)
        initial, orbit = q, []
        while True:
            assert time.monotonic() < deadline, "Incomplete: wall cap"
            orbit.append(q)
            q = column_step(column_step(q, n, 1), n, 3)
            if q == initial:
                break
            if len(orbit) == period_cap:
                incomplete = {"at_further_update": n, "unclosed_period_cap": period_cap}
                break
        if incomplete:
            break
        assert len(orbit) % old_period == 0 and len(set(orbit)) == len(orbit)
        following, signatures = {}, {}
        for residue, alpha in accepted.items():
            if alpha not in signatures:
                signatures[alpha] = {signature(tuple(map(int, alpha+s))): alpha+s
                                     for s in "01"}
            for k in range(residue, len(orbit), old_period):
                q = column_step(column_step(orbit[k], n, 0), n, 3)
                # The last original symbol is3, so its free original high bit
                # is one. The signature intentionally omits that bit.
                if q & ~1 in signatures[alpha]:
                    following[k] = signatures[alpha][q & ~1]
        rows.append({"further_updates": n, "spatial_period_in_13_blocks": len(orbit),
                     "accepted_residues": following,
                     "max_total_D_after_initial_00": max(
                         (repeats("00" + a) for a in following.values()), default=None),
                     "orbit_sha256": hashlib.sha256(json.dumps(orbit).encode()).hexdigest()})
        orbits.append(orbit)
        old_period, accepted = len(orbit), following
        if not accepted:
            break
    return {"second_image_prefix": "".join(map(str, prefix)), "body": "13", "suffix": "03",
            "rows": rows, "uniform_mortality_proved": bool(rows and not accepted),
            "incomplete": incomplete}, orbits


def independent_closed_family(orbits, oracle):
    period = max(map(len, orbits))
    original = tuple(map(int, "303")) + (1, 3) * (2 * period)
    aa, bb = [x >> 1 for x in original], [x & 1 for x in original]
    for n, orbit in enumerate(orbits, 1):
        aa, bb, _, _ = oracle(aa, bb, 1)
        aa.pop()
        bb.pop()  # Remove the unconditional oracle birth: this checks bulk only.
        for k in range(2 * period + 1):
            i = len((3, 0, 3)) + 2*k - 1
            assert 2*aa[i] + bb[i] == orbit[k % len(orbit)] >> (2*n-1)
    return {"bulk_rows_checked": len(orbits), "whole_spatial_periods": 2,
            "maximum_period_in_13_blocks": period}


def witness(oracle):
    k = 30500
    words = [p + (0,)*(2*k) for p in PREFIXES]
    endpoints = []
    for word in words:
        for s in (0, 0):
            actual = oracle_step(word, oracle)
            assert actual == step(word) and actual[1] == s
            word = actual[0]
        endpoints.append(word)
    assert len(set(endpoints)) == 1
    assert endpoints[0] == tuple(map(int, "21213")) + (1, 3)*k + (0, 3)
    word, tape = words[0], ""
    for attempt in range(32):
        actual = oracle_step(word, oracle)
        assert actual == step(word)
        if actual is None:
            break
        word, scalar = actual
        tape += str(scalar)
    assert actual is None and tape == "001000001101001100000"
    assert len(tape) == 21 and repeats(tape) == 12
    return {"original": "20001 0^61000", "original_length": 61005,
            "k": k, "complete_two_step_fiber": 6,
            "all_six_originals_first_two_updates_checked": True,
            "full_successful_tape": tape, "N": len(tape), "D": repeats(tape),
            "next_guard_fails": True, "independent_oracle": True}


def main():
    started = time.monotonic()
    deadline = started + WALL_SECONDS
    states, edges = capacity_graph()
    classification = classify()
    loop = family_loop()
    oracle = load_oracle()
    closed, orbits = spatial_family("303", 16, 2048, deadline)
    assert closed["uniform_mortality_proved"] and len(closed["rows"]) == 16
    assert max(r["max_total_D_after_initial_00"] or 0 for r in closed["rows"]) == 9
    independent = independent_closed_family(orbits, oracle)
    open_family, _ = spatial_family("21213", DEPTH_CAP, PERIOD_CAP, deadline)
    assert not open_family["uniform_mortality_proved"]
    assert open_family["incomplete"] == {"at_further_update": 20, "unclosed_period_cap": 262144}
    exact_witness = witness(oracle)
    assert time.monotonic() < deadline
    sources = [Path(__file__), HERE / "panel/cert33.py", HERE / "aperiodic_mortality_audit.py",
               HERE / "canonical_ancestry_certificate.py", HERE / "constant_high_history_certificate.py",
               HERE / "cumulative_history_transfer.py"]
    result = {
        "scope": {"complete_capacity_8_language_proved": True,
                  "arbitrary_capacity_structure_proved": False,
                  "uniform_capacity_8_mortality_proved": False,
                  "unrestricted_counting_bound_proved": False, "period_two_excluded": False},
        "capacity_cap": K, "count_states": states, "count_edges": edges,
        "classification": classification, "six_ancestor_loop": loop,
        "closed_303_family": closed, "closed_family_oracle": independent,
        "unresolved_21213_family": open_family, "counterexample": exact_witness,
        "limits": {"seconds": WALL_SECONDS, "spatial_period": PERIOD_CAP, "depth": DEPTH_CAP},
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources}, "elapsed_seconds": time.monotonic() - started}
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"classification_states": len(states),
                      "closed_family_max_original_N": 17,
                      "witness_D": 12, "witness_capacity": 6,
                      "unresolved_family_cap_recorded": True,
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
