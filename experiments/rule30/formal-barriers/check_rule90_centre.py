"""Numerical sanity check for Rule90CentreZero.lean, using its exact definitions.

r90(0, x) = [x == 0]; r90(t+1, x) = r90(t, x-1) XOR r90(t, x+1), x an integer.
"""
from functools import lru_cache

@lru_cache(maxsize=None)
def r90(t, x):
    if t == 0:
        return x == 0
    return r90(t - 1, x - 1) ^ r90(t - 1, x + 1)

T = 64
sym = sum(r90(t, x) != r90(t, -x) for t in range(T) for x in range(-T - 3, T + 4))
centre = [t for t in range(1, T) if r90(t, 0)]
edge = [t for t in range(T) if not r90(t, -t)]
left0 = sum(r90(t, x) for t in range(T) for x in range(-T - 5, -t))
perm = sum(a != ((a ^ d) ^ d) for a in (0, 1) for b in (0, 1) for d in (0, 1))
print("symmetry failures:", sym)
print("t>=1 with centre 1:", centre)
print("t with r90(t,-t) != 1:", edge)
print("ones left of -t:", left0)
print("left-permutivity failures:", perm)
print("control r90(0,0):", r90(0, 0))
