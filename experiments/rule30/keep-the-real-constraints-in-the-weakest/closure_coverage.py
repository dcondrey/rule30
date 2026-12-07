"""How much of {1,2}^n do proved RW exclusions reach through full-source M-equality?

W ~ W' (same length) when M_W = M_W' as suffix actions. Then F^n(WQ)=F^n(W'Q)
for every Q, so a witness (W,Q) transfers to (W',Q) if the junction survives.
A word is COVERED when its class contains a source that a proved theorem
excludes. Classes are found by a fingerprint (sound for "different"), and every
covering pair is then confirmed by exact bisimulation (sound for "equal").
"""
import sys, json, random, time
from itertools import product
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'p1-period2-invariant'))
from endpoint_section_machine import block_section, bisimilar, OUTPUT, SECTION

ST = 'ABCDEFG'
OUT = np.array([OUTPUT[s] for s in ST], dtype=np.int64)
SEC = np.array([[ST.index(SECTION[s][x]) for x in range(4)] for s in ST], dtype=np.int64)

EXACT_MAX = 9

def f_pad(k):
    return {0: 0, 1: 0, 2: 2, 3: 2}.get(k, 3*k-8)

def excluded_sources(n):
    """(word, tag) for every source of length n excluded by a proved theorem."""
    out = {}
    out[(1,)*n] = 'hom1'; out[(2,)*n] = 'hom2'
    for k in range(0, n):
        m = n-1-k
        if m >= f_pad(k)+2:
            out[(2,)*k+(1,)+(2,)*m] = f'2^{k}12^{m}(cocycle m>=f(k)+2)'
    if n >= 3: out.setdefault((1,)+(2,)*(n-1), '12^(n-1)')
    if n >= 4: out.setdefault((2,1)+(2,)*(n-2), '212^(n-2)')
    return out

def fingerprints(words, n, tests):
    N = len(words)
    secs = np.array([[ST.index(c) for c in block_section(w)[1]] for w in words], dtype=np.int64)
    h = np.zeros(N, dtype=np.uint64)
    P = np.uint64(1000003)
    for x in tests:
        # apply s_n first ... s_1 last; each state reads the current word
        cur = np.tile(np.array(x, dtype=np.int64), (N, 1))
        for i in range(n-1, -1, -1):
            s = secs[:, i].copy()
            nxt = np.empty_like(cur)
            for t in range(cur.shape[1]):
                sym = cur[:, t]
                nxt[:, t] = OUT[s, sym]
                s = SEC[s, sym]
            cur = nxt
        for t in range(cur.shape[1]):
            h = h*P + cur[:, t].astype(np.uint64) + np.uint64(1)
    return h

def run(n, ntests=300, seed=1):
    rnd = random.Random(seed)
    L = 3*n+6
    tests = [tuple(rnd.randrange(4) for _ in range(L)) for _ in range(ntests)]
    tests += [tuple(list(p)+[rnd.randrange(4) for _ in range(L-4)]) for p in product(range(4), repeat=4)]
    words = list(product((1, 2), repeat=n))
    fp = fingerprints(words, n, tests)
    exc = excluded_sources(n)
    idx = {w: i for i, w in enumerate(words)}
    byfp = {}
    for i, f in enumerate(fp.tolist()):
        byfp.setdefault(f, []).append(i)
    covered, pairs = {}, []
    for ew, tag in exc.items():
        for j in byfp[fp[idx[ew]].item()]:
            w = words[j]
            if ew[-1] == 2 or w[-1] == 1:
                if j not in covered:
                    covered[j] = (ew, tag)
    # exact confirmation of every covering pair
    bad, confirmed, capped = 0, 0, 0
    if n <= EXACT_MAX:
        for j, (ew, tag) in covered.items():
            w = words[j]
            if w == ew: continue
            try:
                r = bisimilar(block_section(w)[1], block_section(ew)[1], cap=60000)
            except AssertionError:
                capped += 1; continue
            confirmed += 1
            if not r['equal']: bad += 1
    ones = lambda w: sum(1 for c in w if c == 1)
    desc = sum(1 for g in byfp.values() if len(g) > 1 and min(ones(words[i]) for i in g) < max(ones(words[i]) for i in g))
    words_with_fewer = sum(1 for g in byfp.values() for i in g if ones(words[i]) > min(ones(words[k]) for k in g))
    nclass = len(byfp)
    def inN(w):
        t = ''.join(map(str, w))
        return '11' not in t and '22222' not in t
    def inH(w):
        return '11' not in ''.join(map(str, w))
    Nidx = [i for i, w in enumerate(words) if inN(w)]
    Hidx = [i for i, w in enumerate(words) if inH(w)]
    nar = {'N_sources': len(Nidx), 'N_covered': sum(1 for i in Nidx if i in covered),
           'N_classes': len({fp[i].item() for i in Nidx}),
           'H_sources': len(Hidx), 'H_covered': sum(1 for i in Hidx if i in covered),
           'H_classes': len({fp[i].item() for i in Hidx})}
    unc = [words[i] for i in range(len(words)) if i not in covered]
    return {'n': n, 'sources': len(words), 'classes': nclass, 'excluded_seed_words': len(exc),
            'covered': len(covered), 'uncovered': len(unc), **nar, 'bisim_failures': bad, 'bisim_confirmed': confirmed, 'bisim_capped': capped, 'words_in_class_with_fewer_ones': words_with_fewer,
            'uncovered_examples': [''.join(map(str, w)) for w in unc[:6]],
            'min_ones_uncovered': min((sum(1 for c in w if c == 1) for w in unc), default=None)}

if __name__ == '__main__':
    for n in range(int(sys.argv[1]), int(sys.argv[2])+1):
        t = time.time(); r = run(n); r['sec'] = round(time.time()-t, 1)
        print(json.dumps(r), flush=True)
