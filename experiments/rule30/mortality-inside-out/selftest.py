"""Gate: the primitives reproduce pin_halving.json (left-diagonal-family) survivor counts for 01@0, 01@1, 011@0..2
at W = 4..12, and Lemma E (edge pattern 1 1 0) on random rows."""
import json, sys
import numpy as np
from lhp import drive, step, pin_value, lifetimes
ref = json.load(open('../left-diagonal-family/pin_halving.json'))
ok = True
for key in ['01@0', '01@1', '011@0', '011@1', '011@2', '0111@0', '0001@3']:
    word, ph = key.split('@'); ph = int(ph)
    for W in range(4, 13):
        n = 1 << (W - 1)
        seeds = np.zeros((n, W), dtype=np.uint8)
        idx = np.arange(n)
        for i in range(W - 1): seeds[:, i] = (idx >> i) & 1
        seeds[:, W - 1] = 1
        T = 8 * W + 40
        w = drive(word, ph, T); rows = seeds.copy(); alive = np.ones(n, bool); counts = []
        for t in range(T):
            if w[t] == 1:
                alive &= rows[:, 0] == pin_value(w, t); counts.append(int(alive.sum()))
                if not alive.any(): break
            rows = step(rows, int(w[t]))
        want = ref[key][str(W)]['counts']
        if counts[:len(want)] != want[:len(counts)] or (ref[key][str(W)]['constraints_to_kill'] != len(counts)):
            ok = False; print('MISMATCH', key, W, counts[:16], want[:16])
# Lemma E
rng = np.random.default_rng(1)
for _ in range(200):
    W = int(rng.integers(3, 30)); r = rng.integers(0, 2, size=(1, W)).astype(np.uint8); r[0, W - 1] = 1
    wd = int(rng.integers(0, 2)); r1 = step(r, wd); r2 = step(r1, int(rng.integers(0, 2)))
    assert r1.shape[1] == W + 1 and r1[0, W] == 1 and r1[0, W - 1] == 1 and r2[0, W - 1] == 0 and r2[0, W + 1] == 1 and r2[0, W] == 1, (r, r1, r2)
print('selftest', 'OK' if ok else 'FAIL'); sys.exit(0 if ok else 1)
