"""Complete N3/base3/T3/q7 observation encoding and exact gate CEGIS.

All 6,561 padded ternary time-axis tables receive their exact guarded
aperiodicity condition upfront. Gate cuts negate deterministic candidate
paths forcing actual-coordinate violations. A resource cap proves nothing.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import sys
from threading import Timer
import time

from pysat.solvers import Glucose3
from memory2_pair_extension import Formula, FWD
from direct_dfa_radix_check import HERE, coordinate_path, value, check_centre, check_gates
from direct_dfa_path_cegis import output_cube, write_proof

sys.path.insert(0,str(HERE.parents[1]/'r1-isolated-column'))
from radix_automatic_period_bound import endpoint_pairs


class TernarySynthesis:
    def __init__(self):
        self.cnf=Formula()
        self.true=self.cnf.var(('true',))
        self.cnf.add(self.true)
        self.delta=[[[self.cnf.var(('delta',q,s,v)) for v in range(3)]
                     for s in range(9)] for q in range(3)]
        preceding=[]
        for row in self.delta:
            for options in row:
                self.onehot(options)
                self.cnf.add(-options[2],*(old[1] for old in preceding))
                preceding.append(options)
        self.cnf.add(self.delta[0][0][0])
        self.outputs=[[[self.cnf.var(('output',p,x,q)) for q in range(3)]
                       for x in range(7)] for p in range(3)]
        self.clock=[self.cnf.var(('clock',p)) for p in range(3)]
        self.cnf.add(*self.clock)
        self.start=[self.true,-self.true,-self.true]
        self.ground_states={(0,0):self.start}
        self.ground_outputs={}
        self.composed=[[self.cnf.var(('composed',p,q)) for q in range(3)] for p in range(3)]
        self.selectors={}
        for p in range(3):
            for q in range(3):
                for dest in range(3):
                    selected=self.delta[q][3*p+1][dest]
                    actual=self.outputs[p][1][dest]
                    composed=self.composed[p][q]
                    self.cnf.add(-selected,-actual,composed)
                    self.cnf.add(-selected,actual,-composed)
            for a,b in itertools.combinations(range(3),2):
                selector=self.cnf.var(('pair',p,a,b))
                self.selectors[p,a,b]=selector
                self.cnf.add(-selector,-self.clock[p])
                self.cnf.add(-selector,self.composed[p][a],self.composed[p][b])
                self.cnf.add(-selector,-self.composed[p][a],-self.composed[p][b])
        self.axis_records=[]
        for rest in itertools.product(range(3),repeat=8):
            entries=(0,)+rest
            axis=tuple(tuple(entries[3*q+d] for d in range(3)) for q in range(3))
            exact=endpoint_pairs(axis)
            pairs=sorted({tuple(sorted(record['states'])) for record in exact['pairs']
                          if record['states'][0]!=record['states'][1]})
            guards=[-self.delta[q][3*d][axis[q][d]] for q in range(3) for d in range(3)]
            clause=sorted(set(guards+[self.selectors[p,a,b] for p in range(3) for a,b in pairs]))
            self.cnf.add(*clause)
            self.axis_records.append(dict(axis=axis,exact=exact,clause=clause))
        assert len(self.axis_records)==6561

    def onehot(self,variables):
        self.cnf.add(*variables)
        for a,b in itertools.combinations(variables,2):self.cnf.add(-a,-b)

    def ground_state(self,t,x):
        if (t,x) not in self.ground_states:
            parent=self.ground_state(t//3,x//3)
            state=[self.cnf.var(('ground_state',t,x,q)) for q in range(3)]
            self.onehot(state)
            symbol=3*(t%3)+x%3
            for q in range(3):
                for v in range(3):self.cnf.add(-parent[q],-self.delta[q][symbol][v],state[v])
            self.ground_states[t,x]=state
        return self.ground_states[t,x]

    def ground_value(self,t,x):
        if (t,x) not in self.ground_outputs:
            out=self.cnf.var(('ground_output',t,x))
            for q,selected in enumerate(self.ground_state(t,x)):
                actual=self.outputs[t%3][x%7][q]
                self.cnf.add(-selected,-actual,out)
                self.cnf.add(-selected,actual,-out)
            self.ground_outputs[t,x]=out
        return self.ground_outputs[t,x]

    def add_centre(self,t):
        out,clock=self.ground_value(t,0),self.clock[t%3]
        self.cnf.add(-out,clock)
        self.cnf.add(out,-clock)

    def add_gate(self,t,x):
        variables=[self.ground_value(*p) for p in((t,x-1),(t,x),(t,x+1),(t+1,x))]
        a,b,c,out=variables
        for aa,bb,cc in itertools.product((0,1),repeat=3):
            self.cnf.add(-a if aa else a,-b if bb else b,-c if cc else c,
                         out if FWD[30](aa,bb,cc) else -out)

    def extract(self,assignment):
        return dict(radix=3,period=3,spatial=7,
                    transitions=[[next(v for v,literal in enumerate(options) if literal in assignment)
                                  for options in row] for row in self.delta],
                    outputs=[[[int(literal in assignment) for literal in words] for words in row]
                             for row in self.outputs],
                    clock=[int(literal in assignment) for literal in self.clock])


def observation(model):
    axis=tuple(tuple(row[3*d] for d in range(3)) for row in model['transitions'])
    exact=endpoint_pairs(axis)
    for p in range(3):
        if model['clock'][p]:continue
        for record in exact['pairs']:
            a,b=record['states']
            a,b=model['transitions'][a][3*p+1],model['transitions'][b][3*p+1]
            if model['outputs'][p][1][a]!=model['outputs'][p][1][b]:
                n=record['witness']
                times=[3*n+p,3*(n+exact['P'])+p]
                assert value(model,times[0],1)!=value(model,times[1],1)
                return dict(aperiodic=True,phase=p,coarse_time=n,actual_times=times,exact=exact)
    return dict(aperiodic=False,exact=exact)


def make_cut(synth,model,violation,candidate):
    t=violation['time']
    if violation['kind']=='centre':
        coords=[(t,0)]
        selected=[0]
    else:
        x=violation['space']
        coords=[(t,x-1),(t,x),(t,x+1),(t+1,x)]
        selected=output_cube(violation['values'],30)
    paths=[coordinate_path(model,*point) for point in coords]
    guards=set()
    for i in selected:
        path=paths[i]
        for q,s,v in path['steps']:guards.add(synth.delta[q][s][v])
        output=synth.outputs[path['time']%3][path['space']%7][path['state']]
        guards.add(output if path['output'] else -output)
    if violation['kind']=='centre':
        assert paths[0]['output']!=model['clock'][t%3]
        clock=synth.clock[t%3]
        guards.add(clock if model['clock'][t%3] else -clock)
    return dict(candidate=candidate,violation=violation,paths=paths,selected=selected,
                implicant=sorted(guards),clause=sorted(-literal for literal in guards))


def build():
    synth=TernarySynthesis()
    for t in range(1,6):synth.add_centre(t)
    for t in range(6):
        for x in range(1,15):synth.add_gate(t,x)
    return synth


def run(args):
    destination=HERE/args.output
    assert not destination.exists()
    synth=build()
    before=(len(synth.cnf.variables),len(synth.cnf.clauses))
    print(json.dumps(dict(initialized=True,variables=before[0],clauses=before[1],axis_tables=6561)),flush=True)
    candidates,cuts=[],[]
    started=time.monotonic()
    last=started
    status,reason,certificate,proof=None,'time cap',None,None
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses),with_proof=True) as solver:
        timer=Timer(args.seconds,solver.interrupt)
        timer.start()
        try:
            while time.monotonic()-started<args.seconds:
                status=solver.solve_limited(expect_interrupt=True)
                if status is not True:
                    reason='UNSAT' if status is False else 'time cap'
                    if status is False:proof=solver.get_proof()
                    break
                assignment=set(solver.get_model())
                model=synth.extract(assignment)
                obs=observation(model)
                assert obs['aperiodic']
                number=len(candidates)
                candidates.append(dict(model=model,observation=obs))
                centre=check_centre(model)
                if not centre['valid']:
                    pending=[dict(kind='centre',time=centre['time'])]
                else:
                    gates=check_gates(model,30,bad_cap=args.batch)
                    assert gates['valid'] is not None and gates['product_bound']==13608
                    if gates['valid']:
                        certificate=dict(model=model,observation=obs,centre=centre,gates=gates)
                        reason='verified full diagram and exact aperiodicity'
                        break
                    pending=[dict(kind='gate',**failure) for failure in gates['failures']]
                fresh=[]
                for violation in pending:
                    cut=make_cut(synth,model,violation,number)
                    assert all(literal in assignment for literal in cut['implicant'])
                    if tuple(cut['clause']) not in synth.cnf.clauses:fresh.append(cut['clause'])
                    synth.cnf.add(*cut['clause'])
                    cuts.append(cut)
                assert fresh and len(synth.cnf.variables)==before[0]
                solver.append_formula(fresh)
                if time.monotonic()-last>=10:
                    last=time.monotonic()
                    print(json.dumps(dict(progress=True,candidates=len(candidates),cuts=len(cuts),seconds=last-started)),flush=True)
            else:
                status=None
        finally:
            timer.cancel()
    elapsed=time.monotonic()-started
    for cut in cuts:
        assert make_cut(synth,candidates[cut['candidate']]['model'],cut['violation'],cut['candidate'])==cut
    report=dict(evidence='C' if status is not None else 'M',radix=3,states=3,period=3,spatial=7,rule=30,
                canonical_state_numbering=True,nonzero_clock_required=True,
                axis_tables=6561,exact_upfront_observation=True,seed_gates=84,seed_centre_equations=5,
                base_variables=before[0],base_clauses=before[1],variables=len(synth.cnf.variables),clauses=len(synth.cnf.clauses),
                gate_product_bound=13608,seconds=elapsed,seconds_cap=args.seconds,sat=status,reason=reason,
                candidate_count=len(candidates),cut_count=len(cuts),candidates=candidates,counterexamples=cuts,
                axis_records=synth.axis_records,producer_path_replay=True)
    if certificate:report['certificate']=certificate
    # Persist semantic data before any optional external proof checker.
    destination.write_text(json.dumps(report,indent=2)+'\n')
    if status is False:
        report.update(write_proof(synth,proof,destination.stem))
        destination.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in('candidates','counterexamples','axis_records','certificate')},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds',type=float,default=60)
    parser.add_argument('--batch',type=int,default=32)
    parser.add_argument('--output',default='direct-dfa-base3-N3-T3-q7.json')
    args=parser.parse_args()
    run(args)
