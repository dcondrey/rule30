"""Class-level survivor census: how many DISTINCT current rows the survivors occupy (lens B, merging).

Survivor-only branching: level m = partial seeds on cols 0..m-1 (positions -1..-m) passing every one-time check
t <= m-1 (the check at t depends on cols 0..t and is permutive in col t, so appending one col and checking
keeps exactly half when t = m-1 is a one-time; asserted). Width-W seeds = level-W seeds with col W-1 = 1. They
are run forward with every check. At every one-time t >= 0 the record holds: seeds alive before/after the check,
distinct rows (classes) alive before/after, the largest class, and the number of classes among the dead.
For W <= 16 the seeds are also enumerated in full as a gate on the branching. Writes class_census_<word>@<f>.json.
"""
import json, sys
import numpy as np
from lhp import drive, step, pin_value

def pack(rows):
    return np.ascontiguousarray(np.packbits(rows, axis=1)).view(np.dtype((np.void, (rows.shape[1] + 7) // 8))).ravel()

def classes(rows):
    if len(rows) == 0: return 0, 0
    _, cnt = np.unique(pack(rows), return_counts=True)
    return int(len(cnt)), int(cnt.max())

def levels(word, f, Wmax):
    w = drive(word, f, Wmax + 4)
    lev = {1: np.array([[0], [1]], dtype=np.uint8)}      # col 0 free; check at t=0 depends on col 0 only
    if w[0] == 1:
        lev[1] = lev[1][lev[1][:, 0] == pin_value(w, 0)]
    for m in range(2, Wmax + 1):
        prev = lev[m - 1]
        ext = np.concatenate([np.tile(prev, (2, 1)), np.repeat(np.array([[0], [1]], dtype=np.uint8), len(prev), axis=0)], axis=1)
        t = m - 1
        if w[t] == 1:
            rows = ext
            for s in range(t): rows = step(rows, int(w[s]))
            keep = rows[:, 0] == pin_value(w, t)
            ext = ext[keep]
            assert len(ext) == len(prev), (m, len(ext), len(prev))
        lev[m] = ext
    return lev

def run_width(seeds, word, f, Tcap):
    w = drive(word, f, Tcap); rows = seeds; alive = np.ones(len(seeds), bool); rec = []
    for t in range(Tcap):
        if w[t] == 1:
            cb, mb = classes(rows[alive])
            ok = rows[:, 0] == pin_value(w, t)
            dead_now = alive & ~ok
            cd, _ = classes(rows[dead_now])
            alive &= ok
            ca, ma = classes(rows[alive])
            rec.append(dict(t=t, seeds_before=int((alive | dead_now).sum()), seeds_after=int(alive.sum()),
                            classes_before=cb, classes_after=ca, classes_dead=cd, max_class_before=mb, max_class_after=ma))
            if not alive.any(): break
        rows = step(rows, int(w[t]))
    return rec, alive.any()

def main():
    word, f = sys.argv[1], int(sys.argv[2]); Wmax = int(sys.argv[3]); Wmin = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    dens = word.count("1") / len(word)
    lev = levels(word, f, Wmax)
    out = {}
    for W in range(Wmin, Wmax + 1):
        seeds = lev[W][lev[W][:, W - 1] == 1]
        Tcap = int(4 * W / dens) + 60
        if len(seeds) == 0:
            print(f"{word}@{f} W={W:2d} seeds 0 (every width-{W} row fails a check at t <= {W-1})", flush=True)
            out[W] = dict(seeds=0, capped=False, checks=[]); continue
        rec, capped = run_width(seeds, word, f, Tcap)
        if W <= 16:   # gate against full enumeration
            n = 1 << (W - 1); idx = np.arange(n); full = np.zeros((n, W), dtype=np.uint8)
            for i in range(W - 1): full[:, i] = (idx >> i) & 1
            full[:, W - 1] = 1
            rec_full, _ = run_width(full, word, f, Tcap)
            a = [r['seeds_after'] for r in rec]; b = [r['seeds_after'] for r in rec_full]
            nfresh = sum(1 for t in range(W) if drive(word, f, W)[t] == 1)
            assert b[nfresh:] == a[len(a) - len(b[nfresh:]):] if len(b) > nfresh else True, (W, a, b)
            assert [r['classes_after'] for r in rec_full][nfresh:] == [r['classes_after'] for r in rec][-len(b[nfresh:]):], (W,)
        out[W] = dict(seeds=int(len(seeds)), capped=bool(capped), checks=rec)
        prof = [(r['seeds_after'], r['classes_after']) for r in rec]
        print(f"{word}@{f} W={W:2d} seeds {len(seeds):7d} checks {len(rec):3d} death t={rec[-1]['t'] if not capped else 'cap'} "
              f"(law (W+6)/d = {(W + 6) / dens:.0f}) profile (seeds,classes) {prof}", flush=True)
    json.dump(out, open(f"class_census_{word}@{f}.json", "w"))

if __name__ == "__main__":
    main()
