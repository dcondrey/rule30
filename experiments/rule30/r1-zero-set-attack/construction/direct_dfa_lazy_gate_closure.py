"""Necessary shared reachability clauses, instantiated from checked cores.

Unlike coordinate-path cuts, joint-prefix flags can share consequences
between different paths and different parameter candidates.  Every saved
edge is universally valid under its four explicit transition guards.
Only the complete checker may accept a model; a partial closure cannot.
"""
from collections import deque
import itertools
import json

from memory2_pair_extension import FWD, HERE
from direct_dfa_check import BIT_TRANSITIONS, check_gates
from direct_dfa_gate_closure import bare_synth, fix
from pysat.solvers import Glucose3


class LazyGateClosure:
    def __init__(self, synth):
        self.synth = synth
        self.cnf = synth.cnf
        self.flags = {}
        self.edges = set()
        self.new_clauses = []
        self.initial = (0,)*9
        self.add(self.flag(self.initial))

    def add(self, *clause):
        reduced = set(clause)
        if any(-x in reduced for x in reduced):
            return
        reduced = tuple(sorted(reduced))
        if reduced not in self.cnf.clauses:
            self.cnf.clauses.add(reduced)
            self.new_clauses.append(reduced)

    def flag(self, state):
        if state in self.flags:
            return self.flags[state]
        active = self.cnf.var(('lazy_all_gate_reach', state))
        self.flags[state] = active
        ql, qm, qr, qn, dt, dm, dp, phase, space = state
        if (dt, dm, dp) == (1, -1, 1):
            s = self.synth
            inputs = (s.outputs[phase][(space-1) % s.spatial][ql],
                      s.outputs[phase][space][qm],
                      s.outputs[phase][(space+1) % s.spatial][qr])
            out = s.outputs[(phase+1) % s.period][space][qn]
            for bits in itertools.product((0, 1), repeat=3):
                self.add(-active, *(-v if b else v for v, b in zip(inputs, bits)),
                         out if FWD[s.rule](*bits) else -out)
        return active

    def edge(self, source, bits, target):
        key = source, bits, target
        if key in self.edges:
            return
        self.edges.add(key)
        ql, qm, qr, qn, dt, dm, dp, phase, space = source
        tb, tnb, xmb, xb, xpb = bits
        assert target[4:] == (2*dt+tnb-tb, 2*dm+xmb-xb, 2*dp+xpb-xb,
                              (2*phase+tb) % self.synth.period,
                              (2*space+xb) % self.synth.spatial)
        guards = [self.synth.delta[q][a][r] for q, a, r in zip(
            source[:4], (2*tb+xmb, 2*tb+xb, 2*tb+xpb, 2*tnb+xb), target[:4])]
        self.add(-self.flag(source), *(-g for g in guards), self.flag(target))

    def refine(self, model, failures=32):
        """Instantiate all traversed edges through a complete-checker BFS.

        failures=None traverses the whole graph, including failed gates.
        Returned scalar failures retain explicit representative coordinates.
        """
        assert model['period'] == self.synth.period and model['spatial'] == self.synth.spatial
        self.new_clauses = []
        representatives = {self.initial: (0, 0)}
        queue = deque([self.initial])
        bad = []
        while queue:
            source = queue.popleft()
            ql, qm, qr, qn, dt, dm, dp, phase, space = source
            if (dt, dm, dp) == (1, -1, 1):
                out = model['outputs']
                values = [out[phase][(space-1) % model['spatial']][ql],
                          out[phase][space][qm], out[phase][(space+1) % model['spatial']][qr],
                          out[(phase+1) % model['period']][space][qn]]
                if values[3] != FWD[self.synth.rule](*values[:3]):
                    bad.append(dict(time=representatives[source][0], space=representatives[source][1],
                                    state=list(source), values=values))
                    if failures is not None and len(bad) >= failures:
                        break
            for bits, nd in BIT_TRANSITIONS[(dt, dm, dp)]:
                tb, tnb, xmb, xb, xpb = bits
                delta = model['transitions']
                target = (delta[ql][2*tb+xmb], delta[qm][2*tb+xb],
                          delta[qr][2*tb+xpb], delta[qn][2*tnb+xb], *nd,
                          (2*phase+tb) % model['period'], (2*space+xb) % model['spatial'])
                self.edge(source, bits, target)
                if target not in representatives:
                    t, x = representatives[source]
                    representatives[target] = 2*t+tb, 2*x+xb
                    queue.append(target)
        return dict(valid=not bad, failures=bad, traversed_states=len(representatives),
                    joint_flags=len(self.flags), saved_edges=len(self.edges),
                    added_clauses=len(self.new_clauses))


def regression():
    records = []
    for rule in (30, 90):
        synth = bare_synth(2, rule)
        closure = LazyGateClosure(synth)
        models = []
        for free in itertools.product((0, 1), repeat=7):
            flat = (0,) + free
            model = dict(period=1, spatial=1, transitions=[list(flat[:4]), list(flat[4:])],
                         outputs=[[[0, 0]]])
            closure.refine(model, failures=None)
            models.append(model)
        accepted = rejected = 0
        with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
            for model in models:
                for labels in itertools.product((0, 1), repeat=2):
                    model = dict(model, outputs=[[list(labels)]])
                    actual = solver.solve(assumptions=fix(synth, model))
                    assert actual == check_gates(model, rule)['valid']
                    accepted += actual
                    rejected += not actual
        records.append(dict(rule=rule, accepted=accepted, rejected=rejected,
                            joint_flags=len(closure.flags), saved_edges=len(closure.edges),
                            variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses)))
    return dict(evidence='C', exhaustive_projection_checks=1024, records=records)


if __name__ == '__main__':
    result = regression()
    (HERE/'direct-dfa-lazy-gate-closure-regression.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
