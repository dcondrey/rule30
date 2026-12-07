"""Exact controls for the characteristic-map backward-basin criterion.

Claim card: the all-n finite-fiber bound, shift-permutation argument and
conditional density implication have written proofs. This checker tests
their local inputs, not density. It checks complete fibers at n<=3,m<=3,
the exact zero-coordinate flip, all eight three-ring states, and a fixed
eight-arrow traveling cycle on the nine-ring. No ring-size or orbit-growth
census is performed. Ring wrap is kept distinct from zero-tail evolution.
One further fixed control verifies the one-hot twelve-ring entrance into
the retained nonzero cycle, against nilpotent one-hot three/six controls.

Default output is temporary. Canonical receipt writing requires an
explicit matching final report hash.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPORT = HERE / "RESULTS-BACKWARD-BASIN.md"


def gate(left, center, right):
    return (30 >> (4 * left + 2 * center + right)) & 1


def cone(word, steps):
    row = tuple(word)
    for _ in range(steps):
        row = tuple(gate(*row[i:i + 3]) for i in range(len(row) - 2))
    return row


def ring_literal(value, width):
    row = tuple((value >> i) & 1 for i in range(width))
    return sum(gate(row[i], row[(i + 1) % width], row[(i + 2) % width]) << i
               for i in range(width))


def ring_packed(value, width):
    mask = (1 << width) - 1
    r1 = (value >> 1) | ((value & 1) << (width - 1))
    r2 = (r1 >> 1) | ((r1 & 1) << (width - 1))
    return (value ^ (r1 | r2)) & mask


def rotate_left(value, amount, width):
    amount %= width
    mask = (1 << width) - 1
    if not amount:
        return value
    return ((value << amount) | (value >> (width - amount))) & mask


def compose(after, before):
    return tuple(after[before[i]] for i in range(4))


def cycles(mapping):
    answer = set()
    for start in range(4):
        seen = {}
        path = []
        x = start
        while x not in seen:
            seen[x] = len(path)
            path.append(x)
            x = mapping[x]
        cycle = tuple(path[seen[x]:])
        answer.add(min(cycle[k:] + cycle[:k] for k in range(len(cycle))))
    return sorted(answer)


def inverse_pair_controls():
    tables = []
    for y in (0, 1):
        table = []
        for state in range(4):
            b, c = state >> 1, state & 1
            a = y ^ (b | c)
            assert gate(a, b, c) == y
            table.append(2 * a + b)
        tables.append(tuple(table))
    assert tables == [(0, 2, 3, 3), (2, 0, 1, 1)]
    assert all(t[2] == t[3] for t in tables)
    rank_products = [compose(t, tables[0]) for t in tables]
    assert all(len(set(t)) == 2 for t in rank_products)
    assert cycles(tables[0]) == [(0,), (3,)]
    assert cycles(tables[1]) == [(0, 2, 1)]

    def monodromy(word):
        out = tuple(range(4))
        for bit in reversed(word):
            out = compose(tables[bit], out)
        return out

    assert len(set(monodromy((0, 1)))) == 3
    assert len(set(monodromy((1, 0)))) == 2
    # Complete ordered-pair graph under the hypothesis that both input
    # phases avoid010. State2 under target1 reconstructs that forbidden triple.
    vertices = [(a, b) for a in range(4) for b in range(4) if a != b]
    reach = {v: set() for v in vertices}
    edges = []
    unordered = {0: set(), 1: set()}
    graph_cases = 0
    for a, b in vertices:
        for bit, table in enumerate(tables):
            graph_cases += 1
            if bit == 1 and 2 in (a, b):
                continue
            target = (table[a], table[b])
            if target[0] == target[1]:
                continue
            reach[(a, b)].add(target)
            edges.append(((a, b), bit, target))
            unordered[bit].add((tuple(sorted((a, b))), tuple(sorted(target))))
    for _ in vertices:
        for v in vertices:
            reach[v] |= set().union(*(reach[u] for u in list(reach[v])))
    assert {v for v in vertices if v in reach[v]} == {(0, 3), (3, 0)}
    assert (3, 0) not in reach[(0, 3)] and (0, 3) not in reach[(3, 0)]
    expected0 = {((0,1),(0,2)), ((0,2),(0,3)), ((0,3),(0,3)),
                 ((1,2),(2,3)), ((1,3),(2,3))}
    expected1 = {((0,1),(0,2)), ((0,3),(1,2)), ((1,3),(0,1))}
    assert unordered == {0: expected0, 1: expected1}
    assert len(set(monodromy((0,0,1,0)))) == 1
    assert len(set(monodromy((1,0,1,0)))) == 1
    rotation_checks = 0
    for p in (2, 3):
        for word in product((0, 1), repeat=p):
            if len(set(word)) == 1:
                continue
            ranks = [len(set(monodromy(word[r:] + word[:r]))) for r in range(p)]
            assert min(ranks) <= 2
            rotation_checks += 1
    return {"complete_inverse_pair_gates": 8,
            "rank_two_compositions": [list(t) for t in rank_products],
            "constant_output_pair_cycles": [cycles(t) for t in tables],
            "short_nonconstant_output_rotation_checks": rotation_checks,
            "complete_ordered_pair_cases": graph_cases,
            "allowed_ordered_pair_edges": len(edges),
            "only_cyclic_ordered_vertices": [[0, 3], [3, 0]],
            "unordered_edges": {str(bit): [[list(a), list(b)] for a, b in sorted(items)]
                                for bit, items in unordered.items()},
            "negative_control": "01 has rank3 at one cut; only a suitable rotated cut is asserted"}


def backward_basin_controls():
    gates = 0
    for a, b, c in product((0, 1), repeat=3):
        assert gate(a, b, c) == a ^ (b | c)
        gates += 1

    cones = 0
    fibers = 0
    for n in range(4):
        for m in range(1, 4):
            counts = Counter()
            for w in product((0, 1), repeat=m + 2 * n):
                out = cone(w, n)
                counts[out] += 1
                flipped = (w[0] ^ 1,) + w[1:]
                assert cone(flipped, n) == (out[0] ^ 1,) + out[1:]
                cones += 1
            assert len(counts) == 1 << m
            assert set(counts.values()) == {1 << (2 * n)}
            fibers += len(counts)

    three = []
    for start in range(8):
        row = start
        path = [row]
        for _ in range(3):
            assert ring_literal(row, 3) == ring_packed(row, 3)
            row = ring_literal(row, 3)
            path.append(row)
        assert row == 0
        three.append(path)

    segment = (385, 97, 473, 39, 444, 323, 178, 463, 56)
    for a, b in zip(segment, segment[1:]):
        assert ring_literal(a, 9) == ring_packed(a, 9) == b
    assert segment[-1] == rotate_left(segment[0], 5, 9)
    assert ring_literal(1, 9) == ring_packed(1, 9) == segment[0]

    cycle = []
    rotated_arrows = 0
    for turn in range(9):
        shift = (5 * turn) % 9
        for a, b in zip(segment, segment[1:]):
            a1 = rotate_left(a, shift, 9)
            b1 = rotate_left(b, shift, 9)
            assert ring_literal(a1, 9) == ring_packed(a1, 9) == b1
            assert a1 != 0 and b1 != 0
            cycle.append(a1)
            rotated_arrows += 1
    assert len(cycle) == len(set(cycle)) == 72
    assert ring_literal(cycle[-1], 9) == cycle[0]

    # Fixed six-ring zero-basin witness, not a search over ring sizes.
    six_path = (49, 13, 58, 5, 54, 9, 63, 0)
    for a, b in zip(six_path, six_path[1:]):
        assert ring_literal(a, 6) == ring_packed(a, 6) == b
    assert all(six_path[:-1]) and six_path[-1] == 0
    for x in (1, 30):
        assert ring_literal(x, 6) == ring_packed(x, 6) == 49
    six_periods = {}
    for x in (1, 30, 49):
        p = next(p for p in range(1, 7) if rotate_left(x, p, 6) == x)
        assert p == 6
        six_periods[x] = p
    assert (1).bit_count() != (30).bit_count()

    # A fixed allowed-period row outside the basin calibrates the fact that
    # the period spectrum is not a membership characterization.
    twelve_segment = (4032, 2096, 3628, 2483, 1870, 3257, 967, 3636,
                      2475, 1876, 1195, 3028, 3115, 820, 747, 3860,
                      2267, 1700, 1375, 2720, 3416, 2726, 1373, 2722,
                      1371, 2724, 3423, 672, 856, 678, 2909, 1186,
                      4059, 36, 63)
    assert next(p for p in range(1, 13)
                if rotate_left(twelve_segment[0], p, 12) == twelve_segment[0]) == 12
    assert twelve_segment[-1] == rotate_left(twelve_segment[0], 6, 12)
    for shift in (0, 6):
        for a, b in zip(twelve_segment, twelve_segment[1:]):
            a1, b1 = rotate_left(a, shift, 12), rotate_left(b, shift, 12)
            assert a1 and b1
            assert ring_literal(a1, 12) == ring_packed(a1, 12) == b1

    # Fixed test of the single-one 3*2^k construction, stopped at k=2.
    # This is not a search for a completion of the same finite prefix.
    one_hot_twelve = (1, 3073, 769, 3777, 305, 3565, 530, 2975,
                      1136, 1868, 1211, 3012, 3127, 808, 758, 2825,
                      1231, 3000, 3142, 885, 3722, 365, 3474, 639, 4032)
    assert one_hot_twelve[-1] == twelve_segment[0]
    for a, b in zip(one_hot_twelve, one_hot_twelve[1:]):
        assert a and b
        assert ring_literal(a, 12) == ring_packed(a, 12) == b
    one_hot_three = (1, 7, 0)
    one_hot_six = (1,) + six_path
    for width, path in ((3, one_hot_three), (6, one_hot_six)):
        assert all(path[:-1]) and path[-1] == 0
        for a, b in zip(path, path[1:]):
            assert ring_literal(a, width) == ring_packed(a, width) == b
    # Literal six-bit block concatenation and zero insertion agree with
    # the twelve-ring counterexample; no symbolic closure is assumed.
    six_word = tuple((1 >> i) & 1 for i in range(6))
    glued_word = six_word + (0,) * 6
    inserted_word = tuple(bit for value in six_word for bit in (value, 0))
    assert glued_word == inserted_word
    assert sum(bit << i for i, bit in enumerate(glued_word)) == one_hot_twelve[0]

    first_arrivals = []
    for t in (1, 2, 3):
        word = (0,) * (2 * t) + (1,)
        assert word[0] == 0 and cone(word, t) == (1,)
        first_arrivals.append({"time": t, "initial_one_site": 2 * t,
                               "arrival_site": 0, "arrival_value": 1})
    # P_1 conditions on the first coordinate. Compute both conditional
    # expectations directly from numbered Rule30 gates, not a Walsh formula.
    fourier_before, fourier_after = {}, {}
    fourier_inputs = 0
    for bit in (0, 1):
        before, after = 0, 0
        for tail in product((0, 1), repeat=4):
            word = (bit,) + tail
            output = cone(word, 1)
            before += (-1) ** (word[0] + word[2])
            after += (-1) ** (output[0] + output[2])
            fourier_inputs += 1
        fourier_before[bit] = Fraction(before, 16)
        fourier_after[bit] = Fraction(after, 16)
        assert fourier_before[bit] == 0
        assert fourier_after[bit] == Fraction(-((-1) ** bit), 4)
    before_energy = sum(q * q for q in fourier_before.values()) / 2
    after_energy = sum(q * q for q in fourier_after.values()) / 2
    assert before_energy == 0 and after_energy == Fraction(1, 16)

    # The one-sided zero-tail e is fixed; ring wrap is a different domain.
    e_prefix = (1,) + (0,) * 10
    assert cone(e_prefix, 1) == e_prefix[:-2]
    assert ring_literal(1, 9) != 1
    # An incorrect rotation direction does not verify the displayed segment.
    assert segment[-1] != rotate_left(segment[0], -5, 9)
    # The center/right OR pair cannot be replaced by XOR in the proof inputs.
    assert gate(0, 1, 1) != 0 ^ 1 ^ 1

    return {
        "local_gates": gates,
        "inverse_pairs": inverse_pair_controls(),
        "complete_finite_input_cones_and_flip_checks": cones,
        "finite_output_fibers": fibers,
        "fiber_scope": {"iterate_n": [0, 3], "output_length_m": [1, 3]},
        "three_ring_trajectories": three,
        "nine_ring_eight_arrow_segment": list(segment),
        "rotation": {"direction": "cyclic left", "amount": 5, "width": 9},
        "rotated_arrows": rotated_arrows,
        "distinct_nonzero_cycle_states": len(set(cycle)),
        "same_period_two_preimages": {"output": 49, "preimages": [1, 30],
                                       "least_periods": six_periods,
                                       "output_zero_hitting_path": list(six_path)},
        "allowed_period_nonzero_cycle": {"least_spatial_period": 12,
                                          "segment": list(twelve_segment),
                                          "rotation": 6,
                                          "checked_arrows_including_rotation": 68},
        "single_one_allowed_period_control": {
            "positive_three_ring_path": list(one_hot_three),
            "positive_six_ring_path": list(one_hot_six),
            "negative_twelve_ring_entrance_path": list(one_hot_twelve),
            "entrance_arrows": len(one_hot_twelve) - 1,
            "terminal_nonzero_cycle_entry": twelve_segment[0],
            "refuted_closures": ["equal_length_six_bit_block_gluing",
                                  "zero_insertion_0_to_00_1_to_10"],
            "scope": "Specified periodic rows only; larger-period prefix completion remains open."},
        "zero_anchor_first_arrival_cones": first_arrivals,
        "fourier_prefix_energy": {
            "exact_five_bit_inputs": fourier_inputs,
            "input_observable": "r0*r2",
            "conditional_before": {str(k): str(v) for k, v in fourier_before.items()},
            "conditional_after": {str(k): str(v) for k, v in fourier_after.items()},
            "squared_norm_before": str(before_energy),
            "squared_norm_after": str(after_energy)},
        "negative_controls": ["ring_wrap_is_not_zero_tail",
                              "reversed_rotation_rejected", "XOR_substitution_rejected"],
        "scope": "Finite controls only; no density or rate-free rigidity theorem certified.",
    }


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    report_hash = sha(REPORT)
    if args.write_receipt and args.report_sha != report_hash:
        parser.error("canonical receipt requires the current --report-sha")
    dependencies = [REPORT, Path(__file__).resolve(), HERE / "RESULTS.md",
                    ROOT / "experiments/rule30/quarter-wave-global-energy/RESULTS.md"]
    receipt = {
        "status": "PASS",
        "evidence": "written uniform proof with independent finite controls",
        "controls": backward_basin_controls(),
        "sha256": {str(p.relative_to(ROOT)): sha(p) for p in dependencies},
    }
    output = (HERE / "backward-basin-verification.json" if args.write_receipt else
              Path("/tmp/rule30-backward-basin-verification.json"))
    output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": receipt["status"], "output": str(output),
                      "cones": receipt["controls"]["complete_finite_input_cones_and_flip_checks"],
                      "fibers": receipt["controls"]["finite_output_fibers"],
                      "rotated_arrows": receipt["controls"]["rotated_arrows"]}))


if __name__ == "__main__":
    main()
