#!/usr/bin/env python3
"""Produce/replay inverse-orbit certificates on periodic source prefixes.

The driver decomposition is in Python; the exact orbit engine uses packed
lookup inverses, with a separate scalar four-candidate search for replay.
The fixed target depth is sixteen, registered before the experiment.
"""

from __future__ import annotations

import argparse
import copy
import json
import subprocess
import tempfile
from pathlib import Path

from periodic_source_certificate import (
    append_initial, direct_source, driver_initial, driver_step,
    scalar_step, source_path, source_words,
)
from psi_kernel import CONE
from dyadic_periodicity_analyzer import terminal_cone


ROOT = Path(__file__).resolve().parent
LIMIT = 200_000
DEPTH = 16


def inverse_letter(state, letter):
    answer = []
    for value in state:
        choices = [s for s in range(4) if CONE[letter][s] == value]
        assert len(choices) == 1
        letter = choices[0]
        answer.append(letter)
    return tuple(answer)


def inverse_word(state, word):
    for letter in reversed(word):
        state = inverse_letter(state, letter)
    return state


def literal_inverse(word, n, c, width):
    path = source_path(word, n)
    return terminal_cone(inverse_word((c,) * width, path))


def run_length(endpoint, last):
    for i, value in enumerate(endpoint):
        if value not in (1, 2) or (last == value == 1):
            return i
        last = value
    return len(endpoint)


def decomposition(word, phase):
    """Return a,b and letters with periodic continuation after path length a."""
    p = len(word)
    first, second = driver_initial(word)
    letters = [word[phase]]
    seen = {}
    while True:
        length = len(letters)
        key = (first, second, length % (2 * p))
        if key in seen:
            a, b = seen[key], length
            assert (b - a) % (2 * p) == 0
            return a, b, tuple(letters)
        seen[key] = length
        assert length < LIMIT
        letters.append(first[(phase - (length - 1)) % p])
        first, second = driver_step(first, second)


def make_tasks():
    tasks = []
    for word in source_words():
        for phase in range(len(word)):
            a, b, letters = decomposition(word, phase)
            period = b - a

            def letter(i):
                return letters[i if i < b else a + (i - a) % period]

            threshold = (a + 1) // 2
            for n in range(1, threshold + period // 2):
                if (n - 1) % len(word) != phase:
                    continue
                prefix = tuple(letter(i) for i in range(2 * n))
                block = (() if n < threshold else
                         tuple(letter(i) for i in range(2 * n, 2 * n + period)))
                assert prefix == source_path(word, n)
                if block:
                    assert prefix + block * 2 == source_path(word, n + period)
                for c in (2, 3):
                    tasks.append({
                        "id": len(tasks), "word": "".join(map(str, word)),
                        "phase": phase, "tail": c, "last": word[phase],
                        "base": n, "stride": period // 2 if block else 0,
                        "prefix": "".join(map(str, prefix)),
                        "block": "".join(map(str, block)),
                        "driver_start": a, "driver_stop": b,
                    })
    return tasks


def compile_engine(directory):
    executable = Path(directory) / "inverse-orbit"
    subprocess.run(["clang++", "-O3", "-std=c++17",
                    str(ROOT / "periodic_source_inverse_orbit.cpp"), "-o", str(executable)],
                   check=True, capture_output=True, text=True)
    return executable


def execute(executable, tasks, width, *, scalar=False, expected=None):
    lines = []
    for task in tasks:
        limit = LIMIT if expected is None else expected[task["id"]]["steps"]
        lines.append(" ".join(map(str, (
            task["id"], width, task["tail"], task["last"], task["base"],
            task["stride"], limit, task["prefix"], task["block"] or "-",
        ))))
    if not lines:
        return []
    # A regular file avoids a stdin/stdout pipe deadlock on the complete task list.
    with tempfile.TemporaryFile(mode="w+") as task_input:
        task_input.write("\n".join(lines) + "\n")
        task_input.seek(0)
        process = subprocess.Popen([str(executable)] + (["--scalar"] if scalar else []),
                                   stdin=task_input, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True)
        results = []
        for line in process.stdout:
            result = json.loads(line)
            results.append(result)
            if len(results) % 50 == 0 or width == DEPTH:
                print(f"{'scalar' if scalar else 'packed'} depth={width} "
                      f"{len(results)}/{len(tasks)} id={result['id']} "
                      f"period={result['period']} max={result['max_run']} "
                      f"closed={result['closed']}", flush=True)
        stderr = process.stderr.read()
        assert process.wait() == 0, stderr
    assert [r["id"] for r in results] == [t["id"] for t in tasks]
    return results


def controls(executable):
    from binary_wedge_high_elimination import wedge
    from itertools import product

    comparisons = 0
    for word in source_words():
        for n in range(1, 9):
            source, _ = direct_source(word, n)
            for c in (2, 3):
                for width in (1, 3, 8, 16):
                    q = literal_inverse(word, n, c, width)
                    assert wedge(source + q, n) == (c,) * width
                    assert inverse_word((c,) * width, source_path(word, n)) == append_initial(q)
                    comparisons += 1
    for width in range(1, 5):
        for state in product(range(4), repeat=width):
            for letter in range(4):
                assert scalar_step(inverse_letter(state, letter), letter) == state
    # Exercise both native implementations against Python on direct paths.
    tasks = []
    for word in source_words():
        for n in (1, 5, 17):
            for c in (2, 3):
                tasks.append({"id": len(tasks), "word": "".join(map(str, word)),
                              "tail": c, "last": word[(n - 1) % len(word)],
                              "base": n, "stride": 0,
                              "prefix": "".join(map(str, source_path(word, n))), "block": ""})
    native = execute(executable, tasks, 16)
    scalar = execute(executable, tasks, 16, scalar=True)
    assert native == scalar
    for task, result in zip(tasks, native):
        q = literal_inverse(tuple(map(int, task["word"])), task["base"], task["tail"], 16)
        run = run_length(q, task["last"])
        assert result["max_run"] == run
        assert result["max_prefix"] == "".join(map(str, q[:run]))
    return {"original_wedges": comparisons, "native_python_cases": len(tasks)}


def small_rw():
    from binary_wedge_high_elimination import force_high_one, wedge

    count = 0
    witnesses = []
    for word in source_words():
        for n in range(1, DEPTH - 2):
            source = tuple(word[i % len(word)] for i in range(n))
            for r in range(3):
                suffix, _ = force_high_one(source, n + r + 2)
                full = source + suffix
                good = run_length(suffix, source[-1]) == len(suffix)
                terminal = full[-3:-1] == (1, 2)
                cut = wedge(full, n)
                for c in (2, 3):
                    count += 1
                    if good and terminal and cut == (c,) * len(cut):
                        witnesses.append({"word": list(word), "n": n, "r": r, "tail": c})
    return {"checks": count, "witnesses": witnesses}


def summarize(tasks, first, deeper):
    selected = {r["id"]: r for r in first}
    selected.update({r["id"]: r for r in deeper})
    summary = {}
    for task in tasks:
        key = f"{task['word']}:{task['tail']}"
        result = selected[task["id"]]
        row = summary.setdefault(key, {"closed": True, "max_run": 0, "full_witnesses": []})
        row["closed"] &= result["closed"]
        row["max_run"] = max(row["max_run"], result["max_run"])
        if result["max_run"] == DEPTH:
            row["full_witnesses"].append({"task": task["id"], "n": result["first_full_n"],
                                          "append": result["full_prefix"]})
    return summary


def check_eight_reference(tasks, records):
    previous = json.loads((ROOT / "periodic_source_certificate.json").read_text())
    maxima = {}
    for task, record in zip(tasks, records):
        assert record["closed"]
        key = task["word"], task["phase"], str(task["tail"])
        maxima[key] = max(maxima.get(key, 0), record["max_run"])
    witnesses = 0
    for phase in previous["phases"]:
        for c in (2, 3):
            key = phase["word"], phase["phase"], str(c)
            assert maxima[key] == phase["max_prefix_within_eight"][str(c)]
        for c, witness in phase["eight_cell_witnesses"].items():
            suffix = literal_inverse(tuple(map(int, phase["word"])), witness["n"], int(c), 8)
            assert "".join(map(str, suffix)) == witness["append"]
            witnesses += 1
    return {"phase_tail_bounds": len(maxima), "failure_witnesses": witnesses}


def assert_records(actual, expected):
    if actual != expected:
        raise ValueError("recomputed orbit record differs from certificate")


def right_filter_consequence(tasks, first, deeper):
    """Post hoc uniform corollary: every remaining 16-cell word violates R5."""
    from right_trace_forbidden import ZERO, all_zero_indicator, independent_five_zero_check, symbolic_rho

    assert all_zero_indicator(symbolic_rho(5)) == ZERO
    assert independent_five_zero_check() == (512, None)
    checked90, witness90 = independent_five_zero_check(rule30=False)
    assert checked90 == 512 and witness90 is not None
    selected = {r["id"]: r for r in first}
    selected.update({r["id"]: r for r in deeper})
    obstructions = []
    for task in tasks:
        result = selected[task["id"]]
        assert result["closed"]
        if result["max_run"] < 16:
            assert not (result["width"] == 8 and result["max_run"] == 8)
            continue
        assert result["width"] == 16 and result["full_residues"]
        for witness in result["full_residues"]:
            word = witness["append"]
            offsets = [i for i in range(len(word) - 4) if word[i:i+5] == "22222"]
            assert offsets, "a 16-cell survivor passes the five-zero filter"
            obstructions.append({"word": task["word"], "tail": task["tail"],
                                 "n": witness["n"], "modulus": task["stride"] * result["period"],
                                 "append": word, "forbidden_offsets": offsets})
    return {"bound_with_no_five_twos": 15, "obstructions": obstructions,
            "rule30_light_cones": 512, "rule90_counterexample": witness90}


def replay(executable, document):
    assert document["depth"] == DEPTH
    assert document["tasks"] == make_tasks()
    assert document["controls"] == controls(executable)
    tasks = document["tasks"]
    by_id = {r["id"]: r for r in document["depth8"]}
    first = execute(executable, tasks, 8, scalar=True, expected=by_id)
    assert_records(first, document["depth8"])
    assert document["previous_depth8"] == check_eight_reference(tasks, first)
    ids = {r["id"] for r in first if r["max_run"] == 8 and r["closed"]}
    deeper_tasks = [t for t in tasks if t["id"] in ids]
    by_id = {r["id"]: r for r in document["depth16"]}
    deeper = execute(executable, deeper_tasks, 16, scalar=True, expected=by_id)
    assert_records(deeper, document["depth16"])
    assert summarize(tasks, first, deeper) == document["summary"]
    assert small_rw() == document["small_rw"]
    assert right_filter_consequence(tasks, first, deeper) == document["right_filter_corollary"]
    # A deliberately shortened nontrivial return must not certify closure.
    r = next(r for r in first if r["period"] > 1)
    broken = copy.deepcopy(r)
    broken["steps"] -= 1
    wrong = execute(executable, [tasks[r["id"]]], 8, scalar=True, expected={r["id"]: broken})[0]
    assert not wrong["closed"] and wrong["final_state"] != wrong["initial_state"]
    broken_bound = copy.deepcopy(r)
    broken_bound["max_run"] += 1
    try:
        assert_records([r], [broken_bound])
    except ValueError:
        pass
    else:
        raise AssertionError("altered bound was accepted")
    print("PASS scalar orbit replay, previous depth-eight results, finite RW remainder, "
          "and altered return/bound rejection", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="rule30-inverse-orbit-") as directory:
        executable = compile_engine(directory)
        if args.verify:
            replay(executable, json.loads(args.verify.read_text()))
            return
        gates = controls(executable)
        print("PASS identity controls", json.dumps(gates), flush=True)
        tasks = make_tasks()
        first = execute(executable, tasks, 8)
        previous_depth8 = check_eight_reference(tasks, first)
        ids = {r["id"] for r in first if r["max_run"] == 8 and r["closed"]}
        deeper_tasks = [t for t in tasks if t["id"] in ids]
        print(f"depth-eight filter: {len(deeper_tasks)}/{len(tasks)} classes survive", flush=True)
        deeper = execute(executable, deeper_tasks, 16)
        document = {"depth": DEPTH, "controls": gates, "tasks": tasks,
                    "depth8": first, "depth16": deeper,
                    "previous_depth8": previous_depth8,
                    "summary": summarize(tasks, first, deeper), "small_rw": small_rw(),
                    "right_filter_corollary": right_filter_consequence(tasks, first, deeper)}
        if args.output:
            args.output.write_text(json.dumps(document, indent=2) + "\n")
        print(json.dumps(document["summary"], indent=2), flush=True)


if __name__ == "__main__":
    main()
