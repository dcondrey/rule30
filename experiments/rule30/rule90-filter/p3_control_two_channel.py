"""Control replay of the two-channel blocking step (RESULTS-p3-b-two-channel-block.md).

For each rule p XOR g(q, r): run the output-driven Mealy machine K twice
(B then B) over random base-four digit strings and count the distinct
carrier pairs (state of pass 1, state of pass 2) at even digit positions,
starting from the fixed boundary (B, B).  Also test whether the 2-adic map B
(and hence B squared) is affine over F2, which is what lets a bounded
renormalization close for the linear controls.

Run: uv run --no-project python experiments/rule30/rule90-filter/p3_control_two_channel.py
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from p3_control_mealy import G, PREC, RULES, run_mealy, state_signature


def main() -> None:
    rng = random.Random(7)
    report = {}
    for rule in (30, 90, 150, 210):
        sigs = {e: state_signature(rule, e) for e in range(4)}
        canon = {e: min(f for f in range(4) if sigs[f] == sigs[e]) for e in range(4)}
        carriers: set[tuple[int, int]] = set()
        for _ in range(400):
            digits = [rng.randrange(4) for _ in range(64)]
            out1, st1 = run_mealy(rule, 1, digits)
            out2, st2 = run_mealy(rule, 1, out1)
            for k in range(0, 64, 2):
                carriers.add((canon[st1[k]], canon[st2[k]]))
        # affineness of B = G XOR 1 over F2 (B(x)+B(y)+B(x+y)+B(0) == 0)
        fails = 0
        for _ in range(300):
            x, y = rng.getrandbits(PREC), rng.getrandbits(PREC)
            m = (1 << (PREC - 2)) - 1
            if ((G(rule, x) ^ G(rule, y) ^ G(rule, x ^ y) ^ G(rule, 0)) & m) != 0:
                fails += 1
        report[rule] = {
            "distinct_states": len(set(canon.values())),
            "reachable_carriers_from_BB": len(carriers),
            "carriers": sorted(carriers),
            "B_affine_over_F2": fails == 0,
            "affine_test_failures": fails,
        }
        print(rule, report[rule])
    out = Path(__file__).with_name("p3_control_two_channel.json")
    out.write_text(json.dumps(report, indent=1) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
