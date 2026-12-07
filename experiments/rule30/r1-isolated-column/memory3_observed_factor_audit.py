"""Exact memory-three observed-graph test against certified rho factors.

This tests a finite certificate class, not all Rule 30 diagrams. Any
forbidden word in a recurrent component occurs on a path arbitrarily late.
Two equal-length, differently labelled return walks certify a branching
observable language; no such pair means that component has periodic labels.
"""
from collections import Counter, deque
import hashlib
from itertools import product
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent


def legal(word, phase):
    return all(not word[i] or word[i+1] == 1-(phase+i)%2
               for i in range(len(word)-1))


def components(edges):
    reach = []
    for v in range(4):
        seen, queue = {v}, [v]
        for w in queue:
            for z in edges[w]:
                if z not in seen:
                    seen.add(z)
                    queue.append(z)
        reach.append(seen)
    left, answer = set(range(4)), []
    while left:
        v = min(left)
        component = {w for w in left if w in reach[v] and v in reach[w]}
        left -= component
        if len(component)>1 or v in edges[v]:
            answer.append(component)
    return answer


def contains_factor(edges, component, labels, word):
    states = set(component)
    for bit in word:
        states = {v for v in states if labels[v] == int(bit)}
        if not states:
            return False
        states = {w for v in states for w in edges[v] if w in component}
    return True


def different_returns(edges, component, labels):
    for root in sorted(component):
        initial = root, root, False
        paths = {initial: ([], [])}
        queue = deque([initial])
        while queue:
            a, b, different = state = queue.popleft()
            pa, pb = paths[state]
            for aa in edges[a]:
                for bb in edges[b]:
                    if aa not in component or bb not in component:
                        continue
                    successor = aa, bb, different or labels[a] != labels[b]
                    pair = pa+[a], pb+[b]
                    if successor == (root, root, True):
                        return dict(root=root, walks=pair,
                                    words=[''.join(str(labels[v]) for v in p) for p in pair])
                    if successor not in paths:
                        paths[successor] = pair
                        queue.append(successor)
    return None


def run():
    source = HERE/'cumulative-factor-results.json'
    data = json.loads(source.read_text())
    factors = data['minimal_factors']
    words = [(p, w) for p in (0,1) for w in product((0,1), repeat=4) if legal(w,p)]
    vertices = [w for w in product((0,1), repeat=3) if legal(w,0)]
    assert len(words)==14 and len(vertices)==4
    index = {entry:i for i,entry in enumerate(words)}
    requirements = {}
    for a, u in enumerate(vertices):
        for b, v in enumerate(vertices):
            if u[-1] != v[0]:
                continue
            first, second = (0,u+(v[1],)), (1,u[1:]+v[1:])
            if first in index and second in index:
                requirements[a,b] = (1<<index[first]) | (1<<index[second])
    labels = [w[0] for w in vertices]
    hist, seen_graphs, surviving, killed = Counter(), {}, [], Counter()
    started = time.monotonic()
    for selection in range(1<<len(words)):
        edges = tuple(tuple(b for b in range(4) if (a,b) in requirements and
                            selection & requirements[a,b] == requirements[a,b]) for a in range(4))
        if edges not in seen_graphs:
            results = []
            for component in components(edges):
                forbidden = next((w for w in factors if contains_factor(edges,component,labels,w)),None)
                witness = None if forbidden else different_returns(edges,component,labels)
                results.append(dict(component=sorted(component), forbidden=forbidden, witness=witness))
            seen_graphs[edges] = results
        results = seen_graphs[edges]
        if not results:
            hist['acyclic'] += 1
        elif any(row['witness'] for row in results):
            hist['live_branching'] += 1
            if len(surviving)<20:
                surviving.append(dict(selection=selection,
                                      enabled=[(p,list(w)) for i,(p,w) in enumerate(words) if selection>>i&1],
                                      edges=edges,components=results))
        elif any(row['forbidden'] is None for row in results):
            hist['periodic_survivors_only'] += 1
        else:
            hist['every_recurrent_component_killed'] += 1
        for row in results:
            if row['forbidden']:
                killed[row['forbidden']] += 1
        assert time.monotonic()-started < 60
    report = dict(evidence='C', memory=3, phase_period=2, edge_count=len(words),
                  selections=1<<len(words), unique_macrographs=len(seen_graphs),
                  vertices=vertices, labels=labels, factors=factors,
                  factor_source=source.name, factor_source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  classification=dict(hist), killed_component_counts=dict(killed),
                  first_live_graphs=surviving, seconds=time.monotonic()-started,
                  scope='Observed-language necessary-condition test only; no full right-extension assertion.')
    output=HERE/'memory3-observed-factor-audit.json'
    if output.exists():
        previous=json.loads(output.read_text())
        normalized=json.loads(json.dumps(report))
        assert {k:v for k,v in previous.items() if k!='seconds'} == {
            k:v for k,v in normalized.items() if k!='seconds'}
    else:
        output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    run()
