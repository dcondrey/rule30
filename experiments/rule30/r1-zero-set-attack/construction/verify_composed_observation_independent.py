"""Independent T4/q2 exhaustive audit of composed observation cuts.

The expected endpoint relation uses the separate coarse-prefix/low-word
algorithm, and observation values are reconstructed as actual coordinates.
No production folding, selector, or eligibility helper computes expectations.
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from direct_dfa_observation import LeanSynthesis, observe
from direct_dfa_composed_observation import add_composed_base, add_composed_cut
from direct_dfa_synthesis import Glucose3
from verify_direct_dfa_lean import independent_endpoints

HERE = Path(__file__).resolve().parent


def main():
    counts = dict(axis_tables=0, padded_cores=0, parameter_assignments=0,
                  aperiodic_accepted=0, periodic_rejected=0,
                  composed_bit_checks=0, clause_checks=0,
                  independent_endpoint_pairs=0)
    for tail in itertools.product((0, 1), repeat=3):
        axis = ((0, tail[0]), (tail[1], tail[2]))
        exact, _ = independent_endpoints(axis)
        counts['independent_endpoint_pairs'] += len(exact)
        reach = {0}
        while True:
            following = reach | {axis[q][a] for q in reach for a in (0, 1)}
            if following == reach:
                break
            reach = following
        delta = [[axis[q][0], 0, axis[q][1], 0] for q in range(2)]
        reference = dict(period=4, spatial=2, transitions=delta,
                         outputs=[[[1, 1], [0, 0]] for _ in range(4)], clock=[0]*4)
        result = observe(reference)
        assert {(pair['left'], pair['right']) for pair in result['endpoint_relation']['pairs']} == exact
        synth = LeanSynthesis(2, 4, 2, 16, 90, bound_mode='msb', symmetry=False)
        old_variables, old_clauses = len(synth.cnf.variables), set(synth.cnf.clauses)
        fresh = add_composed_base(synth)
        values = [[synth.cnf.variables[('observation_composed_value', p, q)] for q in range(2)]
                  for p in range(4)]
        selectors = [synth.cnf.variables[('observation_composed_pair', p, 0, 1)] for p in range(4)]
        expected = set()
        for p in range(4):
            for q in range(2):
                for target in range(2):
                    transition = synth.delta[q][2*(p % 2)+1][target]
                    output = synth.outputs[p][1][target]
                    expected.add(tuple(sorted((-transition, -values[p][q], output))))
                    expected.add(tuple(sorted((-transition, values[p][q], -output))))
            expected.add(tuple(sorted((-selectors[p], -synth.clock[p]))))
            expected.add(tuple(sorted((-selectors[p], *values[p]))))
            expected.add(tuple(sorted((-selectors[p], *[-v for v in values[p]]))))
        expected.add(tuple(sorted(selectors)))
        assert set(fresh) == expected and synth.cnf.clauses-old_clauses == expected
        assert len(synth.cnf.variables)-old_variables == 12
        counts['clause_checks'] += len(expected)
        cut = add_composed_cut(synth, reference, result)
        pairs = sorted({(p, *sorted((axis[a][p//2], axis[b][p//2])))
                        for p in range(4) for a, b in exact
                        if axis[a][p//2] != axis[b][p//2]})
        guards = [(q, 2*bit, axis[q][bit]) for q in sorted(reach) for bit in (0, 1)]
        assert cut['axis_guard'] == [list(g) for g in guards]
        assert cut['pre_final_pairs'] == [list(pair) for pair in pairs]
        expected_cut = tuple(sorted([-synth.delta[q][a][target] for q, a, target in guards]
                                    + [selectors[p] for p, _, _ in pairs]))
        assert cut['clauses'] == [expected_cut]
        counts['clause_checks'] += 1
        counts['axis_tables'] += 1
        with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
            for odd in itertools.product((0, 1), repeat=4):
                delta = [[axis[q][0], odd[2*q], axis[q][1], odd[2*q+1]] for q in range(2)]
                fixed_core = [synth.delta[q][a][target] for q in range(2)
                              for a, target in enumerate(delta[q])]
                fixed_core += [v for p in range(4) for v in synth.outputs[p][0]]
                counts['padded_cores'] += 1
                # At x=1, appending the two low coordinate digits is
                # (time high bit,space0), then(time low bit,space1).
                targets = [[delta[axis[q][p//2]][2*(p % 2)+1] for q in range(2)]
                           for p in range(4)]
                for output_bits in itertools.product((0, 1), repeat=8):
                    labels = [output_bits[2*p:2*p+2] for p in range(4)]
                    eligible = sum(1 << p for p in range(4)
                                   if any(labels[p][targets[p][a]] != labels[p][targets[p][b]]
                                          for a, b in exact))
                    fixed_output = fixed_core + [v if labels[p][q] else -v
                                                for p in range(4) for q, v in enumerate(synth.outputs[p][1])]
                    for clock in range(16):
                        expected_sat = bool(eligible & (15 ^ clock))
                        assumptions = fixed_output + [v if (clock >> p) & 1 else -v
                                                      for p, v in enumerate(synth.clock)]
                        actual = solver.solve(assumptions=assumptions)
                        assert actual == expected_sat
                        counts['parameter_assignments'] += 1
                        counts['aperiodic_accepted' if actual else 'periodic_rejected'] += 1
                        if actual:
                            assignment = set(solver.get_model())
                            for p in range(4):
                                for q in range(2):
                                    expected_bit = labels[p][delta[q][2*(p % 2)+1]]
                                    assert int(values[p][q] in assignment) == expected_bit
                                    counts['composed_bit_checks'] += 1
    report = dict(evidence='C independent exhaustive T4/q2 check; not a Rule 30 existence result',
                  counts=counts, exact_endpoint_method='Unbounded coarse-prefix difference graph plus all fixed low words',
                  coordinate='Column 1 modulo spatial period 2; other-column outputs fixed to 1',
                  cut_scope='All odd transitions, clock bits, and neighbour output labels for each guarded axis')
    path = HERE / 'direct-dfa-composed-observation-independent.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
