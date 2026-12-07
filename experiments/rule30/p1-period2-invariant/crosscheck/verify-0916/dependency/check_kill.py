"""The kill witness and the tight word, recomputed from scratch on the referee's triangle.
  K1  W = 1212, c = 2: run, forced word, D_0, D_1, matching, (L-fresh) status
  K2  W = 2121, c = 3: same
  K3  W = 121, c = 3: run 4, forced 2122, D_j = {1, 2} for all steps, matching 1
  K4  W = 2222121, c = 2: run 4, forced 2221, matching 3 (the only non-saturating c = 2 word, n <= 14)
  K5  tight word 12212121212121212, c = 2: run 10, forced 2122122121, the ten D_j, matching 8 with a Hall
      certificate (deficiency 2), greedy - run for all six orders, first fresh / nested failures, c = 3 run 0
  K6  extinction: columns on which the flips of e_0 and e_1 of the tight word perturb no cell
  K7  the cut perturbation matrix of section 2.6
Exit 1 if any expectation printed in the document fails."""
import sys
from ref_core import (forced_run, dep_sets, max_matching, hall_deficiency, greedy, ORDERS,
                      fresh_first_fail, nested_first_fail, triangle, cell, Hb, Eb, s)

fails = []


def expect(name, got, want):
    ok = got == want
    print(f"  {'ok  ' if ok else 'FAIL'} {name}: got {got}" + ("" if ok else f", document says {want}"))
    if not ok:
        fails.append((name, got, want))


def full(W, c):
    n = len(W)
    r, Q, T = forced_run(W, c)
    D = dep_sets(W, Q, c) if r else []
    adj = [[i for i in Dj if W[i] == 2] for Dj in D]
    m = max_matching(adj, r) if r else 0
    return r, Q, D, adj, m


print("K1  W=1212 c=2")
W = (1, 2, 1, 2)
r, Q, D, adj, m = full(W, 2)
expect("run", r, 2)
expect("forced", s(Q), "22")
expect("D_0", D[0], [1, 2, 3])
expect("D_1", D[1], [1, 3])
expect("matching", m, 2)
expect("matching saturates", m >= r, True)
expect("(L-fresh) first failing step", fresh_first_fail(D, adj), 1)
expect("(L-nested) first failing step", nested_first_fail(adj), 1)
expect("step 1 2-positions all inside D_0", set(adj[1]) <= set(D[0]), True)

print("K2  W=2121 c=3")
W = (2, 1, 2, 1)
r, Q, D, adj, m = full(W, 3)
expect("run", r, 2)
expect("forced", s(Q), "22")
expect("D_0", D[0], [0, 1, 2, 3])
expect("D_1", D[1], [0, 1, 2, 3])
expect("matching", m, 2)
expect("(L-fresh) first failing step", fresh_first_fail(D, adj), 1)

print("K3  W=121 c=3")
W = (1, 2, 1)
r, Q, D, adj, m = full(W, 3)
expect("run", r, 4)
expect("forced", s(Q), "2122")
expect("D_j all equal {1,2}", D, [[1, 2]] * 4)
expect("matching", m, 1)
expect("(L-nested) first failing step", nested_first_fail(adj), 1)

print("K4  W=2222121 c=2")
W = (2, 2, 2, 2, 1, 2, 1)
r, Q, D, adj, m = full(W, 2)
expect("run", r, 4)
expect("forced", s(Q), "2221")
expect("matching", m, 3)
print("    D_j:", D)

print("K5  tight word 12212121212121212 c=2")
W = tuple(int(x) for x in "12212121212121212")
n = len(W)
r, Q, D, adj, m = full(W, 2)
expect("run", r, 10)
expect("forced", s(Q), "2122122121")
expect("#2", sum(1 for x in W if x == 2), 9)
doc_D = [[5, 6, 7, 9, 10, 12, 13, 14, 15],
         [2, 4, 5, 6, 7, 8, 9, 12, 13, 14, 16],
         [2, 4, 5, 6, 7, 8, 12, 13, 14, 15, 16],
         [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
         [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
         [4, 5, 6, 7, 8, 9, 10, 11, 14, 15, 16],
         [4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
         [7, 8, 9, 10, 11, 13, 15],
         [6, 7, 8, 9, 10, 12, 14, 15],
         [7, 8, 10, 11, 12, 13, 14, 15]]
for j in range(10):
    expect(f"D_{j}", D[j], doc_D[j])
expect("maximum matching", m, 8)
defic = hall_deficiency(adj, r)
expect("Hall deficiency (max |S| - |N(S)|)", defic, 2)
expect("union of all 2-positions read", sorted(set().union(*adj)), [2, 4, 6, 8, 10, 12, 14, 16])
expect("(L-fresh) first failing step", fresh_first_fail(D, adj), 2)
expect("(L-nested) first failing step", nested_first_fail(adj), 2)
g = {o: greedy(adj, *o) - r for o in ORDERS}
expect("greedy - run", g, {("forward", "oldest"): -3, ("forward", "newest"): -3, ("reverse", "oldest"): -2,
                          ("reverse", "newest"): -2, ("size", "oldest"): -2, ("size", "newest"): -2})
expect("D_0 u D_1 2-positions", sorted(set(adj[0]) | set(adj[1])), [2, 4, 6, 8, 10, 12, 14, 16]),
expect("fresh lists empty from step 2", all(set(adj[j]) <= set().union(*D[:j]) for j in range(2, r)), True)
r3, Q3, _ = forced_run(W, 3)
expect("c=3 run", r3, 0)

print("K6  extinction on the tight word")
S = W + Q
T0 = triangle(S)
for i, want in ((0, list(range(3, 27))), (1, list(range(17, 27)))):
    Sp = list(S)
    Sp[i] = 3 - Sp[i]
    Ti = triangle(Sp)
    silent = [u for u in range(i + 1, n + r) if T0[u] == Ti[u]]
    expect(f"silent columns of flip e_{i}", silent, want)
    # every perturbed column of the flip lies inside the light cone
    cone_ok = all(cell(T0, u, d) == cell(Ti, u, d) for u in range(i + 1, n + r) for d in range(-u - 1, u - 2 * i - 1))
    expect(f"cone respected by flip e_{i}", cone_ok, True)

print("K7  cut perturbation matrix")
doc_M = """..........
..........
.BHHB.....
...BB.....
.HEBEEH...
EHEEHH....
BBEHEEH.E.
EEEEEHBEEH
.BHBBHBEEE
BE.BEEEEE.
B..EEEBHEH
...HBBEB.B
HHEBE.B.EE
EBHHB.BB.B
EEBHHEH.HH
E.EHEHBBBH
.BHEBBH...""".split("\n")
M = []
for i in range(n):
    Sp = list(S)
    Sp[i] = 3 - Sp[i]
    Ti = triangle(Sp)
    row = ""
    for j in range(r):
        x, y = cell(T0, n + j, n), cell(Ti, n + j, n)
        row += ".HEB"[(Hb(x) ^ Hb(y)) + 2 * (Eb(x) ^ Eb(y))]
    M.append(row)
expect("matrix", M, doc_M)
# cut cell is (h,F) = (1,0) at every step
expect("cut cell (h,F) at every step", [(Hb(cell(T0, n + j, n)), Eb(cell(T0, n + j, n))) for j in range(r)], [(1, 0)] * r)
print("RESULT:", "ALL PASS" if not fails else f"FAILURES {fails}")
sys.exit(1 if fails else 0)
