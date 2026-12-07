"""Independent geometric suffix audit of every binary N<=5 OR-tail cut."""
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from direct_dfa_general_observation import GeneralSynthesis, add_general_composition
from direct_dfa_axis_canonical import add_axis_canonical
from direct_dfa_or_tail_prune import add_nonzero_tail_prune
from direct_dfa_odd_phase_encoding import OddPhaseSynthesis
from memory2_pair_extension import FWD

HERE = Path(__file__).resolve().parent


def state(axis, n):
    q = 0
    for bit in bin(n)[2:]:
        q = axis[q][int(bit)]
    return q


def main():
    source = HERE.parents[1]/'r1-isolated-column'/'canonical-axis-b2-N5-T4.jsonl.gz'
    synth = GeneralSynthesis(5, 4, 2, 30)
    add_axis_canonical(synth)
    add_general_composition(synth)
    counts = dict(axis_records=0, cuts=0, skipped_unobservable_axes=0,
                  actual_coordinate_prefixes=0, complete_tail_label_assignments=0)
    sample = None
    with gzip.open(source, 'rt') as stream:
        for line in stream:
            record = json.loads(line)
            sample = record
            axis = record['delta']
            counts['axis_records'] += 1
            fresh = add_nonzero_tail_prune(synth, record)
            if not record['pre_final_pairs']:
                assert not fresh
                counts['skipped_unobservable_axes'] += 1
                continue
            representatives = {}
            for item in record['endpoint_pairs']:
                n = item['witness']
                assert n >= record['H']
                assert state(axis, n) == item['states'][0]
                representatives.setdefault(item['states'][0], n)
            # Read actual time floor((4*n+p)/2) from its most significant
            # digit. This is the state before the final (timebit,space0)
            # symbol, without using the production phase-fold loop.
            visited = set()
            for n in representatives.values():
                for p in range(4):
                    visited.add((p, state(axis, (4*n+p)//2)))
                    counts['actual_coordinate_prefixes'] += 1
            guard = [-synth.axis_size_selectors[len(axis)]]
            guard += [-synth.delta[q][2*bit][target] for q, row in enumerate(axis)
                      for bit, target in enumerate(row)]
            positive = [synth.cnf.variables['general_composed_output', p, q, 0]
                        for p, q in sorted(visited)]
            expected = tuple(sorted(set(guard+positive)))
            assert fresh == [expected]
            # Independently evaluate the clause on every assignment of its
            # tail-output labels when the guard is active.  Small axes
            # suffice for exhaustive label checks; all N<=5 cuts are rebuilt.
            if len(axis) <= 3:
                for bits in itertools.product((0, 1), repeat=len(positive)):
                    assigned = dict(zip(positive, bits))
                    actual = any(assigned[lit] for lit in expected if lit > 0)
                    assert actual == any(bits)
                    counts['complete_tail_label_assignments'] += 1
            counts['cuts'] += 1
    primitive = []
    for r, right in itertools.product((0, 1), repeat=2):
        out = FWD[30](0, r, right)
        assert out == (r | right) and out >= r
        primitive.append([r, right, out])
    assert FWD[90](0, 1, 0) == 0
    for other in (GeneralSynthesis(5, 4, 2, 90), OddPhaseSynthesis(3, 40, 8, 30)):
        rejected = False
        try:
            add_nonzero_tail_prune(other, sample)
        except AssertionError:
            rejected = True
        assert rejected
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    controls = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    report = dict(evidence='U OR latch implication; C independent all-catalog clause replay',
                  catalog_compressed_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  **counts, zero_centre_rule30_truth_table=primitive,
                  rule90_monotonicity_counterexample=[0, 1, 0, 0],
                  rule90_and_unlifted_odd_period_application_rejected=True,
                  unchanged_rule90_control=controls,
                  scope='Necessary prune for Rule30 countermodel synthesis; no R1 proof or model-class exclusion.')
    path = HERE/'direct-dfa-or-tail-prune-independent.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
