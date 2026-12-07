"""Exhaustive check of the Bool identities in Rule30PinIdentity.lean."""
from itertools import product
f = lambda a, b, d: a ^ (b | d)
fail = 0
for c, c2, l, r in product((0, 1), repeat=4):
    if c2 == f(l, c, r):
        fail += c == 1 and l != 1 - c2
        fail += c == 0 and r != c2 ^ l
for c, c2, l in product((0, 1), repeat=3):
    if c == 0 or l == 1 - c2:
        fail += not any(c2 == f(l, c, r) for r in (0, 1))
        fail += c2 != f(l, c, c2 ^ l)  # the witness used in Lean
for a, b, d in product((0, 1), repeat=3):
    fail += a != f(a, b, d) ^ (b | d)
# control: dropping the guard admits a triple with no solution r
print("failures:", fail, "| unguarded triples without solution:",
      sum(not any(c2 == f(l, c, r) for r in (0, 1)) for c, c2, l in product((0, 1), repeat=3)))
