"""Producer regression for exact projection of the uniform-prefix gate CNF."""
import itertools
import json
from pathlib import Path
import time

from pysat.solvers import Cadical195
from direct_dfa_general_observation import GeneralSynthesis
from direct_dfa_prefix_gates import PrefixGates, check_prefix_depth, exact_reachable

HERE = Path(__file__).resolve().parent


def assumptions(synth, model):
    out = [synth.delta[q][a][v] for q, row in enumerate(model['transitions']) for a, v in enumerate(row)]
    out.extend(variable if bit else -variable
               for phase, row in enumerate(model['outputs'])
               for space, word in enumerate(row)
               for variable, bit in zip(synth.outputs[phase][space], word))
    return out


def run():
    started = time.monotonic()
    synth = GeneralSynthesis(2, 2, 2)
    gates = PrefixGates(synth)
    size = gates.add_depth(2)
    total = accepted = 0
    with Cadical195(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        for bits in itertools.product((0, 1), repeat=7):
            flat = (0, *bits)
            delta = [list(flat[4*q:4*q+4]) for q in range(2)]
            for output in itertools.product((0, 1), repeat=8):
                model = dict(period=2, spatial=2, transitions=delta,
                             outputs=[[list(output[4*p+2*x:4*p+2*x+2]) for x in range(2)] for p in range(2)])
                expected = check_prefix_depth(model, 2)['valid']
                actual = solver.solve(assumptions=assumptions(synth, model))
                assert actual == expected, (model, expected, actual)
                if actual:
                    assignment = set(solver.get_model())
                    assert all(gates.reach[key] in assignment for key in exact_reachable(model))
                total += 1
                accepted += actual
    controls = []
    source = json.loads((HERE/'direct-dfa-rule90-control.json').read_text())['model']
    for period, spatial, depth in ((2, 1, 2), (4, 14, 2), (4, 14, 3)):
        model = dict(period=period, spatial=spatial, transitions=source['transitions'],
                     outputs=[[source['outputs'][p % 2][0] for _ in range(spatial)] for p in range(period)])
        control = GeneralSynthesis(5, period, spatial, rule=90)
        prefix = PrefixGates(control)
        stats = prefix.add_depth(depth)
        concrete = check_prefix_depth(model, depth, rule=90)
        assert concrete['valid']
        with Cadical195(bootstrap_with=sorted(control.cnf.clauses)) as solver:
            assert solver.solve(assumptions=assumptions(control, model))
        controls.append(dict(period=period, spatial=spatial, depth=depth, encoding=stats,
                             scalar=concrete, variables=len(control.cnf.variables), clauses=len(control.cnf.clauses)))
    result = dict(evidence='C', models=total, accepted=accepted, rejected=total-accepted,
                  encoding=size, variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  rule90_controls=controls, seconds=time.monotonic()-started,
                  scope='Exact finite necessary-gate encoding projection; not R1 and not full diagram closure.')
    path = HERE/'direct-dfa-prefix-gate-encoding-regression.json'
    path.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    run()
