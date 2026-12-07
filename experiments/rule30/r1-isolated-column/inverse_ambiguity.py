"""Exact pair-automaton characterization of Rule30 halfline ambiguity.

The language of rows with two predecessors is omega-regular: diagonal
pair states may occur initially, but an accepting path must eventually
enter the off-diagonal part and then remains there.
"""
from collections import Counter, deque
import hashlib
import itertools
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
RULE30=HERE.parent
sys.path[:0]=[str(RULE30/'ladder'),str(RULE30/'ladder-rung2')]
from ladder import FWD
from controls import rule90_control
assert hashlib.sha256((RULE30/'ladder'/'ladder.py').read_bytes()).hexdigest()=='589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'

def inverse_maps(rule):
    rows=[]
    for bit in (0,1):
        row=[]
        for q in range(4):
            current,right=divmod(q,2)
            left=bit^((current|right) if rule==30 else right)
            assert FWD[rule](left,current,right)==bit
            row.append(2*left+current)
        rows.append(tuple(row))
    return tuple(rows)

def product_graph(maps,size,diagonal=False):
    nodes=list(itertools.combinations_with_replacement(range(4),size) if diagonal
               else itertools.combinations(range(4),size))
    edges={q:[] for q in nodes}
    for target in nodes:
        for bit,row in enumerate(maps):
            source=tuple(sorted(row[q] for q in target))
            if source in edges:edges[source].append((bit,target))
    return nodes,edges

def productive(nodes,edges):
    live=set(nodes)
    while True:
        new={q for q in live if any(r in live for bit,r in edges[q])}
        if new==live:return live
        live=new

def advance(states,bit,edges):
    return {r for q in states for label,r in edges[q] if label==bit}

def output(initial,boundary,rule):
    return tuple(FWD[rule](boundary if j==0 else initial[j-1],initial[j],initial[j+1])
                 for j in range(len(initial)-1))

def main():
    maps=inverse_maps(30)
    assert maps==((0,2,3,3),(2,0,1,1))
    nodes,edges=product_graph(maps,2);live=productive(nodes,edges)
    assert live=={(0,1),(0,2),(0,3),(1,2),(2,3)}
    core=live-{(2,3)}
    for q in core:
        assert not advance(advance(advance({q},0,edges),1,edges),0,edges)
    for word in ('110','111'):
        assert (0,1) in set.union(*(advance({q},int(word[-1]),edges)
                  for q in advance(advance({(0,1)},int(word[0]),edges),int(word[1]),edges)))
    triples,tedges=product_graph(maps,3);tlive=productive(triples,tedges)
    assert tlive=={(0,1,2),(0,2,3)}
    assert [(b,r) for b,r in tedges[(0,1,2)] if r in tlive]==[(1,(0,1,2))]
    assert [(b,r) for b,r in tedges[(0,2,3)] if r in tlive]==[(0,(0,1,2))]
    # Complete finite-word calibration of the diagonal-plus-distinct product:
    # terminal off-diagonal exactly means two different length(n+1) inputs.
    words_checked=initials_checked=0
    for rule in (30,90):
        allnodes,all_edges=product_graph(inverse_maps(rule),2,True)
        for boundary in (0,1):
            roots={(2*boundary,2*boundary),(2*boundary,2*boundary+1),(2*boundary+1,2*boundary+1)}
            for n in range(1,9):
                counts=Counter(output(bits,boundary,rule) for bits in itertools.product((0,1),repeat=n+1))
                initials_checked+=2**(n+1)
                for word in itertools.product((0,1),repeat=n):
                    states=roots
                    for bit in word:states=advance(states,bit,all_edges)
                    ambiguous=any(a!=b for a,b in states)
                    assert ambiguous==(counts[word]>=2)
                    if rule==90:assert counts[word]==2
                    words_checked+=1
    # Explicit Cantor family, both recursive lifts, checked using frozen gates.
    cantor_cells=0
    for e in itertools.product((0,1),repeat=8):
        expected=tuple(b for bit in e for b in (1,1,bit))
        for first in (0,1):
            a=[first]
            for bit in e:a.append(1^a[-1]^bit)
            row=tuple(b for bit in a for b in (bit,1-bit,0))
            assert output(row,0,30)[:len(expected)]==expected
            cantor_cells+=len(row)-1
    sharp=[]
    for boundary,prefix in ((0,'110'),(1,'010')):
        rows=[]
        for head,tail in (('100','010'),('010','100'),('011','001')):
            row=tuple(map(int,head+tail*22));actual=output(row,boundary,30)
            assert actual==tuple(map(int,prefix+'1'*(len(actual)-3)))
            rows.append(dict(prefix=head,periodic_tail=tail))
        sharp.append(dict(boundary=boundary,target_prefix=prefix,target_tail='1',preimages=rows))
    controls=rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    result=dict(evidence='U exact inverse-product language and fiber bounds; C finite independent calibration',
                inverse_maps=maps,pair_nodes=nodes,pair_edges={str(q):edges[q] for q in nodes},
                productive_pairs=sorted(live),recurrent_pair_core=sorted(core),
                pair_core_avoids='010',triple_productive_states=sorted(tlive),
                triple_edges={str(q):tedges[q] for q in triples},
                all_infinite_fibers_at_most=3,three_preimages_force_eventually_all_ones=True,
                aperiodic_targets_at_most=2,sharp_three_preimage_examples=sharp,
                finite_output_words_checked=words_checked,finite_initial_rows_checked=initials_checked,
                finite_output_max_length=8,Cantor_family_frozen_cell_checks=cantor_cells,
                Cantor_output_form='(1,1,e_n), arbitrary binary e',
                Cantor_lifts='a_0=0 or1; a_(n+1)=1 XOR a_n XOR e_n; input blocks(a_n,1-a_n,0)',
                explicit_aperiodic_e='e_n=v2(n+1) mod2',unchanged_rule90_control=controls,
                scope='Ambiguous target rows need not be eventually periodic. No invariant return set, Rule30 aperiodic temporal neighbour, or R1 kill is constructed.')
    (HERE/'inverse-ambiguity.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
