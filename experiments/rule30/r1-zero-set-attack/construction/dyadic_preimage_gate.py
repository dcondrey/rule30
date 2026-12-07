"""Necessary all-radius gates at a dyadic pulse, for q14/T4 factors.

This enumerates spatially periodic backgrounds and exact periodic
preimages.  It is a complete finite gate, independent of lookup radius.
The ordinary factor pulse has spatial period14; the scale2 pulse and
its previous microstep both have spatial period28.
"""
from __future__ import annotations
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def step(row,width):
    mask=(1<<width)-1
    left=((row<<1)|(row>>(width-1)))&mask
    right=(row>>1)|((row&1)<<(width-1))
    return left^(row|right)


def periodic_preimages(target,width):
    result=set()
    for a in(0,1):
        for b in(0,1):
            bits={0:a,1:b}
            for j in range(0,-width,-1):
                bits[j-1]=((target>>(j%width))&1)^(bits[j]|bits[j+1])
            if bits[-width]==a and bits[-width+1]==b:
                source=sum(bits[j-width]<<j for j in range(width))
                assert step(source,width)==target
                result.add(source)
    return sorted(result)


def all_line_preimages(target,period):
    """Every complete left-recursion orbit lies on a cycle of a 4-state map.

    Consequently every two-sided preimage has a spatial period d*period
    for some 1<=d<=4.  Unioning these four finite sets is complete.
    """
    result={}
    for d in range(1,5):
        expanded=sum(target<<(j*period) for j in range(d))
        for source in periodic_preimages(expanded,d*period):
            # A two-sided orbit of the deterministic 4-state block map is
            # on a directed cycle. Its initial pair specifies that cycle
            # and therefore the entire preimage in both directions.
            word=(source&1,(source>>(1%(d*period)))&1)
            result.setdefault(word,(source,d*period))
    assert len(result)<=4
    return list(result.values())


def main():
    q=14
    records=[]
    counts=dict(period4_backgrounds=0,centre_zero_backgrounds=0,ordinary_samecentre_flipneighbour=0,
                scale2_samecentre_flipneighbour=0,scale2_previouscentre_compatible=0,
                all_line_samecentre_flipneighbour=0,all_line_previouscentre_compatible=0)
    for b3 in range(1<<q):
        b0=step(b3,q);b1=step(b0,q);b2=step(b1,q)
        if step(b2,q)!=b3:continue
        counts['period4_backgrounds']+=1
        if b3&1:continue
        counts['centre_zero_backgrounds']+=1
        target_neighbour=1-((b3>>1)&1)
        ordinary=[a for a in periodic_preimages(b0,q) if not(a&1) and ((a>>1)&1)==target_neighbour]
        counts['ordinary_samecentre_flipneighbour']+=len(ordinary)
        doubled=b0|(b0<<q)
        scale2=[a for a in periodic_preimages(doubled,2*q) if not(a&1) and ((a>>1)&1)==target_neighbour]
        counts['scale2_samecentre_flipneighbour']+=len(scale2)
        previous=[(a,p) for a in scale2 for p in periodic_preimages(a,2*q) if (p&1)==(b2&1)]
        counts['scale2_previouscentre_compatible']+=len(previous)
        all_line=[(a,w) for a,w in all_line_preimages(b0,q) if not(a&1) and ((a>>1)&1)==target_neighbour]
        counts['all_line_samecentre_flipneighbour']+=len(all_line)
        all_previous=[(a,w,p,pw) for a,w in all_line for p,pw in all_line_preimages(a,w) if(p&1)==(b2&1)]
        counts['all_line_previouscentre_compatible']+=len(all_previous)
        if ordinary or scale2 or all_line:
            records.append(dict(background_phases=[b0,b1,b2,b3],ordinary_pulse_preimages=ordinary,
                scale2_pulse_preimages=scale2,scale2_two_step_preimages=previous,
                all_line_pulse_preimages=all_line,all_line_two_step_preimages=all_previous))
    # Independently calibrate all periodic preimages at the smallest widths.
    for width in range(1,9):
        direct={y:[] for y in range(1<<width)}
        for x in range(1<<width):direct[step(x,width)].append(x)
        assert all(periodic_preimages(y,width)==direct[y] for y in direct)
    result=dict(evidence='C',q=q,T=4,counts=counts,surviving_background_records=records,
                preimage_routine_exhaustively_calibrated_widths=list(range(1,9)))
    output=HERE/'dyadic-preimage-gate-T4-q14.json'
    assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
