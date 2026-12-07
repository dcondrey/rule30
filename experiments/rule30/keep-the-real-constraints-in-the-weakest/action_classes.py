"""Exact count of distinct suffix actions M_W over restricted source languages.

M_W = s_1...s_n with s_i the section of start state 'ABCE'[W_i] along J(W_{i+1..n})
(block_section). Equal state STRINGS prove equal actions. Different fingerprints
(actual outputs on explicit test inputs) prove different actions. When both counts
agree the number of distinct actions is exact.
Languages: N = no '11', no '22222' (actual period-two source language);
           H = no '11' (hard-core only); B = all binary.
"""
import sys, json, random, time
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'p1-period2-invariant'))
from endpoint_section_machine import block_section, OUTPUT, SECTION

ST = 'ABCDEFG'
OUT = np.array([OUTPUT[s] for s in ST], dtype=np.int64)
SEC = np.array([[ST.index(SECTION[s][x]) for x in range(4)] for s in ST], dtype=np.int64)
BAN = {'N': ('11', '22222'), 'H': ('11',), 'B': ()}

def words(lang, n):
    ban = BAN[lang]
    res = []
    def rec(w):
        if len(w) == n:
            res.append(tuple(int(c) for c in w)); return
        for c in '12':
            t = w+c
            if any(t.endswith(b) for b in ban): continue
            rec(t)
    rec('')
    return res

def fingerprints(secs, n, tests):
    N = secs.shape[0]
    h = np.zeros(N, dtype=np.uint64); P = np.uint64(1000003)
    for x in tests:
        cur = np.tile(np.array(x, dtype=np.int64), (N, 1))
        for i in range(n-1, -1, -1):
            s = secs[:, i].copy(); nxt = np.empty_like(cur)
            for t in range(cur.shape[1]):
                sym = cur[:, t]; nxt[:, t] = OUT[s, sym]; s = SEC[s, sym]
            cur = nxt
        for t in range(cur.shape[1]):
            h = h*P + cur[:, t].astype(np.uint64) + np.uint64(1)
    return h

def run(lang, n, ntests=200, seed=7):
    ws = words(lang, n)
    S = [block_section(w)[1] for w in ws]
    secs = np.array([[ST.index(c) for c in s] for s in S], dtype=np.int64)
    rnd = random.Random(seed); L = 2*n+8
    tests = [tuple(rnd.randrange(4) for _ in range(L)) for _ in range(ntests)]
    fp = fingerprints(secs, n, tests)
    return {'lang': lang, 'n': n, 'sources': len(ws), 'string_classes': len(set(S)),
            'action_classes_ge': len(set(fp.tolist()))}

if __name__ == '__main__':
    lang, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for n in range(lo, hi+1):
        t = time.time(); r = run(lang, n); r['sec'] = round(time.time()-t, 1)
        print(json.dumps(r), flush=True)
