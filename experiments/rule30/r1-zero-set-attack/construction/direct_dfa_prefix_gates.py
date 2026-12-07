"""Necessary Rule gates uniformly over all reachable paired-digit prefixes.

No centre condition is imposed.  A finite suffix-depth check is not the
all-coordinate checker.  It is a class-preserving strengthening for synthesis.
"""
from __future__ import annotations

import itertools
from collections import deque

from memory2_pair_extension import FWD


def odd_part(n):
    assert n >= 1
    while n % 2 == 0:
        n //= 2
    return n


def min_depth(synth):
    return max((synth.period // odd_part(synth.period)).bit_length() - 1,
               (synth.spatial // odd_part(synth.spatial)).bit_length() - 1)


def add_prefix_reachability(synth):
    """Existential closed superset of the exact finite prefix-reachable set."""
    if hasattr(synth, 'prefix_reach'):
        return synth.prefix_reach
    tm, xm = odd_part(synth.period), odd_part(synth.spatial)
    reach = {(q, t, x): synth.cnf.var(('prefix_reach', q, t, x))
             for q in range(synth.states) for t in range(tm) for x in range(xm)}
    synth.cnf.add(reach[0, 0, 0])
    for (q, t, x), active in reach.items():
        for symbol in range(4):
            nt, nx = (2*t + symbol//2) % tm, (2*x + symbol % 2) % xm
            for target in range(synth.states):
                synth.cnf.add(-active, -synth.delta[q][symbol][target], reach[target, nt, nx])
    synth.prefix_reach = reach
    return reach


def exact_reachable(model):
    """Concrete least set and a finite coordinate prefix witnessing each item."""
    tm, xm = odd_part(model['period']), odd_part(model['spatial'])
    records = {(0, 0, 0): (0, 0)}
    pending = deque(records)
    while pending:
        q, t, x = pending.popleft()
        wt, wx = records[q, t, x]
        for symbol in range(4):
            key = (model['transitions'][q][symbol],
                   (2*t + symbol//2) % tm, (2*x + symbol % 2) % xm)
            if key not in records:
                records[key] = (2*wt + symbol//2, 2*wx + symbol % 2)
                pending.append(key)
    return records


class PrefixGates:
    def __init__(self, synth):
        self.synth = synth
        self.reach = add_prefix_reachability(synth)
        self.states = {}
        self.values = {}
        self.depths = set()

    def state(self, q, depth, t, x):
        key = q, depth, t, x
        if key not in self.states:
            if depth == 0:
                assert t == x == 0
                self.states[key] = [self.synth.true if j == q else -self.synth.true
                                    for j in range(self.synth.states)]
            else:
                previous = self.state(q, depth-1, t//2, x//2)
                self.states[key] = self.synth.advance(
                    previous, self.synth.true if t & 1 else -self.synth.true,
                    x & 1, ('prefix_suffix', *key))
        return self.states[key]

    def value(self, q, rt, rx, depth, t, x):
        key = q, rt, rx, depth, t, x
        if key not in self.values:
            phase = ((1 << depth)*rt + t) % self.synth.period
            space = ((1 << depth)*rx + x) % self.synth.spatial
            self.values[key] = self.synth.observe(
                self.state(q, depth, t, x), phase, space, ('prefix_suffix', *key))
        return self.values[key]

    def add_depth(self, depth):
        assert depth >= max(2, min_depth(self.synth))
        assert depth not in self.depths
        self.depths.add(depth)
        side = 1 << depth
        old = len(self.synth.cnf.variables), len(self.synth.cnf.clauses)
        gates = 0
        for (q, rt, rx), active in self.reach.items():
            for t in range(side-1):
                for x in range(1, side-1):
                    outputs = [self.value(q, rt, rx, depth, *coordinate)
                               for coordinate in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
                    for a, b, c in itertools.product((0, 1), repeat=3):
                        actual = (a, b, c, FWD[self.synth.rule](a, b, c))
                        clause = [-v if bit else v for v, bit in zip(outputs[:3], actual[:3])]
                        self.synth.cnf.add(-active, *clause, outputs[3] if actual[3] else -outputs[3])
                    gates += 1
        return dict(depth=depth, prefix_states=len(self.reach), symbolic_gates=gates,
                    added_variables=len(self.synth.cnf.variables)-old[0],
                    added_clauses=len(self.synth.cnf.clauses)-old[1])


def check_prefix_depth(model, depth, rule=30):
    """Scalar check of the same finite necessary conditions, with exact prefixes."""
    from direct_dfa_check import value
    tm, xm = odd_part(model['period']), odd_part(model['spatial'])
    assert (1 << depth) % (model['period']//tm) == 0
    assert (1 << depth) % (model['spatial']//xm) == 0
    side = 1 << depth
    count = 0
    for (q, rt, rx), (pt, px) in exact_reachable(model).items():
        for t in range(side-1):
            for x in range(1, side-1):
                coords = [(side*pt+u, side*px+v)
                          for u, v in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
                observed = [value(model, *coordinate) for coordinate in coords]
                count += 1
                if observed[3] != FWD[rule](*observed[:3]):
                    return dict(valid=False, prefix=[q, rt, rx], prefix_coordinate=[pt, px],
                                time=side*pt+t, space=side*px+x, values=observed, gates=count)
    return dict(valid=True, gates=count)


def make_prefix_cut(synth, model, violation, candidate):
    """Refute a bad low-digit gate at every prefix of its reachable type.

    This uses a reach flag as well as actual transition/output literals.
    It cannot be imported into a base without the reachability constraints.
    """
    from direct_dfa_path_cegis import output_cube
    assert violation['kind'] == 'gate'
    t, x = violation['time'], violation['space']
    assert t >= 0 and x >= 1
    depth = min_depth(synth)
    while ((t >> depth) != ((t+1) >> depth)
           or ((x-1) >> depth) != ((x+1) >> depth)):
        depth += 1
    pt, px = t >> depth, x >> depth
    q = 0
    prefix_symbols = []
    for bit in range(max(pt.bit_length(), px.bit_length(), 1)-1, -1, -1):
        symbol = 2*((pt >> bit) & 1) + ((px >> bit) & 1)
        prefix_symbols.append(symbol)
        q = model['transitions'][q][symbol]
    key = q, pt % odd_part(synth.period), px % odd_part(synth.spatial)
    assert key in exact_reachable(model)
    reach = add_prefix_reachability(synth)[key]
    paths = []
    for ct, cx in ((t, x-1), (t, x), (t, x+1), (t+1, x)):
        state = q
        steps = []
        for bit in range(depth-1, -1, -1):
            symbol = 2*((ct >> bit) & 1) + ((cx >> bit) & 1)
            target = model['transitions'][state][symbol]
            steps.append(dict(source=state, symbol=symbol, target=target,
                              literal=synth.delta[state][symbol][target]))
            state = target
        bit_value = model['outputs'][ct % synth.period][cx % synth.spatial][state]
        var = synth.outputs[ct % synth.period][cx % synth.spatial][state]
        paths.append(dict(time=ct, space=cx, steps=steps, final_state=state,
                          output_value=bit_value, output_variable=var,
                          output_literal=var if bit_value else -var))
    values = [p['output_value'] for p in paths]
    assert values == violation['values']
    assert values[3] != FWD[synth.rule](*values[:3])
    retained = output_cube(values, synth.rule)
    implicant = {reach}
    for index in retained:
        implicant.add(paths[index]['output_literal'])
        implicant.update(step['literal'] for step in paths[index]['steps'])
    assert not any(-literal in implicant for literal in implicant)
    return dict(kind='prefix_gate', candidate=candidate, time=t, space=x,
                depth=depth, prefix=list(key), prefix_coordinate=[pt, px],
                prefix_symbols=prefix_symbols, reach_literal=reach,
                paths=paths, retained_output_sites=retained,
                implicant=sorted(implicant), clause=sorted(-v for v in implicant))
