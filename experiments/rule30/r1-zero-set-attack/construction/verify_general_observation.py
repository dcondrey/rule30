"""Independent automatic-classifier versus general R1 predicate SAT checks."""
from functools import lru_cache
import gzip
import itertools
import json
import random
import sys

from pysat.solvers import Glucose3
from direct_dfa_check import HERE, value, check_gates
from direct_dfa_axis_canonical import add_axis_canonical, rename_model
from direct_dfa_general_observation import GeneralSynthesis, add_general_composition, add_catalog_record, classify_general, composed
from verify_direct_dfa_lean import independent_endpoints

sys.path.insert(0, str(HERE.parents[1] / 'r1-isolated-column'))
from canonical_axis_catalog import axes
from msb_automatic_period_bound import mismatch


@lru_cache(None)
def periodic(axis, labels):
    return mismatch(axis, labels)['eventually_periodic']


def fixed(synth, model):
    result = [synth.delta[q][a][r] for q, row in enumerate(model['transitions']) for a, r in enumerate(row)]
    result += [v if model['outputs'][p][s][q] else -v for p, row in enumerate(synth.outputs)
               for s, word in enumerate(row) for q, v in enumerate(word)]
    return result


def independent_result(model):
    axis = tuple((row[0], row[2]) for row in model['transitions'])
    period = model['period']
    centres, masks = [], []
    for phase in range(period):
        c, m = [], []
        for start in range(len(axis)):
            q = start
            for bit in range(period.bit_length()-2, 0, -1):
                q = axis[q][phase >> bit & 1]
            left = model['outputs'][phase][0][model['transitions'][q][2*(phase & 1)]]
            right = model['outputs'][phase][1][model['transitions'][q][2*(phase & 1)+1]]
            c.append(left)
            m.append((1-left)*right)
        centres.append(periodic(axis, tuple(c)))
        masks.append(periodic(axis, tuple(m)))
    return all(centres) and not all(masks)


def check_values(synth, model, assignment):
    for p, q, s in itertools.product(range(synth.period), range(synth.states), (0, 1)):
        expected = model['outputs'][p][s % synth.spatial][model['transitions'][q][2*(p & 1)+s]]
        assert int(composed(synth, p, q, s) in assignment) == expected


def small_catalog(synth):
    for size in range(1, synth.states+1):
        for axis in axes(size, 2):
            pairs, _ = independent_endpoints(axis)
            prefinal = set()
            for p in range(synth.period):
                for a, b in pairs:
                    for bit in range(synth.period.bit_length()-2, 0, -1):
                        a, b = axis[a][p >> bit & 1], axis[b][p >> bit & 1]
                    if a != b:
                        prefinal.add((p, min(a, b), max(a, b)))
            add_catalog_record(synth, dict(states=size, delta=axis, pre_final_pairs=sorted(prefinal)))


def run():
    rng = random.Random(20909)
    results = []
    for period in (2, 4):
        synth = GeneralSynthesis(2, period, 2, 90)
        add_axis_canonical(synth)
        add_general_composition(synth)
        small_catalog(synth)
        cases = accepted = 0
        with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
            for tail in itertools.product(range(2), repeat=7):
                flat = (0,)+tail
                delta = [list(flat[4*q:4*q+4]) for q in range(2)]
                assignments = (itertools.product((0, 1), repeat=8) if period == 2 else
                               ([rng.randrange(2) for _ in range(16)] for _ in range(256)))
                for bits in assignments:
                    output = [[list(bits[4*p+2*s:4*p+2*s+2]) for s in range(2)] for p in range(period)]
                    model = dict(period=period, spatial=2, transitions=delta, outputs=output)
                    expected = independent_result(model)
                    actual = solver.solve(assumptions=fixed(synth, model))
                    assert actual == expected
                    if actual:
                        check_values(synth, model, set(solver.get_model()))
                    cases += 1
                    accepted += actual
        results.append(dict(states=2, time_phases=period, spatial_classes=2, padded_cores=128,
                            assignments=cases, accepted=accepted,
                            output_labelings='all' if period == 2 else '256 deterministic random per core',
                            seed=None if period == 2 else 20909,
                            variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses)))
    source = json.loads((HERE / 'direct-dfa-rule90-control.json').read_text())['model']
    control, permutation = rename_model(source)
    control['period'] = 4
    control['outputs'] = control['outputs']*2
    control.pop('clock')
    synth = GeneralSynthesis(5, 4, 1, 90)
    add_axis_canonical(synth)
    add_general_composition(synth)
    catalog = HERE.parents[1] / 'r1-isolated-column' / 'canonical-axis-b2-N5-T4.jsonl.gz'
    catalog_count = 0
    with gzip.open(catalog, 'rt') as stream:
        for line in stream:
            add_catalog_record(synth, json.loads(line))
            catalog_count += 1
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fixed(synth, control))
        check_values(synth, control, set(solver.get_model()))
    exact = classify_general(control)
    assert exact['R1_countermodel_observation'] and check_gates(control, 90)['valid']
    row = {0: 1}
    cells = 0
    for t in range(128):
        for x in range(128):
            assert value(control, t, x) == row.get(x, 0)
            cells += 1
        row = {x: row.get(x-1, 0) ^ row.get(x+1, 0) for x in range(-t-1, t+2)}
    report = dict(evidence='C exact independent classifier/SAT comparisons and unchanged Rule90 dynamics',
                  small_class_comparisons=results, independent_classifier_calls=periodic.cache_info().currsize,
                  full_N5_catalog_control=dict(records=catalog_count, variables=len(synth.cnf.variables),
                                               clauses=len(synth.cnf.clauses), SAT=True),
                  Rule90=dict(renaming=permutation, exact_observation=exact,
                              all_coordinate_gate_closure=True, scalar_forward_cells=cells))
    (HERE / 'direct-dfa-general-observation-regression.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'Rule90'}, indent=2))
    print(json.dumps(dict(Rule90_witness=exact['masked_witness'], centre_period_bound=exact['centre_period_bound'])))


if __name__ == '__main__':
    run()
