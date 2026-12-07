"""Preflight for the UNPROVED average-forced-bit repeat hypothesis.

Tests a new statistic, without extending the original-frontier census.
A reverse spatial automaton certifies the statistic at all original lengths
for tape depths through nine. BDDs inspect the seven already counted cohorts.
An explicit staircase independently kills the stronger worst-path proposal.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import product
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import graph, origin, signature
from history_locality_certificate import check_originals, oracle


def reverse_graph(n):
    states = np.arange(2*4**n, dtype=np.int64)
    tau, q = states & 1, states & ~1
    edges = np.empty((len(states), 4), dtype=np.int64)
    for symbol in range(4):
        a, b = symbol >> 1, symbol & 1
        target = q ^ (a*(1+2*tau))
        previous, new_a, new_b = 0, a, b
        before = np.zeros(len(states), dtype=np.int64)
        for j in range(n):
            pair = (target >> (2*j+1)) & 3
            u, v = pair >> 1, pair & 1
            old_a = u ^ (v | new_a)
            old_b = v ^ (previous | new_b)
            before |= (2*old_a+old_b) << (2*j+1)
            previous, new_a, new_b = old_a, u, v
        edges[:, symbol] = before | (1-b)
    candidate = q ^ 1 ^ (2*tau)
    terminal = (candidate == origin(n, 0)) | (candidate == origin(n, 1))
    assert int(terminal.sum()) == 4
    return edges, terminal


def costs(alive):
    low_forced = (alive[:, 0] | alive[:, 2]) ^ (alive[:, 1] | alive[:, 3])
    high0 = alive[:, 0] ^ alive[:, 2]
    high1 = alive[:, 1] ^ alive[:, 3]
    return np.column_stack([low_forced.astype(np.uint64)+high0,
                            low_forced.astype(np.uint64)+high1,
                            low_forced.astype(np.uint64)+high0,
                            low_forced.astype(np.uint64)+high1])


def advance_counts(edges, count, total):
    # Bounds are checked before every unsigned multiplication and addition.
    assert 4*int(count.max()) < 2**64
    assert 4*int(total.max()) + 8*int(count.max()) < 2**64
    child = count[edges]
    charge = costs(child > 0)
    return child.sum(axis=1), (total[edges]+child*charge).sum(axis=1)


def all_length_certificates():
    rows = []
    for n in range(1, 10):
        edges, terminal = reverse_graph(n)
        count = terminal.astype(np.uint64)
        total = count.copy()  # At the origin the remaining b_0 is forced.
        tapes = ["".join(map(str, t)) for t in product(range(2), repeat=n)]
        targets = np.array([signature(tuple(map(int, t))) for t in tapes])
        repeats = np.array([sum(a == b for a, b in zip(t, t[1:])) for t in tapes], dtype=np.uint64)
        checks = 0
        for r in range(1, 41):
            assert 2*int(total.max()) < 2**64
            assert max(n-1, 1)*int(count.max()) < 2**64
            assert np.all(2*total[targets] >= repeats*count[targets]), (n, r)
            checks += len(tapes)
            if np.all(count > 0) and np.all(2*total >= (n-1)*count):
                # Every following bit pair has all branches available. New
                # charges vanish; both arrays obey the SAME positive linear map.
                assert not np.any(costs((count > 0)[edges]))
                rows.append({"tape_length": n, "reverse_states": len(edges),
                             "tail_cutoff_original_length": r,
                             "finite_tape_length_checks": checks,
                             "minimum_tail_surplus": int((2*total-(n-1)*count).min()),
                             "all_original_lengths_certified": True})
                break
            count, total = advance_counts(edges, count, total)
        else:
            raise RuntimeError("No tail certificate within fixed work cap")
    assert [x["tail_cutoff_original_length"] for x in rows] == [3, 6, 8, 11, 13, 16, 19, 22, 25]
    return rows


def bits(word):
    out = [word[0] & 1]
    for x in word[1:]:
        out.extend((x >> 1, x & 1))
    return tuple(reversed(out))


def word_from_bits(values):
    values = tuple(reversed(values))
    return (2+values[0],) + tuple(2*values[i]+values[i+1] for i in range(1, len(values), 2))


def explicit_trie(rows, level=0):
    if level == len(rows[0]):
        assert len(rows) == 1
        return 1, 0, 0
    low = [x for x in rows if not x[level]]
    high = [x for x in rows if x[level]]
    if not low or not high:
        n, s, f = explicit_trie(low or high, level+1)
        return n, s+n, f+1
    a, b = explicit_trie(low, level+1), explicit_trie(high, level+1)
    return a[0]+b[0], a[1]+b[1], min(a[2], b[2])


def bdd_preflight(direct):
    old_path = HERE / "guarded-history-bdd.json"
    old = json.loads(old_path.read_text())
    assert old["complete"]
    for name, digest in old["source_sha256"].items():
        p = HERE / ("panel/cert33.py" if name == "cert33.py" else name)
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, name
    rows, controls = [], []
    with tempfile.TemporaryDirectory(prefix="rule30-mean-forcing-") as directory:
        binary = Path(directory) / "probe"
        subprocess.run(["c++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic",
                        str(HERE / "average_forced_history_probe.cpp"), "-o", str(binary)],
                       check=True, capture_output=True, text=True, timeout=20)

        def run(mode, r, cut, tape):
            process = subprocess.run([str(binary), mode, str(r), str(cut), tape],
                                     check=True, capture_output=True, text=True, timeout=18)
            result = [json.loads(line) for line in process.stdout.splitlines()]
            assert result[-1]["complete"]
            return result[:-1]

        original_sets = json.loads((HERE / "aperiodic-mortality-audit.json").read_text())[
            "census"]["three_repeat_plateau_original_starts"]
        for tape, words in original_sets.items():
            originals = [tuple(map(int, word)) for word in words]
            n, s, f = explicit_trie([bits(word) for word in originals])
            tested = run("count", 6, 3, tape)[-1]
            assert (int(tested["count"]), int(tested["forced_sum"]), tested["forced_minimum"]) == (n, s, f)
            controls.append({"tape": tape, "count": n, "forced_sum": s, "minimum": f})
        for tree in old["trees"]:
            expected = {(x["kind"], x["tape"]): x["count"] for x in tree["records"]}
            tested = run("tree", tree["r"], tree["cut"], tree["requested_prefix"])
            assert len(tested) == len(expected)
            for row in tested:
                assert row["count"] == expected[row["kind"], row["tape"]]
                assert row["half_rate_passes"]
                rows.append({"r": tree["r"], **row})
    # Independently derive the new weighted statistic at every nine-symbol
    # cohort root, using the reverse graph rather than Boolean predicates.
    roots = {(x["r"], x["tape"]): x for x in rows if len(x["tape"]) == 9}
    edges, terminal = reverse_graph(9)
    count = terminal.astype(np.uint64)
    total = count.copy()
    for r in range(1, max(x[0] for x in roots)+1):
        for (length, tape), row in roots.items():
            if length == r:
                q = signature(tuple(map(int, tape)))
                assert (int(count[q]), int(total[q])) == (int(row["count"]), int(row["forced_sum"]))
        if r < max(x[0] for x in roots):
            count, total = advance_counts(edges, count, total)
    weighted = [x for x in rows if x["D"]]
    worst = min(weighted, key=lambda x: Fraction(int(x["forced_sum"]), int(x["count"])*x["D"]))
    return {"previous_count_artifact_sha256": hashlib.sha256(old_path.read_bytes()).hexdigest(),
            "complete_existing_cohorts": len(old["trees"]), "records": rows,
            "explicit_original_trie_controls": controls,
            "independent_reverse_graph_root_checks": len(roots),
            "smallest_mean_per_repeat": str(Fraction(int(worst["forced_sum"]), int(worst["count"])*worst["D"])),
            "minimizing_record": worst}


def worst_path_obstruction(direct):
    n, r, tape = 8, 31, "00000000"
    edges, terminal = reverse_graph(n)
    alive = [terminal]
    minimum = [np.where(terminal, 1, 1000).astype(np.int16)]
    count, total = terminal.astype(np.uint64), terminal.astype(np.uint64)
    for _ in range(r-1):
        children = alive[-1][edges]
        charge = costs(children).astype(np.int16)
        minimum.append(np.min(np.where(children, minimum[-1][edges]+charge, 1000), axis=1))
        alive.append(children.any(axis=1))
        count, total = advance_counts(edges, count, total)
    start = signature(tuple(map(int, tape)))
    assert minimum[-1][start] == 3

    def decode(given=(), optimize=False):
        state, values, branching = start, [], []
        for k in reversed(range(1, r)):
            permitted = [a for a in range(4) if alive[k-1][edges[state, a]]]
            lows = sorted({symbol & 1 for symbol in permitted})
            high_options = {b: [a for a in range(2) if 2*a+b in permitted] for b in lows}
            if optimize:
                best = min(permitted, key=lambda x:
                    int(minimum[k-1][edges[state, x]]) + int(len(high_options[x & 1]) == 1))
                b = best & 1
            else:
                b = given[len(values)] if len(values) < len(given) else lows[0]
            assert b in lows
            branching.append(len(lows) == 2)
            values.append(b)
            highs = high_options[b]
            if optimize:
                a = min(highs, key=lambda a: int(minimum[k-1][edges[state, 2*a+b]]))
            else:
                a = given[len(values)] if len(values) < len(given) else highs[0]
            assert a in highs
            branching.append(len(highs) == 2)
            values.append(a)
            state = int(edges[state, 2*a+b])
        q = (state & ~1) ^ 1 ^ (2*(state & 1))
        choices = [beta for beta in range(2) if q == origin(n, beta)]
        assert len(choices) == 1
        values.append(choices[0])
        branching.append(False)
        if given:
            assert tuple(values[:len(given)]) == tuple(given)
        return tuple(values), branching

    base, branching = decode(optimize=True)
    assert len(base)-sum(branching) == 3
    original = word_from_bits(base)
    witnesses = []
    for j, branches in enumerate(branching):
        if branches:
            alternative, _ = decode(base[:j]+(1-base[j],))
            assert alternative[:j] == base[:j] and alternative[j] != base[j]
            witnesses.append({"reading_index": j, "original": "".join(map(str, word_from_bits(alternative)))})
    assert len(witnesses) == 58
    records = [(original, tape)] + [(tuple(map(int, x["original"])), tape) for x in witnesses]
    assert len({word for word, _ in records}) == 59
    replay = check_originals(records, direct)
    # Independent FORWARD graph count: this does not compute forcing statistics.
    forward, incoming = graph(n)
    counts = np.zeros(len(forward), dtype=np.uint64)
    counts[origin(n, 0)] = counts[origin(n, 1)] = 1
    for _ in range(r-1):
        assert 4*int(counts.max()) < 2**64
        counts = counts[incoming].sum(axis=1)
    assert int(counts[start])+int(counts[start+1]) == int(count[start])
    assert 2*int(total[start]) >= 7*int(count[start])
    return {"r": r, "tape": tape, "D": 7, "minimum_forced_bits": 3,
            "original": "".join(map(str, original)), "alternative_originals": witnesses,
            "count": int(count[start]), "forced_sum": int(total[start]),
            "mean_forced_bits": str(Fraction(int(total[start]), int(count[start]))),
            "independent_replay": replay, "average_hypothesis_refuted": False}


def main():
    started = time.monotonic()
    direct = oracle()
    finite = all_length_certificates()
    bdd = bdd_preflight(direct)
    obstruction = worst_path_obstruction(direct)
    sources = [Path(__file__).resolve(), HERE / "average_forced_history_probe.cpp",
               HERE / "guarded_history_bdd.cpp", HERE / "cumulative_history_transfer.py",
               HERE / "history_locality_certificate.py", HERE / "panel/cert33.py"]
    result = {"schema": "rule30.average-forced-history-hypothesis.v1", "complete": True,
              "hypothesis": "2 * sum_{w in C_r(alpha)} forced(w; r, alpha) >= D(alpha) * |C_r(alpha)|",
              "scope": {"uniform_hypothesis_proved": False, "uniform_hypothesis_refuted": False,
                        "mortality_proved": False, "period_two_excluded": False,
                        "seed_reachability_claimed": False},
              "all_length_bounded_tape_certificates": finite,
              "existing_cohort_preflight": bdd,
              "worst_path_version_refuted": obstruction,
              "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sources}}
    (HERE / "average-forced-history-probe.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"complete": True, "all_original_lengths_through_tape_depth": 9,
                      "known_cohort_records": len(bdd["records"]),
                      "independent_reverse_root_checks": bdd["independent_reverse_graph_root_checks"],
                      "minimum_version_obstruction": {k: obstruction[k] for k in ("r", "tape", "D", "minimum_forced_bits")},
                      "uniform_average_hypothesis_still_open": True,
                      "seconds": round(time.monotonic()-started, 3)}, indent=2))


if __name__ == "__main__":
    main()
