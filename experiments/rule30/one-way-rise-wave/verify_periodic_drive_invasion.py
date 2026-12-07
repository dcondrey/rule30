"""Complete local controls for the written constant-drive invasion proof."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
RULE30 = (0, 1, 1, 1, 1, 0, 0, 0)


def f(left, middle, right):
    return RULE30[4 * left + 2 * middle + right]


def shorten(row, boundary):
    """Keep only outputs whose complete initial right cone is supplied."""
    return [f(boundary if i == 0 else row[i - 1], row[i], row[i + 1])
            for i in range(len(row) - 1)]


def main():
    pair_graph = {}
    pair_count = 0
    for a, b, exterior in product((0, 1), repeat=3):
        pair_graph.setdefault((a, b), set()).add((f(1, a, b), f(a, b, exterior)))
        pair_count += 1
    assert pair_graph == {
        (0, 0): {(1, 0), (1, 1)},
        (0, 1): {(0, 1)},
        (1, 0): {(0, 0), (0, 1)},
        (1, 1): {(0, 0)},
    }

    zero_phase = {}
    five_cell_count = 0
    for b, c, d, e in product((0, 1), repeat=4):
        row = [0, b, c, d, e]
        out = tuple(shorten(shorten(row, 0), 1))
        zero_phase.setdefault(tuple(row[:3]), set()).add(out)
        if (b, c) == (0, 0):
            assert out[0] == 1
        elif (b, c) == (0, 1):
            assert out == (0, 1, 0)
        elif (b, c) == (1, 0):
            assert out == (0, 0, 0)
        else:
            assert out == (0, 0, d | e)
        five_cell_count += 1

    # Exterior bits may vary in this overapproximating graph. Its empty
    # fifth layer therefore also excludes every consistent actual right tail.
    zero_nodes = set(zero_phase)
    paths = [(state,) for state in zero_nodes]
    path_counts = [len(paths)]
    for _ in range(4):
        paths = [path + (state,) for path in paths
                 for state in zero_phase[path[-1]] if state in zero_nodes]
        path_counts.append(len(paths))
    assert path_counts[-1] == 0
    assert path_counts[-2] > 0

    # Exactly the cases in the all-k edge/interior induction for equation (7).
    front_gates = {
        (0, 0, 0): 0,
        (0, 0, 1): 1,
        (0, 1, 0): 1,
        (0, 1, 1): 1,
        (1, 0, 0): 1,
        (1, 0, 1): 0,
        (1, 1, 0): 0,
    }
    for triple, value in front_gates.items():
        assert f(*triple) == value

    # Realizable boundary switch: zero input, boundary bits 1,1,0.
    row = [0] * 5
    switch_pairs = []
    for boundary in (1, 1, 0):
        row = shorten(row, boundary)
        switch_pairs.append(row[:2])
    assert switch_pairs == [[1, 0], [0, 1], [1, 1]]
    assert all((f(0, 0, 1), f(0, 1, exterior)) == (1, 1)
               for exterior in (0, 1))

    # Mask formula phase cases and the independent left-input reconstruction.
    mask_phase_cases = 0
    for previous, neighbor in product((0, 1), repeat=2):
        current = 1
        assert (1 - current) * neighbor == (1 - current) * (1 - previous)
        mask_phase_cases += 1
    for previous, neighbor in ((1, 0), (0, 1)):
        current = 0
        assert (1 - current) * neighbor == (1 - current) * (1 - previous)
        mask_phase_cases += 1
    for current, following, neighbor in product((0, 1), repeat=3):
        mask = (1 - current) * neighbor
        left = following ^ (current | neighbor)
        assert left == following ^ current ^ mask
        assert f(left, current, neighbor) == following

    # Each five-cell arrow is universal over the only exterior input used.
    five_cell_reset = ['10101', '00101', '11101', '00001', '10011', '01110']
    reset_cases = 0
    for before, after in zip(five_cell_reset, five_cell_reset[1:]):
        assert before[-1] == '1'
        for exterior in (0, 1):
            row = [int(bit) for bit in before] + [exterior]
            assert ''.join(map(str, shorten(row, 1))) == after
            reset_cases += 1

    # The long-run assumption cannot simply be dropped: zero initialization
    # with drive 01 has x1(2)=1 on the next boundary-zero phase.
    short_run_row = shorten(shorten([0, 0, 0], 0), 1)
    assert short_run_row == [1]
    short_run_mask = short_run_row[0]
    asserted_without_reset = (1 - 0) * (1 - 1)
    assert short_run_mask != asserted_without_reset

    # Infinite Rule90 control: x0 x1 ... = (110)^infinity, so x0=1
    # and the right row starts 10 rather than the claimed universal 01.
    cycle90 = (1, 1, 0)
    for i in range(3):
        assert cycle90[i] == cycle90[(i - 1) % 3] ^ cycle90[(i + 1) % 3]
    assert (cycle90[1], cycle90[2]) == (1, 0)
    assert (1 ^ 1, 0 ^ 0) == (0, 0)  # 01 is not a Rule90 shield.

    report = HERE / 'RESULTS-PERIODIC-DRIVE-INVASION.md'
    result = {
        'status': 'pass',
        'rule30_pair_gate_assignments': pair_count,
        'zero_phase_five_cell_assignments': five_cell_count,
        'zero_phase_path_counts_by_number_of_zero_samples': path_counts,
        'front_and_checkerboard_gate_assignments': len(front_gates),
        'realizable_switch_pairs': switch_pairs,
        'gated_mask_phase_cases': mask_phase_cases,
        'left_reconstruction_identity_cases': 8,
        'five_cell_reset_exterior_cases': reset_cases,
        'five_cell_reset': five_cell_reset,
        'rule90_fixed_period_three_gate_assignments': 3,
        'negative_controls': [
            'Boundary switch 1 to 0 sends the captured pair 01 to 11.',
            'Rule90 constant-one wall has fixed right row (101)^infinity.',
            'Rule90 pair 01 is not invariant over all exterior bits.',
            'Dropping the long-one reset fails at time2 for zero initialization and drive01.',
        ],
        'scope': ('Complete local gates and a finite path graph verify the capture '
                  'lemma ingredients. The report supplies the all-length invasion '
                  'induction and the separately audited moving-to-fixed proof. '
                  'No finite trajectory census establishes an asymptotic claim.'),
        'checker_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'report_sha256': sha256(report.read_bytes()).hexdigest(),
    }
    target = HERE / 'periodic_drive_invasion_verification.json'
    target.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': 'pass', 'pair_gates': pair_count,
                      'zero_phase_gates': five_cell_count,
                      'zero_phase_path_counts': path_counts,
                      'receipt': str(target)}))


if __name__ == '__main__':
    main()
