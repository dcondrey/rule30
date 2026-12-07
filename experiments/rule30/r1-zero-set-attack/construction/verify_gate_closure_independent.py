"""Independent all-coordinate Horn-CNF projection and residue controls.

The reference digit closure derives its transitions from integer prefix
differences directly; it does not use BIT_TRANSITIONS or check_gates.
"""
from collections import deque
import itertools
import json
import random
import sys
import time
sys.dont_write_bytecode=True
from pysat.solvers import Glucose3
from direct_dfa_gate_closure import bare_synth,add_gate_closure
from direct_dfa_rule90_minimal import model as rule90_model
from memory2_pair_extension import FWD,HERE


def scalar_state(delta,t,x):
    q=0
    for i in range(max(t.bit_length(),x.bit_length(),1)-1,-1,-1):
        q=delta[q][2*((t>>i)&1)+((x>>i)&1)]
    return q

def constraints(delta,T,Q):
    # Symbols are chosen independently, then exact integer differences filter
    # possible adjacent prefixes; no production geometry table is imported.
    initial=(0,0,0,0,0,0,0,0,0);seen={initial:(0,0)};queue=deque([initial]);gates=set();terminals=0
    N=len(delta)
    def index(t,x,q):return ((t%T)*Q+(x%Q))*N+q
    while queue:
        state=queue.popleft();a,b,c,d,dt,dxm,dxp,pt,px=state;t,x=seen[state]
        if (dt,dxm,dxp)==(1,-1,1):
            assert x>=1
            assert tuple(scalar_state(delta,tt,xx) for tt,xx in ((t,x-1),(t,x),(t,x+1),(t+1,x)))==(a,b,c,d)
            gates.add((index(pt,px-1,a),index(pt,px,b),index(pt,px+1,c),index(pt+1,px,d)))
            terminals+=1
        for tb,xb in itertools.product((0,1),repeat=2):
            for extra_time,left_bit,right_bit in itertools.product((0,1),repeat=3):
                ndt=2*dt+extra_time-tb;ndm=2*dxm+left_bit-xb;ndp=2*dxp+right_bit-xb
                if ndt not in (0,1) or ndm not in (-1,0) or ndp not in (0,1):continue
                following=(delta[a][2*tb+left_bit],delta[b][2*tb+xb],delta[c][2*tb+right_bit],
                           delta[d][2*extra_time+xb],ndt,ndm,ndp,(2*pt+tb)%T,(2*px+xb)%Q)
                if following not in seen:seen[following]=(2*t+tb,2*x+xb);queue.append(following)
    return sorted(gates),len(seen),terminals

def truth(labels,gates,rule):
    for a,b,c,d in gates:
        l,m,r=labels[a],labels[b],labels[c]
        want=l^(m|r) if rule==30 else l^r
        assert want==FWD[rule](l,m,r)
        if labels[d]!=want:return False
    return True

def projected(synth,solver,delta,labels):
    fixed=[synth.delta[q][a][target] for q,row in enumerate(delta) for a,target in enumerate(row)]
    variables=[v for phase in synth.outputs for space in phase for v in space]
    fixed.extend(v if b else -v for v,b in zip(variables,labels))
    return solver.solve(assumptions=fixed)

def run_case(N,T,Q,cores,labelsets,rule,collapse=False):
    synth=bare_synth(N,rule,T,Q);setup=add_gate_closure(synth,collapse)
    counts=dict(states=N,period=T,spatial=Q,rule=rule,collapse_time=collapse,
                cores=len(cores),queries=0,accepted=0,rejected=0,concrete_states=0,terminal_coordinates=0)
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        for delta in cores:
            gates,states,terminals=constraints(delta,T,Q)
            counts['concrete_states']+=states;counts['terminal_coordinates']+=terminals
            for labels in labelsets:
                expected=truth(labels,gates,rule)
                if collapse:expected &= all(labels[(p*Q+x)*N+q]==labels[x*N+q]
                                               for p in range(T) for x in range(Q) for q in range(N))
                actual=projected(synth,solver,delta,labels)
                assert actual==expected,(N,T,Q,rule,collapse,delta,labels,actual,expected)
                counts['queries']+=1;counts['accepted' if actual else 'rejected']+=1
    counts.update(variables=len(synth.cnf.variables),clauses=len(synth.cnf.clauses),setup=setup)
    print(json.dumps(counts),flush=True);return counts

def main():
    start=time.monotonic();cases=[]
    cores2=[(flat[:4],flat[4:]) for rest in itertools.product((0,1),repeat=7) for flat in [(0,)+rest]]
    for rule in (30,90):
        cases.append(run_case(1,3,2,[((0,0,0,0),)],list(itertools.product((0,1),repeat=6)),rule))
        cases.append(run_case(2,2,2,cores2,list(itertools.product((0,1),repeat=8)),rule))
        rng=random.Random(731);chosen=rng.sample(cores2,16)
        labels=[tuple((word>>i)&1 for i in range(12)) for word in rng.sample(range(4096),128)]
        cases.append(run_case(2,3,2,chosen,labels,rule))
        cases.append(run_case(1,3,2,[((0,0,0,0),)],list(itertools.product((0,1),repeat=6)),rule,True))
    # Nontrivial odd residue control using the actual aperiodic Rule90 DFA.
    model=rule90_model(period=3,spatial=2)
    labels=tuple(v for row in model['outputs'] for word in row for v in word)
    modified=[labels]+[labels[:i]+(1-labels[i],)+labels[i+1:] for i in range(len(labels))]
    cases.append(run_case(3,3,2,[model['transitions']],modified,90))
    sys.path.insert(0,str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    controls=rule90_control(6)
    assert all(c['L90_bijective'] and c['torus_ok'] for c in controls)
    result=dict(evidence='U existential least-closure equivalence; C independent projection checks',
                cases=cases,total_queries=sum(c['queries'] for c in cases),
                geometry_reference='Independently derived integer prefix differences and scalar coordinate replay',
                unchanged_rule90_control=controls,seconds=time.monotonic()-start,
                scope='Audits exact all-coordinate gate encoding. No Rule30 model or R1 proof/kill claimed.')
    (HERE/'direct-dfa-gate-closure-independent-check.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))
if __name__=='__main__':main()
