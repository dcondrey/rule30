"""Exact observation refinements guarded only by the time-axis core.

For T=2**a, x=1 has spatial bit zero in the upper a-1 suffix digits
and spatial bit one only in the last digit. Global composed outputs
V[p,q]=g[p][1][delta[q][2*(p&1)+1]] represent that last transition
symbolically. Consequently one exact endpoint-pair clause covers every
choice of the odd-symbol transitions and output labels for a fixed axis.

This module is separate from the currently running audited backend.
"""
import itertools

from direct_dfa_observation import _record_clause


def composed_value(synth, phase, state):
    return synth.cnf.var(('observation_composed_value', phase, state))


def composed_selector(synth, phase, left, right):
    left, right = sorted((left, right))
    assert left != right
    return synth.cnf.var(('observation_composed_pair', phase, left, right))


def add_composed_base(synth):
    """Exact shared composition gates and one necessary global disjunction."""
    fresh = []
    selectors = []
    for phase in range(synth.period):
        symbol = 2*(phase & 1)+1
        for state in range(synth.states):
            value = composed_value(synth, phase, state)
            for target in range(synth.states):
                transition = synth.delta[state][symbol][target]
                output = synth.outputs[phase][1 % synth.spatial][target]
                _record_clause(synth, fresh, -transition, -value, output)
                _record_clause(synth, fresh, -transition, value, -output)
        for left, right in itertools.combinations(range(synth.states), 2):
            selector = composed_selector(synth, phase, left, right)
            a, b = composed_value(synth, phase, left), composed_value(synth, phase, right)
            _record_clause(synth, fresh, -selector, -synth.clock[phase])
            _record_clause(synth, fresh, -selector, a, b)
            _record_clause(synth, fresh, -selector, -a, -b)
            selectors.append(selector)
    _record_clause(synth, fresh, *selectors)
    return sorted(fresh)


def axis_cut_specification(model, result):
    """Semantic record independent of SAT variable numbering."""
    period = model['period']
    assert period >= 2 and period & (period-1) == 0
    delta = model['transitions']
    guards = [(q, symbol, delta[q][symbol])
              for q in result['reachable_axis_states'] for symbol in (0, 2)]
    pairs = set()
    low = period.bit_length()-1
    for phase in range(period):
        for pair in result['endpoint_relation']['pairs']:
            left, right = pair['left'], pair['right']
            for bit in range(low-1, 0, -1):
                symbol = 2*((phase >> bit) & 1)
                left, right = delta[left][symbol], delta[right][symbol]
            if left != right:
                pairs.add((phase, min(left, right), max(left, right)))
    return dict(axis_guard=[list(entry) for entry in guards],
                pre_final_pairs=[list(pair) for pair in sorted(pairs)])


def add_composed_cut(synth, model, result):
    """Necessary clause; exact for all models extending the guarded axis."""
    assert not result['aperiodic']
    specification = axis_cut_specification(model, result)
    guards = [-synth.delta[q][symbol][target] for q, symbol, target in specification['axis_guard']]
    selectors = [composed_selector(synth, p, a, b) for p, a, b in specification['pre_final_pairs']]
    fresh = []
    _record_clause(synth, fresh, *guards, *selectors)
    return dict(**specification, clauses=sorted(fresh))
