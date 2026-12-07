"""Unconstrained domain: all pairs (y,x) of P-periodic words with period(x)=P, period(y) in {P/2,P}, y <= Delta x, and
Z={x=y=0} invariant under the half shift (so the next diagonal would have period <= P: a C' violation).  Then count how
many admit a backward chain of depth m: z_1 with Delta x = y | z_1, z_1 <= Delta y; z_2 with Delta y = z_1 | z_2,
z_2 <= Delta z_1; ... (each z_j P-periodic, no reachability).  Reports survivors by depth."""
import sys
from itertools import product
P = int(sys.argv[1]); h = P // 2; M = (1 << P) - 1
def rot(x, k): k %= P; return ((x >> k) | (x << (P - k))) & M
def delta(x): return x ^ rot(x, 1)      # Delta x(t) = x(t+1) ^ x(t)
def minper(x):
    p = P
    while p > 1:
        q = p >> 1
        if (x & ((1 << q) - 1)) != ((x >> q) & ((1 << q) - 1)): break
        p = q
    return p
def preds(y, x):
    """all z with Delta x = y | z and z <= Delta y"""
    dx = delta(x); dy = delta(y)
    if (y & ~dx) & M: return []
    forced = dx & ~y & M          # z must be 1 where dx=1,y=0
    free = dx & y                 # z free where dx=1,y=1
    if forced & ~dy & M: return []
    free &= dy
    out = []
    bits = [i for i in range(P) if (free >> i) & 1]
    for sub in product((0, 1), repeat=len(bits)):
        z = forced
        for b, s in zip(bits, sub):
            if s: z |= 1 << b
        out.append(z)
    return out
viol = []
for x in range(1 << P):
    if minper(x) != P: continue
    dx = delta(x)
    # enumerate y <= dx
    ybits = [i for i in range(P) if (dx >> i) & 1]
    for sub in product((0, 1), repeat=len(ybits)):
        y = 0
        for b, s in zip(ybits, sub):
            if s: y |= 1 << b
        if minper(y) not in (h, P): continue
        Z = ~x & ~y & M
        if Z == rot(Z, h):
            viol.append((y, x))
print(f"P={P}: C'-violating pairs with y<=Delta x: {len(viol)}")
level = [(y, x) for (y, x) in viol]
depth = 0
while level and depth < 12:
    nxt = []
    for (y, x) in level:
        for z in preds(y, x):
            nxt.append((z, y))
    # survivors at this depth are those with at least one predecessor; dedupe next level
    surv = {(y, x) for (y, x) in level if preds(y, x)}
    depth += 1
    print(f"  depth {depth}: {len(surv)} of {len(level)} have a backward extension; next-level pairs {len(set(nxt))}")
    level = list(set(nxt))
