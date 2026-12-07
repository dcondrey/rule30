#!/usr/bin/env python3
"""Exact ANF audit of the code-defined C3 boundary predicate.

Preregistered target: E_j(W)=[j in raw S_j], 0<=j<n. Raw means the
affine graph is extended to every computed row even if the original word
does not survive there. Also measure H_j=[some k>=j is in raw S_j].
The latter, restricted to legal rows, is C3's conclusion.

Source bit z_i=1 means symbol 1; z_i=0 means symbol 2. Full-cube ANF
and the canonical hard-core ANF are reported separately. In the latter
only independent-set monomials survive (z_i*z_(i+1)=0). No extrapolation
from finite degrees to unbounded degree is made. Zero degree is encoded -1.

Kill conditions: disagreement with the scalar/reference graph stops the
audit; a degree >2 kills a quadratic representation on the stated domain;
a legal H_j=0 is a C3 counterexample and is printed explicitly. We do not
infer a prohibition on bounded-arity recursive computation from high degree.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from constant_tail_bitsliced_derivative import (
    bitsliced_trace_states,
    scenario_affine,
    scenario_state,
)
from constant_tail_ordered_matching import forced_trace
from constant_tail_scale import hard_core_extension_length
from constant_tail_zero_prefix_bitsliced import zero_prefix_bitsliced_graph


def cube(n: int):
    size = 1 << n
    full = (1 << size) - 1
    lower = [full // ((1 << (1 << i)) + 1) for i in range(n)]
    variables = [full ^ low for low in lower]
    hc = full
    for a, b in zip(variables, variables[1:]):
        hc &= full ^ (a & b)
    weights = [bytearray((size + 7) // 8) for _ in range(n + 1)]
    for index in range(size):
        weights[index.bit_count()][index // 8] |= 1 << (index % 8)
    return full, lower, variables, hc, [int.from_bytes(w, "little") for w in weights]


def transform(bits: int, lower: list[int]) -> int:
    for i, low in enumerate(lower):
        bits ^= (bits & low) << (1 << i)
    return bits


def source(index: int, n: int) -> tuple[int, ...]:
    return tuple(1 if (index >> i) & 1 else 2 for i in range(n))


def independent_transform_control(bits: int, lower: list[int]) -> None:
    size = 1 << len(lower)
    values = [(bits >> i) & 1 for i in range(size)]
    stride = 1
    while stride < size:
        for block in range(0, size, 2 * stride):
            for i in range(block, block + stride):
                values[i + stride] ^= values[i]
        stride *= 2
    packed = sum(value << i for i, value in enumerate(values))
    assert packed == transform(bits, lower)


def degree(anf: int, weights: list[int]) -> int:
    return next((d for d in range(len(weights) - 1, -1, -1) if anf & weights[d]), -1)


def run_length(n: int, control_length: int) -> dict:
    full, lower, variables, hc, weights = cube(n)
    all_results = []
    controls = {
        "scalar_scenario_rows": 0,
        "graph_word_tails": 0,
        "transform_columns": 0,
        "legal_rows": 0,
    }
    for tail in (2, 3):
        traces = []
        for k in range(n + 1):
            states = [
                (0, 0) if i < k else (full ^ z, z) for i, z in enumerate(variables)
            ]
            traces.append(bitsliced_trace_states(states, n, tail, full))
        # Exact survival mask including the source/extension junction.
        alive = hc
        previous_is_one = variables[-1]
        surviving = []
        for high, low in traces[0][0]:
            is_one = (full ^ high) & low
            alive &= high ^ low
            alive &= full ^ (previous_is_one & is_one)
            surviving.append(alive)
            previous_is_one = is_one
        legal = [
            surviving[j] if tail == 2 else surviving[j + 1] if j + 1 < 2 * n else 0
            for j in range(2 * n)
        ]
        edges, alpha_edges = [], []
        for j in range(2 * n):
            row, arow = [], []
            for k in range(n):
                left, right = traces[k][1][j], traces[k + 1][1][j]
                diffs = [a ^ b for a, b in zip(left, right)]
                edge = diffs[0] | diffs[1] | diffs[2]
                forced_diff = (traces[k][0][j][0] ^ traces[k + 1][0][j][0]) | (
                    traces[k][0][j][1] ^ traces[k + 1][0][j][1]
                )
                assert forced_diff & (full ^ edge) == 0
                row.append(edge)
                arow.append(diffs[0])
            edges.append(row)
            alpha_edges.append(arow)
        if n <= control_length:
            for index in range(1 << n):
                word = source(index, n)
                for k in range(n + 1):
                    extension, steps = forced_trace((0,) * k + word[k:], tail)
                    for j, step in enumerate(steps):
                        assert scenario_state(traces[k][0][j], index) == extension[j]
                        assert scenario_affine(traces[k][1][j], index) == (
                            step.affine.alpha,
                            step.affine.beta,
                            step.affine.gamma,
                        )
                        controls["scalar_scenario_rows"] += 1
                if index & (index << 1) == 0:
                    graph, survival = zero_prefix_bitsliced_graph(word, tail)
                    original = tuple(scenario_state(v, index) for v in traces[0][0])
                    assert survival == hard_core_extension_length(word, original)
                    for j in range(2 * n):
                        assert ((legal[j] >> index) & 1) == int(
                            j < survival and (tail == 2 or j + 1 < survival)
                        )
                        if j < survival:
                            assert graph[j] == {
                                k for k in range(n) if (edges[j][k] >> index) & 1
                            }
                    controls["graph_word_tails"] += 1
        rows = []
        failures = []
        for j in range(2 * n):
            support = 0
            for edge in edges[j][j:]:
                support |= edge
            bad = legal[j] & (full ^ support)
            if bad:
                index = (bad & -bad).bit_length() - 1
                failures.append(
                    {
                        "word": "".join(map(str, source(index, n))),
                        "tail": tail,
                        "row": j,
                    }
                )
            controls["legal_rows"] += legal[j].bit_count()
            if j >= n:
                continue
            predicates = {
                "edge": edges[j][j],
                "alpha_edge": alpha_edges[j][j],
                "suffix_support": support,
                "legal": legal[j],
                "legal_edge": legal[j] & edges[j][j],
            }
            result = {"j": j, "legal_words": legal[j].bit_count()}
            for name, bits in predicates.items():
                anf = transform(bits, lower)
                # Independent-set coefficients use only hard-core evaluations.
                hc_anf = anf & hc
                assert transform(hc_anf, lower) & hc == bits & hc
                if n <= control_length:
                    independent_transform_control(bits, lower)
                    controls["transform_columns"] += 1
                d = degree(hc_anf, weights)
                top = hc_anf & weights[d] if d >= 0 else 0
                first_top = (top & -top).bit_length() - 1 if top else None
                result[name] = {
                    "cube_degree": degree(anf, weights),
                    "hc_degree": d,
                    "hc_top_monomial": first_top,
                }
                if name == "edge" and d > 2:
                    quadratic = hc_anf & (weights[0] | weights[1] | weights[2])
                    disagreement = (bits ^ transform(quadratic, lower)) & hc
                    # Prefer a legal witness; report the exact scope either way.
                    candidates = disagreement & legal[j] or disagreement
                    index = (candidates & -candidates).bit_length() - 1
                    result[name]["quadratic_truncation_witness"] = {
                        "word": "".join(map(str, source(index, n))),
                        "legal": bool((legal[j] >> index) & 1),
                        "actual": (bits >> index) & 1,
                        "quadratic": (transform(quadratic, lower) >> index) & 1,
                    }
            rows.append(result)
        all_results.append({"tail": tail, "rows": rows, "c3_failures": failures})
    return {"n": n, "controls": controls, "tails": all_results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-length", type=int, default=14)
    parser.add_argument("--control-length", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if (
        not 1 <= args.max_length <= 20
        or not 0 <= args.control_length <= args.max_length
    ):
        parser.error("require 1<=max-length<=20 and 0<=control-length<=max-length")
    results = []
    for n in range(1, args.max_length + 1):
        result = run_length(n, args.control_length)
        results.append(result)
        fields = []
        for tail_result in result["tails"]:
            rows = tail_result["rows"]
            fields.append(
                {
                    "tail": tail_result["tail"],
                    **{
                        key: [
                            max(r[key]["cube_degree"] for r in rows),
                            max(r[key]["hc_degree"] for r in rows),
                        ]
                        for key in (
                            "edge",
                            "alpha_edge",
                            "suffix_support",
                            "legal_edge",
                        )
                    },
                    "failures": tail_result["c3_failures"],
                }
            )
        print(
            json.dumps(
                {"n": n, "max_degrees_cube_hc": fields, "controls": result["controls"]}
            ),
            flush=True,
        )
    files = [Path(__file__)] + [
        Path(__file__).with_name(name)
        for name in (
            "constant_tail_bitsliced_derivative.py",
            "constant_tail_zero_prefix_bitsliced.py",
            "constant_tail_scale.py",
            "constant_tail_ordered_matching.py",
            "dyadic_periodicity_analyzer.py",
        )
    ]
    args.output.write_text(
        json.dumps(
            {
                "encoding": "z_i=[W_i=1]; zero degree=-1",
                "source_sha256": {
                    p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files
                },
                "results": results,
            },
            indent=2,
        )
        + "\n"
    )
    if any(t["c3_failures"] for r in results for t in r["tails"]):
        raise SystemExit("C3 COUNTEREXAMPLE: inspect output")


if __name__ == "__main__":
    main()
