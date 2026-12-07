"""Exact pointed sofic inverse-cover iteration for driven Rule30 right rows.

A language is a partial deterministic bit graph rooted at state0; all
infinite paths are admitted. Finite dead ends are removed before canonical
minimization. Image construction uses actual overlapping local gates.
"""
from __future__ import annotations
import argparse
from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import time

from memory2_pair_extension import FWD

HERE=Path(__file__).resolve().parent
FULL=((0,0),)
EMPTY=()


class ResourceLimit(Exception):
    pass


class Budget:
    def __init__(self,states=5000,seconds=60):
        self.states=states
        self.deadline=time.monotonic()+seconds
        self.largest=0
    def check(self,size=0):
        self.largest=max(self.largest,size)
        if size>self.states:raise ResourceLimit(f'deterministic state cap {self.states}')
        if time.monotonic()>self.deadline:raise ResourceLimit('time cap')


def canonical(graph,budget):
    """The unique BFS-numbered minimal DFA of productive finite prefixes."""
    if not graph:return EMPTY
    budget.check(len(graph))
    reverse=[set() for _ in graph]
    degree=[]
    for q,row in enumerate(graph):
        targets={r for r in row if r>=0}
        degree.append(len(targets))
        for r in targets:reverse[r].add(q)
    removed=set()
    pending=deque(q for q,d in enumerate(degree) if not d)
    while pending:
        q=pending.popleft()
        if q in removed:continue
        removed.add(q)
        for p in reverse[q]:
            degree[p]-=1
            if not degree[p]:pending.append(p)
    if 0 in removed:return EMPTY
    order=[0]
    seen={0}
    for q in order:
        for r in graph[q]:
            if r>=0 and r not in removed and r not in seen:
                seen.add(r);order.append(r)
    old_to_new={q:i for i,q in enumerate(order)}
    rows=[tuple(old_to_new.get(r,-1) for r in graph[q]) for q in order]
    part=[0]*len(rows)
    while True:
        budget.check(len(rows))
        signatures={}
        following=[]
        for row in rows:
            signature=tuple(part[r] if r>=0 else -1 for r in row)
            if signature not in signatures:signatures[signature]=len(signatures)
            following.append(signatures[signature])
        if following==part:break
        part=following
    representatives={}
    for q,p in enumerate(part):representatives.setdefault(p,q)
    reduced=[tuple(part[r] if r>=0 else -1 for r in rows[representatives[p]])
             for p in range(len(representatives))]
    order=[part[0]];seen=set(order)
    for q in order:
        for r in reduced[q]:
            if r>=0 and r not in seen:seen.add(r);order.append(r)
    index={q:i for i,q in enumerate(order)}
    return tuple(tuple(index[r] if r>=0 else -1 for r in reduced[q]) for q in order)


def image(graph,boundary,rule,budget,first_bit=None):
    """Exact G_boundary image; optional source first-bit restriction.

NFA state(q,l,c) records the input automaton after consuming current c.
Choosing its next input bit r emits F(l,c,r) and moves to(qnext,c,r).
Only the initial l is the prescribed boundary. Infinite NFA paths and
infinite input paths correspond in both directions.
"""
    if not graph:return EMPTY
    starts=frozenset((graph[0][bit],boundary,bit) for bit in (0,1)
                     if graph[0][bit]>=0 and first_bit in (None,bit))
    if not starts:return EMPTY
    subsets=[starts];indices={starts:0};result=[]
    for state in subsets:
        budget.check(len(subsets))
        following=[set(),set()]
        for q,l,c in state:
            for r in (0,1):
                target=graph[q][r]
                if target>=0:
                    following[FWD[rule](l,c,r)].add((target,c,r))
        row=[]
        for value in following:
            frozen=frozenset(value)
            if not frozen:row.append(-1);continue
            if frozen not in indices:
                indices[frozen]=len(subsets);subsets.append(frozen)
            row.append(indices[frozen])
        result.append(tuple(row))
    return canonical(result,budget)


def intersect(graphs,budget):
    if any(not graph for graph in graphs):return EMPTY
    states=[(0,)*len(graphs)];indices={states[0]:0};rows=[]
    for state in states:
        budget.check(len(states))
        row=[]
        for bit in (0,1):
            following=tuple(graph[q][bit] for graph,q in zip(graphs,state))
            if -1 in following:row.append(-1);continue
            if following not in indices:
                indices[following]=len(states);states.append(following)
            row.append(indices[following])
        rows.append(tuple(row))
    return canonical(rows,budget)


def driven_image(graph,drive,rule,budget,first_bit=None,steps=None):
    current=graph
    for phase,boundary in enumerate(drive):
        current=image(current,int(boundary),rule,budget,first_bit if phase==0 else None)
        if steps is not None:steps.append(len(current))
        if not current:break
    return current


def spelling(graph):
    return hashlib.sha256(json.dumps(graph,separators=(',',':')).encode()).hexdigest()


def cover(drive,rule=30,iterations=4,state_cap=5000,seconds=60):
    assert drive and drive[0]=='0'
    started=time.monotonic();budget=Budget(state_cap,seconds)
    current=FULL;records=[];status='iteration cap';failure=None;interrupted_stage=None
    try:
        for iteration in range(1,iterations+1):
            branches=[];sizes=[]
            for bit in (0,1):
                micro=[]
                branches.append(driven_image(current,drive,rule,budget,bit,micro))
                sizes.append(micro)
            following=intersect([current,*branches],budget)
            record=dict(iteration=iteration,source=current,source_sha256=spelling(current),
                        branch_images=branches,branch_microstate_counts=sizes,
                        target=following,target_sha256=spelling(following),
                        source_states=len(current),branch_states=list(map(len,branches)),
                        target_states=len(following),seconds=time.monotonic()-started)
            records.append(record)
            print(json.dumps(dict(progress='exact sofic covering',drive=drive,rule=rule,
                                  iteration=iteration,source=len(current),branches=list(map(len,branches)),
                                  target=len(following),largest_subset_graph=budget.largest)),flush=True)
            if not following:status='empty';break
            if following==current:status='nonempty fixed point';break
            current=following
    except ResourceLimit as exc:
        status='resource cap';failure=str(exc)
        interrupted_stage=dict(iteration=iteration,branch=bit,completed_microstate_counts=micro)
    return dict(evidence='C exact automata; U conditional cover/fixed-point implication',
                drive=drive,rule=rule,observation='initial neighbour once per entire drive',
                status=status,failure=failure,interrupted_stage=interrupted_stage,
                caps=dict(iterations=iterations,states=state_cap,seconds=seconds),
                seconds=time.monotonic()-started,largest_subset_graph=budget.largest,records=records,
                scope='A nonempty fixed point gives a full temporal binary factor; empty excludes this cover mechanism. A cap does not decide it.')


def accepts(graph,word):
    if not graph:return False
    q=0
    for bit in word:
        q=graph[q][bit]
        if q<0:return False
    return True


def calibration():
    # Independent finite word enumeration for every input graph below and
    # both first-bit filters. Every accepted finite source word extends,
    # because the input graphs are productive.
    graphs=[FULL,((0,-1),),((-1,0),),((1,-1),(-1,0)),((0,1),(0,-1)),
            ((1,2),(0,-1),(-1,0))]
    checks=0
    for graph in graphs:
        graph=canonical(graph,Budget())
        for rule,boundary,first in itertools.product((30,90),(0,1),(None,0,1)):
            actual=image(graph,boundary,rule,Budget(),first)
            for length in range(1,7):
                expected=set()
                for word in itertools.product((0,1),repeat=length+1):
                    if not accepts(graph,word) or first not in (None,word[0]):continue
                    output=tuple(FWD[rule](boundary if i==0 else word[i-1],word[i],word[i+1])
                                 for i in range(length))
                    expected.add(output)
                for word in itertools.product((0,1),repeat=length):
                    assert accepts(actual,word)==(word in expected)
                    checks+=1
    # A finite common prefix need not extend to an infinite common row.
    assert not intersect([((1,-1),(1,-1)),((1,-1),(-1,1))],Budget())
    return dict(exact_image_prefix_membership_checks=checks,
                graphs=len(graphs),rules=[30,90],max_output_prefix=6,
                productive_intersection_empty_prefix_trap_rejected=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--drives',nargs='+',default=['01','0101','010101','011','0111','0011'])
    parser.add_argument('--iterations',type=int,default=4)
    parser.add_argument('--states',type=int,default=5000)
    parser.add_argument('--seconds',type=float,default=60)
    parser.add_argument('--output',default='sofic-return-cover.json')
    args=parser.parse_args()
    controls=calibration()
    ninety=cover('01',90,args.iterations,args.states,args.seconds)
    assert ninety['status']=='nonempty fixed point' and len(ninety['records'])==1
    records=[cover(d,30,args.iterations,args.states,args.seconds) for d in args.drives]
    report=dict(calibration=controls,rule90_control=ninety,records=records)
    (HERE/args.output).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({d['drive']:dict(status=d['status'],failure=d['failure'],seconds=d['seconds'])
                      for d in records},indent=2))


if __name__=='__main__':main()
