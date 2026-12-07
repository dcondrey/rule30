"""Exact actual-guard applicability from two fixed one-hot H cycles.

No singleton row or growing query sequence is generated.  The two parity
checks cover every later N because every full cycle edge is verified.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def H(value: int) -> int:
    return (value >> 2) ^ ((value >> 1) | value)


def scalar_H(value: int) -> int:
    output = 0
    for i in range(value.bit_length()):
        a, b, c = ((value >> (i + j)) & 1 for j in range(3))
        output |= (c ^ (b | a)) << i
    return output


CORES = {5: [32, 56, 50, 55], 6: [64, 112, 100, 111]}


def core_at(k: int, time: int) -> int:
    if time < 0 or k not in CORES:
        raise ValueError("only the two certified cores at nonnegative times")
    states = CORES[k]
    return states[time if time < 2 else 2 + ((time - 2) & 1)]


def edge_bit(k: int, time: int) -> int:
    if not 0 <= k <= 6:
        raise ValueError("this fixed certificate supplies only edge indices0..6")
    return (core_at(6, time) >> (6 - k)) & 1


def verify() -> dict:
    cycle_edges = []
    for k, states in CORES.items():
        assert states[0] == 1 << k and len(set(states)) == 4
        assert all(value.bit_length() == k + 1 for value in states)
        for time, value in enumerate(states):
            following = states[time + 1] if time < 3 else states[2]
            assert H(value) == scalar_H(value) == following
            cycle_edges.append({"k": k, "time": time, "input": value,
                                "output": following, "cycle_closing_edge": time == 3})
        assert core_at(k, 2) & 1 == 0 and core_at(k, 3) & 1 == 1
    # Exact right-shift compatibility on every retained transition.
    for time in range(4):
        assert core_at(6, time) >> 1 == core_at(5, time)
        assert H(core_at(6, time)) >> 1 == H(core_at(5, time))

    obstructions = []
    for e, k, threshold in ((0, 6, 6), (1, 5, 4)):
        assert k >= 3 + 2 * e and k <= threshold + e
        parity_checks = []
        for parity in (0, 1):
            N = threshold + ((parity - threshold) & 1)
            actual = core_at(k, N) & 1
            required = 1 ^ ((N + e - k) & 1)
            assert actual == parity and required == (parity ^ 1)
            parity_checks.append({"N_parity": parity, "cycle_representative_N": N,
                                  "actual_edge_bit": actual, "required_guard_bit": required})
        obstructions.append({"readout_bit_e": e, "edge_index_k": k,
                             "all_N_at_least": threshold, "both_parities": parity_checks})

    small = []
    for N in range(2, 6):
        for e in (0, 1):
            width = N - 2 - e
            if width <= 0:
                small.append({"N": N, "e": e, "width": width,
                              "status": "outside_positive_width_theorem"})
                continue
            guards = []
            for k in range(3 + 2 * e, N + e + 1):
                actual = edge_bit(k, N)
                required = 1 ^ ((N + e - k) & 1)
                guards.append({"k": k, "actual": actual, "required": required})
            passes = all(row["actual"] == row["required"] for row in guards)
            assert passes == (e == 0 and N in (3, 4))
            small.append({"N": N, "e": e, "width": width, "guard_bits": guards,
                          "status": "guard_holds" if passes else "guard_fails"})
    root = Path(__file__).resolve().parents[2]
    sources = [Path(__file__).resolve(),
               root / "docs/rule30/RESULTS-p3-actual-alternating-guard.md",
               root / "docs/rule30/RESULTS-p3-actual-b-query.md",
               root / "docs/rule30/RESULTS-p3-triangular-core-power.md"]
    return {"status": "PASS",
            "scope": "All-length classification of the specific full-observation alternating1 guard; no general pruning or P3 impossibility theorem",
            "complete_cores": {str(k): {"states": states, "transient": 2, "period": 2}
                               for k, states in CORES.items()},
            "checked_cycle_edges": cycle_edges, "universal_obstructions": obstructions,
            "small_remaining_cases": small,
            "complete_positive_width_classification": "guard holds iff e=0 and N is3 or4",
            "probe_provenance": "The initially fixed k3..10, width<=11 discriminator reduced to these two decisive certificates; no larger window was pursued",
            "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                               for path in sources}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-actual-alternating-guard.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "decisive_core_cycle_edges": len(result["checked_cycle_edges"]),
                      "positive_width_exceptions": [{"e": 0, "N": 3}, {"e": 0, "N": 4}]}))
