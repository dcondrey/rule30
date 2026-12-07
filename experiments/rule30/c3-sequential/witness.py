"""Explicit distinguishable-prefix certificate for the largest finite bound."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from minimize import bitsliced_trace_states, truth, variable_masks

HERE = Path(__file__).resolve().parent


def main():
    n, tail, row, cut = 22, 2, 2, 17
    full, z = variable_masks(n)
    traces = [
        bitsliced_trace_states(
            [(0, 0) if i < k else (full ^ v, v) for i, v in enumerate(z)], n, tail, full
        )
        for k in (row, row + 1)
    ]
    edge = 0
    for a, b in zip(traces[0][1][row], traces[1][1][row]):
        edge |= a ^ b
    for a, b in zip(traces[0][0][row], traces[1][0][row]):
        edge |= a ^ b
    values = truth(edge, n)
    # 32 suffix assignments, ordered by their 5-bit little-endian mask.
    matrix = values.reshape((1 << (n - cut), 1 << cut)).T
    packed = np.packbits(matrix, axis=1, bitorder="little").copy().view("<u4").ravel()
    residuals, prefixes = np.unique(packed, return_index=True)
    assert len(residuals) == 13207 and len(set(map(int, residuals))) == 13207
    path = HERE / "n22-distinguishable-prefixes.npz"
    np.savez_compressed(
        path, prefixes=prefixes.astype(np.uint32), residual_tables=residuals
    )
    out = {
        "n": n,
        "tail": tail,
        "row": row,
        "cut": cut,
        "distinct_residuals": len(residuals),
        "prefix_encoding": "bit i=1 iff W_i=1; otherwise W_i=2, i<17",
        "suffix_encoding": "bit s of residual_table is E_2 for suffix mask s on positions 17..21",
        "certificate_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "pair_separation": "For any two rows, any set bit of their residual-table XOR is a distinguishing common suffix.",
    }
    (HERE / "n22-witness.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
