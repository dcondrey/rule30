"""All-length, labeled regular-language decomposition of a capped E_2 fiber.

The counted automaton and an independently constructed pattern NFA must agree
on their complete reachable product. Each star has its own free nonnegative
integer parameter. No temporal-mortality conclusion is inferred here.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import time

from bounded_capacity_language import root,capped_edge,terminal

HERE=Path(__file__).resolve().parent


def normalize(parts):
    result=[]
    for part in parts:
        if part=='':continue
        if isinstance(part,str) and result and isinstance(result[-1],str):result[-1]+=part
        else:result.append(part)
    return result


def decompose(cap):
    start=time.monotonic()
    states=[root(0),root(1)];ids={s:i for i,s in enumerate(states)}
    adj=defaultdict(list);rev=defaultdict(list);edges=[]
    for a,state in enumerate(states):
        for y in range(4):
            target=capped_edge(state,y,cap)
            if target is None:continue
            if target not in ids:ids[target]=len(states);states.append(target)
            b=ids[target];adj[a].append((b,str(y)));rev[b].append(a);edges.append((a,b,y))
        if len(states)>100000 or time.monotonic()-start>30:raise RuntimeError('Graph cap; no complete classification')
    accepting={i for i,s in enumerate(states) if terminal(s,cap)}
    live=set(accepting);queue=list(accepting)
    for b in queue:
        for a in rev[b]:
            if a not in live:live.add(a);queue.append(a)
    reach={}
    for a in live:
        seen={a};queue=[a]
        for x in queue:
            for b,y in adj[x]:
                if b in live and b not in seen:seen.add(b);queue.append(b)
        reach[a]=seen
    components={a:frozenset(b for b in live if b in reach[a] and a in reach[b]) for a in live}
    patterns=[]
    def emit(a,parts):
        for s0,s1,count in terminal(states[a],cap):
            patterns.append({'parts':normalize(parts),'scalars':str(s0)+str(s1),'capacity':count,
                             'birth_suffix':str(3*s1)+str(3-s1)})
    def walk(a,parts):
        group=components[a]
        cyclic=len(group)>1 or any(b==a for b,y in adj[a])
        if not cyclic:
            emit(a,parts)
            for b,y in adj[a]:
                if b in live:walk(b,parts+[y])
            return
        cycle=[];q=a;word=''
        while not cycle or q!=a:
            cycle.append((q,word))
            links=[(b,y) for b,y in adj[q] if b in group]
            if len(links)!=1:raise RuntimeError('Branching SCC: the simple-cycle grammar does not apply')
            q,y=links[0];word+=y
        for q,offset in cycle:
            base=parts+[{'repeat':word},offset]
            emit(q,base)
            for b,y in adj[q]:
                if b in live and b not in group:walk(b,base+[y])
    for a,y in [(0,'2'),(1,'3')]:
        if a in live:walk(a,[y])
    return states,edges,patterns,len(live)


def closure(states,patterns):
    result=set(states);queue=list(states)
    for i,j,offset in queue:
        parts=patterns[i]['parts']
        if j==len(parts):continue
        part=parts[j]
        if isinstance(part,str):
            skip=offset==len(part)
        else:
            skip=offset==0
        if skip and (i,j+1,0) not in result:
            result.add((i,j+1,0));queue.append((i,j+1,0))
    return frozenset(result)


def nfa_step(states,y,patterns):
    following=set()
    for i,j,offset in states:
        parts=patterns[i]['parts']
        if j==len(parts):continue
        part=parts[j];word=part if isinstance(part,str) else part['repeat']
        if offset<len(word) and word[offset]==y:
            following.add((i,j,(offset+1)%len(word) if isinstance(part,dict) else offset+1))
    return closure(following,patterns)


def pattern_labels(states,patterns):
    return sorted({(int(patterns[i]['scalars'][0]),int(patterns[i]['scalars'][1]),patterns[i]['capacity'])
                   for i,j,o in states if j==len(patterns[i]['parts'])})


def verify_language(cap,patterns):
    initial=('start',closure({(i,0,0) for i in range(len(patterns))},patterns))
    states=[initial];ids={initial:0};edges=[]
    for q,language in states:
        actual=[] if q in ('start',None) else sorted(terminal(q,cap))
        assert actual==pattern_labels(language,patterns),(q,actual,pattern_labels(language,patterns))
        for y in range(4):
            nxt=(root(y-2) if y>=2 else None) if q=='start' else (None if q is None else capped_edge(q,y,cap))
            pair=(nxt,nfa_step(language,str(y),patterns))
            if pair not in ids:ids[pair]=len(states);states.append(pair)
            edges.append((ids[q,language],ids[pair],y))
    return {'closed_product_states':len(states),'closed_product_edges':len(edges),
            'all_lengths':True,'labels_include_both_guards_and_exact_capacity':True}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cap',type=int,default=17)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.cap<1:parser.error('Positive cap required')
    states,edges,patterns,live=decompose(args.cap)
    verification=verify_language(args.cap,patterns)
    out={'capacity_cap':args.cap,'states':states,'edges':edges,'coaccessible_states':live,
         'patterns':patterns,'verification':verification,
         'max_independent_repetition_parameters':max(sum(isinstance(p,dict) for p in r['parts']) for r in patterns),
         'capacities_present':sorted({r['capacity'] for r in patterns}),
         'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),HERE/'bounded_capacity_language.py')},
         'scope':'Second bulk outputs at all lengths with exact guarded E_2 cardinality at most the cap; no mortality assertion.'}
    target=args.output or HERE/f'capacity-{args.cap}-language.json'
    target.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('states','edges','source_sha256')},indent=2))


if __name__=='__main__':main()
