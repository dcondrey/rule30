# Depth-d adversarial strip: columns 1..d evolve under Rule 30, column 0 = t mod 2, column d+1 a free input
# at every step. X^(d) = response words e (e_s = 1 - x^{2s}(1)) realisable by some initial strip and input.
# For each word, the least d at which it is refuted.
import sys, json, numpy as np
def nexttab(d):
    S=np.arange(1<<d,dtype=np.int64)
    bit=lambda i: (S>>(i-1))&1          # column i in 1..d
    tabs={}
    for c in (0,1):
        for b in (0,1):
            nxt=np.zeros_like(S)
            for i in range(1,d+1):
                l = c if i==1 else bit(i-1)
                r = b if i==d else bit(i+1)
                nxt |= ((l ^ (bit(i) | r)) & 1) << (i-1)
            tabs[(c,b)]=nxt
    return tabs
def realisable(e, d, tabs):
    S=np.arange(1<<d)
    cur=np.ones(1<<d,dtype=bool)
    T=2*len(e)-1
    for t in range(T):
        if t%2==0:
            cur &= ((S & 1) == (1 - e[t//2]))
            if not cur.any(): return False
        if t==T-1: break
        new=np.zeros_like(cur); idx=np.nonzero(cur)[0]
        for b in (0,1): new[tabs[(t%2,b)][idx]]=True
        cur=new
    return True
if __name__=='__main__':
    LANG='experiments/rule30/proof-sprint-20261009/track-a/period2/logs/response_language_sat_n64.json'
    mf=json.load(open(LANG))['minimal_forbidden']
    L=int(sys.argv[1]); DMAX=int(sys.argv[2])
    words=[w for n,w in mf if n<=L]
    tabs={d:nexttab(d) for d in range(1,DMAX+1)}
    for hw in words:
        e=[1-int(ch) for ch in hw]
        dstar=None
        for d in range(1,DMAX+1):
            if not realisable(e,d,tabs[d]): dstar=d; break
        print(f"h={hw:24s} e={''.join(map(str,e)):24s} len={len(e):2d} refuted_at_depth={dstar}",flush=True)
