#!/usr/bin/env python3
"""Finite return certificates for RW on prefixes of periodic sources.

The source length is unbounded. A certificate closes a product of the exact
periodic inverse-cone driver and all admissible eight-append states. The
checker uses scalar four-state transitions, independently of the producer's
packed transition table. See PREREGISTRATION-PERIODIC-SOURCE-CERTIFICATE.md.
"""

from __future__ import annotations

import argparse
import json
from itertools import product
from pathlib import Path

from psi_kernel import BOUNDARY, CONE, Endpoint


DEPTH = 8
NECKLACES = ("2", "12", "122", "1222")
STEP_LIMIT = 200_000


def pack(values):
    return sum(value << (2 * i) for i, value in enumerate(values))


def unpack(value, width):
    return tuple((value >> (2 * i)) & 3 for i in range(width))


def scalar_step(state, letter):
    return (CONE[letter][state[0]],) + tuple(
        CONE[left][right] for left, right in zip(state, state[1:])
    )


def transition_tables(width):
    """Bit-parallel implementation; validated against scalar_step."""
    mask = sum(1 << (2 * i) for i in range(width))
    tables = []
    for letter in range(4):
        table = []
        for state in range(4**width):
            high, low = (state >> 1) & mask, state & mask
            left_high = ((high << 2) | (letter >> 1)) & mask
            left_low = ((low << 2) | (letter & 1)) & mask
            activity = left_high | left_low
            following = ((high ^ activity) << 1) | (
                low ^ (high & (mask ^ left_low)) ^ activity
            )
            assert unpack(following, width) == scalar_step(unpack(state, width), letter)
            table.append(following)
        tables.append(table)
    return tables


def append_initial(symbols):
    """New columns' values at the old source's endpoint depth."""
    previous = []
    answer = []
    for j, symbol in enumerate(symbols):
        row = [0] * (j + 1)
        row[j] = BOUNDARY[symbol]
        for offset in range(j - 1, -1, -1):
            left = symbols[j - 1] if offset == j - 1 else previous[offset + 1]
            row[offset] = CONE[left][row[offset + 1]]
        answer.append(row[0])
        previous = row
    return tuple(answer)


def admissible_patterns(last, width=DEPTH):
    return tuple(
        word for word in product((1, 2), repeat=width)
        if all((a, b) != (1, 1) for a, b in zip((last,) + word, word))
    )


def driver_initial(word):
    first = tuple(BOUNDARY[e] for e in word)
    second = tuple(CONE[e][BOUNDARY[word[(i + 1) % len(word)]]]
                   for i, e in enumerate(word))
    return first, second


def driver_step(first, second):
    following = tuple(CONE[first[(i + 1) % len(first)]][second[(i + 1) % len(first)]]
                      for i in range(len(first)))
    return second, following


def source_path(word, length):
    """Full read path: reversed old column, then old dependency diagonal."""
    phase = (length - 1) % len(word)
    values = [word[phase]]
    first, second = driver_initial(word)
    for t in range(2 * length - 1):
        values.append(first[(phase - t) % len(word)])
        first, second = driver_step(first, second)
    return tuple(values)


def direct_source(word, length):
    source = tuple(word[i % len(word)] for i in range(length))
    endpoint = Endpoint()
    for e in source:
        endpoint.append(e)
    return source, endpoint


def direct_cuts(endpoint, symbols, depth):
    endpoint = endpoint.clone()
    cells = []
    for e in symbols:
        endpoint.append(e)
        cells.append(endpoint.diagonal[depth])
    return tuple(cells)


def validate_identities():
    from binary_wedge_high_elimination import wedge

    paths = appends = original = 0
    for period in range(1, 5):
        for word in product((1, 2), repeat=period):
            for length in range(1, 41):
                source, endpoint = direct_source(word, length)
                path = source_path(word, length)
                assert path == tuple(endpoint.column[:0:-1] + endpoint.diagonal)
                paths += 1
                if length > 8:
                    continue
                for symbols in product((1, 2), repeat=3):
                    state = append_initial(symbols)
                    for letter in path:
                        state = scalar_step(state, letter)
                    assert state == direct_cuts(endpoint, symbols, length)
                    appends += 1
                    if length <= 4:
                        assert state == wedge(source + symbols, length)
                        original += 1

    # Exercise the exact certificate width, including all bottom-triangle rows.
    depth_eight_appends = depth_eight_original = 0
    for word in source_words():
        for length in range(1, 9):
            source, endpoint = direct_source(word, length)
            path = source_path(word, length)
            for symbols in admissible_patterns(source[-1]):
                state = append_initial(symbols)
                for letter in path:
                    state = scalar_step(state, letter)
                assert state == direct_cuts(endpoint, symbols, length)
                depth_eight_appends += 1
                if length <= 4:
                    assert state == wedge(source + symbols, length)
                    depth_eight_original += 1

    # The old six-cell conjecture fails at k=144: retain this adversarial control.
    _, endpoint = direct_source((1, 2), 288)
    symbols, cells = [], []
    for _ in range(7):
        choices = [(s, endpoint.peek(s)[1][288]) for s in (1, 2)]
        choices = [(s, cell) for s, cell in choices if cell >> 1]
        assert len(choices) == 1
        s, cell = choices[0]
        endpoint.append(s)
        symbols.append(s)
        cells.append(cell)
    assert cells == [3] * 6 + [2]
    state = append_initial(tuple(symbols))
    for letter in source_path((1, 2), 288):
        state = scalar_step(state, letter)
    assert state == tuple(cells)
    return {"source_paths": paths, "append_vectors": appends,
            "original_wedges": original, "depth_eight_appends": depth_eight_appends,
            "depth_eight_original_wedges": depth_eight_original,
            "alternating_n288": cells}


def state_record(first, second, length_mod, images):
    return {"first": list(first), "second": list(second),
            "length_mod": length_mod, "images": list(images)}


def examine(images, patterns, n, maxima, witnesses):
    for image, pattern in zip(images, patterns):
        cells = unpack(image, DEPTH)
        for c in (2, 3):
            run = 0
            for cell in cells:
                if cell != c:
                    break
                run += 1
            maxima[str(c)] = max(maxima[str(c)], run)
            if run == DEPTH and str(c) not in witnesses:
                witnesses[str(c)] = {"n": n, "append": "".join(map(str, pattern)),
                                     "cells": list(cells)}


def produce_phase(word, phase, tables):
    p = len(word)
    patterns = admissible_patterns(word[phase])
    # The first source-path letter is its final endpoint symbol, not Z_0.
    images = tuple(tables[word[phase]][pack(append_initial(w))] for w in patterns)
    first, second = driver_initial(word)
    length = 1
    seen = {}
    maxima, witnesses = {"2": 0, "3": 0}, {}
    samples = 0
    while length <= STEP_LIMIT:
        key = (first, second, length % (2 * p), images)
        if key in seen:
            return {
                "word": "".join(map(str, word)), "phase": phase,
                "start": seen[key], "stop": length,
                "return_state": state_record(*key), "patterns": len(patterns),
                "checked_lengths": samples, "max_prefix_within_eight": maxima,
                "eight_cell_witnesses": witnesses, "closed": True,
            }
        seen[key] = length
        if length % 2 == 0 and (length // 2 - 1) % p == phase:
            examine(images, patterns, length // 2, maxima, witnesses)
            samples += 1
        t = length - 1
        letter = first[(phase - t) % p]
        images = tuple(tables[letter][v] for v in images)
        first, second = driver_step(first, second)
        length += 1
    return {"word": "".join(map(str, word)), "phase": phase, "closed": False,
            "step_limit": STEP_LIMIT, "checked_lengths": samples,
            "max_prefix_within_eight": maxima, "eight_cell_witnesses": witnesses}


def check_phase(certificate):
    """Verify a recorded return with scalar states; do not search for a cycle."""
    assert certificate["closed"], "cannot verify an unresolved phase"
    word = tuple(map(int, certificate["word"]))
    p, phase = len(word), certificate["phase"]
    assert 0 <= phase < p
    start, stop = certificate["start"], certificate["stop"]
    assert 1 <= start < stop <= STEP_LIMIT
    patterns = admissible_patterns(word[phase])
    states = tuple(scalar_step(append_initial(w), word[phase]) for w in patterns)
    first, second = driver_initial(word)
    entered = None
    maxima, witnesses = {"2": 0, "3": 0}, {}
    samples = 0
    for length in range(1, stop + 1):
        images = tuple(pack(s) for s in states)
        record = state_record(first, second, length % (2 * p), images)
        if length == start:
            entered = record
        if length == stop:
            assert entered == record == certificate["return_state"], "return mismatch"
            break
        if length % 2 == 0 and (length // 2 - 1) % p == phase:
            examine(images, patterns, length // 2, maxima, witnesses)
            samples += 1
        letter = first[(phase - (length - 1)) % p]
        states = tuple(scalar_step(state, letter) for state in states)
        first, second = driver_step(first, second)
    assert len(patterns) == certificate["patterns"]
    assert samples == certificate["checked_lengths"]
    assert maxima == certificate["max_prefix_within_eight"]
    assert witnesses == certificate["eight_cell_witnesses"]


def small_rw_checks(words):
    """The finite remainder n+2 < eight, using the original wedge evaluator."""
    from binary_wedge_high_elimination import force_high_one, wedge

    checks, counterexamples = 0, []
    for word in words:
        for n in range(1, DEPTH - 2):
            source = tuple(word[i % len(word)] for i in range(n))
            for r in range(3):
                continuation, _ = force_high_one(source, n + r + 2)
                endpoint = source + continuation
                hard_core = all((a, b) != (1, 1) for a, b in
                                zip(endpoint[n - 1:], endpoint[n:]))
                terminal = endpoint[-3:-1] == (1, 2)
                cells = wedge(endpoint, n)
                for c in (2, 3):
                    checks += 1
                    if hard_core and terminal and cells == (c,) * len(cells):
                        counterexamples.append({"word": "".join(map(str, word)),
                                                "n": n, "r": r, "c": c,
                                                "endpoint": list(endpoint)})
    return {"checks": checks, "counterexamples": counterexamples}


def source_words():
    return tuple(tuple(map(int, w[i:] + w[:i]))
                 for w in NECKLACES for i in range(len(w)))


def check_document(document):
    assert document["depth"] == DEPTH
    assert document["identity_controls"] == validate_identities()
    words = source_words()
    expected = {(word, phase) for word in words for phase in range(len(word))}
    records = document["phases"]
    assert len(records) == len(expected)
    assert {(tuple(map(int, c["word"])), c["phase"]) for c in records} == expected
    for certificate in records:
        check_phase(certificate)
    assert document["small_rw"] == small_rw_checks(words)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify", type=Path)
    parser.add_argument("--identities-only", action="store_true")
    args = parser.parse_args()
    if args.verify:
        document = json.loads(args.verify.read_text())
        check_document(document)
        # Corruption controls exercise certificate rejection, not production code.
        import copy
        for mutation in ("state", "period"):
            broken = copy.deepcopy(document["phases"][0])
            if mutation == "state":
                broken["return_state"]["images"][0] ^= 1
            else:
                broken["stop"] += 1
            try:
                check_phase(broken)
            except AssertionError:
                pass
            else:
                raise AssertionError(f"accepted mutated {mutation}")
        print("PASS scalar certificate replay; corrupt state and period rejected", flush=True)
        return
    checks = validate_identities()
    print("PASS independent identity controls", json.dumps(checks), flush=True)
    if args.identities_only:
        return
    tables = transition_tables(DEPTH)
    records = []
    for word in source_words():
        for phase in range(len(word)):
            result = produce_phase(word, phase, tables)
            records.append(result)
            compact = {k: v for k, v in result.items() if k != "return_state"}
            print(json.dumps(compact, sort_keys=True), flush=True)
    document = {"depth": DEPTH, "identity_controls": checks,
                "phases": records, "small_rw": small_rw_checks(source_words())}
    if args.output:
        args.output.write_text(json.dumps(document, indent=2) + "\n")
    print("small RW remainder", json.dumps(document["small_rw"]), flush=True)


if __name__ == "__main__":
    main()
