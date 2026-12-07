"""Certified lower bounds on the period-two overhang at every width from small seeds, with the running maximum.

For a right half R (seed y on positions 1..w, zeros beyond) and phase f, the left completion L_R under the
alternating centre column is a fixed infinite sequence. A zero run of L_R of length Z starting at position W + 1,
with W >= w, is a row supported in [-W, W] (left half L_R(1..W), centre, right half R) whose centre column is
(t + f) mod 2 through time W + Z and not at W + Z + 1 (extremal_rows.py reduction), so K(W, f) >= Z. Over all
seeds of width <= w0 to depth D this gives LB(W) <= K(W) at every W <= D - 1, and the running maximum
M(X) = max_{W <= X} LB(W) is a certified lower bound on max_{W <= X} K(W). Every new record of M is checked
by building the explicit row and simulating it with sustain_sat.simulate_centre (exact integers).
Usage: zero_run_envelope.py w0 D"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain")))
from left_reconstruct import left_row
from sustain_sat import simulate_centre

w0, D = int(sys.argv[1]), int(sys.argv[2])
CHECK = [20, 30, 50, 100, 150, 200, 300, 500, 700, 1000, 1500, 2000, 3000, 5000, 7000, 10000, 15000, 20000]
t0 = time.time()
result = {}
for phase, drive in ((0, '01'), (1, '10')):
    best = {}
    for y in range(1 << w0):
        wy = y.bit_length()
        L = left_row(y, drive, D)
        k = 0
        while k < D:
            if L[k] == 0:
                j = k
                while j < D and L[j] == 0: j += 1
                if j < D and k >= wy and (k not in best or j - k > best[k][0]):
                    best[k] = (j - k, y)        # run of zeros at positions k+1..j, W = k
                k = j
            else:
                k += 1
    records, M, table = [], -1, {}
    for W in range(0, D):
        if W in best and best[W][0] > M:
            Z, y = best[W]
            M = Z
            # certify: explicit row supported in [-W, W]
            Lw = left_row(y, drive, W + 1)
            bits = [Lw[k - 1] for k in range(W, 0, -1)] + [int(drive[0])] + [(y >> j) & 1 for j in range(W)]
            row = sum(b << i for i, b in enumerate(bits))
            col = simulate_centre(30, row, W, W + Z + 1)
            target = [int(drive[t % 2]) for t in range(W + Z + 2)]
            ok = col[:W + Z + 1] == target[:W + Z + 1] and col[W + Z + 1] != target[W + Z + 1]
            records.append(dict(W=W, K_lower=Z, seed=format(y, 'b') if y else '0', seed_width=y.bit_length(), certified=ok))
            if not ok:
                raise SystemExit(f"CERTIFICATION FAILED phase {phase} W={W} Z={Z} seed={y:b}")
        for X in CHECK:
            if W == X: table[X] = M
    result[phase] = dict(records=records, running_max_at=table, LB={str(W): best[W][0] for W in sorted(best)})
    print(f"phase {phase} (x_0(0) = {drive[0]}), seeds of width <= {w0}, depth {D}, {time.time() - t0:.0f}s", flush=True)
    print("  records of the running maximum M(X) = max_{W <= X} LB(W), every one certified by simulation:")
    for r in records:
        print(f"    W={r['W']:5d}  K >= {r['K_lower']:2d}  seed(x_w..x_1)={r['seed']} (width {r['seed_width']})", flush=True)
    print("  M(X) at checkpoints:", {X: M for X, M in table.items()}, flush=True)
json.dump(dict(w0=w0, D=D, phases=result), open(os.path.join(HERE, 'logs', f'zero_run_envelope_w{w0}_D{D}.json'), 'w'))
