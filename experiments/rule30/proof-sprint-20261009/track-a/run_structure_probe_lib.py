def sierp(d, P):
    E_ = P.bit_length() - 1
    c = [(d >> t) & 1 for t in range(P)]
    for b in range(E_):
        for m in range(P):
            if not (m >> b) & 1: c[m] ^= c[m | (1 << b)]
    return [m for m in range(P) if c[m]]
def ordp(d, P):
    s = sierp(d, P); return s[0] if s else P
def ord_div(d, P):
    """(1+x)-adic order by repeated division: d divisible by (1+x) iff even weight; quotient = prefix sums."""
    M = (1 << P) - 1; d &= M; m = 0
    while d and (d.bit_count() & 1) == 0 and m < P:
        # q with (1+x) q = d, i.e. q(t) + q(t-1) = d(t): q(t) = sum_{s<=t} d(s)
        q = 0; acc = 0
        for t in range(P):
            acc ^= (d >> t) & 1; q |= acc << t
        d = q; m += 1
    return m if d else P
