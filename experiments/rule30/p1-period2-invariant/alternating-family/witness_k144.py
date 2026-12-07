#!/usr/bin/env python3
"""Witness for the failed pre-registered bound: k_E(3) at k = 144 through psi() directly.

Prints, for k = 144 and the next residue-mate k = 368 (period 224 of k_E(3)),
the first eight forced symbols, the first eight cut cells T[2k+j][2k], the
defect word prefix, and k_E(2), k_E(3), n + 2.  Not part of the proof script;
it only exhibits the witness psi_alternating_proof.py reports.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from psi_kernel import Endpoint, psi  # noqa: E402

for k in (144, 368, 5):
    q, d = psi((1, 2) * k)
    e = Endpoint()
    for x in (1, 2) * k:
        e.append(x)
    cuts = []
    for s in q[:8]:
        _, dia = e.peek(s)
        cuts.append(dia[2 * k])
        e.append(s)
    kE3 = next((j for j, b in enumerate(d) if b != 1), len(d))
    kE2 = next((j for j, b in enumerate(d) if b != 0), len(d))
    print(f"k={k} n={2*k} Q[:8]={''.join(map(str, q[:8]))} cuts[:8]={cuts} defect[:12]={''.join(map(str, d[:12]))} kE2={kE2} kE3={kE3} n+2={2*k+2}")
