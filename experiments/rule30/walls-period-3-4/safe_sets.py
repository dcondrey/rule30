"""Greatest determined-future safe set D_L of L-cell prefixes at the block boundary of a drive word.

Usage: uv run --offline --no-project --with numpy python safe_sets.py WORD L [L ...]
A prefix u (cell j in bit j-1, read at a time kp, drive at phase 0 of WORD) is in D_L when the whole future
sequence of visible samples x_1(k'p + i), w_i = 0, k' >= k, is the same for every right continuation beyond
cell L. Computed by partition refinement over the 2^p exteriors (cells L+1..L+p decide the next L-prefix).
Every member's successors lie in D_L and share one class, so the class graph is a deterministic function;
its sample sequence is eventually periodic. Writes D_<WORD>_L<L>.npz (labels int32, -1 outside D_L; per-class
block pattern and next class) and appends a summary line to safe_sets.jsonl.
"""
import sys, json, time
import numpy as np

U64 = np.uint64


def build(word, L):
    w = [int(c) for c in word]; p = len(w)
    zero = [i for i, b in enumerate(w) if b == 0]
    n = 1 << L
    u = np.arange(n, dtype=U64)
    mask = U64((1 << (L + p)) - 1)
    nxt = np.empty((1 << p, n), dtype=np.uint32)
    pat = None
    for z in range(1 << p):
        row = u | (U64(z) << U64(L))
        bits = []
        for b in w:
            bits.append((row & U64(1)).astype(np.int64))
            row = (((row << U64(1)) | U64(b)) ^ (row | (row >> U64(1)))) & mask
        pz = np.zeros(n, dtype=np.int64)
        for k, ph in enumerate(zero):
            pz |= bits[ph] << k
        if pat is None:
            pat = pz
        else:
            assert (pat == pz).all()
        nxt[z] = (row & U64(n - 1)).astype(np.uint32)
    del u, row
    lab = pat.copy()  # class id; -1 = outside
    nclass = int(lab.max()) + 1
    it = 0
    while True:
        it += 1
        s0 = lab[nxt[0]]
        ok = (lab >= 0) & (s0 >= 0)
        for z in range(1, 1 << p):
            ok &= lab[nxt[z]] == s0
        key = np.where(ok, (lab << 32) | s0, -1)
        uniq, inv = np.unique(key, return_inverse=True)
        if uniq[0] == -1:
            new = inv.astype(np.int64) - 1
        else:
            new = inv.astype(np.int64)
        nnew = int(new.max()) + 1
        if nnew == nclass and ((new >= 0) == (lab >= 0)).all():
            lab = new
            break
        lab, nclass = new, nnew
    inD = lab >= 0
    # class table
    cpat = np.full(nclass, -1, np.int64); cnext = np.full(nclass, -1, np.int64)
    idx = np.nonzero(inD)[0]
    cpat[lab[idx]] = pat[idx]
    cnext[lab[idx]] = lab[nxt[0][idx]]
    # consistency: every member of a class has the same pattern and next class under every exterior
    for z in range(1 << p):
        assert (lab[nxt[z][idx]] == cnext[lab[idx]]).all()
    assert (pat[idx] == cpat[lab[idx]]).all()
    return lab.astype(np.int32), cpat, cnext, zero, it


def cycle_info(cpat, cnext, nz):
    """For each class: eventual sample word on its cycle (minimal period in samples), as bit strings."""
    words = {}
    seen_cycles = {}
    for c in range(len(cnext)):
        path = {}; x = c
        while x not in path:
            path[x] = len(path); x = cnext[x]
        cyc = []; y = x
        while True:
            cyc.append(y); y = cnext[y]
            if y == x: break
        key = min(cyc)
        if key not in seen_cycles:
            s = "".join("".join(str(cpat[q] >> k & 1) for k in range(nz)) for q in cyc)
            q = next(d for d in range(1, len(s) + 1) if len(s) % d == 0 and s == s[d:] + s[:d])
            seen_cycles[key] = s[:q] if s[:q] else s
        words[c] = key
    return seen_cycles


if __name__ == "__main__":
    word = sys.argv[1]
    for L in map(int, sys.argv[2:]):
        t0 = time.time()
        lab, cpat, cnext, zero, it = build(word, L)
        cyc = cycle_info(cpat, cnext, len(zero))
        size = int((lab >= 0).sum())
        # eventual sample words (rotation-canonical) and how many prefixes reach each
        canon = {}
        for k, s in cyc.items():
            r = min(s[i:] + s[:i] for i in range(len(s)))
            canon.setdefault(r, 0)
        # count members by eventual canonical word
        memb = {}
        if size:
            cls_word = {}
            for c in range(len(cnext)):
                x = c; seen = set()
                while x not in seen:
                    seen.add(x); x = cnext[x]
                # x on cycle; find cycle key
                y = x; mn = x
                while True:
                    y = cnext[y]; mn = min(mn, y)
                    if y == x: break
                s = cyc[mn]; cls_word[c] = min(s[i:] + s[:i] for i in range(len(s)))
            cnt = np.bincount(lab[lab >= 0], minlength=len(cnext))
            for c, n in enumerate(cnt):
                memb[cls_word[c]] = memb.get(cls_word[c], 0) + int(n)
        out = dict(word=word, L=L, size=size, fraction=size / (1 << L), classes=len(cnext), iterations=it,
                   eventual_sample_words=memb, zero_phases=zero, seconds=round(time.time() - t0, 1))
        print(json.dumps(out), flush=True)
        np.savez_compressed(f"D_{word}_L{L}.npz", lab=lab, cpat=cpat, cnext=cnext)
        with open("safe_sets.jsonl", "a") as f:
            f.write(json.dumps(out) + "\n")
