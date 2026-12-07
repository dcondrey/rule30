"""Complete P=4 temporal-column certificate for finite positive H cycles.

Enumerates 256 ordered four-bit temporal pairs, not integer initial states.
The one period-eight lift is checked only after the P=4 graph is exhausted.
"""
from __future__ import annotations

from collections import deque
import hashlib
import json
from pathlib import Path


PERIOD = 4
MASK = (1 << PERIOD) - 1


def bit(word, t, period=PERIOD):
    return (word >> (t % period)) & 1


def rotate(word, shift, period=PERIOD):
    return sum(bit(word, t + shift, period) << t for t in range(period))


def h(integer):
    return (integer >> 2) ^ ((integer >> 1) | integer)


def cyclic_lifts(u, v, period=PERIOD):
    """Try the two initial bits, recording the entire ordered temporal seam."""
    outputs = []
    for initial in (0, 1):
        z, word = initial, 0
        for t in range(period):
            word |= z << t
            z = bit(u, t, period) ^ (bit(v, t, period) | z)
        if z == initial:
            outputs.append(word)
    return sorted(outputs)


def canonical_columns(columns, period=PERIOD):
    return min(tuple(rotate(c, s, period) for c in columns)
               for s in range(period))


def primitive_period(columns, period=PERIOD):
    return next(p for p in range(1, period + 1)
                if all(rotate(c, p, period) == c for c in columns))


def states_from_columns(columns, period=PERIOD):
    return [int("".join(str(bit(c, t, period)) for c in columns), 2)
            for t in range(period)]


def refined_period_bound(width):
    assert isinstance(width, int) and width >= 0
    if width <= 3:
        return 1
    if width <= 8:
        return 2
    if width <= 29:
        return 4
    return 1 << ((width - 9) // 7)


def verify():
    # Construct every edge from the exact inverse relation. An edge is
    # (u,v)->(v,z), where u(t)=z(t+1) XOR(v(t) OR z(t)).
    outgoing = [[] for _ in range(1 << (2 * PERIOD))]
    scalar_edge_checks = 0
    for v in range(MASK + 1):
        for z in range(MASK + 1):
            u = rotate(z, 1) ^ (v | z)
            outgoing[(u << PERIOD) | v].append(z)
            for t in range(PERIOD):
                assert bit(z, t + 1) == bit(u, t) ^ (bit(v, t) | bit(z, t))
                scalar_edge_checks += 1
    for children in outgoing:
        children.sort()

    # Independent forward construction retains each initial bit and the
    # wraparound guard, and verifies completeness of all 256 outgoing lists.
    for u in range(MASK + 1):
        for v in range(MASK + 1):
            children = outgoing[(u << PERIOD) | v]
            assert children == cyclic_lifts(u, v)
            count = 1 if v else (0 if u.bit_count() % 2 else 2)
            assert len(children) == count

    # Above the highest one are two zero columns. Select the first nonzero
    # column, constant one; the zero self-loop is excluded by positive width.
    assert outgoing[0] == [0, MASK]
    queue = deque([((0, MASK), (MASK,))])
    seen = {(0, MASK)}
    vertices, paths_by_width, leaves, splits = [], {}, [], []
    while queue:
        (u, v), columns = queue.popleft()
        width = len(columns)
        children = outgoing[(u << PERIOD) | v]
        vertices.append({"pair": [u, v], "width": width,
                         "outgoing_columns": children})
        paths_by_width.setdefault(width, []).append(columns)
        if not children:
            assert v == 0 and u.bit_count() % 2 == 1
            leaves.append((u, v, columns))
        elif len(children) == 2:
            splits.append({"width": width, "pair": [u, v],
                           "outgoing_columns": children})
        for z in children:
            following = (v, z)
            # This also verifies that the displayed root component is a tree.
            assert following not in seen and following != (0, 0)
            seen.add(following)
            queue.append((following, columns + (z,)))

    assert len(seen) == 97 and len(leaves) == 4
    assert set(paths_by_width) == set(range(1, 30))
    assert [s["width"] for s in splits] == [3, 8, 8]
    phase_classes = []
    whole_row_edges = 0
    for width, paths in sorted(paths_by_width.items()):
        expected = 1 if width <= 3 else (2 if width <= 8 else 4)
        assert len(paths) == expected
        representatives = {canonical_columns(path) for path in paths}
        assert len(representatives) == 1
        representative = next(iter(representatives))
        assert primitive_period(representative) == expected
        states = states_from_columns(representative)
        assert len(set(states)) == expected
        assert all(x.bit_length() == width for x in states)
        for t in range(PERIOD):
            assert h(states[t]) == states[(t + 1) % PERIOD]
            whole_row_edges += 1
        phase_classes.append({"width": width, "rooted_paths": len(paths),
                              "classes_mod_time_rotation": 1,
                              "primitive_period": expected})

    assert {u for u, _, _ in leaves} == {7, 11, 13, 14}
    assert all(len(columns) == 29 for _, _, columns in leaves)

    # At the first failure, duplicate each upper temporal column to period8.
    # Only four driver pairs, and their two entering bits, are checked here;
    # no period-eight pair graph or integer orbit census is constructed.
    width30_paths = []
    for u, v, columns in leaves:
        expanded = tuple(c | (c << PERIOD) for c in columns)
        lifts = cyclic_lifts(u | (u << PERIOD), v, period=8)
        assert len(lifts) == 2
        for z in lifts:
            assert rotate(z, PERIOD, 8) == (z ^ 255)
            width30_paths.append(expanded + (z,))
    representatives30 = {canonical_columns(p, 8) for p in width30_paths}
    assert len(width30_paths) == 8 and len(representatives30) == 1
    columns30 = next(iter(representatives30))
    states30 = states_from_columns(columns30, 8)
    assert primitive_period(columns30, 8) == 8
    assert len(set(states30)) == 8
    for t in range(8):
        assert states30[t].bit_length() == 30
        assert h(states30[t]) == states30[(t + 1) % 8]
        whole_row_edges += 1

    for width, expected in [(0, 1), (3, 1), (4, 2), (8, 2), (9, 4),
                            (29, 4), (30, 8), (36, 8), (37, 16)]:
        assert refined_period_bound(width) == expected

    columns29 = canonical_columns(leaves[0][2])
    root = Path(__file__).resolve().parents[2]
    sources = [Path(__file__).resolve(),
               root / "docs/rule30/RESULTS-p3-period-four-column-certificate.md",
               root / "docs/rule30/RESULTS-p3-triangular-core-power.md"]
    return {
        "status": "PASS",
        "scope": "All positive H cycles of widths1..30 via the complete P=4 column graph; no P=8 graph",
        "temporal_period": PERIOD,
        "all_pair_nodes": len(outgoing),
        "all_inverse_edges": sum(map(len, outgoing)),
        "scalar_edge_checks": scalar_edge_checks,
        "independent_forward_pair_checks": len(outgoing),
        "whole_integer_cycle_edges": whole_row_edges,
        "outgoing_z_by_pair_index_16u_plus_v": outgoing,
        "rooted_nonzero_vertices": vertices,
        "splits": splits,
        "leaves": [{"width": len(c), "pair": [u, v],
                    "upper_driver_parity": u.bit_count() % 2}
                   for u, v, c in leaves],
        "phase_classes_by_width": phase_classes,
        "width29_cycle": {"columns_high_first": list(columns29),
                          "states": states_from_columns(columns29)},
        "width30_cycle": {"columns_high_first": list(columns30),
                          "states": states30},
        "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
    }


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-period-four-column-certificate.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in [
        "status", "all_pair_nodes", "all_inverse_edges", "scalar_edge_checks",
        "independent_forward_pair_checks", "whole_integer_cycle_edges"]}))
