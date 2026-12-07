"""Greatest closed sets with one zero-phase sample held constant, per word and window.

Usage: uv run --offline --no-project --with numpy python partial_safe.py WORD L [L ...]
For zero phase i and value v, A_(i,v) is the greatest set of L-prefixes (block boundary of WORD) on which the
sample x_1(kp + i) equals v and which is mapped into itself by one block under every exterior. Entry into
A_(i,v) fixes that phase's sample forever for every continuation. Prints sizes and, for nonempty sets of
fewer than 64 members, the members as x_1-first bit strings. Appends to partial_safe.jsonl.
"""
import sys, json
import numpy as np
U64 = np.uint64
word = sys.argv[1]; w = [int(c) for c in word]; p = len(w)
zero = [i for i, b in enumerate(w) if b == 0]
for L in map(int, sys.argv[2:]):
    n = 1 << L
    u = np.arange(n, dtype=U64); mask = U64((1 << (L + p)) - 1)
    nxt = np.empty((1 << p, n), dtype=np.uint32); smp = None
    for z in range(1 << p):
        row = u | (U64(z) << U64(L)); bits = []
        for b in w:
            bits.append((row & U64(1)).astype(np.int8))
            row = (((row << U64(1)) | U64(b)) ^ (row | (row >> U64(1)))) & mask
        if smp is None: smp = bits
        nxt[z] = (row & U64(n - 1)).astype(np.uint32)
    res = {}
    for i in zero:
        for v in (0, 1):
            A = smp[i] == v
            while True:
                B = A.copy()
                for z in range(1 << p): B &= A[nxt[z]]
                if (B == A).all(): break
                A = B
            k = int(A.sum())
            members = [format(int(x), f"0{L}b")[::-1] for x in np.nonzero(A)[0]] if 0 < k < 64 else None
            res[f"phase{i}={v}"] = dict(size=k, members=members)
    out = dict(word=word, L=L, sets=res)
    print(json.dumps({k: v["size"] for k, v in res.items()} | {"word": word, "L": L}), flush=True)
    with open("partial_safe.jsonl", "a") as f: f.write(json.dumps(out) + "\n")
