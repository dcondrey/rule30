"""Complete automatic R1 predicate with no prescribed centre clock.

The centre must be eventually periodic, with any eventual period allowed
by its finite time-axis automaton. The masked neighbour (1-centre)*right
must be aperiodic. Exact endpoint-pair constraints express both conditions.
"""
import itertools

from direct_dfa_synthesis import Synthesis
from direct_dfa_observation import _record_clause, endpoint_pairs
from direct_dfa_check import value


class GeneralSynthesis(Synthesis):
    def add_aperiodicity(self):
        pass

    def __init__(self, states, period, spatial, rule=30):
        super().__init__(states, period, spatial, 0, rule, bound_mode='msb', symmetry=False)
        # These legacy variables are the final allocations, and no base
        # clause mentions them because add_aperiodicity is empty here.
        # Keep every transition/output ID unchanged for semantic gate cuts.
        assert set(self.clock).isdisjoint(abs(v) for c in self.cnf.clauses for v in c)
        for p in reversed(range(period)):
            assert self.cnf.variables[('clock', p)] == len(self.cnf.variables)
            del self.cnf.variables[('clock', p)]
        del self.clock

    def extract(self, assignment):
        return dict(period=self.period, spatial=self.spatial,
                    transitions=[[next(v for v, identifier in enumerate(options) if identifier in assignment)
                                  for options in row] for row in self.delta],
                    outputs=[[[int(v in assignment) for v in words] for words in row] for row in self.outputs])


def composed(synth, phase, state, spatial):
    return synth.cnf.var(('general_composed_output', phase, state, spatial))


def selector(synth, phase, left, right):
    left, right = sorted((left, right))
    assert left < right
    return synth.cnf.var(('general_mask_pair', phase, left, right))


def add_general_composition(synth):
    fresh = []
    for phase in range(synth.period):
        for q in range(synth.states):
            for spatial in (0, 1):
                composed_bit = composed(synth, phase, q, spatial)
                symbol = 2*(phase & 1)+spatial
                for target in range(synth.states):
                    transition = synth.delta[q][symbol][target]
                    output = synth.outputs[phase][spatial % synth.spatial][target]
                    _record_clause(synth, fresh, -transition, -composed_bit, output)
                    _record_clause(synth, fresh, -transition, composed_bit, -output)
        for a, b in itertools.combinations(range(synth.states), 2):
            selected = selector(synth, phase, a, b)
            ca, cb = composed(synth, phase, a, 0), composed(synth, phase, b, 0)
            va, vb = composed(synth, phase, a, 1), composed(synth, phase, b, 1)
            _record_clause(synth, fresh, -selected, -ca)
            _record_clause(synth, fresh, -selected, -cb)
            _record_clause(synth, fresh, -selected, va, vb)
            _record_clause(synth, fresh, -selected, -va, -vb)
    return sorted(fresh)


def phase_forests(edges):
    """One deterministic spanning forest for each phase's endpoint graph."""
    parents, forest = {}, []
    def find(p, a):
        key = (p, a)
        parents.setdefault(key, a)
        while parents[p, a] != a:
            a = parents[p, a]
        return a
    for p, a, b in sorted(set(tuple(e) for e in edges)):
        left, right = find(p, a), find(p, b)
        if left != right:
            parents[p, max(left, right)] = min(left, right)
            forest.append((p, a, b))
    return forest


def add_catalog_record(synth, record):
    size = record['states']
    guards = [-synth.axis_size_selectors[size]]
    guards += [-synth.delta[q][2*d][target] for q, row in enumerate(record['delta'])
               for d, target in enumerate(row)]
    forest = phase_forests(record['pre_final_pairs'])
    fresh = []
    eligible = []
    for phase, a, b in forest:
        ca, cb = composed(synth, phase, a, 0), composed(synth, phase, b, 0)
        _record_clause(synth, fresh, *guards, -ca, cb)
        _record_clause(synth, fresh, *guards, ca, -cb)
        eligible.append(selector(synth, phase, a, b))
    _record_clause(synth, fresh, *guards, *eligible)
    return dict(forest=[list(edge) for edge in forest], clauses=sorted(fresh))


def classify_general(model):
    """Exact eventual-centre/masked-neighbour test of a concrete model."""
    period = model['period']
    assert period >= 2 and period & (period-1) == 0
    delta = model['transitions']
    order = [0]
    mapping = {0: 0}
    for q in order:
        for symbol in (0, 2):
            target = delta[q][symbol]
            if target not in mapping:
                mapping[target] = len(order)
                order.append(target)
    axis = tuple(tuple(mapping[delta[q][symbol]] for symbol in (0, 2)) for q in order)
    relation = endpoint_pairs(axis)
    low = period.bit_length()-1
    centre_failure = masked_witness = None
    for phase in range(period):
        for pair in relation['pairs']:
            outputs = []
            for endpoint in (pair['left'], pair['right']):
                q = order[endpoint]
                for bit in range(low-1, 0, -1):
                    q = delta[q][2*((phase >> bit) & 1)]
                c = model['outputs'][phase][0][delta[q][2*(phase & 1)]]
                r = model['outputs'][phase][1 % model['spatial']][delta[q][2*(phase & 1)+1]]
                outputs.append((c, r))
            n = pair['n']
            times = [period*n+phase, period*(n+relation['period_bound'])+phase]
            assert outputs == [(value(model, t, 0), value(model, t, 1)) for t in times]
            if outputs[0][0] != outputs[1][0] and centre_failure is None:
                centre_failure = dict(phase=phase, coarse_time=n, times=times, values=outputs)
            if ((1-outputs[0][0])*outputs[0][1] != (1-outputs[1][0])*outputs[1][1]
                    and masked_witness is None):
                masked_witness = dict(phase=phase, coarse_time=n, times=times, values=outputs)
    return dict(centre_eventually_periodic=centre_failure is None,
                masked_neighbour_aperiodic=masked_witness is not None,
                R1_countermodel_observation=centre_failure is None and masked_witness is not None,
                reachable_axis_states=order, axis_size=len(order),
                onset_bound=period*relation['onset_bound'],
                centre_period_bound=period*relation['period_bound'],
                centre_failure=centre_failure, masked_witness=masked_witness,
                endpoint_relation=relation)
