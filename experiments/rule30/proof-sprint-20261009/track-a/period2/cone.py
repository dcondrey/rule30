# Driven cone library. x_0(t)=c(t); seed y occupies positions 1.. at t=0 (bit i-1 of y -> x_i(0)).
def step(R, cnext):
    new = (R << 1) ^ (R | (R >> 1))
    return (new & ~1) | cnext

def run(y, T, drive=(0, 1), L=64):
    p = len(drive)
    R = (y << 1) | drive[0]
    h = []    # x_1 at times with c(t)=0
    pre = []  # first L cells (positions 1..L) at times t = 0 mod p
    for t in range(T):
        c = drive[t % p]
        if c == 0:
            h.append((R >> 1) & 1)
        if t % p == 0:
            pre.append((R >> 1) & ((1 << L) - 1))
        R = step(R, drive[(t + 1) % p])
    return h, pre

def eventual_period(s, pmax, tailmin):
    L = len(s)
    for p in range(1, pmax + 1):
        last = -1
        for n in range(L - p - 1, -1, -1):
            if s[n] != s[n + p]:
                last = n
                break
        if L - (last + 1) - p >= tailmin:
            return p, last + 1
    return None
