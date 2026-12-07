"""Independent odd-period projection audit of reachable-prefix gates.

Reachability uses full residues modulo T and q, not the production
odd-part quotient. Concrete local-output variable identities are computed
by reading suffix digits directly, then compared with existential CNF.
"""
from collections import deque
import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from pysat.solvers import Glucose3
from direct_dfa_odd_phase_encoding import OddPhaseSynthesis, fix_parameters
from direct_dfa_prefix_gates import PrefixGates
from memory2_pair_extension import FWD

HERE = Path(__file__).resolve().parent


def concrete_gates(delta, period, spatial, depth):
    reached, queue = {(0, 0, 0)}, deque([(0, 0, 0)])
    while queue:
        q, t, x = queue.popleft()
        for a, b in itertools.product((0, 1), repeat=2):
            following = delta[q][2*a+b], (2*t+a) % period, (2*x+b) % spatial
            if following not in reached:
                reached.add(following)
                queue.append(following)
    side, size = 1 << depth, len(delta)
    prefixes = {(q, side*t % period, side*x % spatial) for q, t, x in reached}
    gates = set()
    def output_index(q, t0, x0, t, x):
        for position in range(depth-1, -1, -1):
            q = delta[q][2*((t >> position) & 1)+((x >> position) & 1)]
        return (((t0+t) % period)*spatial+(x0+x) % spatial)*size+q
    for q, t0, x0 in prefixes:
        for t in range(side-1):
            for x in range(1, side-1):
                gates.add(tuple(output_index(q, t0, x0, *point)
                                for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))))
    return gates, len(reached), len(prefixes)


def audit_small():
    synth = OddPhaseSynthesis(2, 40, 8, 30)
    encoding = PrefixGates(synth)
    added = encoding.add_depth(3)
    ether = [7]
    for _ in range(39):
        row = ether[-1]
        ether.append(sum(FWD[30]((row >> ((x-1) % 8)) & 1, (row >> x) & 1,
                                  (row >> ((x+1) % 8)) & 1) << x for x in range(8)))
    counts = dict(cores=0, models=0, accepted=0, rejected=0,
                  full_residue_states=0, scaled_prefix_states=0, concrete_gate_tuples=0)
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        for rest in itertools.product((0, 1), repeat=7):
            flat = (0,)+rest
            delta = [list(flat[4*q:4*q+4]) for q in range(2)]
            gates, reached, prefixes = concrete_gates(delta, 40, 8, 3)
            affected = [[] for _ in range(640)]
            for gate in gates:
                for index in set(gate):
                    affected[index].append(gate)
            for background in ('checkerboard', 'ether40'):
                outputs = [[[((x % 2) if background == 'checkerboard' else (ether[p] >> x) & 1)]*2
                            for x in range(8)] for p in range(40)]
                model = dict(period=40, spatial=8, transitions=delta, outputs=outputs)
                labels = [v for row in outputs for word in row for v in word]
                assert all(labels[g[3]] == FWD[30](*(labels[i] for i in g[:3])) for g in gates)
                # A deterministic spread through every lookup dimension.
                mutations = [None]+[(37*j+11*counts['cores']) % 640 for j in range(16)]
                for index in mutations:
                    current = labels[:]
                    if index is not None:
                        current[index] ^= 1
                    assumptions = [synth.delta[q][symbol][target]
                                   for q, row in enumerate(delta) for symbol, target in enumerate(row)]
                    assumptions += [synth.outputs[p][x][q] if current[(p*8+x)*2+q]
                                    else -synth.outputs[p][x][q]
                                    for p in range(40) for x in range(8) for q in range(2)]
                    expected = index is None or all(current[g[3]] == FWD[30](*(current[i] for i in g[:3]))
                                                   for g in affected[index])
                    actual = solver.solve(assumptions=assumptions)
                    assert actual == expected
                    counts['models'] += 1
                    counts['accepted' if actual else 'rejected'] += 1
            counts['cores'] += 1
            counts['full_residue_states'] += reached
            counts['scaled_prefix_states'] += prefixes
            counts['concrete_gate_tuples'] += len(gates)
    return dict(**counts, variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                encoding=added, sampling='All128 padded N2 cores; two exact ethers and16 one-bit mutations per ether.')


def rule90_control():
    original = json.loads((HERE/'direct-dfa-rule90-control.json').read_text())['model']
    model = dict(period=40, spatial=8, transitions=original['transitions'],
                 outputs=[[original['outputs'][p % original['period']][x % original['spatial']][:]
                           for x in range(8)] for p in range(40)])
    synth = OddPhaseSynthesis(5, 40, 8, 90)
    added = PrefixGates(synth).add_depth(3)
    gates, states, prefixes = concrete_gates(model['transitions'], 40, 8, 3)
    labels = [v for row in model['outputs'] for word in row for v in word]
    assert all(labels[g[3]] == FWD[90](*(labels[i] for i in g[:3])) for g in gates)
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix_parameters(synth, model))
    return dict(full_core_states=5, lookup_period=40, spatial=8, depth=3,
                full_residue_states=states, scaled_prefix_states=prefixes,
                exact_gate_tuples=len(gates), existential_CNF_accepted=True, encoding=added)


def main():
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control as frozen_control
    controls = frozen_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    report = dict(evidence='C independent full-residue gate projection and existential CNF checks',
                  small=audit_small(), rule90=rule90_control(), unchanged_rule90_control=controls,
                  scope='Necessary bounded suffix gates only; no complete all-coordinate or R1 claim.')
    path = HERE/'direct-dfa-prefix-odd-independent.json'
    normalized = json.loads(json.dumps(report))
    if path.exists():
        assert json.loads(path.read_text()) == normalized
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
