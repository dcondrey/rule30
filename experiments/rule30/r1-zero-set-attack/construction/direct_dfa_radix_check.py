"""Exact all-coordinate check for an MSB paired-digit DFA in any radix.

The three prefix differences remain in {0,1}, {-1,0}, {0,1}.
A difference leaving its interval cannot return under any later digits.
The finite product therefore covers every actual Rule gate in the right
half-plane; this is not a finite-coordinate horizon test.
"""
from collections import deque
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent


def digits(number, radix):
    assert number >= 0 and radix >= 2
    answer = []
    while number:
        number, digit = divmod(number, radix)
        answer.append(digit)
    return list(reversed(answer or [0]))


def coordinate_path(model,t,x):
    radix=model['radix']
    td,xd=digits(t,radix),digits(x,radix)
    length=max(len(td),len(xd))
    td=[0]*(length-len(td))+td
    xd=[0]*(length-len(xd))+xd
    state=0
    steps=[]
    for a,b in zip(td,xd):
        symbol=radix*a+b
        following=model['transitions'][state][symbol]
        steps.append([state,symbol,following])
        state=following
    return dict(time=t,space=x,steps=steps,state=state,
                output=model['outputs'][t%model['period']][x%model['spatial']][state])


def value(model,t,x):
    return coordinate_path(model,t,x)['output']


@lru_cache(maxsize=None)
def bit_transitions(radix,differences):
    dt,dm,dp=differences
    answer=[]
    for t,tn,xm,x,xp in itertools.product(range(radix),repeat=5):
        following=(radix*dt+tn-t,radix*dm+xm-x,radix*dp+xp-x)
        if following[0] in(0,1) and following[1] in(-1,0) and following[2] in(0,1):
            answer.append(((t,tn,xm,x,xp),following))
    return answer


def check_centre(model):
    radix,period=model['radix'],model['period']
    states={(0,0,False):0}
    queue=deque(states)
    while queue:
        q,phase,positive=state=queue.popleft()
        t=states[state]
        if positive and model['outputs'][phase][0][q]!=model['clock'][phase]:
            assert value(model,t,0)!=model['clock'][t%period]
            return dict(valid=False,time=t,states=len(states))
        for digit in range(radix):
            following=(model['transitions'][q][radix*digit],
                       (radix*phase+digit)%period,positive or bool(digit))
            if following not in states:
                states[following]=radix*t+digit
                queue.append(following)
    return dict(valid=True,states=len(states),closure=sorted(states))


def check_gates(model,rule=30,state_cap=None,bad_cap=1):
    radix,period,spatial=model['radix'],model['period'],model['spatial']
    assert model['transitions'][0][0]==0
    bound=len(model['transitions'])**4*8*period*spatial
    if state_cap is None:
        state_cap=bound
    initial=(0,0,0,0,0,0,0,0,0)
    representatives={initial:(0,0)}
    queue=deque([initial])
    terminals,transitions=0,0
    failures=[]
    while queue:
        ql,qm,qr,qn,dt,dm,dp,phase,space=state=queue.popleft()
        t,x=representatives[state]
        if (dt,dm,dp)==(1,-1,1):
            terminals+=1
            actual=[model['outputs'][phase][(space-1)%spatial][ql],
                    model['outputs'][phase][space][qm],
                    model['outputs'][phase][(space+1)%spatial][qr],
                    model['outputs'][(phase+1)%period][space][qn]]
            a,b,c,out=actual
            if out!=((rule>>(4*a+2*b+c))&1):
                assert x>=1
                assert [value(model,*p) for p in((t,x-1),(t,x),(t,x+1),(t+1,x))]==actual
                failures.append(dict(time=t,space=x,values=actual))
                if len(failures)>=bad_cap:
                    return dict(valid=False,failures=failures,states=len(representatives),
                                terminals=terminals,product_bound=bound)
        for raw,nd in bit_transitions(radix,(dt,dm,dp)):
            tb,tnb,xmb,xb,xpb=raw
            transitions+=1
            following=(model['transitions'][ql][radix*tb+xmb],
                       model['transitions'][qm][radix*tb+xb],
                       model['transitions'][qr][radix*tb+xpb],
                       model['transitions'][qn][radix*tnb+xb],
                       *nd,(radix*phase+tb)%period,(radix*space+xb)%spatial)
            if following not in representatives:
                assert len(representatives)<bound
                if len(representatives)>=state_cap:
                    return dict(valid=False if failures else None,failures=failures,
                                reason='closure state cap',states=len(representatives),product_bound=bound)
                representatives[following]=(radix*t+tb,radix*x+xb)
                queue.append(following)
    if failures:
        return dict(valid=False,failures=failures,states=len(representatives),
                    terminals=terminals,product_bound=bound,complete_closure=True)
    closure=[[*state,*representatives[state]] for state in sorted(representatives)]
    return dict(valid=True,states=len(representatives),terminals=terminals,
                transitions=transitions,product_bound=bound,closure=closure)


def controls():
    # Ternary parity automaton represents the spatial checkerboard.
    model=dict(radix=3,period=3,spatial=7,
               transitions=[[(3*q+x)%2 for t in range(3) for x in range(3)] for q in range(2)],
               outputs=[[[0,1] for x in range(7)] for t in range(3)],clock=[0,0,0])
    centre,gates=check_centre(model),check_gates(model)
    assert centre['valid'] and gates['valid']
    scalar_checks=0
    for t,x in itertools.product(range(81),repeat=2):
        assert value(model,t,x)==x%2
        scalar_checks+=1
    binary=json.loads((HERE/'direct-dfa-rule90-control.json').read_text())['model']
    binary['radix']=2
    binary_centre,binary_gates=check_centre(binary),check_gates(binary,90)
    assert binary_centre['valid'] and binary_gates['valid']
    sys.path.insert(0,str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    frozen=rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in frozen)
    # Independent coordinate evaluator uses simultaneous repeated division.
    def independent(m,t,x):
        powers=[1]
        while powers[-1]<=max(t,x):powers.append(powers[-1]*m['radix'])
        q=0
        for power in reversed(powers):
            q=m['transitions'][q][m['radix']*((t//power)%m['radix'])+(x//power)%m['radix']]
        return m['outputs'][t%m['period']][x%m['spatial']][q]
    rng=random.Random(30909)
    random_checks=0
    for k in range(12):
        m=dict(radix=3,period=3,spatial=7,
               transitions=[[rng.randrange(3) for _ in range(9)] for _ in range(3)],
               outputs=[[[rng.randrange(2) for _ in range(3)] for _ in range(7)] for _ in range(3)],
               clock=[rng.randrange(2) for _ in range(3)])
        m['transitions'][0][0]=0
        result=check_gates(m)
        assert result['valid'] is not None
        for t,x in itertools.product(range(27),range(1,28)):
            quad=[independent(m,*p) for p in((t,x-1),(t,x),(t,x+1),(t+1,x))]
            assert quad==[value(m,*p) for p in((t,x-1),(t,x),(t,x+1),(t+1,x))]
            if result['valid']:
                a,b,c,out=quad
                assert out==((30>>(4*a+2*b+c))&1)
            random_checks+=1
        for failure in result.get('failures',[]):
            t,x=failure['time'],failure['space']
            a,b,c,out=[independent(m,*p) for p in((t,x-1),(t,x),(t,x+1),(t+1,x))]
            assert out!=((30>>(4*a+2*b+c))&1)
    report=dict(evidence='U+C',ternary_checkerboard=dict(model=model,centre=centre,gates=gates),
                ternary_coordinate_checks=scalar_checks,random_gate_coordinate_checks=random_checks,
                binary_rule90=dict(centre=binary_centre,gates=binary_gates),
                unchanged_rule90_control=frozen,scope='Exact arbitrary-coordinate gate checker and finite calibration; no new Rule30 counterdiagram.')
    (HERE/'direct-dfa-radix-controls.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in('ternary_checkerboard','binary_rule90')},indent=2))


if __name__=='__main__':
    controls()
