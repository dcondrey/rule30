"""Exact obstruction to the fixed-high-row c=1, epsilon=1/8 proposal.

The unrestricted original-ancestor inequality is not refuted. A first-scan
affine-rank identity counts every low row with the specified original high
row. A scalar engine and the unchanged frozen bit-plane oracle replay the
four effective originals through every guard, including death. No original
frontier census or search is performed by this verifier.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
import hashlib
import importlib.util
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ORACLE = HERE / "panel/cert33.py"
R, HOLE = 46735, 17197
EXPECTED = ("1100000000000111110000", "00", "", "")


def load_oracle():
    spec = importlib.util.spec_from_file_location("sparse_high_cert33", ORACLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.direct_step


def affine_terminal(high):
    """Return visible positions, constants (u,v), and coefficients of u.

    Every visible low bit has coefficient one in terminal v. Its coefficient
    in terminal u is the parity of original high zeros at or after its site.
    This computes the proposed formula from the high row alone, without Z.
    """
    visible = [0] + [i for i in range(1, len(high)) if not high[i - 1]]
    prefix_parity = constant_u = 0
    for a in high:
        constant_u ^= 1 if a else prefix_parity
        prefix_parity ^= a
    constant_v = prefix_parity ^ high[-1]
    zero_parity = 0
    suffix = [0] * len(high)
    for i in reversed(range(len(high))):
        zero_parity ^= 1 ^ high[i]
        suffix[i] = zero_parity
    return visible, constant_u, constant_v, [suffix[i] for i in visible]


def rank_controls(oracle, deadline):
    """Check the new first-scan formula; no later trajectories are counted."""
    high_rows = assignments = 0
    rank_distribution = Counter()
    for r in range(1, 8):
        for tail in product((0, 1), repeat=r - 1):
            if time.monotonic() > deadline:
                raise RuntimeError("Time cap in affine first-scan controls")
            high = (1,) + tail
            visible, cu, cv, coefficients = affine_terminal(high)
            k = len(visible)
            lanes = 1 << k
            one = (1 << lanes) - 1
            a = [one if x else 0 for x in high]
            b = [0] * r
            for j, site in enumerate(visible):
                b[site] = sum(((case >> j) & 1) << case for case in range(lanes))
            aa, bb, _, _ = oracle(a, b, one)
            outcomes = Counter()
            for case in range(lanes):
                u, v = cu, cv
                for j, coefficient in enumerate(coefficients):
                    bit = (case >> j) & 1
                    u ^= coefficient & bit
                    v ^= bit
                assert (u, v) == ((aa[-2] >> case) & 1, (bb[-2] >> case) & 1)
                outcomes[u, v] += 1
            rank = 2 if len(set(coefficients)) == 2 else 1
            assert rank == (2 if k >= 2 else 1)
            assert len(outcomes) == 1 << rank
            assert set(outcomes.values()) == {1 << (k - rank)}
            high_rows += 1
            assignments += lanes
            rank_distribution[rank] += 1
    assert high_rows == 127 and assignments == 1458
    return {"original_high_rows": high_rows, "visible_low_assignments": assignments,
            "original_lengths": [1, 7], "first_scan_only": True,
            "affine_ranks": dict(sorted(rank_distribution.items()))}


def scalar_scan(word):
    """Ordinary symbol representation, returning even a failed bulk scan."""
    u = v = previous = 0
    output = bytearray()
    for symbol in word:
        high, low = divmod(symbol, 2)
        v ^= previous | low
        u ^= v | high
        output.append(2 * u + v)
        previous = high
    return output, u, v


def canonical(case):
    word = bytearray([2]) * R
    word[0] |= case & 1
    word[HOLE] = 0
    word[HOLE + 1] |= (case >> 1) & 1
    return word


def replay_scalar(case, deadline):
    word, tape, records = canonical(case), "", []
    for attempt in range(1, 81):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap in scalar replay")
        output, u, v = scalar_scan(word)
        records.append({"attempt": attempt, "input_length": len(word),
                        "terminal_pair": [u, v], "guard": u == v,
                        "bulk_sha256": hashlib.sha256(output).hexdigest()})
        if u != v:
            return {"case": case, "origin_low": case & 1,
                    "low_after_high_zero": (case >> 1) & 1,
                    "complete_successful_tape": tape, "attempts": records}
        tape += str(v)
        output.append(3 - v)
        word = output
    raise RuntimeError("Lifetime cap; no mortality conclusion")


def replay_oracle(records, oracle, deadline):
    """All four effective choices in independent bit planes, full live mask."""
    one = 15
    a, b = [one] * R, [0] * R
    a[HOLE], b[0], b[HOLE + 1] = 0, 10, 12
    live, attempts, tapes = one, 0, [""] * 4
    for j in range(80):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap in frozen-oracle replay")
        a, b, guards, scalar = oracle(a, b, one)
        for case in range(4):
            bit = 1 << case
            if not live & bit:
                continue
            expected = records[case]["attempts"][j]
            bulk = bytes(2 * ((x >> case) & 1) + ((y >> case) & 1)
                         for x, y in zip(a[:-1], b[:-1]))
            assert len(bulk) == expected["input_length"]
            assert hashlib.sha256(bulk).hexdigest() == expected["bulk_sha256"]
            assert [((a[-2] >> case) & 1), ((b[-2] >> case) & 1)] == expected["terminal_pair"]
            assert bool(guards & bit) == expected["guard"]
            attempts += 1
            if guards & bit:
                tapes[case] += str(int(bool(scalar & bit)))
        live &= guards
        if not live:
            assert tuple(tapes) == EXPECTED
            return {"bit_plane_calls": j + 1, "actual_original_update_attempts": attempts,
                    "complete_successful_tapes": tapes,
                    "every_guard_and_entire_bulk_output_compared": True}
    raise RuntimeError("Oracle lifetime cap; no mortality conclusion")


def erasure_controls(records, oracle):
    """Change erased low bits densely and compare the entire first image."""
    high = [1] * R
    high[HOLE] = 0
    for pattern in ("all_one", "alternating"):
        low = [1 if pattern == "all_one" else i % 2 for i in range(R)]
        low[0] = low[HOLE + 1] = 0
        a, b, alive, scalar = oracle(high, low, 1)
        bulk = bytes(2 * x + y for x, y in zip(a[:-1], b[:-1]))
        assert alive == scalar == 1
        assert hashlib.sha256(bulk).hexdigest() == records[0]["attempts"][0]["bulk_sha256"]
    return 2


def main():
    started = time.monotonic()
    deadline = started + 60
    oracle = load_oracle()
    controls = rank_controls(oracle, deadline)
    records = [replay_scalar(case, deadline) for case in range(4)]
    assert tuple(row["complete_successful_tape"] for row in records) == EXPECTED
    independent = replay_oracle(records, oracle, deadline)
    erased_controls = erasure_controls(records, oracle)
    high = [1] * R
    high[HOLE] = 0
    visible, cu, cv, coefficients = affine_terminal(high)
    assert (visible, cu, cv, coefficients) == ([0, HOLE + 1], 1, 1, [1, 0])
    tape = EXPECTED[0]
    d = sum(x == y for x, y in zip(tape, tape[1:]))
    assert len(tape) == 22 and d == 18
    # Exact integer test; the proposed row-conditioned epsilon=1/8 fails.
    ratio8 = Fraction(2**d, 4**8)
    assert ratio8 == 4 and ratio8 > 1
    result = {
        "schema": "rule30.sparse-high-history-obstruction.v1", "complete": True,
        "scope": {"fixed_high_row_epsilon_one_eighth_c_one_refuted": True,
                  "unconditioned_one_bit_candidate_refuted": False,
                  "all_positive_conditional_rates_refuted": False,
                  "unrestricted_mortality_proved": False, "seed_reachability_claimed": False},
        "original_length": R, "original_high_zero_positions": [HOLE],
        "visible_original_low_positions": visible,
        "terminal_affine_formula": {"u_constant": cu, "v_constant": cv,
                                    "u_coefficients": coefficients, "v_coefficients": [1, 1]},
        "canonical_original_run_lengths": [[2, HOLE], [0, 1], [2, R - HOLE - 1]],
        "successful_tape": tape, "successful_steps": len(tape), "repeats": d,
        "original_low_rows_in_exact_conditional_class": {"base": 2, "exponent": R - 2},
        "all_original_low_rows": {"base": 2, "exponent": R},
        "conditional_probability": "1/4", "weighted_probability_eighth_power": str(ratio8),
        "necessary_c_one_conditional_epsilon_upper_bound": str(Fraction(2, d)),
        "this_subset_unconditioned_weight": {"base": 2, "exponent": d - R - 1},
        "affine_first_scan_controls": controls, "canonical_scalar_replays": records,
        "independent_frozen_oracle": independent, "dense_erased_low_bit_controls": erased_controls,
        "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in (Path(__file__).resolve(), ORACLE)}}
    (HERE / "sparse-high-history-obstruction.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "original_length": R, "successful_steps": len(tape),
                      "repeats": d, "conditional_probability": "1/4",
                      "eighth_power_weighted_ratio": str(ratio8),
                      "frozen_original_update_attempts": independent["actual_original_update_attempts"],
                      "elapsed_seconds": round(time.monotonic() - started, 3)}, indent=2))


if __name__ == "__main__":
    main()
