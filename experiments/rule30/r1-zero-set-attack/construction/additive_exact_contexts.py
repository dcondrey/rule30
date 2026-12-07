"""Exact context closure by binary lifting for source Rules 90 and 150.

Each width-(2W+1) fine window is determined by a coarse window of the
SAME radius W>=1.  Starting with all actual time-zero window classes,
closure under the four (timebit,spacebit) lifts is exact for all t>=0
and x in Z. Fixed x=0 patterns close under lifts with spacebit0; fixed
x=1 patterns are the spacebit1 lifts of those x=0 patterns.
"""
from __future__ import annotations
from collections import deque


def lift(source,radius,et,ex,rule=150):
    assert radius>=1 and rule in(90,150)
    result=0
    for j in range(-radius,radius+1):
        coarse=(ex+j)//2
        odd=(ex+j)%2
        assert -radius<=coarse<=radius
        a=(source>>(coarse+radius))&1
        if not et:
            bit=0 if odd else a
        elif odd:
            assert coarse+1<=radius
            bit=a^((source>>(coarse+1+radius))&1)
        else:
            bit=a if rule==150 else 0
        result|=bit<<(j+radius)
    return result


def source_bit(t,x,rule=150):
    """Scalar parity recursion; independent direct LUT row replay is separate."""
    from functools import lru_cache
    @lru_cache(None)
    def bit(n,j):
        if n==0:return int(j==0)
        if not(n&1):return 0 if j&1 else bit(n//2,j//2)
        if j&1:return bit(n//2,j//2)^bit(n//2,j//2+1)
        return bit(n//2,j//2) if rule==150 else 0
    return bit(t,x)


def window(t,x,radius,rule=150):
    return sum(source_bit(t,x+j,rule)<<(j+radius) for j in range(-radius,radius+1))


def exact_contexts(radius,period,spatial,rule=150):
    representatives={}
    for x in range(-radius,radius+1):
        representatives[(0,x%spatial,1<<(radius-x))]=(0,x)
    for xclass in range(spatial):
        x=xclass+spatial*(radius+1)
        representatives[(0,xclass,0)]=(0,x)
    queue=deque(representatives)
    while queue:
        p,c,s=queue.popleft()
        t,x=representatives[p,c,s]
        for et in(0,1):
            for ex in(0,1):
                new=((2*p+et)%period,(2*c+ex)%spatial,lift(s,radius,et,ex,rule))
                if new not in representatives:
                    representatives[new]=(2*t+et,2*x+ex)
                    queue.append(new)
    for (p,c,s),(t,x) in representatives.items():
        assert(t%period,x%spatial)==(p,c)
        assert window(t,x,radius,rule)==s
    return representatives,dict(states=len(representatives),transitions=4*len(representatives),closure_complete=True,
        radius=radius,period=period,spatial=spatial,source_rule=rule,all_representatives_verified=True)


def exact_column_patterns(radius,period,x,rule=150):
    assert x in(0,1)
    zero={(0,1<<radius):0}
    queue=deque(zero)
    while queue:
        p,s=queue.popleft()
        t=zero[p,s]
        for et in(0,1):
            new=((2*p+et)%period,lift(s,radius,et,0,rule))
            if new not in zero:
                zero[new]=2*t+et;queue.append(new)
    if x==0:result=zero
    else:
        result={}
        for (p,s),t in zero.items():
            for et in(0,1):
                result.setdefault(((2*p+et)%period,lift(s,radius,et,1,rule)),2*t+et)
    for(p,s),t in result.items():
        assert t%period==p and window(t,x,radius,rule)==s
    return result,dict(column0_closure_states=len(zero),column0_closure_transitions=2*len(zero),patterns=len(result),closure_complete=True)
