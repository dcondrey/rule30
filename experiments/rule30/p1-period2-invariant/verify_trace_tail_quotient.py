#!/usr/bin/env python3
"""Independent closure check of the all-word tail-quotient graph."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path


def frozen(value):
    return tuple(frozen(x) for x in value) if isinstance(value, list) else value


def canonical_cell(buffer, incoming, coordinate_class):
    # Encode the local three cells as an integer, most significant = right.
    right, middle, scanning = buffer
    local = 4 * right + 2 * middle + incoming
    may_e, may_o = coordinate_class
    if not scanning:
        return (middle, incoming, 0), right
    if local < 4:
        return (middle, incoming, 1), 0
    rewritten = local
    if may_e and local == 6:
        rewritten = 2
    elif may_o and local == 5:
        rewritten = 3
    else:
        return (middle, incoming, 0), right
    return ((rewritten >> 1) & 1, rewritten & 1, 1), 0


def cell_stream(stream, bit, phase):
    right, center = stream[:2]
    updated = (30 >> (4 * bit + 2 * center + right)) & 1
    # Choose a representative input coordinate for each finite phase class.
    position = (0, -1, -2, -3)[phase]
    ni, oi = canonical_cell(stream[2:5], bit,
                            (position + 2 > 0, position + 2 > 1))
    nf, of = canonical_cell(stream[5:8], updated,
                            (position + 3 > 0, position + 3 > 1))
    return (center, bit) + ni + nf, oi, of


def transition(node, label):
    phase, left, right, different, nonzero_a, nonzero_b = node
    a, b = map(int, label[-2:])
    if label.startswith("center"):
        assert phase == 0 and a == b
        after = 1
    elif label.startswith("positive"):
        assert phase == 0
        after = 0
    else:
        assert phase > 0 and label.startswith("negative")
        after = min(3, phase + 1)
    l2, il, fl = cell_stream(left, a, phase)
    r2, ir, fr = cell_stream(right, b, phase)
    if fl != fr:
        return None
    return (after, l2, r2, int(different or il != ir),
            int(nonzero_a or a), int(nonzero_b or b))


def check(record):
    graph = record["graph"]
    states = [frozen(node) for node in graph["states"]]
    index = {node: i for i, node in enumerate(states)}
    assert len(index) == len(states)
    empty = (0, 0, 0, 0, 1, 0, 0, 1)
    assert states[0] == (0, empty, empty, 0, 0, 0)
    checked = 0
    for i, node in enumerate(states):
        labels = ["negative" + bits for bits in ("00", "01", "10", "11")]
        if node[0] == 0:
            labels = ["positive" + bits for bits in ("00", "01", "10", "11")]
            labels += ["center00", "center11"]
        stored = graph["edges"][i]
        assert set(stored) == set(labels)
        for label in labels:
            following = transition(node, label)
            expected = -1 if following is None else index[following]
            assert stored[label] == expected, (i, label)
            checked += 1
        if node[0] == 3:
            end = node
            for _ in range(4):
                end = transition(end, "negative00")
                if end is None:
                    break
            assert end is None or not (end[3] and end[4] and end[5]), "accepting finite word"
    assert graph["accepting"] == [] and record["proved_by_finite_closure"] is True
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    record = json.loads(args.certificate.read_text())
    checked = check(record)
    corrupt = copy.deepcopy(record)
    corrupt["graph"]["edges"][0]["positive00"] = -1
    try:
        check(corrupt)
    except AssertionError:
        pass
    else:
        raise AssertionError("altered edge accepted")
    print(f"PASS {len(record['graph']['states'])} states, {checked} transitions, all finite endings, altered-edge rejection")


if __name__ == "__main__":
    main()
