"""An exact two-update rewrite and a complete 162-original history class.

The uniform lower bound |C_r(alpha)| >= 2^D is NOT proved or refuted.
Default verification uses the frozen oracle on one specified history and
24 local rewrite cases. --replay-symbolic also reproduces saved bounded
history-tree observations; it does not expand their scope.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from functools import cache
import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from aperiodic_mortality_audit import load_oracle, oracle_step, repeats, step
from blindmind_p1_audit import first_image_formula

TAPE, R = "000101111100", 10
SEARCH = HERE / "lower-multiplicity-search.json"
OUT = HERE / "lower-multiplicity-certificate.json"


def text(word):
    return "".join(map(str, word))


def bulk(word, memory=(0, 0, 0)):
    u, v, previous = memory
    output = []
    for x in word:
        a, b = x >> 1, x & 1
        v ^= previous | b
        u ^= v | a
        output.append(2*u+v)
        previous = a
    return tuple(output), (u, v, previous)


def local_rewrite():
    first_memory = (1, 0, 0)
    prefix = tuple(map(int, "301111"))
    middle, m1 = bulk(prefix)
    second, m2 = bulk(middle)
    assert (m1, m2) == (first_memory, (0, 1, 1))
    rows = []
    for a, u, v in product((0, 1), repeat=3):
        second_memory = (u, v, 1)
        for block in ((1, 2*a), (2, 2*a), (2, 2*a+1)):
            y, out1 = bulk(block, first_memory)
            z, out2 = bulk(y, second_memory)
            assert y == ((1 if block[0] == 1 else 0), 3)
            assert z == (2*(u ^ v ^ 1) + (v ^ 1), 2*(u ^ v) + v)
            assert out1 == (1, 1, a) and out2 == (u ^ v, v, 1)
            rows.append({"a": a, "input_block": text(block), "first_output": text(y),
                         "second_output": text(z), "first_exit_memory": out1,
                         "second_initial_memory": second_memory, "second_exit_memory": out2})
    return {"required_first_memory": first_memory, "second_running_bits_unrestricted": True,
            "legal_prefix_example": text(prefix), "first_bulk_prefix": text(middle),
            "second_bulk_prefix": text(second), "complete_local_table": rows}


def full_original_class(oracle):
    """One lane per ALL original r=10 word; every chronological guard retained."""
    variables = 2*R-1
    lanes = 1 << variables
    one = (1 << lanes) - 1
    planes = []
    for j in range(variables):
        block = 1 << j
        value, width = ((1 << block)-1) << block, 2*block
        while width < lanes:
            value |= value << width
            width *= 2
        planes.append(value)
    aa = [one] + [planes[2*i-1] for i in range(1, R)]
    bb = [planes[0]] + [planes[2*i] for i in range(1, R)]
    care, prefix, counts = one, "", {"": lanes}
    for scalar in TAPE:
        aa, bb, alive, actual = oracle(aa, bb, one)
        care &= alive & (actual if scalar == "1" else one ^ actual)
        prefix += scalar
        counts[prefix] = care.bit_count()
    _, _, alive, _ = oracle(aa, bb, one)
    assert not (care & alive), "The displayed complete tape should end at death"
    assignments, words = [], []
    while care:
        least = care & -care
        assignment = least.bit_length()-1
        care ^= least
        assignments.append(assignment)
        words.append((2+(assignment & 1),) + tuple(
            2*((assignment >> (2*i-1)) & 1) + ((assignment >> (2*i)) & 1)
            for i in range(1, R)))
    assert len(words) == 162
    return assignments, words, counts


def product_family():
    pairs = ((0, 1), (1, 0), (1, 1))
    triples = ((0, 1, 0), (1, 0, 0), (1, 0, 1))
    words = []
    for z, p, q, t, u in product((0, 1), pairs, pairs, triples, pairs):
        aa = (1, 0, p[0], 0, q[0], 0, t[0], u[0], 0, 1)
        bb = (1, z, 1, p[1], 1, q[1], t[1], t[2], u[1], 0)
        words.append(tuple(2*a+b for a, b in zip(aa, bb)))
    assert len(set(words)) == len(words) == 2*3**4
    return set(words)


def inverse_fiber(image):
    """Complete one-step ORIGINAL fiber, generated from its fixed output."""
    prefixes = [()]
    u0 = v0 = 0
    for i, y in enumerate(image[:-1]):
        u, v = y >> 1, y & 1
        following = []
        for prefix in prefixes:
            previous = prefix[-1] >> 1 if prefix else 0
            for x in range(2 if i == 0 else 0, 4):
                a, b = x >> 1, x & 1
                if v == v0 ^ (previous | b) and u == u0 ^ (v | a):
                    following.append(prefix + (x,))
        prefixes, u0, v0 = following, u, v
    assert u0 == v0 and image[-1] == 3-v0
    return set(prefixes)


def maximum_coordinate_cube(assignments):
    @cache
    def visit(values, j):
        if not values:
            return -1000
        if j == 2*R-1:
            return 0
        bit = 1 << j
        low = frozenset(v for v in values if not v & bit)
        high = frozenset(v ^ bit for v in values if v & bit)
        return max(visit(low, j+1), visit(high, j+1), 1+visit(low & high, j+1))
    return visit(frozenset(assignments), 0)


def saved_search_controls(replay):
    saved = json.loads(SEARCH.read_text())
    for name, expected in saved["source_sha256"].items():
        assert hashlib.sha256((HERE.parents[1] / name).read_bytes()).hexdigest() == expected
    trees = []
    for key in ("old_range_symbolic", "targeted_subtrees", "even_symbolic", "odd_symbolic"):
        group = saved["experiments"][key]
        for tree in group["trees"]:
            assert tree["summary"]["complete"]
            counts = {row["tape"]: int(row["count"]) for row in tree["records"]
                      if row["kind"] == "node"}
            prefix = tree["summary"]["requested_prefix"]
            assert counts[prefix] == int(tree["summary"]["base_count"])
            assert all(count >= 1 << repeats(tape) for tape, count in counts.items())
            deaths = {t: c-counts.get(t+"0", 0)-counts.get(t+"1", 0) for t, c in counts.items()}
            assert min(deaths.values()) >= 0 and sum(deaths.values()) == counts[prefix]
            trees.append((tree, counts))
    if replay:
        with tempfile.TemporaryDirectory(prefix="rule30-lower-replay-") as temporary:
            binary = Path(temporary) / "counter"
            subprocess.run(["c++", "-std=c++17", "-O2", str(HERE / "guarded_history_bdd.cpp"),
                            "-o", str(binary)], check=True, capture_output=True, timeout=30)
            for tree, expected in trees:
                s = tree["summary"]
                p = subprocess.run([str(binary), "tree", str(s["r"]), str(s["cut"]),
                                    s["requested_prefix"], "6"], capture_output=True,
                                   text=True, check=True, timeout=9)
                rows = [json.loads(line) for line in p.stdout.splitlines()]
                assert rows[-1]["complete"]
                actual = {row["tape"]: int(row["count"]) for row in rows[:-1]
                          if row["kind"] == "node"}
                assert actual == expected
    return {"saved_completed_symbolic_trees": len(trees), "replayed": replay,
            "status": "finite observations; no uniform proof"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay-symbolic", action="store_true")
    args = parser.parse_args()
    oracle = load_oracle()
    local = local_rewrite()
    assignments, words, counts = full_original_class(oracle)
    assert set(words) == product_family()
    groups, second_endpoints = defaultdict(set), set()
    checked = 0
    for original in words:
        word = original
        for j, scalar in enumerate(TAPE):
            result = oracle_step(word, oracle)
            assert result == step(word) and result is not None and result[1] == int(scalar)
            checked += 1
            word = result[0]
            if j == 0:
                groups[word].add(original)
            if j == 1:
                second_endpoints.add(word)
        assert oracle_step(word, oracle) is None
        checked += 1
    expected_groups = {"32103213203": 54, "32103203203": 108}
    assert {text(w): len(v) for w, v in groups.items()} == expected_groups
    assert second_endpoints == {tuple(map(int, "303121030303"))}
    for image, originals in groups.items():
        assert inverse_fiber(image) == originals
        assert first_image_formula(image, 0) == len(originals)
    maximum_highs = max(sum(x >> 1 for x in word[:-1]) for word in words)
    cube = maximum_coordinate_cube(assignments)
    assert maximum_highs == cube == 5
    assert max(expected_groups.values()) < 1 << repeats(TAPE) <= len(words)
    search_controls = saved_search_controls(args.replay_symbolic)
    sources = (Path(__file__), HERE / "panel/cert33.py", HERE / "aperiodic_mortality_audit.py",
               HERE / "blindmind_p1_audit.py", SEARCH)
    result = {"schema": "rule30.lower-multiplicity-certificate.v1", "complete": True,
              "uniform_lower_bound_proved": False, "uniform_lower_bound_refuted": False,
              "period_two_excluded": False, "two_update_rewrite": local,
              "r": R, "tape": TAPE, "D": repeats(TAPE), "G": len(words),
              "full_original_universe_lanes": 1 << (2*R-1), "original_prefix_counts": counts,
              "all_originals": sorted(map(text, words)),
              "scalar_oracle_attempts_on_ancestors": checked,
              "first_image_fibers": expected_groups, "common_second_image": "303121030303",
              "maximum_nonterminal_original_highs": maximum_highs,
              "maximum_original_coordinate_cube_dimension": cube,
              "independent_binary_choices_in_largest_cube": 5,
              "product_family_size": "2 * 3^4 = 162", "saved_search_controls": search_controls,
              "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sources}}
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"output": str(OUT), "G": len(words), "D": repeats(TAPE),
                      "local_rewrite_cases": len(local["complete_local_table"]),
                      "largest_coordinate_cube_dimension": cube,
                      "uniform_lower_bound_proved": False}))


if __name__ == "__main__":
    main()
