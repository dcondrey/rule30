# Two-time observability of the run-end source

Date: 2026-09-24. Scope fixed before running the new identity checker.

The existing Rule 90 split uses `a_i(x)=x_i(1-x_(i+1))`. Its source
closure and edge response have already been checked. The prior two-step
pair-factor classification and P3 rise-reset construction also have
certificates; those checks are not repeated here.

The new claim is the exact decoding identity

```
x_i = (1-a_(i-1)(x)) * (x_(i-1) OR a_i(x) OR a_i(Fx)).
```

For finite rows, the zero left tail initializes this one-bit scan. The
claim would make two consecutive source layers sufficient to reconstruct
the row. It is not a claim of a fixed-radius inverse or an improved
algorithm for the single-seed center.

Verification is limited to the complete 16 assignments of the four input
bits involved in the identity, a finite witness against using just one
source layer, and a symbolic family proving the absence of a fixed-radius
inverse. An intentionally altered decoder must fail. No seed-orbit scan,
support census, period search, or extension of an existing experiment is
authorized by this scope.

The all-width consequences will be proved from the local identity and
finite left boundary, rather than inferred from finite enumeration.

## Derived three-layer closure

The verified two-layer scan leaves a spatial carry. Comparing a singleton
with a long solid interval ending at the same site gives identical nearby
source pairs but different next sources. This supplies a symbolic
all-radius obstruction, without increasing the finite-row census.

There is a derived finite-window decoder of `Fx` from
`A=a(x), B=a(Fx), C=a(F^2 x)`, using source sites `i-3,...,i+1` for output
`(Fx)_i`. Initialize a provisional input carry to zero at `i-3`, scan
through `i+1`, and use the resulting Rule 30 gate if either of the first
two scan maps resets. If neither resets, the three true input bits at
`i-3,i-2,i-1` are constant, so `(Fx)_(i-2)=0`; the source decoder for
`Fx` can instead start at that known zero and advance twice.

This derivation specifies the window before the added check. Verify all
`2^10` assignments on the input cone `i-5,...,i+4`, not a seed trajectory
or an increasing-radius search. Composing the proved decoder with two
Rule 30 updates and a descent indicator yields the next source layer
from source sites `i-5,...,i+4`. No smaller spatial radius is claimed.
