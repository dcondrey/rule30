"""Independent finite index controls for dyadic entry coherence.

Claim card: all dimensions and unbounded times are handled by the written
unary-map induction and divisibility proof. This script checks only eight
chosen characteristic contexts, two endpoint parities, the j=0 exception,
and the exact left-frame/gate coordinates. It does not estimate correlations
or infer an asymptotic claim from a census. Numbered Rule 30 gates and a
packed moving-frame implementation evolve the same singleton independently.
Default is read-only; --write-receipt is reserved for the frozen report.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPORT = HERE / "RESULTS-ENTRY-COHERENCE.md"
DEPENDENCIES = [
    ROOT / "experiments/rule30/one-way-rise-wave/RESULTS.md",
    ROOT / "docs/rule30/RESULTS-p2/RESULTS-p2-sparse-difference-correlations.md",
]


def require(test: bool, message: str) -> None:
    if not test:
        raise AssertionError(message)


def gate(left: int, center: int, right: int) -> int:
    return (30 >> (4 * left + 2 * center + right)) & 1


def entry_controls() -> dict:
    for a, b, c in itertools.product((0, 1), repeat=3):
        require(gate(a, b, c) == (a ^ (b | c)), "left-frame gate mismatch")
    unary_cases = 0
    for mapping in itertools.product((0, 1), repeat=2):
        for start in (0, 1):
            require(mapping[mapping[mapping[start]]] == mapping[start],
                    "one-block unary-map period argument failed")
            unary_cases += 1

    rows, packed = [{0}], 1
    for time in range(34):
        unpacked = {j - time for j in range(packed.bit_length())
                    if (packed >> j) & 1}
        require(rows[time] == unpacked, "independent singleton rows disagree")
        if time < 33:
            old = rows[time]
            rows.append({i for i in range(min(old) - 1, max(old) + 2)
                         if gate(int(i - 1 in old), int(i in old), int(i + 1 in old))})
            packed = (packed << 2) ^ ((packed << 1) | packed)

    def x(site: int, time: int) -> int:
        return int(site in rows[time])

    def v(depth: int, time: int) -> int:
        return x(depth - time, time)

    period_checks = 0
    for depth in range(5):
        period, onset = 1 << depth, (1 << depth) - 1
        for time in (onset, onset + 1):
            require([v(d, time) for d in range(depth + 1)] ==
                    [v(d, time + period) for d in range(depth + 1)],
                    "finite-prefix period control failed")
            period_checks += 1

    contexts = [(1, 0, 0), (1, 1, 0), (2, 1, 0), (2, 2, 1),
                (3, 3, 1), (3, 4, 1), (6, 31, 1), (6, 32, 1)]
    entries = state_checks = gate_checks = coherence_checks = 0
    j0_rejections = wrong_gate_rejections = 0
    witnesses = []
    for m, t, length in contexts:
        h = (1 << (m - 1)) - 1
        require(t >= h and t >= 2 * length, "test context outside its domain")
        kappa, parity = t // 2, t % 2
        histories = []
        for j in range(m):
            age = (1 << j) - 1
            entry = (t - age + 1) // 2
            require(0 <= entry <= t, "entry outside characteristic")
            require(all(x(-t + r, r + age) == 0 for r in range(entry)),
                    "entry was not the first occupied site")
            require(x(-t + entry, entry + age) == 1, "first entry is not one")
            if j == 0:
                require(entry == kappa + parity, "zeroth entry formula failed")
                base, depth = kappa + parity, parity
            else:
                require(entry == kappa + 1 - (1 << (j - 1)),
                        "positive-index entry formula failed")
                base, depth = kappa + (1 << (j - 1)), 1 - parity
            require(base == entry + age and depth == 2 * entry + age - t,
                    "entry time/depth mismatch")
            require(entry + length <= t, "history passed its center endpoint")
            bits, gates = [], []
            for ell in range(length + 1):
                site, time = -t + entry + ell, base + ell
                bit = x(site, time)
                require(bit == v(depth + 2 * ell, time), "state coordinate failed")
                bits.append(bit)
                state_checks += 1
                if ell < length:
                    direct = x(site + 1, time) | x(site + 2, time)
                    framed = v(depth + 2 * ell + 1, time) | v(depth + 2 * ell + 2, time)
                    require(direct == framed, "gate coordinates failed")
                    require(x(site + 1, time + 1) == (bit ^ direct),
                            "characteristic XOR update failed")
                    require(x(site + 1, time + 1) ==
                            gate(bit, x(site + 1, time), x(site + 2, time)),
                            "literal Rule 30 gate failed")
                    wrong = v(depth + 2 * ell, time) | v(depth + 2 * ell + 1, time)
                    wrong_gate_rejections += wrong != direct
                    gates.append(direct)
                    gate_checks += 1
            histories.append({"j": j, "r_j": entry, "entry_age": base,
                              "entry_depth": depth, "states": bits, "gates": gates})
            entries += 1
        depth_bound = 2 * length + 1
        threshold = max(h, 2 * length, (1 << (depth_bound + 1)) - 2)
        if t >= threshold:
            selected = histories[depth_bound + 1:]
            if len(selected) >= 2:
                require(all((row["states"], row["gates"]) ==
                            (selected[0]["states"], selected[0]["gates"])
                            for row in selected), "coherent history words differ")
                coherence_checks += 1
                j0_rejections += histories[0]["states"] != selected[0]["states"]
                for ell in range(length + 1):
                    spin_sum = sum(1 - 2 * row["states"][ell] for row in histories)
                    require(spin_sum ** 2 >= max(0, m - 4 * length - 4) ** 2,
                            "aligned energy lower bound failed")
                witnesses.append({"m": m, "t": t, "L": length,
                                  "selected_histories": [histories[0]] + selected})
    require(coherence_checks == 2 and j0_rejections == 2,
            "zeroth-copy negative control was not exercised at both parities")
    require(wrong_gate_rejections > 0, "wrong gate shift was not detected")
    return {"numbered_local_gates": 8, "unary_map_value_checks": unary_cases,
            "independently_matched_singleton_rows": len(rows),
            "prefix_period_checks": period_checks, "characteristic_contexts": len(contexts),
            "first_entries": entries, "state_indices": state_checks,
            "gate_indices_and_updates": gate_checks, "coherence_contexts": coherence_checks,
            "zeroth_copy_rejections": j0_rejections,
            "wrong_gate_shift_rejections": wrong_gate_rejections, "witnesses": witnesses}


def fingerprint(path: Path) -> dict:
    return {"path": str(path.relative_to(ROOT)),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    source = fingerprint(REPORT)
    if args.report_sha:
        require(source["sha256"] == args.report_sha, "report changed after review")
    result = {
        "status": "PASS",
        "scope": "Written all-width induction plus finite index controls; no center-energy estimate.",
        "source": source, "checker": fingerprint(Path(__file__).resolve()),
        "dependencies": [fingerprint(path) for path in DEPENDENCIES],
        "controls": entry_controls(),
    }
    encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.write_receipt:
        (HERE / "entry-coherence-verification.json").write_text(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
