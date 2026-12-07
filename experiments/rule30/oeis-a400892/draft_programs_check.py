# The Python program of the OEIS draft of A400892, verbatim, run for n = 1..10.
def A400892_list(n):
    def f(m, x, w=0):
        for t in range(2*m - 1): w |= (x & ~t & 1) << t//2; x = (2*x | t&1) ^ (x | x>>1)
        return w
    return [len({f(m, x) for x in range(1 << 2*m - 1)}) for m in range(1, n + 1)]
print(A400892_list(10))
