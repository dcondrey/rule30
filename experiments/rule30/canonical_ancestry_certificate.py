"""All-length connectivity of guarded two-update ORIGINAL ancestor fibers.

A terminating lexicographic rewrite system has a regular irreducible language.
An exhaustive 74-state product-automaton certificate proves that two different
irreducibles cannot have the same second image and first two guarded scalars.
This proves connectivity, not a cumulative repeat or mortality bound.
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
from aperiodic_mortality_audit import load_oracle, oracle_step, step
from lower_multiplicity_certificate import bulk
from rewrite_ancestry_certificate import neighbors

OUT = HERE / "canonical-ancestry-certificate.json"


def text(w):
    return "".join(map(str, w))


def column(q, x):
    """q=(previous original high, first u,v, second U,V)."""
    p, u, v, U, V = q
    a, b = x >> 1, x & 1
    vv = v ^ (p | b)
    uu = u ^ (vv | a)
    VV = V ^ (u | vv)
    UU = U ^ (VV | uu)
    return (a, uu, vv, UU, VV), 2*UU+VV


def normal_transition(state, x):
    """After the legal origin, recognize absence of a decreasing E,F,T,B move.

    Flags: 0 none; 1 T needs any next symbol; 2 B needs zero then any symbol;
    3 B has seen that zero and needs any next symbol. All flags may terminate.
    """
    q, flag = state
    if flag in (1, 3):
        return None
    p, u, v, U, V = q
    a, b = x >> 1, x & 1
    following, emitted = column(q, x)
    if p and b:  # E lowers the erased low bit.
        return None
    if a and following[2]:  # F lowers this high, including at the terminal site.
        return None
    pending = 0
    if u and not p and a and b == v:
        pending = 1
    if u and not p and not V and x == 1:
        pending = 2
    if flag == 2 and x == 0:
        pending = 3
    return (following, pending), emitted


def normal_word(w):
    q, _ = column((0, 0, 0, 0, 0), w[0])
    state = q, 0
    for x in w[1:]:
        answer = normal_transition(state, x)
        if answer is None:
            return False
        state = answer[0]
    return True


def reductions(w):
    """Explicit original-word moves, separately from the normal-form automaton."""
    u = v = p = 0
    for i, x in enumerate(w):
        a, b = x >> 1, x & 1
        if i and p and b:
            yield w[:i] + (x ^ 1,) + w[i+1:]
        v ^= p | b
        u ^= v | a
        if i and a and v:
            following = list(w)
            following[i] ^= 2
            if i+1 < len(w):
                following[i+1] |= 1
            yield tuple(following)
        p = a
    for following, _ in neighbors(w, 2):
        if following < w:
            yield following


def reduce_word(w, oracle=None):
    steps = 0
    while True:
        following = list(reductions(w))
        assert normal_word(w) == (not following)
        if not following:
            return w, steps
        v = min(following)
        assert len(v) == len(w) and v < w and v[0] >= 2
        if oracle is not None:
            a, b = oracle_step(w, oracle), oracle_step(v, oracle)
            assert a == step(w) and b == step(v)
            assert (None if a is None else a[1]) == (None if b is None else b[1])
            if a is not None:
                assert oracle_step(a[0], oracle) == oracle_step(b[0], oracle)
        w = v
        steps += 1


def local_checks():
    column_cases = e_cases = f_cases = terminal_cases = 0
    for q, x in product(product((0, 1), repeat=5), range(4)):
        p, u, v, U, V = q
        y, first = bulk((x,), (u, v, p))
        z, second = bulk(y, (U, V, u))
        assert column(q, x) == ((first[2], first[0], first[1],
                                second[0], second[1]), z[0])
        column_cases += 1
    for u, v, a in product((0, 1), repeat=3):
        assert bulk((2*a,), (u, v, 1)) == bulk((2*a+1,), (u, v, 1))
        e_cases += 1
    for memory, x, y in product(product((0, 1), repeat=3), (2, 3), range(4)):
        first, _ = bulk((x,), memory)
        if first[0] & 1:
            assert bulk((x, y), memory) == bulk((x ^ 2, y | 1), memory)
            f_cases += 1
    for memory, x in product(product((0, 1), repeat=3), (2, 3)):
        first, _ = bulk((x,), memory)
        if first[0] & 1:
            assert bulk((x ^ 2,), memory)[0] == first
            terminal_cases += 1
    return {"two_layer_column_cases": column_cases, "E_cases": e_cases,
            "F_two_symbol_cases": f_cases, "F_terminal_cases": terminal_cases}


def product_certificate():
    """Close ALL reachable pairs of irreducibles with the same second bulk output."""
    vertices, ids, edges, queue, starts = [], {}, [], deque(), []

    def add(state):
        if state not in ids:
            ids[state] = len(vertices)
            vertices.append(state)
            queue.append(state)
        return ids[state]

    for lead in (2, 3):
        q, _ = column((0, 0, 0, 0, 0), lead)
        starts.append({"origin_symbol": lead, "vertex": add(((q, 0), (q, 0), False))})
    accepting = []
    while queue:
        state = queue.popleft()
        left, right, distinct = state
        q, _ = left
        p, _ = right
        # First guard/scalar agrees. Second guard is U=V, scalar 1-U.
        compatible_terminal = q[1] == q[2] == p[1] == p[2] and q[3] == q[4]
        if compatible_terminal:
            assert not distinct, ("two distinct normal forms", state)
            accepting.append(ids[state])
        for x, y in product(range(4), repeat=2):
            L, R = normal_transition(left, x), normal_transition(right, y)
            if L is None or R is None or L[1] != R[1]:
                continue
            following = L[0], R[0], distinct or x != y
            edges.append({"source": ids[state], "left_input": x, "right_input": y,
                          "common_output": L[1], "target": add(following)})
    assert len(vertices) == 74 and len(edges) == 123
    return {"vertices": vertices, "edges": edges, "starts": starts,
            "compatible_terminal_vertices": accepting,
            "distinct_compatible_terminal_vertices": [], "closed": True}


def fixture_checks(oracle):
    audit = json.loads((HERE / "blindmind-p1/exact-audit.json").read_text())
    ten = json.loads((HERE / "lower-multiplicity-certificate.json").read_text())
    fixtures = [list(audit["unchanged_forcing_plateau"]["fixed_order_masks"]),
                audit["first_image_capacity_counterexample"]["all_original_ancestors"],
                ten["all_originals"]]
    rows = []
    for strings in fixtures:
        words = [tuple(map(int, s)) for s in strings]
        normals, changes = set(), 0
        for w in words:
            normal, count = reduce_word(w, oracle)
            normals.add(normal)
            changes += count
        assert len(normals) == 1
        rows.append({"originals": len(words), "normal_form": text(normals.pop()),
                     "oracle_checked_decreasing_moves": changes})
    # Different irreducibles CAN merge at update three. Connectivity at two
    # does not imply that all chronological mergers occur by update two.
    words = (tuple(map(int, "3000002")), tuple(map(int, "3000110")))
    assert all(normal_word(w) for w in words)
    second, third, tapes = [], [], []
    for w in words:
        tape = ""
        for j in range(3):
            answer = oracle_step(w, oracle)
            assert answer == step(w) and answer is not None
            w, s = answer
            tape += str(s)
            if j == 1:
                second.append(w)
        third.append(w)
        tapes.append(tape)
    assert tapes == ["001", "001"] and second[0] != second[1] and third[0] == third[1]
    return {"known_complete_classes": rows,
            "third_update_merger": {"normal_originals": list(map(text, words)),
                                     "tape": "001", "second_images": list(map(text, second)),
                                     "common_third_image": text(third[0])}}


def main():
    started = time.monotonic()
    local = local_checks()
    graph = product_certificate()
    fixtures = fixture_checks(load_oracle())
    assert time.monotonic()-started < 30, "Time cap; certificate incomplete"
    sources = (Path(__file__), HERE / "panel/cert33.py", HERE / "aperiodic_mortality_audit.py",
               HERE / "lower_multiplicity_certificate.py", HERE / "rewrite_ancestry_certificate.py")
    result = {"schema": "rule30.canonical-ancestry-certificate.v1", "complete": True,
              "scope": {"all_length_two_step_connectivity_proved": True,
                        "unique_irreducible_proved": True, "repeat_rate_proved": False,
                        "period_two_excluded": False},
              "local_checks": local, "product_automaton": graph, "controls": fixtures,
              "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sources}}
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "product_states": len(graph["vertices"]),
                      "product_edges": len(graph["edges"]), "all_length_connectivity_proved": True,
                      "repeat_rate_proved": False, "seconds": round(time.monotonic()-started, 3)}))


if __name__ == "__main__":
    main()
