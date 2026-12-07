"""Every seed attaining f(w) at widths 13, 17 and 18, with the period exponent of its strip.

The realized-row census of exact_fw.py gives f(13) = 181 and f(17) = f(18) = 243; this lists every seed of those
widths whose last event reaches the maximum and the exponent of its strip A = d_(w-1) from the uncapped cascade of
cascade_monotone.py.  Section 8 of RESULTS.md: the maximizers are unique, 7985 at exponent 6, 119915 and 185451
at exponent 8.
Usage: uv run --no-project python maximizer_exponents.py   -> prints, writes maximizer_exponents.json
"""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cascade_monotone import successor
from exact_fw import member, step, drive
from multiprocessing import Pool
def expo(s,w):
    A,pa,B,pb=1,1,0,1
    for k in range(1,w):
        d,p=successor(A,pa,B,pb,(s>>(w-k-1))&1); A,pa,B,pb=d,p,A,pa
    return pa.bit_length()-1
def run(args):
    lo,hi,w,target=args; out=[]
    for s in range(lo,hi):
        row=s; last=-1
        for t in range(8001):
            if t%4==0:
                if (row&15)==0b1110: last=t//4
                if member(row) is not None: break
            row=step(row,drive[t%4])
        if last>=target: out.append((s,last,expo(s,w)))
    return out
if __name__=='__main__':
    res={}
    with Pool(4) as pool:
        for w,target in ((13,181),(17,243),(18,243)):
            lo,hi=1<<(w-1),1<<w; n=hi-lo; ch=max(1,n//64)
            hits=[x for part in pool.map(run,[(a,min(a+ch,hi),w,target) for a in range(lo,hi,ch)]) for x in part]
            res[w]=hits; print(w,'seeds with last event >=',target,':',len(hits),'exponents:',sorted(set(e for _,_,e in hits)),hits[:6],flush=True)
    json.dump({str(w):v for w,v in res.items()},open(f'{HERE}/maximizer_exponents.json','w'))
