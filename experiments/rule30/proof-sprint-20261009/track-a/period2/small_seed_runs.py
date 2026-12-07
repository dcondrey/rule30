"""Lower bound on the period-two overhang from small seeds alone.

K(W, f) = max over right halves R of width <= W of Z_R(W), the zero run of the left completion L_R starting at
position W + 1 (extremal_rows.py reduction). Restricting R to seeds whose last 1 is at position <= w0 gives
LB_w0(W) <= K(W) for every W >= w0, computable at every W from the left rows of 2^w0 seeds to depth D. If
LB_w0(W) equals the exact K(W) (enumeration to W = 30, SAT beyond) at most widths, the overhang is set by zero
runs deep inside the left completions of a few small seeds, that is by the structure of a handful of fixed
infinite sequences, and its growth in W is the growth of their longest zero run.
Usage: small_seed_runs.py w0 D   (prints LB per W to D - 40 and the attaining seed)."""
import sys, json, os
from left_reconstruct import left_row
w0, D = int(sys.argv[1]), int(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
exact = {}
p = os.path.join(HERE, 'logs', 'extremal_01.json')
if os.path.exists(p):
    for r in json.load(open(p))['results']:
        if not r['capped']: exact[(r['phase'], r['W'])] = r['K']
p = os.path.join(HERE, 'logs', 'period2_sustain_state.json')
if os.path.exists(p):
    for r in json.load(open(p))['results']:
        if r['status'] == 'exact': exact[(r['phase'], r['W'])] = r['T'] - r['W']
out = {}
for phase, drive in ((0, '01'), (1, '10')):
    # runs[W] = (best zero run starting at W+1, seed) over seeds of width <= W
    best = {}
    for y in range(1 << w0):
        wy = y.bit_length()            # position of the last 1 (0 for the empty seed)
        L = left_row(y, drive, D)
        k = 0
        while k < D:
            if L[k] == 0:
                j = k
                while j < D and L[j] == 0: j += 1
                run = j - k                # zeros at positions k+1 .. j  (L index k is position k+1)
                W = k                      # run starts at position W + 1 = k + 1
                if W >= wy and (W not in best or run > best[W][0]): best[W] = (run, y, j >= D)
                k = j
            else:
                k += 1
    out[phase] = best
    print(f"phase {phase} (drive {drive}), seeds of width <= {w0}, depth {D}:")
    for W in range(0, D - 40):
        if W in best:
            run, y, capped = best[W]
            ex = exact.get((phase, W))
            flag = '' if ex is None else ('  = exact' if ex == run else f'  exact K={ex} ({"LB below" if run < ex else "LB ABOVE EXACT: BUG"})')
            if W <= 30 or W % 5 == 0 or ex is not None or run >= 12:
                print(f"  W={W:3d} LB={run:2d}{' (capped)' if capped else ''} seed={y:0{max(wy:=y.bit_length(),1)}b}{flag}")
json.dump({str(k): {str(W): v for W, v in b.items()} for k, b in out.items()}, open(os.path.join(HERE, 'logs', f'small_seed_runs_w{w0}_D{D}.json'), 'w'))
