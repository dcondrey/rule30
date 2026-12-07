"""Independent finite controls for the biased-boundary invariant-law construction.

Claim card
----------
Domain: numerical Rule 30 on a right half-line, with a supplied boundary
bit at site -1. Finite controls keep the original right state and the
complete chronological boundary word. All probabilities are Fractions.

Statements checked: (1) at site i=0,1,2, the first boundary bit arrives
at step i+1 as an XOR summand, while the strict right tail is unchanged;
(2) zero-start reached reverse kernels are p or 1-p for p=1/3, with
unreached deterministic sites retained as a negative control; (3) inverse
left-column reconstruction obeys the numbered Rule 30 table and has a
fresh future boundary bit; (4) the 001/010 periodic preimages of 111 have
opposite gate signs; (5) p=1/2 gives fair reached kernels.

Closest retained input: the right-to-left inverse gates and reset word
are already proved. These controls audit the new direction and measure
construction, not a new reset discovery. They do NOT establish existence
of a stationary law, preservation of conditional independence under a
limit, or the infinite label entropy. Those conclusions have written
proofs. No time-horizon or seed-radius scaling is inferred.

The default receipt is temporary and has no report hash. Writing the
repository receipt requires the expected final report SHA explicitly.
"""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def numbered_step(row, boundary):
    """Independent lookup in Wolfram's numbered eight-entry table."""
    out = []
    for i in range(len(row) + 1):
        left = boundary if i == 0 else row[i - 1]
        center = row[i] if i < len(row) else 0
        right = row[i + 1] if i + 1 < len(row) else 0
        out.append((30 >> (4 * left + 2 * center + right)) & 1)
    while out and out[-1] == 0:
        out.pop()
    return tuple(out)


def set_step(ones, boundary):
    """Second implementation: Boolean formula on occupied positions."""
    candidates = {0}
    candidates.update(i + d for i in ones for d in (-1, 0, 1) if i + d >= 0)
    return {i for i in candidates
            if ((bool(boundary) if i == 0 else i - 1 in ones)
                ^ ((i in ones) or (i + 1 in ones)))}


def simulate(initial, drive):
    row = tuple(initial)
    while row and row[-1] == 0:
        row = row[:-1]
    ones = {i for i, value in enumerate(row) if value}
    history = [row]
    for boundary in drive:
        row = numbered_step(row, boundary)
        ones = set_step(ones, boundary)
        assert ones == {i for i, value in enumerate(row) if value}
        history.append(row)
    return history


def bit(row, index):
    return row[index] if index < len(row) else 0


def padded(row, length):
    return tuple(bit(row, i) for i in range(length))


def fresh_arrival_controls():
    trajectories = 0
    flip_pairs = 0
    delayed_site_checks = 0
    remainder_classes = 0
    for i in (0, 1, 2):
        width = 2 * i + 4
        elapsed = i + 1
        for initial in product((0, 1), repeat=width):
            baseline = simulate(initial, (0,) * elapsed)
            remainder = bit(baseline[-1], i)
            for later in product((0, 1), repeat=i):
                histories = [simulate(initial, (b,) + later) for b in (0, 1)]
                trajectories += 2
                for before in range(elapsed):
                    assert bit(histories[0][before], i) == bit(histories[1][before], i)
                    delayed_site_checks += 1
                for b, history in enumerate(histories):
                    assert bit(history[-1], i) == (b ^ remainder)
                    # The full finite strict right tail is identical; the two
                    # models retain the right zero padding without truncation.
                    length = max(len(history[-1]), len(baseline[-1]))
                    assert padded(history[-1], length)[i + 1:] == padded(
                        baseline[-1], length)[i + 1:]
                assert bit(histories[0][-1], i) ^ bit(histories[1][-1], i) == 1
                flip_pairs += 1
            remainder_classes += 1
    return {"sites": [0, 1, 2], "trajectories": trajectories,
            "fresh_flip_pairs": flip_pairs,
            "prearrival_equalities": delayed_site_checks,
            "initial_state_remainders": remainder_classes,
            "strict_right_tail_unchanged": True,
            "later_boundary_bits_do_not_affect_target": True}


def rational_distribution_controls():
    trials = 0
    reached_kernels = 0
    deterministic_negative_kernels = 0
    label_checks = 0
    example = None
    for p in (Fraction(1, 3), Fraction(1, 2)):
        for elapsed in range(1, 6):
            length = elapsed + 2
            distribution = defaultdict(Fraction)
            paths = []
            for drive in product((0, 1), repeat=elapsed):
                history = simulate((), drive)
                row = padded(history[-1], length)
                assert not any(row[elapsed:])
                weight = p ** sum(drive) * (1 - p) ** (elapsed - sum(drive))
                distribution[row] += weight
                paths.append((drive, row))
                trials += 1
            assert sum(distribution.values()) == 1
            assert len(distribution) == 1 << elapsed
            if p == Fraction(1, 2):
                assert set(distribution.values()) == {Fraction(1, 1 << elapsed)}
            kernels = []
            for i in range(length):
                total = defaultdict(Fraction)
                ones = defaultdict(Fraction)
                for row, weight in distribution.items():
                    tail = row[i + 1:]
                    total[tail] += weight
                    ones[tail] += weight * row[i]
                kernel = {tail: ones[tail] / mass for tail, mass in total.items()}
                if i < elapsed:
                    assert set(kernel.values()) <= {p, 1 - p}
                    reached_kernels += len(kernel)
                else:
                    assert set(kernel.values()) == {Fraction(0)}
                    deterministic_negative_kernels += len(kernel)
                kernels.append(kernel)
            for drive, row in paths:
                for i in range(elapsed):
                    g = kernels[i][row[i + 1:]]
                    selected = g if row[i] else 1 - g
                    if p == Fraction(1, 2):
                        assert selected == Fraction(1, 2)
                    else:
                        expected = p if drive[elapsed - i - 1] else 1 - p
                        assert selected == expected
                        assert int(selected > Fraction(1, 2)) == 1 - drive[elapsed - i - 1]
                    label_checks += 1
            if p == Fraction(1, 3) and elapsed == 2:
                example = {"p": str(p), "time": elapsed,
                           "row_probabilities": {''.join(map(str, row[:elapsed])): str(weight)
                                                 for row, weight in sorted(distribution.items())},
                           "site_zero_kernels": {''.join(map(str, tail)): str(g)
                                                  for tail, g in sorted(kernels[0].items())},
                           "unreached_site_kernel": "0"}
    return {"horizons": [1, 2, 3, 4, 5], "probabilities": ["1/3", "1/2"],
            "boundary_histories": trials, "reached_conditional_fibers": reached_kernels,
            "unreached_deterministic_fibers": deterministic_negative_kernels,
            "reached_selected_probability_checks": label_checks,
            "fair_reached_block_control": True, "example": example}


def reconstruct(initial, drive):
    """Return a finite triangular spacetime with inverse left columns."""
    right = simulate(initial, drive)
    cells = {(i, t): bit(row, i)
             for t, row in enumerate(right)
             for i in range(len(initial) + len(drive) + 1)}
    for t, value in enumerate(drive):
        cells[-1, t] = value
    for depth in range(1, len(drive)):
        i = -1 - depth
        for t in range(len(drive) - depth):
            cells[i, t] = cells[i + 1, t + 1] ^ (cells[i + 1, t] | cells[i + 2, t])
    return cells


def left_reconstruction_controls():
    gate_checks = 0
    fresh_checks = 0
    remainders = {}
    cases = 0
    for initial in product((0, 1), repeat=3):
        for drive in product((0, 1), repeat=4):
            cells = reconstruct(initial, drive)
            cases += 1
            # Independent numbered-table verification of every available
            # gate whose output site is at or to the left of the drive.
            for depth in (0, 1, 2):
                i = -1 - depth
                for t in range(3 - depth):
                    value = (30 >> (4 * cells[i - 1, t]
                                    + 2 * cells[i, t] + cells[i + 1, t])) & 1
                    assert cells[i, t + 1] == value
                    gate_checks += 1
            for depth in (1, 2, 3):
                i = -1 - depth
                changed_drive = list(drive)
                changed_drive[depth] ^= 1
                changed = reconstruct(initial, tuple(changed_drive))
                assert cells[i, 0] ^ changed[i, 0] == 1
                for j in range(i + 1, len(initial)):
                    assert cells[j, 0] == changed[j, 0]
                # Every later boundary bit is varied by the exhaustive loop;
                # this key fixes only the older noise and arbitrary initial row.
                key = (initial, depth, drive[:depth])
                remainder = cells[i, 0] ^ drive[depth]
                if key in remainders:
                    assert remainders[key] == remainder
                remainders[key] = remainder
                fresh_checks += 1
    return {"initial_right_width": 3, "drive_length": 4,
            "left_sites": [-2, -3, -4], "spacetime_cases": cases,
            "numbered_rule_left_gate_checks": gate_checks,
            "fresh_future_flip_checks": fresh_checks,
            "older_noise_remainder_classes": len(remainders),
            "strict_right_tail_unchanged": True}


def periodic_continuity_controls():
    records = []
    for word in ((0, 0, 1), (0, 1, 0)):
        image = tuple((30 >> (4 * word[i] + 2 * word[(i + 1) % 3]
                               + word[(i + 2) % 3])) & 1 for i in range(3))
        assert image == (1, 1, 1)
        sign = 1 - 2 * (word[0] | word[1])
        records.append({"word": ''.join(map(str, word)), "image": "111", "gate_sign": sign})
    assert [record["gate_sign"] for record in records] == [1, -1]
    return {"periodic_cells_checked": 6, "opposite_sign_same_image": records}


def biased_boundary_controls():
    return {"status": "PASS",
            "scope": "Exact finite controls only; stationary existence, infinite reverse kernels and infinite label entropy rely on the written proof.",
            "fresh_arrival": fresh_arrival_controls(),
            "rational_distributions": rational_distribution_controls(),
            "left_reconstruction": left_reconstruction_controls(),
            "continuity_obstruction": periodic_continuity_controls()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-receipt', action='store_true')
    parser.add_argument('--report-sha', help='Required expected frozen RESULTS.md SHA when writing the repository receipt.')
    args = parser.parse_args()
    result = biased_boundary_controls()
    if args.write_receipt:
        report = HERE / 'RESULTS.md'
        current = hashlib.sha256(report.read_bytes()).hexdigest()
        if args.report_sha != current:
            parser.error('--report-sha must match the frozen report before writing a repository receipt')
        paths = (report, Path(__file__).resolve(),
                 ROOT / 'docs/rule30/RESULTS-r1/RESULTS-r1-cylinder-cover-obstruction.md')
        result['source_sha256'] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in paths}
        output = HERE / 'biased-boundary-verification.json'
    else:
        output = Path('/tmp/rule30-biased-boundary-verification.json')
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'status': result['status'],
                      'fresh_arrival_trajectories': result['fresh_arrival']['trajectories'],
                      'rational_histories': result['rational_distributions']['boundary_histories'],
                      'reached_fibers': result['rational_distributions']['reached_conditional_fibers'],
                      'unreached_negative_fibers': result['rational_distributions']['unreached_deterministic_fibers'],
                      'left_gates': result['left_reconstruction']['numbered_rule_left_gate_checks'],
                      'future_flip_checks': result['left_reconstruction']['fresh_future_flip_checks'],
                      'receipt': str(output)}))


if __name__ == '__main__':
    main()
