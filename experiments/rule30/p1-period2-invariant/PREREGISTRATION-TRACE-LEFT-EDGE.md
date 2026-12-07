# Does an infinite one-cell trace determine the left support edge?

Date: 2026-09-24. Registered before the pair census.

## Candidate theorem and relevance

For nonzero finite Rule 30 configurations y,z, consider

```
Tr_0(y)=Tr_0(z)  =>  min supp(y)=min supp(z).          (LE)
```

This is weaker than trace injectivity. The known collision `{0}` versus
`{0,1}` has the same left support edge and does not refute LE.
If LE holds, it solves P1: eventual p-periodicity at time T gives equal
traces of y=F^T(singleton) and z=F^p(y), whereas their left support edges
differ by p. The argument would also exclude eventual periodicity for
every nonzero finite row.

No claim is made that left permutivity proves LE. Rule 90 has equal traces
for reflected singleton seeds at -1 and +1, with different left edges.
Its spatial reflection symmetry certifies that negative control at all
times. Rule 30's unequal trace control must be checked independently.

## Registered experiment

Group all nonzero configurations supported in [-8,8] by the first 128
center bits. Record every group that contains two different left edges,
and retain representatives. Recompute each retained candidate through
4096 samples with an independent arbitrary-precision row update.

The census is a falsifier-discovery step only. A matching finite prefix
does not refute LE. If candidates remain, seek an exact all-time identity
or a checked inductive disagreement pattern; do not call a 4096-bit match
an infinite collision. If no candidates remain, do not increase the
radius: attempt a structural proof using the finite-support trace fiber.

Controls: known Rule 30 collision `{0}` / `{0,1}`; reflected Rule 90
singletons; center bits from a separate scalar truth-table evolution
through a short horizon; direct support-edge expansion at each step.

No same-orbit conclusion may be drawn from finite matches. Failure of LE
does not refute P1 and must be preserved with its exact scope.
