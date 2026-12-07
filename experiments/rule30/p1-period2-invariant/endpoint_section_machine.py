#!/usr/bin/env python3
"""Exact endpoint sections, a minimal seven-state machine, and source rewrites.

The proof-bearing checks are finite local squares and complete automaton
bisimulations. Short endpoint controls are separate. No RW census is run.
"""
from __future__ import annotations

import argparse
from collections import deque
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
from core_craig_morph import endpoint_morph as F
from dyadic_periodicity_analyzer import BOUNDARY as B, cone_local as phi, inverse_cone_diagonal as I

PERMS = ((0, 1, 2, 3), (1, 0, 2, 3), (2, 3, 1, 0), (2, 3, 0, 1))
ROOT = ((2, 3, 1, 0), (0, 1, 3, 2), (1, 0, 2, 3), (3, 2, 0, 1))
PHASE = ((0, 0, 0, 0), (0, 0, 1, 1), (0, 0, 0, 0), (2, 1, 3, 0))
RAW_IDS = {"A": 0, "B": 4, "C": 8, "D": 9, "E": 12, "F": 13, "G": 14}
OUTPUT = {"A": (2, 3, 1, 0), "B": (0, 1, 3, 2), "C": (1, 0, 2, 3),
          "D": (0, 1, 2, 3), "E": (3, 2, 0, 1), "F": (2, 3, 0, 1),
          "G": (0, 1, 2, 3)}
SECTION = {"A": "CEBA", "B": "ABFD", "C": "BACE", "D": "ABCE",
           "E": "GDCB", "F": "DGCB", "G": "CBDG"}


def raw_step(state, symbol):
    a, m = divmod(state, 4)
    z = PERMS[m][symbol]
    output = ROOT[a][z]
    return output, 4*output+PHASE[a][z]


def local_certificate():
    checks = 0
    for x in range(4):
        assert raw_step(3, x) == raw_step(8, x)
        assert raw_step(0, x) == raw_step(11, x)
        checks += 2
    for q, e0 in product(range(4), repeat=2):
        a = phi(q, B[e0])
        r = ROOT[q][e0]
        h = PERMS[PHASE[q][e0]]
        assert B[r] == phi(B[q], a)
        checks += 1
        for y in range(4):
            # Cut-root permutation conjugate to endpoint-root permutation h.
            assert phi(r, B[h[B[y]]]) == phi(a, y)
            checks += 1
    for name, state in RAW_IDS.items():
        assert tuple(raw_step(state, x)[0] for x in range(4)) == OUTPUT[name]
        canonical = {3: 8, 11: 0}
        assert tuple(canonical.get(raw_step(state, x)[1], raw_step(state, x)[1]) for x in range(4)) == tuple(
            RAW_IDS[n] for n in SECTION[name])
        checks += 8
    return checks


def minimize():
    classes = [0]*16
    rounds = 0
    while True:
        keys = [tuple((out, classes[following]) for out, following in
                      (raw_step(state, x) for x in range(4))) for state in range(16)]
        known = {}
        following = [known.setdefault(key, len(known)) for key in keys]
        rounds += 1
        if following == classes:
            break
        classes = following
    assert len(set(classes)) == 14
    reached = {0, 4, 8, 12}
    while True:
        more = reached | {raw_step(s, x)[1] for s in reached for x in range(4)}
        if more == reached:
            break
        reached = more
    assert reached == set(RAW_IDS.values()) | {3}
    witnesses = []
    for first, second in product(OUTPUT, repeat=2):
        if first >= second:
            continue
        todo = deque([(first, second, ())])
        seen = set()
        while todo:
            a, b, prefix = todo.popleft()
            if (a, b) in seen:
                continue
            seen.add((a, b))
            found = False
            for x in range(4):
                if OUTPUT[a][x] != OUTPUT[b][x]:
                    witnesses.append({"first": first, "second": second,
                                      "distinguishing_word": prefix+(x,)})
                    found = True
                    break
                todo.append((SECTION[a][x], SECTION[b][x], prefix+(x,)))
            if found:
                break
        else:
            raise AssertionError((first, second, "unexpected equivalent states"))
    assert len(witnesses) == 21
    return {"formal_state_classes": classes, "formal_minimal_states": 14,
            "refinement_rounds": rounds, "reachable_raw_states": sorted(reached),
            "reachable_prefix_representatives": RAW_IDS,
            "reachable_minimal_states": 7, "distinguishing_witnesses": witnesses}


def J(endpoint):
    result = []
    while endpoint:
        result.append(endpoint[0])
        endpoint = F(endpoint)
    return tuple(result)


def action(state, word):
    output = []
    for symbol in word:
        output.append(OUTPUT[state][symbol])
        state = SECTION[state][symbol]
    return tuple(output), state


def word_step(word, symbol):
    """Composition written leftmost after rightmost."""
    following = []
    for state in reversed(word):
        following.append(SECTION[state][symbol])
        symbol = OUTPUT[state][symbol]
    return symbol, "".join(reversed(following))


def bisimilar(first, second, cap=20000):
    todo, seen = deque([(first, second, ())]), set()
    while todo:
        left, right, prefix = todo.popleft()
        if (left, right) in seen:
            continue
        assert len(seen) < cap, "Exact bisimulation cap; do not infer equality"
        seen.add((left, right))
        for x in range(4):
            a, left_next = word_step(left, x)
            b, right_next = word_step(right, x)
            if a != b:
                return {"equal": False, "states_checked": len(seen),
                        "distinguishing_word": prefix+(x,)}
            todo.append((left_next, right_next, prefix+(x,)))
    return {"equal": True, "states_checked": len(seen), "all_word_bisimulation": True}


def block_section(endpoint):
    """Return J(w) and M_w in J(w e)=J(w) M_w(J(e))."""
    prefix, section = (), ""
    for q in reversed(endpoint):
        start = "ABCE"[q]
        output, following = action(start, prefix)
        prefix = (q,)+output
        section = following+section
    return prefix, section


def finite_controls():
    checks = 0
    for size in range(1, 4):
        for suffix in product(range(4), repeat=size):
            for q in range(4):
                output, _ = action("ABCE"[q], J(suffix))
                assert J((q,)+suffix) == (q,)+output
                checks += 1
    return checks


def rewrites():
    records = []
    for left, right in (((1, 2, 2), (2, 2, 2)), ((2, 1, 2, 2), (2, 2, 2, 2))):
        lp, ls = block_section(left)
        rp, rs = block_section(right)
        certificate = bisimilar(ls, rs)
        assert certificate["equal"]
        assert lp[3:] == rp[3:]
        # Independent finite local proof: all later cut cells agree by the
        # endpoint prefix grammar / dependency floor. Check an arbitrary next
        # cut cell, with phi(3,s)=phi(1,s) providing universal coalescence.
        for symbol in range(4):
            cuts = [I(left)+(symbol,), I(right)+(symbol,)]
            for _ in range(3):
                cuts = [tuple(phi(a, b) for a, b in zip(cut, cut[1:])) for cut in cuts]
            assert cuts[0] == cuts[1]
        records.append({"left": left, "right": right, "peel_steps": 3,
                        "left_J_prefix": lp, "right_J_prefix": rp,
                        "left_section": ls, "right_section": rs,
                        "certificate": certificate})
    # The first tempting further internal extension fails even with all guards
    # on the suffix and its junction preserved.
    left, right = (2, 2, 1, 2, 2), (2,)*5
    _, ls = block_section(left)
    _, rs = block_section(right)
    certificate = bisimilar(ls, rs)
    assert not certificate["equal"]
    suffix = (1, 2, 1, 2, 1, 2, 1)
    outputs = []
    for word in (left+suffix, right+suffix):
        assert word[-3:-1] == (1, 2)
        assert all(not (a == b == 1) for a, b in zip(word[4:], word[5:]))
        for _ in range(5):
            word = F(word)
        outputs.append(word)
    assert outputs[0] != outputs[1]
    return {"safe_prefix_rules": records,
            "failed_extension": {"left": left, "right": right,
                                 "left_section": ls, "right_section": rs,
                                 "certificate": certificate, "common_suffix": suffix,
                                 "F5_outputs": outputs, "hard_core_junction_and_12a_preserved": True}}


def indexed_run():
    initial = (1, 3, 0)
    point, seen, records = initial, set(), []
    while point not in seen:
        seen.add(point)
        following, section = action("C", point)
        records.append({"input": point, "output": following, "section": section})
        point = following
    assert point == initial and len(records) == 16
    return_section = "".join(record["section"] for record in reversed(records))
    assert return_section == "CCCAGBAEBEEBDABC"
    permutation = tuple(word_step(return_section, x)[0] for x in range(4))
    assert permutation == (1, 0, 3, 2)
    assert block_section((1, 2))[1] == "FC"
    gaps = []
    for k in range(1, 5):
        prefix, section = block_section((1,)+(2,)*k)
        expected = "FC" if k == 1 else "C"*(k+1)
        assert section == expected
        gaps.append({"gap": k, "J_prefix": prefix, "section": section})
    # Exact neutral section: rules requiring strict descent on EVERY section
    # cannot apply to this nonidentity word, regardless of the lookahead depth.
    assert word_step("CCC", 2) == (2, "CCC")
    assert word_step("CCC", 0)[0] == 1
    return {"C_orbit_of_130": records, "period": 16,
            "return_section": return_section, "return_root_permutation": permutation,
            "gap_block_sections": gaps,
            "neutral_nonidentity_section": {"word": "CCC", "input": 2,
                                            "output": 2, "section": "CCC"},
            "scope": "An indexed residual, not an erasure rule or a finite quotient of the whole word; finiteness of the generated group is not decided."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    started = time.monotonic()
    result = {"schema": "rule30.endpoint-section-machine.v1",
              "local_square_and_transition_equalities": local_certificate(),
              "minimality": minimize(),
              "machine": {name: {"root_permutation": OUTPUT[name], "sections": SECTION[name]}
                          for name in OUTPUT},
              "finite_endpoint_prefix_controls": finite_controls(),
              "rewrites": rewrites(), "indexed_run": indexed_run(),
              "separator_proved": False}
    result["elapsed_seconds"] = round(time.monotonic()-started, 6)
    result["source_sha256"] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (Path(__file__), Path(__file__).with_name("core_craig_morph.py"),
                     Path(__file__).with_name("dyadic_periodicity_analyzer.py"),
                     Path(__file__).with_name("RESULTS-ENDPOINT-SECTION-MACHINE.md"))}
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(args.output), "minimal_reachable_states": 7,
                      "safe_prefix_rewrites": 2, "separator_proved": False,
                      "elapsed_seconds": result["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
