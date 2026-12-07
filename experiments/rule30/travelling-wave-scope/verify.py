from __future__ import annotations

import hashlib
import json
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def numbered(rule: int, a: int, b: int, c: int) -> int:
    return (rule >> ((a << 2) | (b << 1) | c)) & 1


def cone(word: tuple[int, ...], steps: int, rule: int = 30) -> int:
    row = word
    for _ in range(steps):
        row = tuple(numbered(rule, *row[i : i + 3]) for i in range(len(row) - 2))
    assert len(row) == 1
    return row[0]


def formula_cone(word: tuple[int, ...], steps: int) -> int:
    row = word
    for _ in range(steps):
        row = tuple(row[i] ^ (row[i + 1] | row[i + 2]) for i in range(len(row) - 2))
    assert len(row) == 1
    return row[0]


def text(word: tuple[int, ...]) -> str:
    return "".join(map(str, word))


def functional_cycles(mapping: dict[tuple[int, ...], tuple[int, ...]]) -> list[list[str]]:
    done = set()
    cycles = []
    for state in sorted(mapping):
        if state in done:
            continue
        path = []
        where = {}
        current = state
        while current not in done and current not in where:
            where[current] = len(path)
            path.append(current)
            current = mapping[current]
        if current in where:
            cycles.append([text(w) for w in path[where[current] :]])
        done.update(path)
    return cycles


def strongly_connected(edges: list[str]) -> list[list[str]]:
    vertices = sorted({w[:-1] for w in edges} | {w[1:] for w in edges})
    adjacent = {v: [] for v in vertices}
    for word in edges:
        adjacent[word[:-1]].append(word[1:])
    index = {}
    low = {}
    stack = []
    active = set()
    components = []

    def visit(v: str) -> None:
        index[v] = low[v] = len(index)
        stack.append(v)
        active.add(v)
        for w in adjacent[v]:
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in active:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            component = []
            while True:
                w = stack.pop()
                active.remove(w)
                component.append(w)
                if w == v:
                    break
            if len(component) > 1 or v in adjacent[v]:
                components.append(sorted(component))

    for v in vertices:
        if v not in index:
            visit(v)
    return sorted(components)


def biinfinite_core(edges: list[str]) -> tuple[list[str], list[str]]:
    vertices = {w[:-1] for w in edges} | {w[1:] for w in edges}
    while True:
        core_edges = [w for w in edges if w[:-1] in vertices and w[1:] in vertices]
        new = {w[:-1] for w in core_edges} & {w[1:] for w in core_edges}
        if new == vertices:
            return sorted(vertices), core_edges
        vertices = new


def characteristic_control(p: int) -> dict:
    edges = []
    for tail in product((0, 1), repeat=2 * p):
        values = [cone((a, *tail), p) ^ a for a in (0, 1)]
        assert values[0] == values[1]
        assert values[0] == formula_cone((0, *tail), p)
        if values[0] == 0:
            edges.append(text(tail))
    vertices, core_edges = biinfinite_core(edges)
    components = strongly_connected(core_edges)
    component_edges = []
    for component in components:
        present = set(component)
        internal = [w for w in core_edges if w[:-1] in present and w[1:] in present]
        assert len(internal) == len(component)
        for v in component:
            assert sum(w[:-1] == v for w in internal) == 1
            assert sum(w[1:] == v for w in internal) == 1
        component_edges.append(internal)
    return {
        "p": p,
        "complete_local_words": 2 ** (2 * p),
        "admitted_words": len(edges),
        "biinfinite_vertices": len(vertices),
        "biinfinite_edges": len(core_edges),
        "biinfinite_edge_words": core_edges,
        "recurrent_components": components,
        "recurrent_edge_words": component_edges,
        "zero_spatial_entropy": True,
        "all_biinfinite_paths_are_cycle_paths": sum(map(len, component_edges)) == len(core_edges),
    }


def heteroclinic_pair_control() -> dict:
    def x(i: int) -> int:
        return int(i < 0 and i % 2 == 1)

    def y(i: int) -> int:
        return x(i - 2)

    def u(i: int) -> int:
        return int((i <= -2 and i % 2 == 0) or i == -1)

    local_cases = []
    for name, row, boundary in (("x", x, 0), ("y", y, 2)):
        cases = [
            ("left_bulk_even", boundary - 6),
            ("left_bulk_odd", boundary - 5),
            *(("interface", i) for i in range(boundary - 4, boundary)),
            ("right_zero_bulk", boundary),
        ]
        for region, i in cases:
            word = tuple(row(i + j) for j in range(5))
            value = cone(word, 2)
            assert value == formula_cone(word, 2) == row(i)
            local_cases.append({"row": name, "region": region, "site": i,
                                "word": text(word), "output": value})

    for i in (-4, -3, -2, -1, 0):
        assert cone(tuple(x(i + j) for j in range(3)), 1) == u(i)
    for i in (-2, -1, 0, 1, 2):
        assert x(i) ^ y(i) == int(i == 1)

    discrepancies = []
    for t in range(3):
        support = []
        for i in range(1 - 2 * t, 2):
            x_word = tuple(x(i + j) for j in range(2 * t + 1))
            y_word = tuple(y(i + j) for j in range(2 * t + 1))
            if cone(x_word, t) != cone(y_word, t):
                support.append(i)
        discrepancies.append(support)
    assert discrepancies == [[1], [-1, 0, 1], [1]]

    return {
        "x": "x_i=1 iff i<0 and i is odd",
        "y": "sigma^(-2)x=x XOR delta_1",
        "all_coordinate_reduction": "two periodic left-bulk residues, each interface site, and zero right bulk",
        "period_two_local_cases": local_cases,
        "first_step_formula_cases": 5,
        "initial_difference_cases": 5,
        "discrepancy_cone": "after t characteristic steps the initial site 1 can affect only [1-2t,1]",
        "discrepancy_supports_at_times_0_1_2": discrepancies,
        "scope": "homoclinic pair on a heteroclinic bridge; no positive-entropy recurrent component or finite-origin claim",
    }


def main() -> None:
    for a, b, c in product((0, 1), repeat=3):
        assert numbered(30, a, b, c) == a ^ (b | c)
        assert numbered(240, a, b, c) == a

    p, s, d = 3, 1, 6
    mapping = {}
    for tail in product((0, 1), repeat=d):
        roots = []
        for a in (0, 1):
            word = (a, *tail)
            output = cone(word, p)
            assert output == formula_cone(word, p)
            if output == word[p + s]:
                roots.append(a)
        assert len(roots) == 1
        mapping[tail] = (roots[0], *tail[:-1])
    cycles = functional_cycles(mapping)
    assert sorted(map(len, cycles)) == [1, 5]
    states = {w for cycle in cycles for w in cycle}

    paper_edges = sorted(["0011100", "0111001", "1001110", "1100111", "1110011"])
    periodic_row = (0, 0, 1, 1, 1)
    rotations = [periodic_row[k:] + periodic_row[:k] for k in range(5)]
    assert set(paper_edges) == {
        text(tuple(periodic_row[(k + j) % 5] for j in range(7))) for k in range(5)
    }
    paper_vertices, paper_core = biinfinite_core(paper_edges)
    paper_components = strongly_connected(paper_edges)
    assert len(paper_vertices) == len(paper_core) == 5
    assert len(paper_components) == 1 and len(paper_components[0]) == 5
    assert states == {"000000"} | {text(r + r[:1]) for r in rotations}
    for row in rotations:
        evolved = tuple(numbered(30, row[(i - 1) % 5], row[i], row[(i + 1) % 5]) for i in range(5))
        assert evolved == row[2:] + row[:2]

    controls = [characteristic_control(p) for p in (1, 2, 4, 5)]
    assert [r["admitted_words"] for r in controls] == [1, 10, 148, 472]
    assert [(r["biinfinite_vertices"], r["biinfinite_edges"]) for r in controls] == [
        (1, 1), (6, 8), (14, 16), (6, 6)
    ]
    assert [r["all_biinfinite_paths_are_cycle_paths"] for r in controls] == [True, False, False, True]
    heteroclinic = heteroclinic_pair_control()

    receipt = {
        "status": "passed",
        "method": "independent numbered-rule finite cones and exact overlap graphs",
        "proof_scope": {
            "uniform_travelling_wave_theorem": "written proof in RESULTS.md section 1; not inferred from controls",
            "markov_support_equivalence": "written proof in RESULTS.md section 4; positive-entropy proper support remains open",
            "characteristic_controls": "only p in {1,2,4,5}; no all-period claim",
            "heteroclinic_pair": "all-coordinate proof and exhaustive periodic-bulk/interface cone reduction in RESULTS.md section 6",
            "prize_claim": "none",
        },
        "artifacts": {
            "RESULTS.md": hashlib.sha256((ROOT / "RESULTS.md").read_bytes()).hexdigest(),
            "verify.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        },
        "local_truth_table_cases_per_rule": 8,
        "noncharacteristic_control": {
            "rule": 30, "p": p, "s": s, "d": d,
            "functional_states": len(mapping), "unique_root_cases": len(mapping),
            "cycles": cycles, "total_full_line_solutions": len(states),
        },
        "published_graph_control": {
            "doi": "10.25088/ComplexSystems.20.1.31",
            "edges": paper_edges,
            "vertices": paper_vertices,
            "components": paper_components,
            "perron_eigenvalue": 1,
            "entropy_bits_per_site": 0,
            "rule30_action": "sigma^2 on the five phases of (00111)^Z",
        },
        "characteristic_negative_control": {
            "rule": 240,
            "local_identity": "f(a,b,c)=a in all eight cases",
            "consequence": "F^p=sigma^(-p) on the full shift for every p>=1",
        },
        "rule30_characteristic_controls": controls,
        "heteroclinic_pair_control": heteroclinic,
    }
    target = ROOT / "verification.json"
    target.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": receipt["status"], "receipt": str(target), "artifacts": receipt["artifacts"]}))


if __name__ == "__main__":
    main()
