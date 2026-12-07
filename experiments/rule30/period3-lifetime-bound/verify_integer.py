"""Independent integer check of the coding-origin census.

Uses only the pinned wall map H_c(x) = (x>>1) ^ (x | x<<1) ^ c*(1-(x&1)) with the
011 phase-zero macro (pins low(x_1)=0, low(x_2)=1). For each K, enumerates the
2^K residues r < 8^K accepting K macros (digit-by-digit DFS), and reports
tau(R(v)) = tau_int(r) - K keyed by the branch history v (branch = low bit of
the state at the macro start). Also recomputes the words R(v) and the dual
lifetime directly (word implementation from tp3-image-rank/origin_b2_control.py
conventions) and asserts equality for every v.
Usage: uv run python verify_integer.py KMAX [--rule210]
With --rule210 the same enumeration runs the Rule 210 map
H'_c(x) = (x>>1) ^ (~x & x<<1) ^ c*(1-(x&1)), pin c_t=1 => low(x_t)=c_(t+1)
(positive control: its 011 mortality is a proved theorem); the word check is
Rule 30 specific and is skipped.
"""
import sys
from collections import Counter

FLIP = (0, 1, 1)
SECTION = ((0, 2), (2, 0), (2, 1))
PREFIX = ((2, 0, 0), (2, 0, 2))


RULE = 210 if '--rule210' in sys.argv else 30


def H(x, c):
    if RULE == 210:
        return (x >> 1) ^ (~x & (x << 1)) ^ (c * (1 - (x & 1)))
    return (x >> 1) ^ (x | (x << 1)) ^ (c * (1 - (x & 1)))


# 011 from phase zero: pins at t=1 (c=1, c_next=1) and t=2 (c=1, c_next=0).
PIN1, PIN2 = (0, 1) if RULE == 30 else (1, 0)


def macro(x):
    """Return (branch, next) or None."""
    d = x & 1
    x = H(x, 0)
    if x & 1 != PIN1:
        return None
    x = H(x, 1)
    if x & 1 != PIN2:
        return None
    return d, H(x, 1)


def run(x, cap=10_000):
    hist = []
    while len(hist) < cap:
        m = macro(x)
        if m is None:
            return hist
        hist.append(m[0])
        x = m[1]
    raise RuntimeError('cap')


def accepts(x, k):
    for _ in range(k):
        m = macro(x)
        if m is None:
            return False
        x = m[1]
    return True


def action(word, value):
    sec = []
    for letter in word:
        out = 0
        for b in range(3):
            old = (value >> b) & 1
            out |= (old ^ FLIP[letter]) << b
            letter = SECTION[letter][old]
        value = out
        sec.append(letter)
    return value, tuple(sec)


def word_tau(w):
    t = 0
    while True:
        nxt = None
        for d in (0, 1):
            o, s = action(w, 7 * d)
            if o == 0:
                nxt = PREFIX[d] + s
        if nxt is None:
            return t
        w = nxt
        t += 1


def R(v):
    w = ()
    for d in v:
        w = PREFIX[d] + action(w, 7 * d)[1]
    return w


def main():
    kmax = int(sys.argv[1])
    level = [0]
    for K in range(kmax + 1):
        table = {}
        for r in level:
            h = run(r)
            assert len(h) >= K
            v = tuple(h[:K])
            assert v not in table
            table[v] = len(h) - K
        assert len(table) == 2 ** K, (K, len(table))
        if RULE == 30:
            for v, t in table.items():
                assert word_tau(R(v)) == t, (K, v)
        hist = Counter(table.values())
        m = max(table.values())
        arg = min(''.join(map(str, v)) for v, t in table.items() if t == m)
        print(f'K={K} max_tau={m} hist={dict(sorted(hist.items()))} argmax_min={arg}')
        if K == kmax:
            break
        level = [r + q * 8 ** K for r in level for q in range(8)
                 if accepts(r + q * 8 ** K, K + 1)]
    if RULE == 30:
        assert word_tau(R((1,) * 7)) == 3


if __name__ == '__main__':
    main()
