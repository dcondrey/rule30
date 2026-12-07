"""A constant two-step fiber, its sharp repeat maximum, and a four-step repair.

w_k = 30111111 0^k 01 has exactly 108 guarded two-step original ancestors
for every k>=0. Its complete tape has at most nine repeats at every k,
with equality at k=1536. This refutes a unit-rate lower bound inside one
two-step merger fiber, not either unrestricted original-ancestor conjecture.

A 64-choice eight-symbol identity merging after four guarded updates repairs
this family. The default is an exact finite certificate, not a search.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from aperiodic_mortality_audit import load_oracle, oracle_step, repeats, step
from canonical_ancestry_certificate import column
from constant_high_history_certificate import column_step
from cumulative_history_transfer import origin, signature
from lower_multiplicity_certificate import bulk

P = tuple(map(int, "30111111"))
S = (0, 1)
OUT = HERE / "merger-capacity-obstruction.json"
PERIOD_CAP, DEPTH_CAP, WALL_SECONDS = 8192, 18, 30


def text(w):
    return "".join(map(str, w))


def prefix_family():
    pairs = ((0, 1), (1, 0), (1, 1))
    words = []
    for z, p, q, t in product((0, 1), pairs, pairs, pairs):
        aa = (1, 0, p[0], 0, q[0], 0, t[0], 0)
        bb = (1, z, 1, p[1], 1, q[1], 1, t[1])
        words.append(tuple(2*a+b for a, b in zip(aa, bb)))
    assert len(set(words)) == len(words) == 54
    return sorted(words)


def constant_two_fiber():
    """Complete paths for a specified eight-symbol output, not a start census."""
    target = tuple(map(int, "30312100"))
    paths = {((0, 0, 0, 0, 0), ()): 1}
    for i, y in enumerate(target):
        following = {}
        for (q, prefix), _ in paths.items():
            for x in (range(2, 4) if i == 0 else range(4)):
                t, z = column(q, x)
                if z == y:
                    following[t, prefix+(x,)] = 1
        paths = following
    assert {q for q, _ in paths} == {(0, 0, 0, 0, 0)}
    assert sorted(w for _, w in paths) == prefix_family()
    for w in prefix_family():
        first, memory = bulk(w)
        assert first == tuple(map(int, "32103210")) and memory == (0, 0, 0)
    # For ANY incoming two-layer memory, two successive zero output symbols
    # end at zero memory. Subsequent zero output has the sole input symbol 0.
    zero_paths = 0
    for q in product((0, 1), repeat=5):
        for x, y in product(range(4), repeat=2):
            t, a = column(q, x)
            u, b = column(t, y)
            if a == b == 0:
                assert u == (0, 0, 0, 0, 0)
                zero_paths += 1
    assert [(x, column((0, 0, 0, 0, 0), x)[0]) for x in range(4)
            if column((0, 0, 0, 0, 0), x)[1] == 0] == [(0, (0, 0, 0, 0, 0))]
    accepted_suffixes = []
    for tail in product(range(4), repeat=2):
        q = (0, 0, 0, 0, 0)
        outputs = []
        for x in tail:
            q, y = column(q, x)
            outputs.append(y)
        if outputs == [0, 3] and q[1] == q[2] == 1:
            accepted_suffixes.append(tail)
    assert accepted_suffixes == [(0, 1), (0, 3)]
    return {"prefix_output": text(target), "prefix_count": len(paths),
            "all_original_prefixes": list(map(text, prefix_family())),
            "suffixes": list(map(text, accepted_suffixes)), "two_step_fiber_size": 108,
            "first_two_scalars": "10", "zero_output_reset_paths_checked": zero_paths,
            "all_nonnegative_gap_lengths": True}


def prefix_column(n):
    q = origin(n, P[0] & 1)
    for x in P[1:]:
        q = column_step(q, n, x)
    return q


def family_orbits(deadline):
    """Full spatial cycles and all guarded surviving residue classes, until empty."""
    old, accepted, rows, orbits = [0], {0: ""}, [], []
    for n in range(1, DEPTH_CAP+1):
        assert time.monotonic() < deadline, "Incomplete: orbit deadline"
        p, initial_q = len(old), prefix_column(n)
        a, b = (initial_q >> (2*n)) & 1, (initial_q >> (2*n-1)) & 1
        initial = a, b
        orbit = []
        for i in range(4*p):
            lower, following = old[i % p], old[(i+1) % p]
            orbit.append(lower | ((2*a+b) << (2*n-1)))
            assert len(orbit) <= PERIOD_CAP, "Incomplete: orbit period cap"
            previous_a = lower & 1 if n == 1 else (lower >> (2*n-2)) & 1
            new_a = 0 if n == 1 else (following >> (2*n-2)) & 1
            new_b = 0 if n == 1 else (following >> (2*n-3)) & 1
            b ^= previous_a | new_b
            a ^= b | new_a
            if (i+1) % p == 0 and (a, b) == initial:
                break
        else:
            raise AssertionError("Affine top pair did not return within four lower periods")
        assert orbit[0] == initial_q and len(set(orbit)) == len(orbit)
        assert all(column_step(q, n, 0) == orbit[(i+1) % len(orbit)]
                   for i, q in enumerate(orbit))
        following, signatures = {}, {}
        for prior_residue, alpha in accepted.items():
            if alpha not in signatures:
                signatures[alpha] = {signature(tuple(map(int, alpha+s))): alpha+s for s in "01"}
            for residue in range(prior_residue, len(orbit), p):
                q = orbit[residue]
                for x in S:
                    q = column_step(q, n, x)
                if q in signatures[alpha]:
                    following[residue] = signatures[alpha][q]
        rows.append({"successful_steps": n, "spatial_period": len(orbit),
                     "accepted_gap_residues": {str(i): t for i, t in sorted(following.items())},
                     "maximum_repeats": max(map(repeats, following.values()), default=None),
                     "column_orbit_sha256": hashlib.sha256(
                         json.dumps(orbit, separators=(",", ":")).encode()).hexdigest()})
        orbits.append(orbit)
        old, accepted = orbit, following
        if not accepted:
            break
    assert len(rows) == 18 and not accepted
    assert max(row["maximum_repeats"] or 0 for row in rows) == 9
    assert rows[14]["accepted_gap_residues"]["1536"] == "100101111100000"
    assert rows[16]["accepted_gap_residues"] == {"5704": "10010011001011011"}
    return rows, orbits


def independent_orbits(orbits, oracle, deadline):
    """Frozen bulk scans verify two whole copies of the common zero-gap period."""
    period = max(map(len, orbits))
    word = P+(0,)*(2*period)
    aa, bb = [x >> 1 for x in word], [x & 1 for x in word]
    hashes = []
    for n, orbit in enumerate(orbits, 1):
        assert time.monotonic() < deadline, "Incomplete: independent orbit deadline"
        aa, bb, _, _ = oracle(aa, bb, 1)
        aa.pop()
        bb.pop()  # Bulk only; no guard is asserted for this periodic-column check.
        outputs = bytes(2*a+b for a, b in zip(aa, bb))
        for k in range(2*period+1):
            assert outputs[len(P)+k-1] == orbit[k % len(orbit)] >> (2*n-1)
        assert outputs[len(P):len(P)+period] == outputs[len(P)+period:]
        hashes.append(hashlib.sha256(outputs).hexdigest())
    return {"common_period": period, "gap_copies": 2, "bulk_rows": len(orbits),
            "checked_column_values": (2*period+1)*len(orbits), "bulk_row_sha256": hashes}


def actual_tape(w, oracle, deadline):
    tape, attempts, records = "", 0, []
    while attempts < DEPTH_CAP:
        assert time.monotonic() < deadline, "Incomplete: replay deadline"
        following = oracle_step(w, oracle)
        assert following == step(w)
        attempts += 1
        records.append({"attempt": attempts, "input_length": len(w),
                        "guard": following is not None,
                        "scalar": None if following is None else following[1],
                        "input_sha256": hashlib.sha256(bytes(w)).hexdigest()})
        if following is None:
            return tape, records
        w, s = following
        tape += str(s)
    raise AssertionError("Incomplete: actual replay survived the depth cap")


def eight_symbol_choices():
    """Complete local four-layer paths with the same output and exit as 0^8."""
    n, initial = 4, prefix_column(4)
    assert initial == 32
    q, target = initial, []
    for _ in range(8):
        q = column_step(q, n, 0)
        target.append(q >> (2*n-1))
    assert q == initial and text(target) == "32103210"
    choices = []

    def visit(q, word):
        if len(word) == 8:
            if q == initial:
                choices.append(word)
            return
        for x in range(4):
            following = column_step(q, n, x)
            if following >> (2*n-1) == target[len(word)]:
                visit(following, word+(x,))

    visit(initial, ())
    assert len(choices) == len(set(choices)) == 64 and (0,)*8 in choices
    # Independent block scans retain the four incoming and outgoing memories.
    for block in choices:
        current = block
        for j in range(4):
            u, v = (initial >> (2*j+2)) & 1, (initial >> (2*j+1)) & 1
            previous = (initial >> (2*j)) & 1
            current, memory = bulk(current, (u, v, previous))
            assert memory == (u, v, previous)
        assert current == tuple(target)
    return {"temporal_depth": 4, "initial_and_final_column": initial,
            "original_block_length": 8, "fourth_bulk_output": text(target),
            "choices": list(map(text, choices)), "choice_count": len(choices),
            "family_lower_bound": "108 * 64^floor(k/8)"}


def witness_controls(rows, oracle, deadline):
    expected = {256: "1001011111110", 1536: "100101111100000"}
    witnesses = []
    for k, tape in expected.items():
        actual, records = actual_tape(P+(0,)*k+S, oracle, deadline)
        assert actual == tape
        d = repeats(tape)
        assert 108 < 1 << d
        witnesses.append({"gap": k, "original_length": k+10, "prefix": text(P),
                          "suffix": text(S), "complete_successful_tape": tape,
                          "D": d, "Q2": 108, "required_unit_rate_count": 1 << d,
                          "guarded_replay": records})
    # These complete residues exercise every saved surviving branch. Empty
    # rows at later depths must also reject the same original residue.
    residues = sorted({int(i) for row in rows for i in row["accepted_gap_residues"]} | set(range(8)))
    attempts = 0
    small = {}
    for k in residues:
        tape, records = actual_tape(P+(0,)*k+S, oracle, deadline)
        attempts += len(records)
        for j, row in enumerate(rows, 1):
            expected_tape = row["accepted_gap_residues"].get(str(k % row["spatial_period"]))
            assert expected_tape == (tape[:j] if len(tape) >= j else None)
        if k < 8:
            small[str(k)] = tape
            assert 108 >= 1 << repeats(tape)
    # Complete 108-member fiber at the stronger witness, in 108 oracle lanes.
    k = 1536
    originals = [prefix+(0,)*k+tail for prefix in prefix_family() for tail in ((0, 1), (0, 3))]
    mask = (1 << len(originals))-1
    aa = [sum((w[i] >> 1) << j for j, w in enumerate(originals)) for i in range(k+10)]
    bb = [sum((w[i] & 1) << j for j, w in enumerate(originals)) for i in range(k+10)]
    first, scalar = step(P+(0,)*k+S)
    aa, bb, alive, scalars = oracle(aa, bb, mask)
    assert alive == scalars == mask and scalar == 1
    assert aa == [mask if x >> 1 else 0 for x in first]
    assert bb == [mask if x & 1 else 0 for x in first]
    return {"witnesses": witnesses, "actual_gap_residues_replayed": residues,
            "actual_update_attempts_on_residue_controls": attempts,
            "small_gap_complete_tapes": small, "complete_fiber_first_image_lanes": len(originals)}


def four_step_controls(local, oracle, deadline):
    choices = [tuple(map(int, s)) for s in local["choices"]]
    endpoints, tapes = set(), set()
    for block in choices:
        w = P+block+S
        tape = ""
        for _ in range(4):
            assert time.monotonic() < deadline, "Incomplete: four-step controls deadline"
            result = oracle_step(w, oracle)
            assert result == step(w) and result is not None
            w, s = result
            tape += str(s)
        endpoints.add(w)
        tapes.add(tape)
    assert tapes == {"1001"} and len(endpoints) == 1
    return {"original_blocks_replayed": len(choices), "successful_updates_checked": 4*len(choices),
            "first_four_scalars": "1001", "common_fourth_image": text(endpoints.pop())}


def main():
    started = time.monotonic()
    deadline = started+WALL_SECONDS
    oracle = load_oracle()
    fixed = constant_two_fiber()
    rows, orbits = family_orbits(deadline)
    independent = independent_orbits(orbits, oracle, deadline)
    local = eight_symbol_choices()
    controls = witness_controls(rows, oracle, deadline)
    fourth = four_step_controls(local, oracle, deadline)
    assert 108*64 >= 2**9  # With k<8 controls, the lower conjecture holds on this family.
    sources = (Path(__file__), HERE / "panel/cert33.py", HERE / "aperiodic_mortality_audit.py",
               HERE / "canonical_ancestry_certificate.py", HERE / "constant_high_history_certificate.py",
               HERE / "cumulative_history_transfer.py", HERE / "lower_multiplicity_certificate.py")
    result = {"schema": "rule30.merger-capacity-obstruction.v1", "complete": True,
              "scope": {"unit_rate_inside_one_two_step_fiber_refuted": True,
                        "all_gap_family_repeat_bound_proved": True,
                        "all_gap_family_lower_ancestor_bound_proved": True,
                        "all_positive_two_step_rates_refuted": False,
                        "unrestricted_upper_bound_refuted": False,
                        "unrestricted_lower_bound_refuted": False,
                        "unrestricted_mortality_proved": False, "period_two_excluded": False},
              "constant_two_step_fiber": fixed, "complete_spatial_orbit_certificate": rows,
              "family_maximum_successful_steps": 17, "family_maximum_repeats": 9,
              "independent_periodic_bulk_checks": independent, "controls": controls,
              "four_step_local_identity": local, "independent_four_step_controls": fourth,
              "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sources}}
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "constant_Q2": 108, "sharp_family_D": 9,
                      "spatial_certificate_depth": len(rows), "family_lifetime_bound": 17,
                      "four_step_block_choices": len(local["choices"]),
                      "unrestricted_mortality_proved": False,
                      "seconds": round(time.monotonic()-started, 3)}))


if __name__ == "__main__":
    main()
