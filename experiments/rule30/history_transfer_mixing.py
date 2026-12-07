"""Exact controls for the all-depth spatial mixing theorem.

The all-depth proof is algebraic. Finite graph traversals check its implementation;
they are not the proof of connectivity at arbitrary depth. A separate exact
maximum-principle certificate bounds every nine-symbol tape at every original
length, yielding the counting candidate for arbitrary tapes with at most six
repeats when combined with the preceding bounded-tape theorem.
"""

from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import graph, origin, signature


def local_elimination_controls():
    """Constant-size identities used in the connectivity induction."""
    def first_pair(p, high, low, a, b):
        v = low ^ (p | b)
        u = high ^ (v | a)
        return u, v

    base_high = base_low = 0
    for high, low, a in product(range(2), repeat=3):
        assert first_pair(0, high, low, a, 1) == first_pair(1, high, low, a, 1)
        base_high += 1
        for b in range(2):
            assert first_pair(0, high, low, a, b) == first_pair(0, high, low ^ 1, a, b ^ 1)
            base_low += 1

    def inverse_pair(h, ell, a, b):
        old_a = a ^ (ell | h)
        old_b = b ^ (old_a | ell)
        return old_a, old_b

    simultaneous = conditional = terminal = 0
    for a, b in product(range(2), repeat=2):
        x = inverse_pair(0, 0, a, b)
        y = inverse_pair(1, 0, a, b)
        assert y == (x[0] ^ 1, x[1] ^ 1)
        simultaneous += 1
    for b in range(2):
        x = inverse_pair(1, 0, 1, b)
        y = inverse_pair(1, 1, 1, b)
        assert x[0] == y[0] == 0 and x[1] ^ y[1] == 1
        conditional += 1
    # Simultaneous flip and a low-bit flip at high=0 connect all four pairs.
    reached = {(0, 0)}
    pending = [(0, 0)]
    while pending:
        a, b = pending.pop()
        neighbors = [(a ^ 1, b ^ 1)] + ([(a, b ^ 1)] if a == 0 else [])
        for pair in neighbors:
            if pair not in reached:
                reached.add(pair)
                pending.append(pair)
    assert len(reached) == 4
    for a in range(2):
        assert (a ^ (0 | 0)) ^ (a ^ (0 | 1)) == 1
        terminal += 1
    return {"origin_high_coalescences": base_high, "first_low_coalescences": base_low,
            "simultaneous_pair_flips": simultaneous, "conditional_low_flips": conditional,
            "pair_orbit_size": len(reached), "terminal_high_flips": terminal}


def graph_controls(max_depth, deadline):
    rows = []
    for n in range(1, max_depth + 1):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap reached; graph controls incomplete")
        delta, incoming = graph(n)
        assert int(delta[0, 0]) == 0

        def distances(edges):
            dist = [-1] * len(edges)
            dist[0] = 0
            queue = deque([0])
            while queue:
                q = queue.popleft()
                for following in edges[q]:
                    following = int(following)
                    if dist[following] < 0:
                        dist[following] = dist[q] + 1
                        queue.append(following)
            assert min(dist) >= 0
            return max(dist)

        rows.append({"temporal_depth": n, "states": len(delta),
                     "maximum_distance_from_zero": distances(delta),
                     "maximum_distance_to_zero": distances(incoming),
                     "zero_self_loop": True})
    return rows


def probability_envelope(deadline):
    """Sharp nine-symbol probability envelope, uniformly in original length."""
    n = 9
    delta, incoming = graph(n)
    targets = [("".join(map(str, tape)), signature(tape))
               for tape in product(range(2), repeat=n)]
    counts = np.zeros(len(delta), dtype=object)
    counts[origin(n, 0)] = counts[origin(n, 1)] = 1
    bound = Fraction(27, 2048)
    best, witness, checks = Fraction(0), None, 0
    for r in range(1, 17):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap reached; envelope certificate incomplete")
        total = 2 * 4 ** (r - 1)
        assert sum(counts) == total
        for tape, q in targets:
            count = int(counts[q] + counts[q + 1])
            ratio = Fraction(count, total)
            assert ratio <= bound, (r, tape, count)
            checks += 1
            if ratio > best:
                best = ratio
                witness = {"initial_length": r, "tape": tape, "ancestors": count,
                           "legal_original_frontiers": total}
        maximum = int(max(counts))
        ceiling = Fraction(maximum, 4 ** (r - 1))
        if ceiling <= bound:
            assert best == bound
            assert bound * 2**6 == Fraction(27, 32) < 1
            return {"tape_length": n, "probability_bound": str(bound),
                    "sharp_witness": witness, "finite_length_tape_checks": checks,
                    "tail_cutoff": r, "maximum_column_count_at_cutoff": maximum,
                    "tail_probability_ceiling": str(ceiling),
                    "all_original_lengths": True,
                    "all_longer_tapes_inherit_the_probability_bound": True}
        counts = counts[incoming].sum(axis=1)
    raise RuntimeError("No envelope cutoff by length 16; inconclusive")


def previous_certificate():
    path = HERE / "cumulative-history-transfer.json"
    artifact = json.loads(path.read_text())
    assert artifact["complete"]
    assert artifact["scope"]["max_tape_length"] == 9
    assert artifact["scope"]["all_original_lengths"]
    assert artifact["scope"]["proved_repeat_factor"] == "(2^24/24561)^(1/6)"
    for name, expected in artifact["source_sha256"].items():
        source = HERE / "panel/cert33.py" if name == "cert33.py" else HERE / name
        assert hashlib.sha256(source.read_bytes()).hexdigest() == expected
    # This checks provenance of the prior theorem, without rerunning its census
    # of coefficients or its separately verified ancestor family.
    return {"path": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "used_as_previously_proved_input": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-graph-depth", type=int, choices=range(1, 9), default=8)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--output", type=Path, default=HERE / "history-transfer-mixing.json")
    args = parser.parse_args()
    start = time.monotonic()
    deadline = start + args.seconds
    prior = previous_certificate()
    local = local_elimination_controls()
    graphs = graph_controls(args.max_graph_depth, deadline)
    envelope = probability_envelope(deadline)
    sources = (Path(__file__).resolve(), HERE / "cumulative_history_transfer.py")
    result = {
        "schema": "rule30.history-transfer-mixing.v1", "complete": True,
        "algebraic_theorems": {
            "all_depth_graphs_strongly_connected_and_aperiodic": True,
            "fixed_tape_probability_limit_as_original_length_grows": "4^(-n)",
            "explicit_spatial_cutoff": "R(n)=1+L*4^L, L=4^(n+1)-2",
            "probability_interval_for_r_at_least_cutoff": "[2/(2*4^n+1), 3/(2*4^n+1)]",
            "four_power_bound_for_r_at_least_cutoff": True,
            "epsilon_greater_than_two_impossible_even_with_fixed_prefactor": True,
            "unrestricted_mortality_proved": False,
            "unrestricted_counting_candidate_proved": False,
            "seed_reachability_claimed": False},
        "local_truth_tables": local, "finite_graph_controls": graphs,
        "nine_symbol_probability_envelope": envelope,
        "bounded_repeat_consequence": {
            "all_original_lengths": True, "all_tape_lengths": True,
            "max_repeats": 6, "bound": "|C_r(alpha)| * 2^D <= 2^(2r-1)",
            "previous_bounded_tape_theorem": prior},
        "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "finite_graph_depth": args.max_graph_depth,
                      "envelope_tail_cutoff": envelope["tail_cutoff"],
                      "envelope_probability": envelope["probability_bound"],
                      "bounded_repeat_theorem_max_D": 6,
                      "elapsed_seconds": round(time.monotonic() - start, 3),
                      "output": str(args.output)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
