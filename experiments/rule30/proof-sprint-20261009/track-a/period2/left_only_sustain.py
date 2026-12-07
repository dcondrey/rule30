"""Left-only necessary condition for the alternating tail, and its own overhang.

At an odd-phase time t (x_0(t) = 1) the centre update x_0(t+1) = x_{-1}(t) XOR (x_0(t) OR x_1(t)) reads
0 = x_{-1}(t) XOR 1, so an alternating centre forces x_{-1}(t) = 1 at every odd-phase time. The left half-line
(positions <= -1) evolves from its own finite row with x_0 as boundary and never reads the right half, so this is a
condition on the left row alone. Over left rows supported in [-W, -1] let S_L(W, f) be the largest T such that some
row keeps x_{-1}(t) = 1 at every odd-phase t <= T under the boundary x_0(t) = (t + f) mod 2; then
T_01(W, f) <= S_L(W, f), i.e. K(W, f) <= K_L(W, f) = S_L(W, f) - W. If K_L = K the right half never binds and the
two-sided sustain problem is a statement about the left half-line only. Vectorised over all 2^W rows in uint64
(bit k = x_{-1-k}); valid while W + T <= 63 (capped otherwise)."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
U = np.uint64
exact = {}
p = os.path.join(HERE, 'logs', 'extremal_01.json')
if os.path.exists(p):
    for r in json.load(open(p))['results']:
        if not r['capped']: exact[(r['phase'], r['W'])] = r['K']
Wmax = int(sys.argv[1]) if len(sys.argv) > 1 else 24
print(" W | f | K_L  (rows attaining) | K two-sided | note")
for W in range(1, Wmax + 1):
    for f in (0, 1):
        s = np.arange(1 << W, dtype=U)
        sustain = np.full(1 << W, -1, dtype=np.int64)   # last T with the condition intact, -1 = none
        alive = np.ones(1 << W, dtype=bool)
        Tcap = 63 - W
        for t in range(Tcap + 1):
            c = (t + f) & 1
            if c == 1:
                dead = alive & ((s & U(1)) == U(0))
                sustain[dead] = t   # the constraint at odd-phase t needs x_0(t+1); failing it ends the sustain at T = t
                alive &= ~dead
            else:
                pass
            sustain[alive] = t
            if not alive.any(): break
            s = ((s >> U(1)) ^ (s | ((s << U(1)) | U(c)))) & U((1 << 64) - 1)
        KL = int(sustain.max()) - W
        n = int((sustain == sustain.max()).sum())
        capped = alive.any()
        ex = exact.get((f, W))
        note = 'CAPPED' if capped else ('= K' if ex == KL else (f'K_L > K by {KL - ex}' if ex is not None else ''))
        print(f"{W:3d} | {f} | {KL:3d}  ({n:8d})        | {ex if ex is not None else '-':>4} | {note}", flush=True)
