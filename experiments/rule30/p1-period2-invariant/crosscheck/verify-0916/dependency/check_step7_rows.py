"""Section 2.6: at step 7 (column 24) the printed strips for i = 0..5 are all '.', on depths [-25, 17].
Confirm on the referee's triangle, and list where (if anywhere) those flips perturb column 24 above the cut."""
from ref_core import triangle, cell, forced_run
W = tuple(map(int, "12212121212121212")); n = len(W)
r, Q, T = forced_run(W, 2); S = W + Q; u = n + 7
for i in range(6):
    Sp = list(S); Sp[i] = 3 - Sp[i]; Ti = triangle(Sp)
    below = [d for d in range(-u - 1, n + 1) if cell(T, u, d) != cell(Ti, u, d)]
    above = [d for d in range(n + 1, u + 1) if cell(T, u, d) != cell(Ti, u, d)]
    print(f"flip e_{i}: perturbed depths of column 24 in [-25, 17]: {below}; in [18, 24]: {above}; cone floor d >= {u - 2*i - 1}")
