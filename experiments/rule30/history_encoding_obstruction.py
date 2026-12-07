"""Exact original-word certificates against two proposed encoding mechanisms.

Thirty-nine unit-difference pairs obstruct coordinate projections to 32 bits.
Forty-two affinely independent originals obstruct 15 independent affine
constraints. Both use the same length-24, D=15 chronological ancestor class.
Neither statement refutes its counting inequality. Verification uses explicit
original words and the unchanged frozen oracle, with no BDD or SAT dependency.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
WITNESSES = HERE / "history-encoding-obstruction-witnesses.json"
ORACLE = HERE / "panel/cert33.py"
PREVIOUS = HERE / "weighted-history-endpoints.json"


def encode(word):
    """Free original bits: b0, a1, b1, ..., a_(r-1), b_(r-1)."""
    digits = tuple(map(int, word))
    assert digits and digits[0] in (2, 3) and all(0 <= x <= 3 for x in digits)
    value = digits[0] & 1
    for i, digit in enumerate(digits[1:], 1):
        value |= (digit >> 1) << (2*i - 1)
        value |= (digit & 1) << (2*i)
    return value


def binary_rank(vectors):
    """Exact row reduction, retaining the final pivot vectors for audit."""
    pivots = {}
    for vector in vectors:
        while vector:
            bit = vector.bit_length() - 1
            if bit in pivots:
                vector ^= pivots[bit]
            else:
                pivots[bit] = vector
                break
    return len(pivots), [str(pivots[i]) for i in sorted(pivots)]


def bit_name(bit):
    if bit == 0:
        return "b_0"
    return f"a_{(bit+1)//2}" if bit & 1 else f"b_{bit//2}"


def scalar_scan(word):
    u = v = previous_high = 0
    bulk = []
    for symbol in word:
        high, low = divmod(symbol, 2)
        v ^= previous_high | low
        u ^= v | high
        bulk.append(2*u + v)
        previous_high = high
    return tuple(bulk), u, v


def check_originals(originals, tape, deadline):
    """Full scalar replays and an independent frozen bit-plane replay."""
    trajectories = []
    for original in originals:
        word = tuple(map(int, original))
        records = []
        for scalar in map(int, tape):
            if time.monotonic() > deadline:
                raise RuntimeError("Time cap: no completed certificate")
            bulk, u, v = scalar_scan(word)
            assert u == v == scalar, (original, len(records), u, v, scalar)
            records.append((bulk, u, v))
            word = bulk + (3 - scalar,)
        bulk, u, v = scalar_scan(word)
        records.append((bulk, u, v))
        # Death is checked as an additional control, not needed for the obstruction.
        assert u != v, original
        trajectories.append(records)

    spec = importlib.util.spec_from_file_location("encoding_obstruction_cert33", ORACLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    one = (1 << len(originals)) - 1
    r = len(originals[0])
    a = [sum((int(word[i]) >> 1) << lane for lane, word in enumerate(originals))
         for i in range(r)]
    b = [sum((int(word[i]) & 1) << lane for lane, word in enumerate(originals))
         for i in range(r)]
    update_records = []
    for step in range(len(tape) + 1):
        a, b, guard, scalar = module.direct_step(a, b, one)
        expected_guard = one if step < len(tape) else 0
        assert guard == expected_guard
        if step < len(tape):
            assert scalar == (one if tape[step] == "1" else 0)
        for lane, original in enumerate(originals):
            bulk, u, v = trajectories[lane][step]
            decoded = tuple(2*((x >> lane) & 1) + ((y >> lane) & 1)
                            for x, y in zip(a[:-1], b[:-1]))
            assert decoded == bulk, (original, step)
            assert ((a[-2] >> lane) & 1, (b[-2] >> lane) & 1) == (u, v)
        update_records.append({"attempt": step + 1, "input_length": len(a) - 1,
                               "all_original_guards_pass": guard == one,
                               "all_original_guards_fail": guard == 0,
                               "entire_bulk_outputs_compared": len(originals)})
    return {"distinct_originals": len(originals), "successful_tape": tape,
            "frozen_bit_plane_calls": len(update_records),
            "individually_checked_update_attempts": len(originals) * len(update_records),
            "next_update_fails_for_every_witness": True, "updates": update_records}


def main():
    start = time.monotonic()
    data = json.loads(WITNESSES.read_text())
    r, tape = data["r"], data["tape"]
    bits = 2*r - 1
    d = sum(x == y for x, y in zip(tape, tape[1:]))
    assert (r, tape, bits, d) == (24, "00011100001111111100", 47, 15)
    originals = set(data["affine_independent_originals"])
    for pair in data["coordinate_pairs"]:
        originals.update(pair["words"])
    originals = sorted(originals)
    assert len(originals) == 59
    assert all(len(word) == r and word[0] in "23" for word in originals)
    replays = check_originals(originals, tape, start + 30)

    mandatory = []
    for pair in data["coordinate_pairs"]:
        first, second = map(encode, pair["words"])
        bit = pair["bit"]
        assert 0 <= bit < bits and first ^ second == 1 << bit
        mandatory.append(bit)
    assert len(mandatory) == len(set(mandatory)) == 39
    assert len(mandatory) > bits - d

    affine_points = [encode(word) for word in data["affine_independent_originals"]]
    assert len(affine_points) == len(set(affine_points)) == 42
    rank, pivots = binary_rank([x ^ affine_points[0] for x in affine_points[1:]])
    assert rank == data["affine_direction_rank"] == 41
    assert bits - rank == 6 < d

    # This prior exact count is used only to illustrate the entropy gap. The
    # two obstruction proofs above require solely the explicit replayed words.
    previous = json.loads(PREVIOUS.read_text())
    earlier = next(w for w in previous["witnesses"]
                   if w["initial_length"] == r and w["full_target_tape"] == tape)
    count = earlier["ancestors"]
    assert count == 55885140 and 2**25 < count < 2**26
    assert count * 2**d <= 2**bits

    result = {
        "schema": "rule30.history-encoding-obstruction.v1", "complete": True,
        "scope": {"coordinate_projection_to_m_minus_D_refuted": True,
                  "D_independent_original_affine_equations_refuted": True,
                  "unrestricted_counting_candidate_refuted": False,
                  "general_linear_encoding_refuted": False,
                  "adaptive_coordinate_encoding_refuted": False,
                  "positive_rate_bound_proved": False,
                  "mortality_proved": False, "seed_reachability_claimed": False},
        "r": r, "tape": tape, "D": d, "original_free_bits": bits,
        "coordinate_projection": {"required_output_bits_for_one_bit_encoding": bits - d,
                                  "proved_minimum_required_bits_at_least": len(mandatory),
                                  "proved_maximum_possible_deletions_at_most": bits - len(mandatory),
                                  "mandatory_bit_indices": mandatory,
                                  "mandatory_bit_names": [bit_name(i) for i in mandatory]},
        "affine_constraints": {"independent_originals": len(affine_points),
                               "proved_affine_dimension_at_least": rank,
                               "proved_independent_affine_equations_at_most": bits - rank,
                               "elimination_pivots": pivots},
        "previous_exact_count": {"ancestors": count,
                                 "information_bits_strictly_greater_than": 21,
                                 "general_binary_label_length": 26,
                                 "source": PREVIOUS.name,
                                 "count_recomputed_in_this_verifier": False,
                                 "not_required_for_either_obstruction_proof": True},
        "witness_replays": replays, "all_distinct_original_words": originals,
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in (Path(__file__).resolve(), WITNESSES, ORACLE, PREVIOUS)},
        "seconds": time.monotonic() - start,
    }
    output = HERE / "history-encoding-obstruction.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "distinct_originals": len(originals),
                      "mandatory_projection_bits": len(mandatory),
                      "affine_rank_lower_bound": rank,
                      "frozen_update_attempts": replays["individually_checked_update_attempts"],
                      "seconds": result["seconds"],
                      "unrestricted_counting_inequality": "open"}, indent=2))


if __name__ == "__main__":
    main()
