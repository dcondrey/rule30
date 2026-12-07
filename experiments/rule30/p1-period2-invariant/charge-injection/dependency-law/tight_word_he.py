"""(H, E) description of the forced steps of one word (default the tight word 12212121212121212, c = 2).
One triangle of S = W Q serves every step: cut_j = T[n+j][n], and column n+j of S equals column n+j of
W Q[:j+1], so D_j = {i < n : flipping W_i perturbs (h, F) at (n+j, n)}.  Printed per step j (u = n + j):
  the quotient (a, b) of column u-1 on [-u, n], the state (h, F) of column u on [-u-1, n],
  and for every source position i the perturbation strip of column u on [-u-1, n]
  ('.' none, 'H' dh only, 'E' dF only, 'B' both), the character at d = n being the cut.
The matrix M[i][j] is that cut character, so row i of M is the membership of i in D_0 .. D_(run-1)."""
import sys
P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)
sys.path.insert(0, P1 + "/charge-injection/dependency-law")
import seam_history_inheritance as shi
from propagation_law import triangle, H, E, qa, qb, endpoint, beta

def s(t): return "".join(map(str, t))
word = sys.argv[1] if len(sys.argv) > 1 else "12212121212121212"
c = int(sys.argv[2]) if len(sys.argv) > 2 else 2
W = tuple(int(x) for x in word); n = len(W)
r, Q = shi.run(endpoint(W), W, n, c, "wide", n + 4)
S = W + Q
print(f"W={word} n={n} c={c} run={r} forced={s(Q)}; positions of 2: {[i for i in range(n) if W[i] == 2]}")
base = triangle(S)
flips = [triangle(S[:i] + (3 - S[i],) + S[i + 1:]) for i in range(n)]
def pert(cols, colsp, u, d):
    x, y = cols[u][d], colsp[u][d]
    dh, dF = H(x) ^ H(y), E(x) ^ E(y)
    return ".HEB"[dh + 2 * dF]
M = [[pert(base, flips[i], n + j, n) for j in range(r)] for i in range(n)]
D = [[i for i in range(n) if M[i][j] != "."] for j in range(r)]
print("cut perturbation matrix, rows = source position i (symbol), columns = step j:")
print("        j: " + "".join(str(j % 10) for j in range(r)))
for i in range(n):
    print(f"  i={i:2d} ({W[i]}): " + "".join(M[i]))
for j in range(r):
    print(f"step {j}: D_j = {D[j]} 2-positions {[i for i in D[j] if W[i] == 2]}"
          f" H-only {[i for i in D[j] if M[i][j] == 'H']} E-only {[i for i in D[j] if M[i][j] == 'E']} both {[i for i in D[j] if M[i][j] == 'B']}")
print("extinction: per source position i, the columns u (i < u < n + run) on which the flip of e_i perturbs no cell,"
      " and the light-cone bound j <= 2i + 1 on the steps it can reach:")
for i in range(n):
    dead = [u for u in range(i + 1, n + r) if all(base[u][d] == flips[i][u][d] for d in base[u])]
    print(f"  i={i:2d} ({W[i]}): silent columns {dead}; cone allows steps j <= {2 * i + 1}; in D_j for j = {[j for j in range(r) if M[i][j] != '.']}")
for j in range(r):
    u = n + j
    ds = list(range(-u - 1, n + 1))
    print(f"\n=== step {j}: column u = {u}, e_u = Q[{j}] = {Q[j]}, depths d = {-u-1} .. {n} (cut at d = {n}, last char) ===")
    lab = "".join("|" if d % 10 == 0 else "." for d in ds)
    print(f"  depth marks (| at d = 0 mod 10, first char d = {-u-1}):  {lab}")
    print(f"  a_{u-1}(d):   " + " " + "".join(str(qa(base[u - 1][d])) if d in base[u - 1] else " " for d in ds))
    print(f"  b_{u-1}(d):   " + " " + "".join(str(qb(base[u - 1][d])) if d in base[u - 1] else " " for d in ds))
    print(f"  h_{u}(d):    " + " " + "".join(str(H(base[u][d])) for d in ds))
    print(f"  F_{u}(d):    " + " " + "".join(str(E(base[u][d])) for d in ds))
    print(f"  cell T[{u}][{n}] = {base[u][n]} (h,F) = ({H(base[u][n])},{E(base[u][n])})")
    for i in range(n):
        strip = "".join(pert(base, flips[i], u, d) for d in ds)
        tag = "in D_j" if M[i][j] != "." else "      "
        print(f"  flip i={i:2d} ({W[i]}) {tag}:  {strip}")
