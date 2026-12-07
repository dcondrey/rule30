"""Certify the recurrent shapes of an X-free zero-change suffix."""

from __future__ import annotations

import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

from relay_noncrossing import compile_program
from survivors import macro
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
COMPONENTS = (
    (57570, 195786),
    (32778, 39074, 163850),
    (15178, 131810, 151370, 224994),
    (7842, 73378, 130570, 137122, 186274, 193034, 196106, 258570, 261642),
)
SURVIVING_LIFT = (1474570, 1874082, 2398370, 3178506, 3571722)
TAIL_RESIDUES = (720, 1552, 1744)
TAIL_DRIVE = (0, 0, 0, 0, 0, 1, 1, 1)
ZERO_CHANGE_BOUND = 65050


def graph(width: int, nodes: tuple[int, ...] | None = None) -> dict[int, tuple[int, ...]]:
    if type(width) is not int or not 18 <= width <= 26:
        raise ValueError("kernel width must be an integer from 18 through 26")
    if nodes is None:
        if width != 18:
            raise ValueError("the unrestricted graph has width eighteen")
        caps = cap_states()
        allowed = {p for p in range(2, 1 << width, 4)
                   if p & 127 != 2 and p & 16383 not in caps}
    else:
        if (not isinstance(nodes, tuple) or len(nodes) > 256
                or any(type(p) is not int or not 0 <= p < 1 << width for p in nodes)
                or len(set(nodes)) != len(nodes)):
            raise ValueError("invalid restricted kernel nodes")
        allowed = set(nodes)
    mask = (1 << width) - 1
    return {
        p: tuple(sorted({macro(p | (tail << width)) & mask for tail in range(16)} & allowed))
        for p in sorted(allowed)
    }


def lift(nodes: tuple[int, ...], width: int) -> dict[int, tuple[int, ...]]:
    return graph(width + 4, tuple(p | (tail << width) for tail in range(16) for p in nodes))


def tail_graph() -> dict[int, tuple[int, ...]]:
    nodes = {p | (tail << 11) for p in TAIL_RESIDUES for tail in range(256)}
    return {
        p: tuple(sorted({macro(p | (tail << 19), TAIL_DRIVE) & ((1 << 19) - 1)
                         for tail in range(256)} & nodes))
        for p in sorted(nodes)
    }


def cyclic_components(edges: dict[int, tuple[int, ...]]) -> tuple[tuple[int, ...], ...]:
    reverse = {p: [] for p in edges}
    for p, successors in edges.items():
        for q in successors:
            reverse[q].append(p)
    visited = set()
    order = []
    for root in edges:
        if root in visited:
            continue
        visited.add(root)
        stack = [(root, iter(edges[root]))]
        while stack:
            p, successors = stack[-1]
            try:
                q = next(successors)
            except StopIteration:
                order.append(p)
                stack.pop()
                continue
            if q not in visited:
                visited.add(q)
                stack.append((q, iter(edges[q])))
    visited = set()
    result = []
    for root in reversed(order):
        if root in visited:
            continue
        component = []
        pending = [root]
        visited.add(root)
        while pending:
            p = pending.pop()
            component.append(p)
            for q in reverse[p]:
                if q not in visited:
                    visited.add(q)
                    pending.append(q)
        if len(component) > 1 or root in edges[root]:
            result.append(tuple(sorted(component)))
    return tuple(sorted(result, key=lambda component: (len(component), component)))


def verify(checker: Path) -> dict:
    base = graph(18)
    assert len(base) == 63248
    assert cyclic_components(base) == COMPONENTS
    refinements = []
    for component in COMPONENTS:
        lifted = lift(component, 18)
        recurrent = cyclic_components(lifted)
        assert recurrent == ((SURVIVING_LIFT,) if component == COMPONENTS[1] else ())
        refinements.append({"parent": list(component), "vertices": len(lifted),
                            "cyclic_components": [list(c) for c in recurrent]})
    survivor = set(COMPONENTS[1])
    assert all((p & 16383 == 6306) != (q & 16383 == 6306)
               for p in survivor for q in base[p] if q in survivor)
    assert tuple(sorted((p - 10) >> 11 for p in SURVIVING_LIFT
                        if p & 16383 == 10)) == TAIL_RESIDUES
    tails = tail_graph()
    assert len(tails) == 768 and cyclic_components(tails) == ()
    checked = subprocess.run([str(checker)], input=struct.pack("<15I", *sorted(cap_states())),
                             capture_output=True, check=True)
    independent = json.loads(checked.stdout)
    assert independent == {"status": "passed", "base_vertices": 63248,
                           "base_components": 4, "lift_vertices": 288,
                           "lift_components": 1, "tail_vertices": 768,
                           "tail_components": 0}
    outside = len(base) - sum(map(len, COMPONENTS))
    excluded = 16 * sum(len(c) for c in COMPONENTS if c != COMPONENTS[1])
    remaining = 16 * len(COMPONENTS[1]) - len(SURVIVING_LIFT) + 2 * len(tails) + 1
    assert outside + excluded + remaining == ZERO_CHANGE_BOUND
    return {"status": "passed", "base_vertices": len(base),
            "components": [list(c) for c in COMPONENTS], "refinements": refinements,
            "outside_residence_bound": 63470,
            "tail_residues": list(TAIL_RESIDUES), "tail_vertices": len(tails),
            "zero_change_transition_bound": ZERO_CHANGE_BOUND,
            "scope": "Z and finite guarded 16-mod-32 termination are proved; R+ and (60) remain live",
            "independent": independent}


def main() -> None:
    with TemporaryDirectory(prefix="rule30-zero-change-kernel-") as directory:
        checker = Path(directory) / "checker"
        compiler = compile_program("check_zero_change_kernel.c", checker)
        report = verify(checker)
        report["compiler"] = compiler
    (HERE / "zero-change-kernel-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, separators=(",", ":")))


if __name__ == "__main__":
    main()
