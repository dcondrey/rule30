# The quiet `0001` left-completion attempt remains open

Date: 2026-09-24. A bounded symbolic inspection; no period-four
exclusion or prize conclusion.

The [scope](QUIET-0001-LEFT-SCOPE.md) fixes the exact family and the
28-column inspection limit. The family is the existing driven
boundary certificate's invariant branch, not a newly discovered
family. In four-time blocks it has

    x_0 = (0,0,0,1),   x_1 = (0,e_k,1,1),
    e_k e_(k+1) = 0.

Left completion is forced by

    x_(j-1)(t) = x_j(t+1) XOR (x_j(t) OR x_(j+1)(t)).

Writing `e_j=e_(k+j)`, its first seven left blocks are exactly

| Spatial depth | Four-time block |
|---|---|
| 1 | `(0,e_0,0,1)` |
| 2 | `(e_0,e_0,1,1)` |
| 3 | `(0,1+e_0,0,1+e_1)` |
| 4 | `(1,1,e_1,1)` |
| 5 | `(0,1+e_1,1+e_1,0)` |
| 6 | `(e_1,e_1,1,1)` |
| 7 | `(0,0,0,1+e_2)` |

All sums are over `F_2`. The next-variable shift enters when the
last time phase advances to the next block. These identities follow
by substituting into the displayed inverse gate, with
`e_j^2=e_j` and `e_j e_(j+1)=0`.

The equality between depths two and six after shifting `e` is only
an equality of one column. Their adjacent columns differ; it is not
a return of the left-completion state. In particular it cannot be
iterated to force nonzero entries arbitrarily far left.

The registered inspection through depth 28 found no return of an
adjacent pair under a uniform shift of the `e` indices by zero
through seven, and no adjacent pair of blocks independent of `e`.
Dependence is no longer affine by depth 18, whose third phase is
`e_4+e_2 e_4`. These are finite symbolic observations, not an
all-depth obstruction to a return or to some other invariant.

The unresolved obligation is still to exclude a finite-left
completion using the whole choice sequence and its actual right
extension. Neither the forced ones at depth four nor a single
column's apparent return establishes that exclusion. The old
driven-right cone, basin, observer-collision, and wake tests were
not rerun.
