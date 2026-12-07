"""Step 1d: finite-seed lower bounds for free residues that random rows leave unwitnessed at depth 400.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with numpy --with python-sat python -B seed_probe.py \
           WBITS T [free-witness.json] [out.json]

Every right seed of bit length at most WBITS (cell j = bit j-1) is simulated, bit-sliced, for T steps under the
canonical rotation from phase 0.  For each residue that free_witness.py left unwitnessed, the script records the last
time t <= T in the class at which some seed has x_1(t) different from the empty row's value.  A seed with x_1(t) = 1 - v
at time t rules out a certificate at every depth <= t (constancy is monotone along the class); a class with no such
seed is left open.  Writes seed-probe.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from cones import apply_rule_np

HERE = Path(__file__).resolve().parent
U = np.uint64


def probe(word, residues, wbits, T):
    p = len(word)
    n = 1 << wbits
    K = max(n // 64, 1)
    W = wbits + T + 3
    x = np.zeros((W, K), dtype=U)
    seeds = np.arange(n, dtype=np.uint64)
    for j in range(wbits):
        bits = ((seeds >> np.uint64(j)) & np.uint64(1)).astype(U)
        packed = np.zeros(K, dtype=U)
        for b in range(min(64, n)):
            packed |= bits[b::64][:K] << U(b)
        x[j + 1] = packed
    empty_mask = U(1)  # seed 0 is the empty row, bit 0 of word 0
    last = {r: None for r in residues}
    width = wbits + 2
    for t in range(T + 1):
        x[0, :] = ~U(0) if word[t % p] == "1" else U(0)
        if t % p in last:
            col = x[1]
            ev = int(col[0] & empty_mask)
            other = (~col) if ev else col
            if np.any(other):
                last[t % p] = t
        width = min(W - 1, width + 1)
        nx = np.zeros_like(x)
        nx[1:width] = apply_rule_np(30, x[0:width - 1], x[1:width], x[2:width + 1])
        x = nx
    return {str(r): v for r, v in last.items()}


def main():
    wbits, T = int(sys.argv[1]), int(sys.argv[2])
    src = sys.argv[3] if len(sys.argv) > 3 else "free-witness.json"
    out_path = HERE / (sys.argv[4] if len(sys.argv) > 4 else "seed-probe.json")
    und = json.loads((HERE / src).read_text())["undecided"]
    out = {}
    for w, rs in und.items():
        out[w] = probe(w, [int(r) for r in rs], wbits, T)
        print(w, out[w], flush=True)
    still = {w: [r for r, v in d.items() if v is None or v <= 400] for w, d in out.items()}
    still = {w: v for w, v in still.items() if v}
    summary = {"wbits": wbits, "T": T, "words": len(out), "residues_with_no_late_disagreement": still}
    print(json.dumps(summary))
    out_path.write_text(json.dumps({"date": "2026-10-07", "summary": summary, "last_disagreement": out}, indent=1) + "\n")


if __name__ == "__main__":
    main()
