"""Re-refute every forcing certificate of the closed tail words with Glucose 4 (tails.py used CaDiCaL), and confirm
least depth along each residue class: one period shallower, both values are reachable.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B recheck.py   (reads tails.jsonl,
writes recheck.jsonl)
"""
import json, sys
from multiprocessing import Pool
from cone_lib import forced
from pysat.solvers import Glucose4
def job(r):
    w=r['w']; p=len(w); out=[]
    for res,(T,v) in r['res'].items():
        ok=forced(w,T,v,Glucose4)
        shallower = (T-p >= 0) and (not forced(w,T-p,0,Glucose4)) and (not forced(w,T-p,1,Glucose4))
        out.append((int(res),T,v,ok,shallower or T-p<0))
    return w, all(o[3] for o in out), out
if __name__=='__main__':
    rs=[json.loads(l) for l in open('tails.jsonl') if json.loads(l)['closed']]
    with Pool(6) as pool, open('recheck.jsonl','w') as f:
        for w,ok,out in pool.imap_unordered(job, rs):
            f.write(json.dumps(dict(w=w,ok=ok,res=out))+'\n'); f.flush()
