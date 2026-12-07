#!/usr/bin/env python3
"""Exact coordinate lifts of the sole depth-sixteen surviving progression."""
from __future__ import annotations

import argparse
import copy
import json
import subprocess
import tempfile
from itertools import product
from pathlib import Path

from periodic_source_inverse_orbit import (
    ROOT, assert_records, compile_engine, inverse_word, literal_inverse, run_length,
)
from dyadic_periodicity_analyzer import terminal_cone
from periodic_source_certificate import pack


DEPTH_LIMIT = 24
PERIOD_LIMIT = 1 << 20


def native_lift(executable, task, width, period, offsets, scalar=False):
    line = " ".join(map(str, (width, task["tail"], period, task["prefix"],
                             task["block"], len(offsets), *offsets))) + "\n"
    result = subprocess.run([str(executable), "--lift-scalar" if scalar else "--lift"],
                            input=line, text=True, capture_output=True, check=True)
    return json.loads(result.stdout)


def children(record, task):
    c = task["tail"]
    permutation = record["return_map"]
    assert sorted(permutation) == list(range(4))
    orbit = [c]
    while permutation[orbit[-1]] != c:
        following = permutation[orbit[-1]]
        assert following not in orbit
        orbit.append(following)
    answer = []
    for section in record["sections"]:
        prefix = tuple(map(int, section["endpoint_prefix"]))
        assert len(prefix) == record["width"]
        assert run_length(prefix, task["last"]) == len(prefix)
        assert sorted(section["map"]) == list(range(4))
        for j, y in enumerate(orbit):
            symbol = section["map"][y]
            if symbol in (1, 2) and (prefix[-1], symbol) != (1, 1):
                answer.append(section["k"] + j * record["period"])
    return record["period"] * len(orbit), sorted(answer)


def python_section(task, width, period, offsets):
    """Small-width control: advance four full extended states independently."""
    c = task["tail"]
    block = tuple(map(int, task["block"]))
    prefix = tuple(map(int, task["prefix"]))
    states = [(c,) * width + (y,) for y in range(4)]
    sections = []
    initial = (c,) * width
    for k in range(period):
        if k in offsets:
            decoded = [terminal_cone(inverse_word(s, prefix)) for s in states]
            assert all(q[:-1] == decoded[0][:-1] for q in decoded)
            sections.append({"k": k, "lower_state": pack(states[0][:-1]),
                             "endpoint_prefix": "".join(map(str, decoded[0][:-1])),
                             "map": [q[-1] for q in decoded]})
        states = [inverse_word(s, block) for s in states]
        if k + 1 < period:
            assert states[0][:-1] != initial
    assert all(s[:-1] == initial for s in states)
    return {"width": width, "period": period, "initial_state": pack(initial),
            "sections": sections, "final_state": pack(initial),
            "return_map": [s[-1] for s in states]}


def controls(executable, task):
    block = tuple(map(int, task["block"]))
    cases = 0
    for width in range(1, 7):
        initial = (task["tail"],) * width
        state = inverse_word(initial, block)
        period = 1
        while state != initial:
            state = inverse_word(state, block)
            period += 1
            assert period <= 4**width
        offsets = sorted({0, period // 2, period - 1})
        expected = python_section(task, width, period, offsets)
        assert native_lift(executable, task, width, period, offsets) == expected
        assert native_lift(executable, task, width, period, offsets, scalar=True) == expected
        cases += len(offsets) * 4
    return {"small_widths": 6, "section_input_cases": cases}


def starting_data():
    prior = json.loads((ROOT / "periodic_source_inverse_orbit.json").read_text())
    survivors = [(prior["tasks"][r["id"]], r) for r in prior["depth16"]
                 if r["max_run"] == 16]
    assert len(survivors) == 1
    task, record = survivors[0]
    assert task["word"] == "221" and task["tail"] == 3
    offsets = []
    for witness in record["full_residues"]:
        delta = witness["n"] - task["base"]
        assert delta % task["stride"] == 0
        offsets.append(delta // task["stride"])
    assert offsets == [1267] and record["period"] == 65536
    return task, record["period"], offsets


def run(executable, task, period, offsets, scalar=False, expected=None):
    levels = []
    width = 16
    while offsets and width < DEPTH_LIMIT and period <= PERIOD_LIMIT:
        record = native_lift(executable, task, width, period, offsets, scalar=scalar)
        assert [s["k"] for s in record["sections"]] == offsets
        next_period, next_offsets = children(record, task)
        record["next_period"] = next_period
        record["next_offsets"] = next_offsets
        if expected is not None:
            assert_records(record, expected[len(levels)])
        levels.append(record)
        print(f"{'scalar' if scalar else 'packed'} depth={width+1} "
              f"period={period}->{next_period} survivors={len(offsets)}->{len(next_offsets)} "
              f"offsets={next_offsets}", flush=True)
        width += 1
        period, offsets = next_period, next_offsets
    if expected is not None:
        assert len(levels) == len(expected)
    return {"levels": levels, "extinct": not offsets, "final_depth": width,
            "remaining_period": period, "remaining_offsets": offsets}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify", type=Path)
    args = parser.parse_args()
    task, period, offsets = starting_data()
    with tempfile.TemporaryDirectory(prefix="rule30-residue-lift-") as directory:
        executable = compile_engine(directory)
        gates = controls(executable, task)
        print("PASS independent four-state section controls", gates, flush=True)
        if args.verify:
            document = json.loads(args.verify.read_text())
            assert document["task"] == task and document["controls"] == gates
            result = run(executable, task, period, offsets, scalar=True,
                         expected=document["result"]["levels"])
            assert result == document["result"]
            # Feed altered certificate data through the same comparison used in replay.
            for mutation in ("map", "children"):
                broken = copy.deepcopy(result["levels"][0])
                if mutation == "map":
                    broken["return_map"][0] ^= 1
                else:
                    broken["next_offsets"] = broken["next_offsets"] + [-1]
                try:
                    assert_records(result["levels"][0], broken)
                except ValueError:
                    pass
                else:
                    raise AssertionError("corrupt section certificate accepted")
            print("PASS section replay; altered fiber/children rejected", flush=True)
            return
        result = run(executable, task, period, offsets)
        document = {"task": task, "controls": gates, "result": result}
        if args.output:
            args.output.write_text(json.dumps(document, indent=2) + "\n")
        print(json.dumps({k:v for k,v in result.items() if k != "levels"}), flush=True)


if __name__ == "__main__":
    main()
