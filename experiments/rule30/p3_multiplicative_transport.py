"""A group-equational certificate for the specified local transport ansatz.

The proof is symbolic cancellation, valid in every group. The finite B
orbit control certifies that all twelve local tiles occur on the actual
zero-seed orbit; it is not used to infer a generic group identity.
"""
from __future__ import annotations

from collections import deque
import hashlib
import json
from pathlib import Path


PERMS = {"A": (0, 3, 2, 1), "B": (1, 2, 3, 0), "C": (3, 2, 1, 0)}
FOLLOW = "ABCC"


def relations():
    return [(g + str(d), ("L" + g, "M" + str(d)),
             ("M" + str(PERMS[g][d]), "L" + FOLLOW[PERMS[g][d]]))
            for g in "ABC" for d in range(4)]


def cancellation_certificate():
    names = ["L" + g for g in "ABC"] + ["M" + str(d) for d in range(4)]
    parent = dict(zip(names, names))

    def representative(name):
        while parent[name] != name:
            name = parent[name]
        return name

    def canonical(product):
        return tuple(representative(name) for name in product)

    deductions = []
    # These are precisely the five nontrivial equalities in the written proof.
    requests = [("LB", "LC", ("LB", "M3"), ("LC", "M3"), "right"),
                ("M1", "M3", ("M1", "LB"), ("M3", "LC"), "right"),
                ("M2", "M0", ("LB", "M2"), ("LB", "M0"), "left"),
                ("LA", "LC", ("M0", "LA"), ("M2", "LC"), "left"),
                ("M0", "M1", ("M0", "LA"), ("M1", "LB"), "right")]
    for first, second, lhs, rhs, side in requests:
        graph = {}
        for label, left, right in relations():
            left, right = canonical(left), canonical(right)
            graph.setdefault(left, []).append((right, label))
            graph.setdefault(right, []).append((left, label))
        start, end = canonical(lhs), canonical(rhs)
        seen, queue = {start: None}, deque([start])
        while queue and end not in seen:
            current = queue.popleft()
            for nxt, label in graph.get(current, []):
                if nxt not in seen:
                    seen[nxt] = (current, label)
                    queue.append(nxt)
        assert end in seen, (first, second)
        path, labels, cursor = [end], [], end
        while seen[cursor] is not None:
            cursor, label = seen[cursor]
            path.append(cursor)
            labels.append(label)
        path.reverse()
        labels.reverse()
        keep, cancel = (0, 1) if side == "right" else (1, 0)
        assert start[cancel] == end[cancel]
        assert start[keep] == representative(first)
        assert end[keep] == representative(second)
        deductions.append({"derived_equality": [first, second],
                           "equal_product_path": path, "local_relations": labels,
                           "cancel_side": side, "cancelled_symbol": start[cancel]})
        parent[representative(first)] = representative(second)
    assert len({representative("L" + g) for g in "ABC"}) == 1
    assert len({representative("M" + str(d)) for d in range(4)}) == 1
    assert representative("LA") != representative("M0")
    return {"local_relations": relations(), "deductions": deductions,
            "remaining_relation": "L M = M L"}


def original_b(x):
    return x ^ ((x << 1) | (x << 2)) ^ 1


def phi_digits(x, count):
    answer = []
    for _ in range(count):
        answer.append(x & 3)
        x = (x >> 2) ^ ((x >> 1) | x)
    return answer


def actual_tile_certificate():
    digits, source = [0] * 7, 0
    witnesses, rows = {}, []
    for time in range(1, 10):
        assert digits == phi_digits(source, 7)
        state, output = "B", []
        for position, digit in enumerate(digits):
            witnesses.setdefault(state + str(digit),
                                 {"B_update": time, "digit_position": position,
                                  "input_prefix": list(digits[:position + 1])})
            emitted = PERMS[state][digit]
            # Independent arithmetic form for every local tile.
            assert emitted == ((-digit) if state == "A" else digit + 1
                               if state == "B" else 3 - digit) % 4
            output.append(emitted)
            state = FOLLOW[emitted]
        source = original_b(source)
        assert output == phi_digits(source, 7)
        rows.append({"time": time, "input_digits": digits, "output_digits": output})
        digits = output
    assert len(witnesses) == 12
    assert witnesses["A2"]["B_update"] == 9
    assert witnesses["A2"]["digit_position"] == 6
    return {"precision_digits": 7, "B_updates": 9, "local_tiles": 63,
            "all_twelve_tile_witnesses": witnesses, "rows": rows,
            "independent_original_integer_itinerary_checks": 18}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-multiplicative-transport.md"
    result = {"schema": "rule30.p3-multiplicative-transport.v1",
              "symbolic_group_proof": cancellation_certificate(),
              "actual_seed_tile_certificate": actual_tile_certificate(),
              "proved": "Every group-valued solution of L_g M_d=M_e L_psi(e) has all L_g equal and all M_d equal; the common values commute.",
              "scope": "One specified homogeneous local multiplicative transport with invertible symbols. Not arbitrary encodings, singular matrices, larger blocks, or general P3 algorithms.",
              "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, report)}}
    here.with_name("p3-multiplicative-transport.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "symbolic_cancellations": 5,
                      "actual_seed_tile_types": 12, "bounded_local_tiles": 63}, indent=2))


if __name__ == "__main__":
    main()
