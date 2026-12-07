"""Independent all-axis replay of the upfront ternary observation CNF."""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from direct_dfa_ternary_synthesis import TernarySynthesis, observation
from direct_dfa_synthesis import Glucose3
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'r1-isolated-column'))
from radix_endpoint_independent import independent

HERE = Path(__file__).resolve().parent


def assumptions(synth, model):
    result = [synth.delta[q][symbol][target]
              for q, row in enumerate(model['transitions']) for symbol, target in enumerate(row)]
    result += [variable if model['clock'][p] else -variable for p, variable in enumerate(synth.clock)]
    result += [variable if model['outputs'][p][x][q] else -variable
               for p, row in enumerate(synth.outputs) for x, words in enumerate(row)
               for q, variable in enumerate(words)]
    return result


def main():
    synth = TernarySynthesis()
    pairs_checked = 0
    for record in synth.axis_records:
        axis = record['axis']
        exact, _ = independent(axis)
        assert exact == {tuple(item['states']) for item in record['exact']['pairs']}
        pairs = {tuple(sorted((a, b))) for a, b in exact if a != b}
        expected = sorted({-synth.delta[q][3*d][axis[q][d]] for q in range(3) for d in range(3)} |
                          {synth.selectors[p, a, b] for p in range(3) for a, b in pairs})
        assert record['clause'] == expected and tuple(expected) in synth.cnf.clauses
        pairs_checked += len(exact)
    clauses_checked = 0
    for p in range(3):
        for q in range(3):
            for target in range(3):
                d = synth.delta[q][3*p+1][target]
                v, g = synth.composed[p][q], synth.outputs[p][1][target]
                assert tuple(sorted((-d, -v, g))) in synth.cnf.clauses
                assert tuple(sorted((-d, v, -g))) in synth.cnf.clauses
                clauses_checked += 2
        for a in range(3):
            for b in range(a+1, 3):
                selector = synth.selectors[p, a, b]
                v, w = synth.composed[p][a], synth.composed[p][b]
                for clause in ((-selector, -synth.clock[p]), (-selector, v, w), (-selector, -v, -w)):
                    assert tuple(sorted(clause)) in synth.cnf.clauses
                    clauses_checked += 1
    # A genuine automatic aperiodic observation, not a Rule30 diagram:
    # parity of the count of ternary digit2, with an unused padded state.
    clock = [1, 0, 0]
    delta = [[q ^ int(t == 2) for t in range(3) for x in range(3)] for q in (0, 1)] + [[0]*9]
    output = [[[clock[p]]*3 if x == 0 else ([0, 1, 0] if x == 1 else [0]*3)
               for x in range(7)] for p in range(3)]
    model = dict(radix=3, period=3, spatial=7, transitions=delta, outputs=output, clock=clock)
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=assumptions(synth, model))
        assignment = set(solver.get_model())
        for p in range(3):
            for q in range(3):
                assert int(synth.composed[p][q] in assignment) == output[p][1][delta[q][3*p+1]]
        actual = observation(model)
        assert actual['aperiodic']
        for p in range(3):
            model['outputs'][p][1] = [0]*3
        assert not observation(model)['aperiodic']
        assert not solver.solve(assumptions=assumptions(synth, model))
    report = dict(evidence='C independent observation-encoding replay',
                  axis_tables=len(synth.axis_records), endpoint_pairs=pairs_checked,
                  composition_and_selector_clauses=clauses_checked,
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  aperiodic_digit_two_control=actual, constant_neighbour_rejected=True,
                  scope='Exact all-axis observation condition; no Rule30 diagram is asserted by the isolated control')
    path = HERE/'direct-dfa-ternary-observation-independent.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'aperiodic_digit_two_control'}, indent=2))


if __name__ == '__main__':
    main()
