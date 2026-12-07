# Backward tail profiles: bounded-period obstruction

Date: 2026-09-24. Written after the symbolic argument below, before running
its finite controls. This is not a preregistration of the discovery itself.

## Object and implication to check

For a cut lasso `x_j = I(sigma^j e)`, the existing identity is
`P(x_(j+1)) = sigma^2 x_j`, where `P(x)_t = phi(x_t,x_(t+1))`.
On absolute-phase periodic tails define

```
B_P(v)[t] = phi(v[t-2],v[t-1])     (indices modulo P).
```

Then `B_P(p_(j+1)) = p_j`. Both constant tails 2 and 3 map to the
zero fixed profile. Hence the zero profile and the successive profiles
starting at either constant tail must all be distinct. In particular,
an immortal constant-tail orbit must have unbounded tail periods.

This argument is adapted from the finite backward-profile method of
Nersissian, *Diagonal Periods and Newton Supports of Rules 30, 86 and 135*,
Theorem 13, https://arxiv.org/abs/2609.25077v1. The map here is the existing
four-state Peel map, not the paper's binary diagonal map.

## Controls and bounded computation

1. Verify the absolute-phase identity on actual hard-core lasso shifts.
2. Enumerate the COMPLETE finite profile maps for P=1,2,4,8. For each
   constant target c=2,3, exhaust its predecessor tree and retain the exact
   maximum backward depth, a full longest chain, and level counts.
3. Replay each retained chain with a separately written scalar `phi` lookup.
   Reject a modified edge. Check the dyadic period divisibility on every
   enumerated edge and the counted bound.

No larger P is authorized by this experiment. Enumeration costs `4^P`,
not a polynomial in P. The full maximum is a finite theorem for those
four rings, not an extrapolated formula.

## Failure and scope

An identity mismatch rejects the transfer. A repeated profile before the
zero boundary rejects the distinctness argument. No conclusion about the
center column follows from unbounded *tail* periods: the hard-core
decoder reads the beginning of each lasso, which may be transient.
Neither mortality nor PT2 nor any prize problem is an acceptance claim.
