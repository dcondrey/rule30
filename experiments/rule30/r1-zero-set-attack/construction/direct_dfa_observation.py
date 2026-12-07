"""Lean exact observation CEGIS for a direct MSB coordinate automaton.

For a fixed core, the all-eventually-periodic output labelings are exactly
the equalities on endpoint pairs (q(n),q(n+P)), n>=H.  The finite MSB
addition closure computes that relation independently of output labels.
A conditional cut requires a zero-clock residue to distinguish one pair,
after the fixed low-coordinate suffix has been applied.  No long binary
witness circuit is present in the synthesis CNF.
"""
from __future__ import annotations
from collections import deque
import hashlib
import itertools
import json
import math
import sys

from direct_dfa_synthesis import Synthesis, Glucose3
from direct_dfa_check import HERE, value


class LeanSynthesis(Synthesis):
    def add_aperiodicity(self):
        # Necessary for any zero-set counterexample. Exact nonperiodicity
        # is imposed by output-pair refinements once a core is proposed.
        self.cnf.add(*[-v for v in self.clock])

    def extract(self, assignment):
        return dict(period=self.period, spatial=self.spatial,
                    transitions=[[next(v for v, identifier in enumerate(options) if identifier in assignment)
                                  for options in row] for row in self.delta],
                    outputs=[[[int(v in assignment) for v in words] for words in row] for row in self.outputs],
                    clock=[int(v in assignment) for v in self.clock])


def endpoint_pairs(delta):
    """All core endpoint pairs at n,n+P for n>=H, with exact witnesses."""
    nstates = len(delta)
    assert delta[0][0] == 0
    onset = 1 << nstates
    period = onset*math.lcm(*range(1, nstates+1))
    constant = tuple(map(int, bin(period)[2:]))
    length = len(constant)
    # Read an arbitrary common high prefix before the leading1 of P,
    # then its fixed digits. Carry means into the already read high part.
    initial = (0, 0, 0, -1, 0)
    paths = {initial: (0, 0)}
    queue = deque([initial])
    endpoints = {}
    transitions = 0
    while queue:
        state = queue.popleft()
        q, r, carry_out, position, significant = state
        n, m = paths[state]
        if position == length:
            if carry_out == 0 and significant == nstates+1:
                assert n >= onset and m == n+period
                endpoints.setdefault((q, r), (n, m))
            continue
        positions = [(0, -1), (constant[0], 1)] if position == -1 else [(constant[position], position+1)]
        for fixed_bit, next_position in positions:
            for bit, carry_in in itertools.product((0, 1), repeat=2):
                other = bit+fixed_bit+carry_in-2*carry_out
                if other not in (0, 1):
                    continue
                transitions += 1
                next_length = min(nstates+1, significant+1) if significant or bit else 0
                following = (delta[q][bit], delta[r][other], carry_in, next_position, next_length)
                if following not in paths:
                    paths[following] = (2*n+bit, 2*m+other)
                    queue.append(following)
    def run(number):
        q = 0
        for bit in bin(number)[2:]:
            q = delta[q][int(bit)]
        return q
    for (q, r), (n, m) in endpoints.items():
        assert (run(n), run(m)) == (q, r)
    closure = [[*state, *paths[state]] for state in sorted(paths)]
    return dict(onset_bound=onset, period_bound=period, product_states=len(paths),
                product_transitions=transitions,
                closure_sha256=hashlib.sha256(json.dumps(closure, separators=(',', ':')).encode()).hexdigest(),
                pairs=[dict(left=q, right=r, n=endpoints[q, r][0], shifted=endpoints[q, r][1])
                       for q, r in sorted(endpoints)])


def observe(model):
    """Complete masked aperiodicity decision for a fixed parameter model."""
    period = model['period']
    assert period >= 2 and period & (period-1) == 0
    axis = [(row[0], row[2]) for row in model['transitions']]
    reachable = {0}
    queue = [0]
    for q in queue:
        for r in axis[q]:
            if r not in reachable:
                reachable.add(r)
                queue.append(r)
    relation = endpoint_pairs(axis)
    low = period.bit_length()-1
    def suffix(q, phase):
        for bit in range(low-1, -1, -1):
            symbol = 2*((phase >> bit) & 1)+int(bit == 0)
            q = model['transitions'][q][symbol]
        return q
    folded = {}
    for phase in range(period):
        for pair in relation['pairs']:
            left, right = suffix(pair['left'], phase), suffix(pair['right'], phase)
            if left == right:
                continue
            key = (phase, *sorted((left, right)))
            folded.setdefault(key, pair['n'])
    witness = None
    for (phase, left, right), n in sorted(folded.items()):
        output = model['outputs'][phase][1 % model['spatial']]
        if model['clock'][phase] == 0 and output[left] != output[right]:
            times = [period*n+phase, period*(n+relation['period_bound'])+phase]
            assert value(model, times[0], 1) != value(model, times[1], 1)
            witness = dict(phase=phase, coarse_time=n, actual_times=times,
                           onset_bound=relation['onset_bound'], period_bound=relation['period_bound'])
            break
    return dict(aperiodic=witness is not None, witness=witness,
                reachable_axis_states=sorted(reachable),
                all_diagonal=all(p['left'] == p['right'] for p in relation['pairs']),
                endpoint_relation=relation,
                folded_edges=[dict(phase=p, left=a, right=b, witness_n=folded[p, a, b])
                              for p, a, b in sorted(folded)])


def _record_clause(synth, fresh, *literals):
    values = set(literals)
    if any(-v in values for v in values):
        return
    clause = tuple(sorted(values))
    if clause not in synth.cnf.clauses:
        synth.cnf.add(*clause)
        fresh.append(clause)


def _shared_selector(synth, phase, left, right, fresh=None):
    left, right = sorted((left, right))
    assert left != right
    selector = synth.cnf.var(('observation_pair_shared', phase, left, right))
    a = synth.outputs[phase][1 % synth.spatial][left]
    b = synth.outputs[phase][1 % synth.spatial][right]
    clauses = [(-selector, -synth.clock[phase]), (-selector, a, b), (-selector, -a, -b)]
    for clause in clauses:
        if fresh is None:
            synth.cnf.add(*clause)
        else:
            _record_clause(synth, fresh, *clause)
    return selector


def add_raw_output_nonconstant(synth):
    """Necessary base condition, independent of the proposed transition core.

    An aperiodic zero-clock residue must distinguish at least two raw
    output states. This does not assert those states are reachable, so
    exact observe() remains necessary. The selectors are globally shared.
    """
    before = set(synth.cnf.clauses)
    selectors = [_shared_selector(synth, phase, a, b)
                 for phase in range(synth.period)
                 for a, b in itertools.combinations(range(synth.states), 2)]
    synth.cnf.add(*selectors)
    return sorted(synth.cnf.clauses-before)


def add_observation_cut(synth, result, model, number, share_selectors=False):
    """Conditional exact output criterion for the candidate transition core.

    All low suffix digits before the final spatial1 remain on the time
    axis. Therefore fixing all four transitions from axis-reachable
    states fixes both the endpoint relation and every folded output key.
    If all endpoint pairs are diagonal, even the suffix is irrelevant;
    fixing only the two time-axis transitions already excludes aperiodicity.
    """
    assert not result['aperiodic']
    before = None if share_selectors else set(synth.cnf.clauses)
    fresh = []
    symbols = (0, 2) if result['all_diagonal'] else range(4)
    guards = [-synth.delta[q][symbol][model['transitions'][q][symbol]]
              for q in result['reachable_axis_states'] for symbol in symbols]
    selectors = []
    for i, edge in enumerate(result['folded_edges']):
        phase = edge['phase']
        if share_selectors:
            selector = _shared_selector(synth, phase, edge['left'], edge['right'], fresh)
        else:
            selector = synth.cnf.var(('observation_pair', number, i))
            left = synth.outputs[phase][1 % synth.spatial][edge['left']]
            right = synth.outputs[phase][1 % synth.spatial][edge['right']]
            synth.cnf.add(-selector, -synth.clock[phase])
            synth.cnf.add(-selector, left, right)
            synth.cnf.add(-selector, -left, -right)
        selectors.append(selector)
    if share_selectors:
        _record_clause(synth, fresh, *guards, *selectors)
        return sorted(fresh)
    synth.cnf.add(*guards, *selectors)
    return sorted(synth.cnf.clauses-before)


def regression():
    sys.path.insert(0, str(HERE.parents[1] / 'r1-isolated-column'))
    from msb_automatic_period_bound import mismatch
    counts = []
    for nstates in (1, 2, 3):
        tables = labelings = endpoint_count = 0
        for rest in itertools.product(range(nstates), repeat=2*nstates-1):
            flat = (0,)+rest
            delta = tuple(tuple(flat[2*q:2*q+2]) for q in range(nstates))
            result = endpoint_pairs(delta)
            tables += 1
            endpoint_count += len(result['pairs'])
            for outputs in itertools.product((0, 1), repeat=nstates):
                from_pairs = all(outputs[p['left']] == outputs[p['right']] for p in result['pairs'])
                independent = mismatch(delta, outputs)['eventually_periodic']
                assert from_pairs == independent
                labelings += 1
        counts.append(dict(states=nstates, transition_tables=tables, output_labelings=labelings,
                           endpoint_pairs=endpoint_count, exact_classifier_agreement=True))
    control = json.loads((HERE / 'direct-dfa-rule90-control.json').read_text())['model']
    observed = observe(control)
    assert observed['aperiodic']
    changed = json.loads(json.dumps(control))
    changed['outputs'] = [[[0]*5] for _ in range(2)]
    excluded = observe(changed)
    assert not excluded['aperiodic'] and not excluded['all_diagonal']
    synth = LeanSynthesis(5, 2, 1, 100, 90, bound_mode='msb', symmetry=True)
    cut = add_observation_cut(synth, excluded, changed, 0)
    fixed = [synth.delta[q][a][v] for q, row in enumerate(control['transitions']) for a, v in enumerate(row)]
    fixed += [-v for v in synth.clock]
    def outputs_as_assumptions(model):
        return [identifier if model['outputs'][p][s][q] else -identifier
                for p, row in enumerate(synth.outputs) for s, words in enumerate(row)
                for q, identifier in enumerate(words)]
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert not solver.solve(assumptions=fixed+outputs_as_assumptions(changed))
        assert solver.solve(assumptions=fixed+outputs_as_assumptions(control))
    report = dict(evidence='U/C', exhaustive_output_partition_checks=counts,
                  rule90_observation=observed, conditional_cut_accepts_actual_rule90=True,
                  conditional_cut_rejects_all_zero_labels=True,
                  lean_control_variables=len(synth.cnf.variables), lean_control_clauses=len(synth.cnf.clauses))
    (HERE / 'direct-dfa-observation-regression.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'rule90_observation'}, indent=2))


if __name__ == '__main__':
    regression()
