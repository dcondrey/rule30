"""Gate 1: RDecider language by extension == right_trace_forbidden.realized_language(m), m=1..12,
and counts through m=13 == 2,3,5,8,12,17,25,36,50,68,91,119,156.
Gate 2: numpy Batch kernel == psi_kernel.psi on all binary words n<=9 and random words n=10..40."""
import random
import sys
import time

import numpy as np

sys.path.insert(0, "experiments/rule30/p1-period2-invariant/crosscheck/realizable-run")
from rcheck import P1, Batch, RDecider, forced_continuation  # noqa: E402

sys.path.insert(0, P1)
from psi_kernel import psi  # noqa: E402
from right_trace_forbidden import numeric_rho, realized_language  # noqa: E402

EXPECTED = [2, 3, 5, 8, 12, 17, 25, 36, 50, 68, 91, 119, 156]

t0 = time.time()
dec = RDecider(13)
print(f"decider built: {dec.nv} vars, {dec.nclauses} clauses", flush=True)
lang = {""}
ok = True
for m in range(1, 14):
    lang = {w + b for w in lang for b in "01" if dec.member(w + b)}
    line = f"m={m} |R_m| mine={len(lang)} expected={EXPECTED[m-1]}"
    if m <= 12:
        ts = time.time()
        ref = realized_language(m)
        line += f" realized_language={len(ref)} equal_sets={lang == ref} ({time.time()-ts:.1f}s)"
        ok &= lang == ref
    ok &= len(lang) == EXPECTED[m - 1]
    print(line, flush=True)
# convention check: numeric_rho of random seeds is a member (positive side, m up to 13)
rng = random.Random(1)
for _ in range(200):
    m = rng.randint(1, 13)
    seed = rng.getrandbits(2 * m - 1)
    w = numeric_rho(seed, m)
    assert dec.member(w), (seed, m, w)
print(f"GATE1 decider: {'PASS' if ok else 'FAIL'} calls={dec.calls} ({time.time()-t0:.1f}s)", flush=True)
dec.close()

# kernel gate
t0 = time.time()
checked = 0
bad = 0
for n in range(1, 10):
    words = np.array([[(v >> (n - 1 - i)) & 1 for i in range(n)] for v in range(1 << n)], dtype=np.int8)
    syms = np.where(words == 1, 1, 2).astype(np.int8)
    Q, C = forced_continuation(syms, n + 2)
    for idx in range(len(syms)):
        q, d = psi(tuple(int(x) for x in syms[idx]))
        assert np.all(C[idx] >> 1 == 1)
        if tuple(int(x) for x in Q[idx]) != q or tuple(int(x) & 1 for x in C[idx]) != d:
            bad += 1
        checked += 1
rng = random.Random(7)
for _ in range(300):
    n = rng.randint(10, 40)
    src = tuple(rng.choice((1, 2)) for _ in range(n))
    Q, C = forced_continuation(np.array([src], dtype=np.int8), n + 2)
    q, d = psi(src)
    if tuple(int(x) for x in Q[0]) != q or tuple(int(x) & 1 for x in C[0]) != d:
        bad += 1
    checked += 1
print(f"GATE2 kernel: {'PASS' if bad == 0 else 'FAIL'} checked={checked} mismatches={bad} ({time.time()-t0:.1f}s)", flush=True)
print("ALL GATES PASS" if ok and bad == 0 else "GATE FAILURE")
