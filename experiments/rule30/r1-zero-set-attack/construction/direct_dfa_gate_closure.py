"""Existential Horn closure encoding of ALL coordinate gates of a 2D DFA.

The four coordinate-prefix core states form a joint relation.  An edge
updates its four components in stages, preserving their correlations.
Reachability flags may overapproximate the least closure.  They cannot
exclude an actually reachable tuple; choosing the least closure proves
completeness.  No finite coordinate cutoff occurs in this encoding.
"""
import itertools
import json
import time
from types import SimpleNamespace

from pysat.solvers import Glucose3
from memory2_pair_extension import Formula, FWD, HERE
from direct_dfa_check import BIT_TRANSITIONS, check_gates


def add_gate_closure(synth, collapse_time=False):
    """Add exact all-coordinate Rule gates; return construction counts.

    collapse_time explicitly EQUATES every time output table to phase zero.
    This intentionally restricts the class unless those equalities already
    hold.  Spatial residues are retained in either mode.
    """
    n, spatial, cnf = synth.states, synth.spatial, synth.cnf
    before_v, before_c = len(cnf.variables), len(cnf.clauses)
    period = 1 if collapse_time else synth.period
    if collapse_time:
        for phase in range(1, synth.period):
            for x in range(spatial):
                for q in range(n):
                    a, b = synth.outputs[0][x][q], synth.outputs[phase][x][q]
                    cnf.add(-a, b)
                    cnf.add(a, -b)
    tuples = list(itertools.product(range(n), repeat=4))
    relations = {}
    for differences in BIT_TRANSITIONS:
        for phase in range(period):
            for space in range(spatial):
                key = differences, phase, space
                relations[key] = {qs: cnf.var(('all_gate_reach', key, qs)) for qs in tuples}
    cnf.add(relations[((0, 0, 0), 0, 0)][(0, 0, 0, 0)])
    terminal = (1, -1, 1)
    for phase in range(period):
        for space in range(spatial):
            for qs, active in relations[(terminal, phase, space)].items():
                ql, qm, qr, qn = qs
                values = (synth.outputs[phase][(space-1) % spatial][ql],
                          synth.outputs[phase][space][qm],
                          synth.outputs[phase][(space+1) % spatial][qr])
                out = synth.outputs[(phase+1) % period][space][qn]
                for bits in itertools.product((0, 1), repeat=3):
                    cnf.add(-active, *(-v if b else v for v, b in zip(values, bits)),
                            out if FWD[synth.rule](*bits) else -out)
    edges = 0
    for differences, transitions in BIT_TRANSITIONS.items():
        for bits, following_d in transitions:
            tb, tnb, xmb, xb, xpb = bits
            symbols = (2*tb+xmb, 2*tb+xb, 2*tb+xpb, 2*tnb+xb)
            for phase in range(period):
                for space in range(spatial):
                    source_key = differences, phase, space
                    target_key = following_d, (2*phase+tb) % period, (2*space+xb) % spatial
                    edge = (source_key, bits, target_key)
                    previous = relations[source_key]
                    for component, symbol in enumerate(symbols):
                        following = (relations[target_key] if component == 3 else
                                     {qs: cnf.var(('all_gate_stage', edge, component, qs)) for qs in tuples})
                        for qs, active in previous.items():
                            for next_q in range(n):
                                changed = qs[:component] + (next_q,) + qs[component+1:]
                                cnf.add(-active, -synth.delta[qs[component]][symbol][next_q],
                                        following[changed])
                        previous = following
                    edges += 1
    return dict(states=n, period=period, spatial=spatial, collapsed_time=collapse_time,
                joint_reach_variables=len(relations)*n**4, edge_groups=edges,
                added_variables=len(cnf.variables)-before_v,
                added_clauses=len(cnf.clauses)-before_c,
                complete_coordinate_constraints=True)


def bare_synth(states, rule=30, period=1, spatial=1):
    cnf = Formula()
    delta = [[[cnf.var(('delta', q, a, r)) for r in range(states)]
              for a in range(4)] for q in range(states)]
    for row in delta:
        for options in row:
            cnf.add(*options)
            for a, b in itertools.combinations(options, 2):
                cnf.add(-a, -b)
    cnf.add(delta[0][0][0])
    outputs = [[[cnf.var(('output', p, x, q)) for q in range(states)]
                for x in range(spatial)] for p in range(period)]
    return SimpleNamespace(states=states, rule=rule, period=period, spatial=spatial,
                           cnf=cnf, delta=delta, outputs=outputs)


def fix(synth, model):
    answer = [synth.delta[q][a][target] for q, row in enumerate(model['transitions'])
              for a, target in enumerate(row)]
    answer += [synth.outputs[p][x][q] if bit else -synth.outputs[p][x][q]
               for p, phase in enumerate(model['outputs'])
               for x, row in enumerate(phase) for q, bit in enumerate(row)]
    return answer


def regression():
    started = time.monotonic()
    counts = []
    for rule in (30, 90):
        synth = bare_synth(2, rule)
        setup = add_gate_closure(synth)
        accepted = rejected = 0
        with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
            for free in itertools.product((0, 1), repeat=7):
                flat = (0,) + free
                transitions = [list(flat[:4]), list(flat[4:])]
                for outputs in itertools.product((0, 1), repeat=2):
                    model = dict(period=1, spatial=1, transitions=transitions,
                                 outputs=[[list(outputs)]])
                    expected = check_gates(model, rule)['valid']
                    actual = solver.solve(assumptions=fix(synth, model))
                    assert actual == expected, (rule, model, expected, actual)
                    accepted += int(actual)
                    rejected += int(not actual)
        counts.append(dict(rule=rule, accepted=accepted, rejected=rejected, setup=setup,
                           variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses)))
    from direct_dfa_rule90_minimal import model as rule90_model
    control = rule90_model(period=2, spatial=1)
    synth = bare_synth(3, 90, 2, 1)
    setup = add_gate_closure(synth, collapse_time=True)
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix(synth, control))
    result = dict(evidence='C', exhaustive_two_state_models=1024, counts=counts,
                  full_rule90_control=True, rule90_setup=setup,
                  seconds=time.monotonic()-started)
    return result


if __name__ == '__main__':
    result = regression()
    path = HERE/'direct-dfa-gate-closure-regression.json'
    path.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
