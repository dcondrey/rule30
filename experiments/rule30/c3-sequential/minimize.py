"""Exact finite-length residual automata for full-affine C3 predicates.

The input is W, read in source order, with n, tail and queried row fixed.
Counts are finite lower bounds, never an extrapolated unbounded-state theorem.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
KERNEL = HERE.parent / "p1-period2-invariant"
sys.path.insert(0, str(KERNEL))
from constant_tail_bitsliced_derivative import bitsliced_trace_states
from constant_tail_ordered_matching import forced_trace
from constant_tail_zero_prefix_bitsliced import zero_prefix_bitsliced_graph


def truth(bits, n):
    return np.unpackbits(
        np.frombuffer(bits.to_bytes(((1 << n) + 7) // 8, "little"), dtype=np.uint8),
        bitorder="little",
    )[: 1 << n]


def minimal(values, n, check=False):
    """Equivalent prefixes have identical residual functions of remaining bits.

    values[mask] uses input bit i at (mask >> i)&1. Bottom-up ordered
    decision diagram reduction, retaining layers (length is given for free).
    """
    ids = values.astype(np.int32)
    counts = [0] * (n + 1)
    counts[n] = len(np.unique(ids))
    for d in range(n - 1, -1, -1):
        half = 1 << d
        pairs = np.column_stack((ids[:half], ids[half:]))
        unique, ids = np.unique(pairs, axis=0, return_inverse=True)
        counts[d] = len(unique)
    if check:
        for d in range(n + 1):
            # Independent direct residual truth tables, no recursive IDs.
            explicit = values.reshape((-1, 1 << d)).T
            assert counts[d] == len({tuple(row) for row in explicit})
    return {"by_cut": counts, "maximum": max(counts), "sum_over_layers": sum(counts)}


def variable_masks(n):
    full = (1 << (1 << n)) - 1
    return full, [full ^ (full // ((1 << (1 << i)) + 1)) for i in range(n)]


def run(n, control_length):
    start = time.monotonic()
    full, z = variable_masks(n)
    records = []
    checked_graphs = checked_scalar_rows = 0
    # A full cube of valid hard-core inputs: even sites fixed to symbol 2.
    free = list(range(1, n, 2))
    hc_indices = np.zeros(1 << len(free), dtype=np.int64)
    masks = np.arange(len(hc_indices), dtype=np.int64)
    for bit, site in enumerate(free):
        hc_indices |= ((masks >> bit) & 1) << site
    for tail in (2, 3):
        traces = [
            bitsliced_trace_states(
                [(0, 0) if i < k else (full ^ v, v) for i, v in enumerate(z)],
                n,
                tail,
                full,
            )
            for k in range(n + 1)
        ]
        raw = []
        for j in range(2 * n):
            edges = []
            for k in range(n):
                delta = [a ^ b for a, b in zip(traces[k][1][j], traces[k + 1][1][j])]
                edge = delta[0] | delta[1] | delta[2]
                forced = (traces[k][0][j][0] ^ traces[k + 1][0][j][0]) | (
                    traces[k][0][j][1] ^ traces[k + 1][0][j][1]
                )
                assert forced & (full ^ edge) == 0
                edges.append(edge | forced)
            raw.append(edges)
        if n <= control_length:
            for mask in range(1 << n):
                word = tuple(1 if (mask >> i) & 1 else 2 for i in range(n))
                for k in range(n + 1):
                    extension, steps = forced_trace((0,) * k + word[k:], tail)
                    for j in range(2 * n):
                        expected = steps[j].affine
                        assert tuple((v >> mask) & 1 for v in traces[k][1][j]) == (
                            expected.alpha,
                            expected.beta,
                            expected.gamma,
                        )
                        assert (
                            2 * ((traces[k][0][j][0] >> mask) & 1)
                            + ((traces[k][0][j][1] >> mask) & 1)
                            == extension[j]
                        )
                        checked_scalar_rows += 1
                if mask & (mask << 1) == 0:
                    graph, survival = zero_prefix_bitsliced_graph(word, tail)
                    for j in range(survival):
                        assert graph[j] == {
                            k for k, edge in enumerate(raw[j]) if (edge >> mask) & 1
                        }
                    checked_graphs += 1
        for j in range(n):
            h = 0
            for edge in raw[j][j:]:
                h |= edge
            record = {"tail": tail, "row": j}
            for name, bits in (("E", raw[j][j]), ("H", h)):
                values = truth(bits, n)
                record[name] = minimal(values, n, n <= 7)
                record[name + "_hc_subcube"] = minimal(
                    values[hc_indices], len(free), n <= 9
                )
                record[name + "_truth_sha256"] = hashlib.sha256(
                    np.packbits(values, bitorder="little").tobytes()
                ).hexdigest()
            records.append(record)
    # High degree by itself is a vacuous control: n-way AND takes two states.
    conjunction = np.zeros(1 << n, dtype=np.uint8)
    conjunction[-1] = 1
    control = minimal(conjunction, n, n <= 7)
    assert control["maximum"] <= 2
    out = {
        "n": n,
        "records": records,
        "scalar_scenario_rows": checked_scalar_rows,
        "frozen_graph_word_tails": checked_graphs,
        "and_control": control,
        "seconds": time.monotonic() - start,
    }
    print(
        json.dumps(
            {
                "n": n,
                "E": max(r["E"]["maximum"] for r in records),
                "H": max(r["H"]["maximum"] for r in records),
                "E_hc": max(r["E_hc_subcube"]["maximum"] for r in records),
                "seconds": out["seconds"],
            }
        ),
        flush=True,
    )
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--lengths", nargs="+", type=int, default=list(range(1, 19)) + [20, 22]
    )
    parser.add_argument("--control-length", type=int, default=5)
    args = parser.parse_args()
    result = {
        "model": "fixed n, tail, row; source-order deterministic read-once branching program; raw E and H",
        "state_cap": 1000000,
        "lengths": [],
        "source_sha256": {},
    }
    for name in (
        "constant_tail_bitsliced_derivative.py",
        "constant_tail_zero_prefix_bitsliced.py",
        "constant_tail_ordered_matching.py",
    ):
        result["source_sha256"][name] = hashlib.sha256(
            (KERNEL / name).read_bytes()
        ).hexdigest()
    for n in args.lengths:
        result["lengths"].append(run(n, args.control_length))
        cap = any(
            r[key]["sum_over_layers"] > result["state_cap"]
            for r in result["lengths"][-1]["records"]
            for key in ("E", "H")
        )
        result["stop_reason"] = "state_cap" if cap else "finite_requested_lengths"
        (HERE / "results.json").write_text(json.dumps(result, indent=2) + "\n")
        if cap:
            break


if __name__ == "__main__":
    main()
