"""Unknown MSB 2D DFA synthesis by exact-coordinate counterexample refinement.

The observation predicate uses the separately proved eventual-period
bound with M=N for the direct-MSB option, or the earlier safe M=2**N
reversal bound. One finite inequality past H=2**M at shift
P=2**M*lcm(1,...,M) is sufficient for aperiodicity. With extra_bits>=4*N*N
the witness-bit cap is complete; smaller caps restrict the searched class.
"""
from __future__ import annotations
import argparse
import ctypes
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
from threading import Timer
import time

from pysat.solvers import Glucose3, Cadical195
from memory2_pair_extension import Formula, FWD
from direct_dfa_check import HERE, value, check_centre, check_gates
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim


class Synthesis:
    def __init__(self, states, period, spatial, extra_bits=8, rule=30,
                 bound_mode='reversal', symmetry=False):
        assert states >= 2 and period >= 2 and period & (period-1) == 0
        self.states, self.period, self.spatial, self.rule = states, period, spatial, rule
        self.cnf = Formula()
        self.true = self.cnf.var(('true',))
        self.cnf.add(self.true)
        self.delta = [[[self.cnf.var(('delta', q, a, v)) for v in range(states)]
                       for a in range(4)] for q in range(states)]
        for row in self.delta:
            for options in row:
                self.onehot(options)
        self.cnf.add(self.delta[0][0][0])
        if symmetry:
            preceding = []
            for row in self.delta:
                for options in row:
                    for v in range(2, states):
                        self.cnf.add(-options[v], *(entry[v-1] for entry in preceding))
                    preceding.append(options)
        self.outputs = [[[self.cnf.var(('output', p, s, q)) for q in range(states)]
                         for s in range(spatial)] for p in range(period)]
        self.clock = [self.cnf.var(('clock', p)) for p in range(period)]
        self.start = [self.true]+[-self.true]*(states-1)
        self.ground_states = {(0, 0): self.start}
        self.ground_outputs = {}
        self.bound_mode = bound_mode
        self.lsd_bound = states if bound_mode == 'msb' else 2**states
        self.onset_bound = 2**self.lsd_bound
        self.period_bound = self.onset_bound*math.lcm(*range(1, self.lsd_bound+1))
        self.witness_bits = max(self.onset_bound.bit_length(), self.period_bound.bit_length())+extra_bits
        self.add_aperiodicity()

    def onehot(self, variables):
        self.cnf.add(*variables)
        for a, b in itertools.combinations(variables, 2):
            self.cnf.add(-a, -b)

    def advance(self, previous, time_bit, space_bit, tag):
        following = [self.cnf.var(('state', tag, q)) for q in range(self.states)]
        self.onehot(following)
        for q, source in enumerate(previous):
            for bit in (0, 1):
                mismatch = -time_bit if bit else time_bit
                for v in range(self.states):
                    self.cnf.add(-source, mismatch, -self.delta[q][2*bit+space_bit][v], following[v])
        return following

    def observe(self, state, phase, space, tag):
        out = self.cnf.var(('observed', tag))
        for q, active in enumerate(state):
            target = self.outputs[phase][space % self.spatial][q]
            self.cnf.add(-active, -out, target)
            self.cnf.add(-active, out, -target)
        return out

    def ground_state(self, t, x):
        if (t, x) not in self.ground_states:
            previous = self.ground_state(t//2, x//2)
            self.ground_states[t, x] = self.advance(previous, self.true if t & 1 else -self.true,
                                                   x & 1, ('coordinate', t, x))
        return self.ground_states[t, x]

    def ground_value(self, t, x):
        if (t, x) not in self.ground_outputs:
            self.ground_outputs[t, x] = self.observe(self.ground_state(t, x), t % self.period,
                                                    x % self.spatial, ('coordinate', t, x))
        return self.ground_outputs[t, x]

    def add_gate(self, t, x):
        assert t >= 0 and x >= 1
        a, b, c, out = [self.ground_value(*point) for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
        for aa, bb, cc in itertools.product((0, 1), repeat=3):
            self.cnf.add(-a if aa else a, -b if bb else b, -c if cc else c,
                         out if FWD[self.rule](aa, bb, cc) else -out)

    def add_centre(self, t):
        assert t >= 1
        out, clock = self.ground_value(t, 0), self.clock[t % self.period]
        self.cnf.add(-out, clock)
        self.cnf.add(out, -clock)

    def add_aperiodicity(self):
        n = [self.cnf.var(('witness_n', i)) for i in range(self.witness_bits)]
        self.witness_n = n
        self.cnf.add(*n[self.lsd_bound:])  # n >= 2**M
        extended = n+[-self.true]
        plus = []
        carry = -self.true
        for i, bit in enumerate(extended):
            constant = (self.period_bound >> i) & 1
            out = self.cnf.var(('witness_plus', i))
            following_carry = self.cnf.var(('witness_carry', i))
            for a, b in itertools.product((0, 1), repeat=2):
                total = a+b+constant
                guards = [-bit if a else bit, -carry if b else carry]
                self.cnf.add(*guards, out if total & 1 else -out)
                self.cnf.add(*guards, following_carry if total >= 2 else -following_carry)
            plus.append(out)
            carry = following_carry
        self.cnf.add(-carry)  # B+1 bits suffice for n+P; prohibit any overflow.
        coarse_states = []
        for branch, bits in enumerate((extended, plus)):
            state = self.start
            for index, bit in enumerate(reversed(bits)):
                state = self.advance(state, bit, 0, ('witness_core', branch, index))
            coarse_states.append(state)
        selectors = []
        low_bits = self.period.bit_length()-1
        for phase in range(self.period):
            observed = []
            for branch, coarse in enumerate(coarse_states):
                state = coarse
                for bit_index in range(low_bits-1, -1, -1):
                    bit = self.true if phase >> bit_index & 1 else -self.true
                    state = self.advance(state, bit, int(bit_index == 0),
                                         ('witness_low', phase, branch, bit_index))
                observed.append(self.observe(state, phase, 1, ('witness', phase, branch)))
            selector = self.cnf.var(('aper_phase', phase))
            selectors.append(selector)
            self.cnf.add(-selector, -self.clock[phase])
            self.cnf.add(-selector, *observed)
            self.cnf.add(-selector, *[-v for v in observed])
        self.selectors = selectors
        self.cnf.add(*selectors)

    def extract(self, assignment):
        model = dict(period=self.period, spatial=self.spatial,
                     transitions=[[next(v for v, identifier in enumerate(options) if identifier in assignment)
                                   for options in row] for row in self.delta],
                     outputs=[[[int(v in assignment) for v in words] for words in row] for row in self.outputs],
                     clock=[int(v in assignment) for v in self.clock])
        n = sum(1 << i for i, v in enumerate(self.witness_n) if v in assignment)
        phase = next(p for p, v in enumerate(self.selectors) if v in assignment)
        assert n >= self.onset_bound and model['clock'][phase] == 0
        old, new = self.period*n+phase, self.period*(n+self.period_bound)+phase
        assert value(model, old, 1) != value(model, new, 1)
        return model, dict(coarse_time=n, phase=phase, actual_times=[old, new],
                           automatic_state_bound=self.lsd_bound,
                           bound_automaton='MSB' if self.bound_mode == 'msb' else 'reversed LSD',
                           onset_bound=self.onset_bound,
                           period_bound=self.period_bound, witness_bits=self.witness_bits)


def certify_unsat(cnf, seconds, stem, solver_name='glucose3'):
    directory = HERE / 'direct-dfa-certificates'
    directory.mkdir(exist_ok=True)
    solver_type = Cadical195 if solver_name == 'cadical195' else Glucose3
    with solver_type(bootstrap_with=sorted(cnf.clauses), with_proof=True) as solver:
        timer = None if solver_name == 'cadical195' else Timer(seconds, solver.interrupt)
        if timer:
            timer.start()
        try:
            if solver_name == 'cadical195':
                started = time.monotonic()
                status = None
                while status is None and time.monotonic()-started < seconds:
                    solver.conf_budget(2000)
                    status = solver.solve_limited()
            else:
                status = solver.solve_limited(expect_interrupt=True)
        finally:
            if timer:
                timer.cancel()
        if status is not False:
            return dict(proof_verified=False, proof_status=str(status))
        if solver_name == 'cadical195':
            assert ctypes.CDLL(None).fflush(None) == 0
        lines = solver.get_proof()
    cnf_path, proof_path, log_path = [directory / (stem+suffix) for suffix in ('.cnf', '.drup', '.log')]
    cnf_path.write_text(f'p cnf {len(cnf.variables)} {len(cnf.clauses)}\n'+''.join(
        ' '.join(map(str, clause))+' 0\n' for clause in sorted(cnf.clauses)))
    proof_path.write_text('\n'.join(lines)+'\n')
    check = subprocess.run([drat_trim(), str(cnf_path), str(proof_path)],
                           capture_output=True, text=True, timeout=60)
    log_path.write_text(check.stdout+check.stderr)
    assert check.returncode == 0 and 's VERIFIED' in check.stdout
    return dict(proof_verified=True, proof_files={str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                                 for p in (cnf_path, proof_path, log_path)})


def run(args):
    synth = Synthesis(args.states, args.period, args.spatial, args.extra_bits, args.rule,
                      args.bound_mode, args.symmetry)
    if args.nonzero_clock:
        assert args.rule == 30
        synth.cnf.add(*synth.clock)
    # Cheap seed constraints, all necessary actual-coordinate equations.
    for t in range(1, 2*args.period):
        synth.add_centre(t)
    for t in range(2*args.period):
        for x in range(1, 2*args.spatial+1):
            synth.add_gate(t, x)
    cuts = []
    if args.resume:
        previous = json.loads(Path(args.resume).read_text())
        assert (previous['states'], previous['period'], previous['spatial'], previous['rule'], previous['witness_bits']) == (
            args.states, args.period, args.spatial, args.rule, synth.witness_bits)
        cuts = previous['counterexamples'][:]
        for cut in cuts:
            if cut['kind'] == 'centre':
                synth.add_centre(cut['time'])
            else:
                synth.add_gate(cut['time'], cut['space'])
    for source in args.import_cuts:
        previous = json.loads(Path(source).read_text())
        assert (previous['states'], previous['period'], previous['spatial'], previous['rule']) == (
            args.states, args.period, args.spatial, args.rule)
        seen = {(cut['kind'], cut['time'], cut.get('space')) for cut in cuts}
        for cut in previous['counterexamples']:
            key = (cut['kind'], cut['time'], cut.get('space'))
            if key in seen:
                continue
            seen.add(key)
            copied = {k: v for k, v in cut.items() if k != 'candidate'}
            cuts.append(copied)
            if cut['kind'] == 'centre':
                synth.add_centre(cut['time'])
            else:
                synth.add_gate(cut['time'], cut['space'])
    resumed_cuts = len(cuts)
    started = time.monotonic()
    candidates = []
    status = None
    reason = 'iteration cap'
    certificate = None
    solver_type = Cadical195 if args.solver == 'cadical195' else Glucose3
    solve_chunks = 0
    with solver_type(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        timer = None if args.solver == 'cadical195' else Timer(args.seconds, solver.interrupt)
        if timer:
            timer.start()
        try:
            for iteration in range(args.iterations):
                if time.monotonic()-started >= args.seconds:
                    status, reason = None, 'time cap'
                    break
                if args.solver == 'cadical195':
                    status = None
                    while status is None and time.monotonic()-started < args.seconds:
                        solver.conf_budget(args.conflict_chunk)
                        status = solver.solve_limited()
                        solve_chunks += 1
                else:
                    status = solver.solve_limited(expect_interrupt=True)
                    solve_chunks += 1
                if status is not True:
                    reason = 'UNSAT' if status is False else 'time cap'
                    break
                model, witness = synth.extract(set(solver.get_model()))
                candidates.append(dict(model=model, witness=witness))
                centre = check_centre(model)
                if not centre['valid']:
                    pending = [dict(kind='centre', time=centre['time'])]
                else:
                    gates = check_gates(model, args.rule, args.closure_cap, args.batch)
                    if gates['valid'] is None:
                        status, reason = None, gates['reason']
                        break
                    if gates['valid']:
                        certificate = dict(model=model, aperiodicity_witness=witness,
                                           centre=centre, gates=gates)
                        reason = 'verified full closure, periodicity lemma required'
                        break
                    pending = [dict(kind='gate', **failure) for failure in gates['failures']]
                before = set(synth.cnf.clauses)
                for cut in pending:
                    cut['candidate'] = len(candidates)-1
                    if cut['kind'] == 'centre':
                        synth.add_centre(cut['time'])
                    else:
                        synth.add_gate(cut['time'], cut['space'])
                fresh = sorted(synth.cnf.clauses-before)
                assert fresh
                solver.append_formula(fresh)
                cuts.extend(pending)
                if iteration and iteration % 50 == 0:
                    print(json.dumps(dict(progress=True, candidates=len(candidates), cuts=len(cuts),
                                          seconds=time.monotonic()-started)), flush=True)
            else:
                status = None
        finally:
            if timer:
                timer.cancel()
        solver_statistics = solver.accum_stats()
    report = dict(evidence='C' if status is not None else 'M', rule=args.rule,
                  states=args.states, period=args.period, spatial=args.spatial,
                  automatic_state_bound=synth.lsd_bound, onset_bound=synth.onset_bound,
                  period_bound=synth.period_bound, witness_bits=synth.witness_bits,
                  bound_mode=args.bound_mode, canonical_state_numbering=args.symmetry,
                  nonzero_clock_required=args.nonzero_clock,
                  solver=args.solver, solve_chunks=solve_chunks, solver_statistics=solver_statistics,
                  witness_cap_complete=args.extra_bits >= 4*args.states*args.states,
                  caps=dict(seconds=args.seconds, iterations=args.iterations, closure_states=args.closure_cap,
                            gate_batch=args.batch),
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  sat=status, reason=reason, seconds=time.monotonic()-started,
                  refinements=len(cuts), resumed_cuts=resumed_cuts, counterexamples=cuts,
                  candidate_models=candidates, extra_bits=args.extra_bits)
    if certificate:
        report['certificate'] = certificate
    elif status is False:
        report.update(certify_unsat(synth.cnf, args.seconds,
                                   f'R{args.rule}-N{args.states}-T{args.period}-q{args.spatial}'+args.tag,
                                   args.solver))
    output = HERE / (f'direct-dfa-R{args.rule}-N{args.states}-T{args.period}-q{args.spatial}'+args.tag+'.json')
    output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: ({'model': v['model'], 'aperiodicity_witness': v['aperiodicity_witness'],
                          'centre_states': v['centre']['states'], 'gate_states': v['gates']['states']}
                         if k == 'certificate' else v)
                      for k, v in report.items() if k not in ('counterexamples', 'candidate_models')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--states', type=int, default=3)
    parser.add_argument('--period', type=int, default=4)
    parser.add_argument('--spatial', type=int, default=14)
    parser.add_argument('--extra-bits', type=int, default=8)
    parser.add_argument('--rule', type=int, choices=(30, 90), default=30)
    parser.add_argument('--seconds', type=float, default=60)
    parser.add_argument('--iterations', type=int, default=1000)
    parser.add_argument('--closure-cap', type=int, default=500000)
    parser.add_argument('--batch', type=int, default=1)
    parser.add_argument('--resume', type=Path)
    parser.add_argument('--tag', default='')
    parser.add_argument('--bound-mode', choices=('reversal', 'msb'), default='reversal')
    parser.add_argument('--symmetry', action='store_true')
    parser.add_argument('--import-cuts', type=Path, action='append', default=[])
    parser.add_argument('--nonzero-clock', action='store_true')
    parser.add_argument('--solver', choices=('glucose3', 'cadical195'), default='glucose3')
    parser.add_argument('--conflict-chunk', type=int, default=2000)
    run(parser.parse_args())
