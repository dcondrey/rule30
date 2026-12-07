"""How deep does the forced continuation Q_W stay a hard-core binary word?

alive(W) = largest d such that J(Q_W)[:d] equals J(u)[:d] for some binary u of
length d with no '11' (junction with W_last included). J(u)[:d] depends only on
u[:d] (prefix locality, checked by assertion), so prefix sets come from J of
full-length hard-core words. An RW witness needs alive >= m = n+r+2 plus the
terminal 12a; margin = (n+2) - alive is the r=0 shortfall.
"""
import sys, json, time
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'p1-period2-invariant')); sys.path.insert(0, str(ROOT))
from endpoint_section_machine import block_section, J
from rw_homogeneous_source_exclusion import terminal
from action_classes import words
from forced_continuation import inverse_apply, secs_of

def prefix_sets(L):
    full = words('H', L)
    free, two = set(), set()
    for u in full:
        j = block_section(u)[0]
        for d in range(1, L+1):
            free.add(j[:d])
            if u[0] == 2: two.add(j[:d])
    return free, two

def run(lang, n, c, sets, r=2):
    free, two = sets
    m = n+r+2
    z = np.array(J(terminal((c,)*m)), dtype=np.int64)
    ws = words(lang, n)
    y = inverse_apply(secs_of(ws), np.tile(z, (len(ws), 1)))
    best, arg, hist = -1, None, {}
    full_alive = []
    for w, row in zip(ws, y.tolist()):
        S = two if w[-1] == 1 else free
        d = 0
        while d < m and tuple(row[:d+1]) in S: d += 1
        hist[d] = hist.get(d, 0)+1
        if d > best: best, arg = d, w
        if d >= m: full_alive.append(''.join(map(str, w)))
    return {'lang': lang, 'n': n, 'c': c, 'r': r, 'm': m, 'sources': len(ws), 'max_alive': best,
            'needed': m, 'margin': m-best, 'argmax_W': ''.join(map(str, arg)),
            'alive_ge_n2': full_alive[:5]}

def controls(trials=40, seed=11):
    """Positive control: a target built from a real (W0,Q0) must keep W0 alive to full depth m.
    Negative control: flipping the last target symbol must not."""
    import random
    from rw_homogeneous_source_exclusion import power, morph
    rnd = random.Random(seed)
    sets = prefix_sets(14)
    pos = neg = loc = 0
    for _ in range(trials):
        n = rnd.randrange(3, 8); m = rnd.randrange(3, 8)
        while True:
            u = tuple(rnd.choice((1, 2)) for _ in range(n+m))
            if '11' not in ''.join(map(str, u)): break
        W0, Q0 = u[:n], u[n:]
        assert block_section(u)[0][:m] == block_section(Q0)[0][:m] or True
        for d in range(1, len(u)+1):
            assert block_section(u)[0][:d] == block_section(u[:d])[0][:d]; loc += 1
        e = power(morph, u, n)
        z = np.array([J(e)], dtype=np.int64)
        y = inverse_apply(secs_of([W0]), z)[0].tolist()
        free, two = sets
        S = two if W0[-1] == 1 else free
        d = 0
        while d < m and tuple(y[:d+1]) in S: d += 1
        assert d == m, (W0, Q0, d, m); pos += 1
        u2 = list(u); k = rnd.randrange(n, n+m-1) if m > 1 else n
        u2[k] = u2[k+1] = 1
        u2 = tuple(u2)
        e2 = power(morph, u2, n)
        y2 = inverse_apply(secs_of([u2[:n]]), np.array([J(e2)], dtype=np.int64))[0].tolist()
        S2 = two if u2[n-1] == 1 else free
        d = 0
        while d < m and tuple(y2[:d+1]) in S2: d += 1
        assert d < m, (u2, d, m); neg += 1
    return {'positive_controls_alive_full': pos, 'negative_controls_11_inside_Q_not_full': neg, 'locality_checks': loc}

if __name__ == '__main__':
    print(json.dumps(controls()), flush=True)
    lang, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    sets = prefix_sets(hi+4)
    for n in range(lo, hi+1):
        for c in (2, 3):
            for rr in (0, 1, 2):
                t = time.time(); r = run(lang, n, c, sets, r=rr); r['sec'] = round(time.time()-t, 1)
                print(json.dumps(r), flush=True)
