"""Same exact inverse-cover operator, retaining spatial NFAs throughout.

Only the inclusion test determinizes its TARGET along a source path.
Images and intersections retain one coherent infinite input path; no
independent boundary choices are supplied at successive times.
"""
from collections import deque
import argparse
import itertools
import json
import sys
import time

from sofic_return_cover import Budget,ResourceLimit,HERE,FWD,canonical,accepts


def raw_dfa(rows):
    return dict(roots=(0,) if rows else (),
                rows=tuple(tuple(frozenset([r]) if r>=0 else frozenset() for r in row) for row in rows))


EMPTY=dict(roots=(),rows=())
FULL=raw_dfa(((0,0),))


def normalize(graph,budget):
    """Productive/reachable trim plus sound strong-bisimulation quotient."""
    rows,roots=graph['rows'],graph['roots']
    if not roots:return EMPTY
    budget.check(len(rows))
    reverse=[set() for _ in rows]
    degree=[]
    for q,row in enumerate(rows):
        targets=set().union(*row);degree.append(len(targets))
        for target in targets:reverse[target].add(q)
    removed=set();pending=deque(q for q,d in enumerate(degree) if not d)
    while pending:
        q=pending.popleft()
        if q in removed:continue
        removed.add(q)
        for p in reverse[q]:
            degree[p]-=1
            if not degree[p]:pending.append(p)
    roots=tuple(q for q in roots if q not in removed)
    if not roots:return EMPTY
    order=list(roots);seen=set(order)
    for q in order:
        for targets in rows[q]:
            for r in sorted(targets-removed):
                if r not in seen:seen.add(r);order.append(r)
    index={q:i for i,q in enumerate(order)}
    reduced=[tuple(frozenset(index[r] for r in targets if r in index) for targets in rows[q]) for q in order]
    roots=tuple(index[q] for q in roots)
    part=[0]*len(reduced)
    while True:
        budget.check(len(reduced))
        signatures={};following=[]
        for row in reduced:
            signature=tuple(frozenset(part[r] for r in targets) for targets in row)
            if signature not in signatures:signatures[signature]=len(signatures)
            following.append(signatures[signature])
        if following==part:break
        part=following
    representatives={}
    for q,p in enumerate(part):representatives.setdefault(p,q)
    quotient=tuple(tuple(frozenset(part[r] for r in targets) for targets in reduced[representatives[p]])
                   for p in range(len(representatives)))
    return dict(roots=tuple(sorted({part[q] for q in roots})),rows=quotient)


def image(graph,boundary,rule,budget,first=None):
    if not graph['roots']:return EMPTY
    initial=sorted({(target,boundary,bit) for q in graph['roots'] for bit in (0,1)
                    if first in (None,bit) for target in graph['rows'][q][bit]})
    if not initial:return EMPTY
    states=list(initial);index={q:i for i,q in enumerate(states)};rows=[]
    for q,l,c in states:
        budget.check(len(states))
        row=[set(),set()]
        for r in (0,1):
            for target in graph['rows'][q][r]:
                following=(target,c,r)
                if following not in index:index[following]=len(states);states.append(following)
                row[FWD[rule](l,c,r)].add(index[following])
        rows.append(tuple(frozenset(s) for s in row))
    return normalize(dict(roots=tuple(range(len(initial))),rows=tuple(rows)),budget)


def intersection(graphs,budget):
    if any(not graph['roots'] for graph in graphs):return EMPTY
    initial=list(itertools.product(*(graph['roots'] for graph in graphs)))
    states=list(initial);index={q:i for i,q in enumerate(states)};rows=[]
    for state in states:
        budget.check(len(states))
        row=[]
        for bit in (0,1):
            targets=set()
            for following in itertools.product(*(graph['rows'][q][bit] for graph,q in zip(graphs,state))):
                if following not in index:index[following]=len(states);states.append(following)
                targets.add(index[following])
            row.append(frozenset(targets))
        rows.append(tuple(row))
    return normalize(dict(roots=tuple(range(len(initial))),rows=tuple(rows)),budget)


def included(source,target,budget):
    """Exact productive-prefix inclusion; returns a shortest failed prefix."""
    roots=frozenset(target['roots'])
    if not source['roots']:return dict(included=True,states=0)
    if not roots:return dict(included=False,states=0,word='')
    states=[(q,roots) for q in source['roots']]
    parent={s:None for s in states}
    for state in states:
        budget.check(len(states))
        q,subset=state
        for bit in (0,1):
            following=frozenset(r for p in subset for r in target['rows'][p][bit])
            for p in source['rows'][q][bit]:
                next_state=p,following
                if not following:
                    word=str(bit);old=state
                    while parent[old] is not None:
                        old,b=parent[old];word=str(b)+word
                    return dict(included=False,states=len(states),word=word)
                if next_state not in parent:
                    parent[next_state]=(state,bit);states.append(next_state)
    return dict(included=True,states=len(states))


def accept(graph,word):
    current=set(graph['roots'])
    for bit in word:current={r for q in current for r in graph['rows'][q][bit]}
    return bool(current)


def serialize(graph):
    return dict(roots=list(graph['roots']),rows=[[sorted(s) for s in row] for row in graph['rows']])


def driven(graph,drive,rule,budget,first,history):
    for phase,bit in enumerate(drive):
        graph=image(graph,int(bit),rule,budget,first if phase==0 else None)
        history.append(len(graph['rows']))
        if not graph['roots']:break
    return graph


def cover(drive,rule,iterations,states,seconds):
    assert drive and drive[0]=='0'
    start=time.monotonic();budget=Budget(states,seconds)
    current=FULL;records=[];status='iteration cap';failure=None;stage=None;record=None
    try:
        for iteration in range(1,iterations+1):
            branches=[];histories=[];inclusions=[];record=None
            for bit in (0,1):
                micro=[];stage=dict(iteration=iteration,branch=bit,operation='image',completed_microstates=micro)
                branch=driven(current,drive,rule,budget,bit,micro)
                branches.append(branch);histories.append(micro)
                stage=dict(iteration=iteration,branch=bit,operation='inclusion')
                inclusions.append(included(current,branch,budget))
            record=dict(iteration=iteration,source=serialize(current),
                        branches=list(map(serialize,branches)),inclusions=inclusions,
                        image_microstates=histories,source_states=len(current['rows']),
                        branch_states=[len(b['rows']) for b in branches])
            if all(item['included'] for item in inclusions):
                record['target']=serialize(current);record['target_states']=len(current['rows'])
                records.append(record);status='nonempty fixed point';break
            stage=dict(iteration=iteration,operation='intersection')
            following=intersection([current,*branches],budget)
            record['target']=serialize(following);record['target_states']=len(following['rows'])
            records.append(record)
            print(json.dumps(dict(progress='exact NFA cover',drive=drive,rule=rule,iteration=iteration,
                                  source=record['source_states'],branches=record['branch_states'],
                                  target=record['target_states'],inclusions=inclusions)),flush=True)
            if not following['roots']:status='empty';break
            current=following
    except ResourceLimit as exc:
        status='resource cap';failure=str(exc).replace('deterministic state cap','automaton state cap')
    return dict(drive=drive,rule=rule,status=status,failure=failure,
                interrupted_stage=stage if failure else None,
                interrupted_record=record if failure else None,records=records,
                caps=dict(iterations=iterations,states=states,seconds=seconds),
                largest_graph=budget.largest,seconds=time.monotonic()-start)


def calibration():
    examples=[FULL,raw_dfa(((0,-1),)),raw_dfa(((-1,0),)),raw_dfa(((1,-1),(-1,0))),
              raw_dfa(((0,1),(0,-1))),
              dict(roots=(0,),rows=((frozenset([0,1]),frozenset([1])),
                                     (frozenset(),frozenset([0,1]))))]
    checks=0
    for raw in examples:
        graph=normalize(raw,Budget())
        for rule,boundary,first in itertools.product((30,90),(0,1),(None,0,1)):
            result=image(graph,boundary,rule,Budget(),first)
            for length in range(1,7):
                expected=set()
                for word in itertools.product((0,1),repeat=length+1):
                    if first not in (None,word[0]) or not accept(graph,word):continue
                    expected.add(tuple(FWD[rule](boundary if i==0 else word[i-1],word[i],word[i+1])
                                       for i in range(length)))
                for word in itertools.product((0,1),repeat=length):
                    assert accept(result,word)==(word in expected);checks+=1
    assert not intersection([raw_dfa(((1,-1),(1,-1))),raw_dfa(((1,-1),(-1,1)))],Budget())['roots']
    for a,b in itertools.product(examples,repeat=2):
        a,b=normalize(a,Budget()),normalize(b,Budget())
        result=included(a,b,Budget())
        if not result['included']:
            word=tuple(map(int,result['word']))
            assert accept(a,word) and not accept(b,word)
    return dict(exact_scalar_image_prefix_checks=checks,examples=len(examples),rules=[30,90],
                longest_prefix=6,productive_intersection_trap_rejected=True,inclusion_witness_pairs=36)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--drive',default='0101')
    parser.add_argument('--iterations',type=int,default=4)
    parser.add_argument('--states',type=int,default=5000)
    parser.add_argument('--seconds',type=float,default=60)
    parser.add_argument('--output',default='sofic-return-cover-nfa-b2.json')
    args=parser.parse_args()
    calibration_result=calibration()
    ninety=cover(args.drive,90,1,args.states,args.seconds)
    assert ninety['status']=='nonempty fixed point'
    result=cover(args.drive,30,args.iterations,args.states,args.seconds)
    sys.path.insert(0,str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    controls=rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    report=dict(evidence='C exact spatial automata and U conditional covering theorem',
                calibration=calibration_result,rule90_same_operator=ninety,
                unchanged_rule90_control=controls,result=result)
    (HERE/args.output).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('records','interrupted_record')},indent=2))


if __name__=='__main__':main()
