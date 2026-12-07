"""Exact all-coordinate check of a most-significant-bit 2D DFA diagram.

The quadrant t>=0,x>=0 suffices: gates are checked for x>=1; the prescribed
centre and right half-plane uniquely reconstruct all columns to the left.
At common digit length, coordinate prefix differences for t+1,t and
x-1,x,x+1 stay respectively in {0,1},{-1,0},{0,1}.  If a difference leaves
its range, no suffix can restore the required final difference.  A finite
product closure therefore covers all local Rule gates exactly.
"""
from collections import deque
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def value(model, t, x):
    assert t >= 0 and x >= 0
    state = 0
    for bit in range(max(t.bit_length(), x.bit_length(), 1)-1, -1, -1):
        state = model['transitions'][state][2*((t >> bit) & 1)+((x >> bit) & 1)]
    return model['outputs'][t % model['period']][x % model['spatial']][state]


def bit_transitions(differences):
    dt, dm, dp = differences
    for t, tn, xm, x, xp in itertools.product((0, 1), repeat=5):
        following = (2*dt+tn-t, 2*dm+xm-x, 2*dp+xp-x)
        if following[0] in (0, 1) and following[1] in (-1, 0) and following[2] in (0, 1):
            yield (t, tn, xm, x, xp), following


BIT_TRANSITIONS = {d: list(bit_transitions(d))
                   for d in itertools.product((0, 1), (-1, 0), (0, 1))}


def check_centre(model):
    period = model['period']
    states = {(0, 0, False): 0}
    queue = deque(states)
    while queue:
        q, phase, positive = state = queue.popleft()
        t = states[state]
        if positive and model['outputs'][phase][0][q] != model['clock'][phase]:
            return dict(valid=False, time=t, states=len(states))
        for bit in (0, 1):
            following = (model['transitions'][q][2*bit], (2*phase+bit) % period, positive or bool(bit))
            if following not in states:
                states[following] = 2*t+bit
                queue.append(following)
    return dict(valid=True, states=len(states), closure=sorted(states))


def check_gates(model, rule=30, state_cap=500000, bad_cap=1):
    assert model['transitions'][0][0] == 0
    period, spatial = model['period'], model['spatial']
    # Four core states: left, middle, right, next-time middle; three
    # coordinate prefix differences; actual t/x residues.
    initial = (0, 0, 0, 0, 0, 0, 0, 0, 0)
    representatives = {initial: (0, 0)}
    queue = deque([initial])
    transition_count = 0
    terminal_count = 0
    failures = []
    while queue:
        state = queue.popleft()
        ql, qm, qr, qn, dt, dm, dp, phase, space = state
        t, x = representatives[state]
        if (dt, dm, dp) == (1, -1, 1):
            terminal_count += 1
            left = model['outputs'][phase][(space-1) % spatial][ql]
            middle = model['outputs'][phase][space][qm]
            right = model['outputs'][phase][(space+1) % spatial][qr]
            following = model['outputs'][(phase+1) % period][space][qn]
            want = (rule >> (4*left+2*middle+right)) & 1
            if following != want:
                assert x >= 1
                assert [value(model, t, x-1), value(model, t, x), value(model, t, x+1), value(model, t+1, x)] == [left, middle, right, following]
                failures.append(dict(time=t, space=x, values=[left, middle, right, following]))
                if len(failures) >= bad_cap:
                    return dict(valid=False, **failures[0], failures=failures,
                                states=len(representatives), terminals=terminal_count)
        for bits, nd in BIT_TRANSITIONS[dt, dm, dp]:
            tb, tnb, xmb, xb, xpb = bits
            transition_count += 1
            following = (model['transitions'][ql][2*tb+xmb],
                         model['transitions'][qm][2*tb+xb],
                         model['transitions'][qr][2*tb+xpb],
                         model['transitions'][qn][2*tnb+xb],
                         *nd, (2*phase+tb) % period, (2*space+xb) % spatial)
            if following not in representatives:
                if len(representatives) >= state_cap:
                    if failures:
                        return dict(valid=False, **failures[0], failures=failures,
                                    states=len(representatives), terminals=terminal_count)
                    return dict(valid=None, reason='closure state cap', states=len(representatives))
                representatives[following] = (2*t+tb, 2*x+xb)
                queue.append(following)
    if failures:
        return dict(valid=False, **failures[0], failures=failures,
                    states=len(representatives), terminals=terminal_count, complete_closure=True)
    closure = [[*state, *representatives[state]] for state in sorted(representatives)]
    return dict(valid=True, states=len(representatives), terminals=terminal_count,
                transitions=transition_count, closure=closure)


def rule90_control():
    from additive_exact_contexts import lift, source_bit
    patterns = [2]
    index = {2: 0}
    transitions = []
    for pattern in patterns:
        row = []
        for time_bit, space_bit in itertools.product((0, 1), repeat=2):
            following = lift(pattern, 1, time_bit, space_bit, 90)
            if following not in index:
                index[following] = len(patterns)
                patterns.append(following)
            row.append(index[following])
        transitions.append(row)
    model = dict(period=2, spatial=1, transitions=transitions,
                 outputs=[[[p >> 1 & 1 for p in patterns]]] * 2, clock=[0, 0])
    centre, gates = check_centre(model), check_gates(model, rule=90)
    assert centre['valid'] and gates['valid']
    checks = 0
    for t in range(128):
        for x in range(128):
            assert value(model, t, x) == source_bit(t, x, rule=90)
            checks += 1
    report = dict(evidence='U+C', rule=90, model=model, patterns=patterns,
                  centre=centre, gates=gates, direct_source_checks=checks,
                  symbolic_neighbour='r(t)=1 exactly when t=2^j-1, j>=1; t>=1 centre is zero')
    output = HERE / 'direct-dfa-rule90-control.json'
    output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != 'closure'} if isinstance(v, dict) else v)
                      for k, v in report.items()}, indent=2))


if __name__ == '__main__':
    rule90_control()
