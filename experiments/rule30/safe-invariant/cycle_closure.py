"""Forward closure, under every 4-cell exterior per block, of the window states a seed cycles through.

For a seed R and window L: take the L-cell prefixes of RHP(R, 0111) at late times 4k (after
burn-in), then close them under one block G with each of the 16 exterior words. If the closure
is finite and every member has x_1 = 0, it is a safe invariant containing the seed's states,
so the seed provably has x_1 = 0 at every later zero time. Stops at max_states or at the first
member with x_1 = 1 (the window is then too narrow for this seed).
"""
import sys
def block(u, z, L):
    row = u | (z << L)
    for c in (0, 1, 1, 1):
        row = ((row << 1) | c) ^ (row | (row >> 1)); row &= (1 << (L + 4)) - 1
    return row & ((1 << L) - 1)
def late_prefixes(R, L, burn=2000, T=2400):
    row = R; out = set()
    for t in range(T):
        if t % 4 == 0 and t >= burn: out.add(row & ((1 << L) - 1))
        row = (((row << 1) | (0, 1, 1, 1)[t % 4]) ^ (row | (row >> 1))) & ((1 << (R.bit_length() + t + 3)) - 1)
    return out
def closure(starts, L, max_states=3_000_000):
    seen = set(starts); stack = list(starts)
    while stack:
        u = stack.pop()
        if u & 1: return "UNSAFE", len(seen)
        for z in range(16):
            v = block(u, z, L)
            if v not in seen:
                seen.add(v); stack.append(v)
                if len(seen) > max_states: return "TOO_BIG", len(seen)
    return "SAFE", len(seen)
if __name__ == "__main__":
    R = int(sys.argv[1])
    for L in [int(x) for x in sys.argv[2].split(",")]:
        st = late_prefixes(R, L)
        print(R, "L", L, "cycle states", len(st), "closure", closure(st, L), flush=True)
