"""Exact (Z) status of every periodic hard-core demand of primitive period <= PMAX.

For a periodic rho of period p the wall column c has period P = 2p in t, every reconstructed
column is P-periodic in t, and the pair (col_{-m}, col_{-m-1}) is a state in a finite set, so the
columns are eventually periodic in m. Iterating the reconstruction on cyclic arrays and hashing the
pair gives the transient R and cycle Q exactly. (Z) holds for rho iff some column in the cycle has
no 11 (then no-11 columns recur forever and sup_m (m - L(m) - 1) = infinity); otherwise the
no-11 columns are finitely many and sup_m (m - L(m) - 1) is their maximum m.

usage: uv run --no-project --with numpy python refute_edge-meets-wall_periodic.py [PMAX] [CAP]
"""
import sys

PMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 14
CAP = int(sys.argv[2]) if len(sys.argv) > 2 else 400000


def lyndon_hardcore(p):
    for v in range(1 << p):
        w = tuple((v >> j) & 1 for j in range(p))
        rots = [w[i:] + w[:i] for i in range(p)]
        if w != min(rots) or len(set(rots)) != p:
            continue
        ww = w + w
        if any(ww[i] == 1 and ww[i + 1] == 1 for i in range(p)):
            continue
        yield w


def analyse(w):
    p = len(w)
    P = 2 * p
    c = tuple(1 if t % 2 else 1 - w[t // 2] for t in range(P))
    prev, cur = tuple([0] * P), c
    seen = {(prev, cur): 1}
    no11 = []
    m = 1
    while True:
        if not any(cur[t] == 1 and cur[(t + 1) % P] == 1 for t in range(P)):
            no11.append(m)
        nxt = tuple(cur[(t + 1) % P] ^ (cur[t] | prev[t]) for t in range(P))
        prev, cur = cur, nxt
        m += 1
        key = (prev, cur)
        if key in seen:
            R = seen[key]
            Q = m - R
            in_cycle = [x for x in no11 if x >= R]
            return R, Q, no11, len(in_cycle) > 0
        if m > CAP:
            return None, None, no11, None
        seen[key] = m


def main():
    print(f"PMAX={PMAX} CAP={CAP}")
    total = 0
    zfail = []
    unresolved = []
    for p in range(1, PMAX + 1):
        for w in lyndon_hardcore(p):
            total += 1
            R, Q, no11, z = analyse(w)
            word = "".join(map(str, w))
            if R is None:
                unresolved.append((word, len(no11)))
            elif not z:
                zfail.append((word, R, Q, no11))
    print(f"periodic hard-core demands with primitive period <= {PMAX}: {total}")
    print(f"(Z) FAILS exactly (no no-11 column in the m-cycle) for {len(zfail)} of them:")
    for word, R, Q, no11 in zfail:
        print(f"  ({word}): columns cycle in m after transient {R} with cycle length {Q}; no-11 columns = {no11}; sup_m (m - L(m) - 1) = {max(no11) if no11 else 0}")
    print(f"unresolved within CAP: {unresolved if unresolved else 'none'}")
    print("every demand above is eventually periodic, hence excluded by the eventually-periodic lemma, but not by (Z)")


if __name__ == "__main__":
    main()
