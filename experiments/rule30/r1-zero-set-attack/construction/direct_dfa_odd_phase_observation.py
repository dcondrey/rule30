"""Exact EP-centre/masked-neighbour relation for T=2**a*d, odd d.

Augment the binary time-axis state by n mod d, then apply the already
proved automatic-period bound. This file builds a finite observation
catalog and checks existing diagrams; it runs no synthesis.
"""
from collections import Counter
from functools import lru_cache
import itertools
import json
import math
from pathlib import Path
import sys
import time

from memory2_pair_extension import FWD
from direct_dfa_check import value,check_gates
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'r1-isolated-column'))
from canonical_axis_catalog import axes
from radix_automatic_period_bound import endpoint_pairs

HERE=Path(__file__).resolve().parent


def lifted_relation(axis,period):
    assert period>=2
    odd,low=period,0
    while odd%2==0:
        odd//=2
        low+=1
    assert low>=1, 'Final-digit composition requires at least one binary low digit.'
    size=len(axis)
    augmented=tuple(tuple(odd*axis[q][digit]+(2*residue+digit)%odd for digit in(0,1))
                    for q in range(size) for residue in range(odd))
    exact=endpoint_pairs(augmented)
    assert exact['P']%odd==0
    folded=set()
    # Keep diagonal endpoint records too: they are needed to certify every
    # centre equality, although they contribute no nontrivial constraint.
    for item in exact['pairs']:
        left,right=item['states']
        a,s=divmod(left,odd)
        b,ss=divmod(right,odd)
        assert s==ss
        n=item['witness']
        assert n%odd==s and(n+exact['P'])%odd==s
        for low_word in range(1<<low):
            aa,bb=a,b
            for bit in range(low-1,0,-1):
                digit=(low_word>>bit)&1
                aa,bb=axis[aa][digit],axis[bb][digit]
            if aa!=bb:
                folded.add(((1<<low)*s+low_word,min(aa,bb),max(aa,bb)))
    return dict(axis_states=size,period=period,odd_modulus=odd,low_bits=low,
                augmented_axis=augmented,augmented_states=size*odd,exact=exact,
                pre_final_pairs=sorted(folded))


@lru_cache(maxsize=None)
def cached_lifted_relation(axis, period):
    """Memoize only the exact transition-table relation, never output labels.

    Callers receive the internal relation read-only.  The classifier below
    only reads it, and returns fresh observation records for each model.
    """
    return lifted_relation(axis, period)


def classify(model):
    original=model['transitions']
    order=[0]
    inverse={0:0}
    for q in order:
        for symbol in(0,2):
            target=original[q][symbol]
            if target not in inverse:
                inverse[target]=len(order)
                order.append(target)
    axis=tuple(tuple(inverse[original[q][symbol]] for symbol in(0,2)) for q in order)
    relation=cached_lifted_relation(axis,model['period'])
    odd,low=relation['odd_modulus'],relation['low_bits']
    exact=relation['exact']
    centre_failure=masked_witness=None
    checked=0
    for item in exact['pairs']:
        qa,s=divmod(item['states'][0],odd)
        qb,ss=divmod(item['states'][1],odd)
        assert s==ss
        for r in range(1<<low):
            phase=(1<<low)*s+r
            observations=[]
            for q in(qa,qb):
                q=order[q]
                for bit in range(low-1,0,-1):q=original[q][2*((r>>bit)&1)]
                c=model['outputs'][phase][0][original[q][2*(r&1)]]
                right=model['outputs'][phase][1%model['spatial']][original[q][2*(r&1)+1]]
                observations.append((c,right))
            n=item['witness']
            times=[(1<<low)*n+r,(1<<low)*(n+exact['P'])+r]
            assert observations==[(value(model,t,0),value(model,t,1)) for t in times]
            checked+=1
            if observations[0][0]!=observations[1][0] and centre_failure is None:
                centre_failure=dict(times=times,observations=observations)
            if ((1-observations[0][0])*observations[0][1] !=
                (1-observations[1][0])*observations[1][1] and masked_witness is None):
                masked_witness=dict(times=times,observations=observations)
    return dict(centre_eventually_periodic=centre_failure is None,
                masked_neighbour_aperiodic=masked_witness is not None,
                R1_countermodel_observation=centre_failure is None and masked_witness is not None,
                axis_order=order,augmented_states=relation['augmented_states'],
                product_states=exact['product_states'],endpoint_pairs=len(exact['pairs']),
                actual_onset_bound=(1<<low)*exact['H'],actual_period_bound=(1<<low)*exact['P'],
                actual_observation_pairs_checked=checked,centre_failure=centre_failure,
                masked_witness=masked_witness)


def controls():
    rows=[7]
    row=7
    for t in range(40):
        following=sum(FWD[30]((row>>((x-1)%8))&1,(row>>x)&1,(row>>((x+1)%8))&1)<<x for x in range(8))
        if t<39:
            assert following!=7
            rows.append(following)
        row=following
    assert row==7 and len(rows)==40
    ether=dict(period=40,spatial=8,transitions=[[0]*4 for _ in range(3)],
               outputs=[[[((row>>x)&1)]*3 for x in range(8)] for row in rows])
    ether_gates=check_gates(ether,30,state_cap=207360)
    assert ether_gates['valid']
    ether_observation=classify(ether)
    assert ether_observation['centre_eventually_periodic'] and not ether_observation['masked_neighbour_aperiodic']
    numeric_checks=0
    for t in range(80):
        for x in range(24):
            assert value(ether,t,x)==((rows[t%40]>>(x%8))&1)
            numeric_checks+=1
    source=json.loads((HERE/'direct-dfa-rule90-control.json').read_text())['model']
    additive=dict(period=40,spatial=8,transitions=source['transitions'],
                  outputs=[[source['outputs'][p%source['period']][x%source['spatial']][:] for x in range(8)]
                           for p in range(40)])
    additive_gates=check_gates(additive,90,state_cap=len(additive['transitions'])**4*8*40*8)
    assert additive_gates['valid']
    additive_observation=classify(additive)
    assert additive_observation['R1_countermodel_observation']
    for t,x in itertools.product(range(128),repeat=2):assert value(additive,t,x)==value(source,t,x)
    sys.path.insert(0,str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    frozen=rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in frozen)
    return dict(ether=dict(initial_ring8_row=7,ring_period=40,rows=rows,
                           full_gate_states=ether_gates['states'],numeric_cells=numeric_checks,
                           observation=ether_observation),
                rule90=dict(full_core_states=len(additive['transitions']),lookup_preserving_coordinate_checks=16384,
                            full_gate_states=additive_gates['states'],observation=additive_observation),
                unchanged_rule90_control=frozen)


def main():
    started=time.monotonic()
    records,counts=[],[]
    for R in(1,2,3):
        stats=dict(axis_states=R,augmented_states=5*R,axes=0,endpoint_pairs=0,
                   maximum_product_states=0,maximum_endpoint_pairs=0,pre_final_pairs=0)
        for axis in axes(R,2):
            record=lifted_relation(axis,40)
            record['axis']=axis
            records.append(record)
            stats['axes']+=1
            stats['endpoint_pairs']+=len(record['exact']['pairs'])
            stats['maximum_endpoint_pairs']=max(stats['maximum_endpoint_pairs'],len(record['exact']['pairs']))
            stats['maximum_product_states']=max(stats['maximum_product_states'],record['exact']['product_states'])
            stats['pre_final_pairs']+=len(record['pre_final_pairs'])
            assert time.monotonic()-started<60
        counts.append(stats)
        print(json.dumps(stats),flush=True)
    assert len(records)==50
    report=dict(evidence='U+C exact odd-phase lift and complete finite parameter catalog; no SAT search',
                states=3,lookup_period=40,spatial=8,gate_product_bound=207360,
                counts=counts,records=records,controls=controls(),seconds=time.monotonic()-started,
                scope='Feasibility and existing-diagram controls only; no Rule30 R1 proof or kill.')
    output=HERE/'direct-dfa-odd-phase-N3-T40-q8.json'
    normalized=json.loads(json.dumps(report))
    if output.exists():
        old=json.loads(output.read_text())
        assert {k:v for k,v in old.items() if k!='seconds'}=={k:v for k,v in normalized.items() if k!='seconds'}
    else:output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='records'},indent=2))


if __name__=='__main__':main()
