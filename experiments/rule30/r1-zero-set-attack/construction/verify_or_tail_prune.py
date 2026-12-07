"""Independent finite periodic-tail replay of the Rule30-only prune."""
import itertools
import json

from direct_dfa_check import HERE, value
from direct_dfa_general_observation import GeneralSynthesis, add_general_composition, add_catalog_record
from direct_dfa_axis_canonical import add_axis_canonical
from direct_dfa_or_tail_prune import add_nonzero_tail_prune
from verify_general_observation import axes, fixed, independent_result
from verify_direct_dfa_lean import independent_endpoints
from memory2_pair_extension import FWD, Glucose3


def run():
    primitive = []
    for r, right in itertools.product((0, 1), repeat=2):
        result = FWD[30](0, r, right)
        assert result == (r | right) and result >= r
        primitive.append([r, right, result])
    assert FWD[90](0, 1, 0) == 0
    synth = GeneralSynthesis(2, 2, 2, 30)
    add_axis_canonical(synth)
    add_general_composition(synth)
    records = []
    for size in (1, 2):
        for axis in axes(size, 2):
            pairs, _ = independent_endpoints(axis)
            record = dict(states=size, delta=axis,
                          endpoint_pairs=[dict(states=list(pair)) for pair in sorted(pairs)],
                          pre_final_pairs=sorted({(p, min(a, b), max(a, b))
                                                  for p in (0, 1) for a, b in pairs if a != b}))
            records.append(record)
            add_catalog_record(synth, record)
            add_nonzero_tail_prune(synth, record)
    queries = accepted = zero_rejected = 0
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        for tail in itertools.product((0, 1), repeat=7):
            flat = (0,)+tail
            delta = [list(flat[4*q:4*q+4]) for q in range(2)]
            for bits in itertools.product((0, 1), repeat=8):
                model = dict(period=2, spatial=2, transitions=delta,
                             outputs=[[list(bits[4*p+2*s:4*p+2*s+2]) for s in range(2)] for p in range(2)])
                general = independent_result(model)
                # Independent complete stable block: the two-state MSB
                # theorem gives H=4,P=4, hence times8..15 cover a full
                # eventual centre period whenever the general test passes.
                nonzero = any(value(model, t, 0) for t in range(8, 16)) if general else False
                expected = general and nonzero
                assert solver.solve(assumptions=fixed(synth, model)) == expected
                accepted += expected
                zero_rejected += general and not nonzero
                queries += 1
    forbidden = GeneralSynthesis(2, 2, 2, 90)
    prevented = False
    try:
        add_nonzero_tail_prune(forbidden, records[0])
    except AssertionError:
        prevented = True
    assert prevented
    report = dict(evidence='U Rule30 OR monotonicity plus C exact bounded-class implementation replay',
                  frozen_Rule30_zero_centre_truth_table=primitive,
                  Rule90_monotonicity_counterexample=dict(left=0, current=1, right=0, next=0),
                  Rule90_prune_application_prevented=True, full_parameter_assignments=queries,
                  nonconstant_eventual_centre_general_models_accepted=accepted,
                  eventually_zero_centre_general_models_rejected=zero_rejected)
    (HERE / 'direct-dfa-or-tail-prune-regression.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    run()
