# Finite-factor terminal-period candidate

Registered before building the avoidance graph, 2026-09-09.

Let F contain the seven frozen minimal forbidden rho words through length
10 and all 24 saved cone-certified forbidden prefixes in the rung-4 data.
Every right-realizable rho avoids F, including factors crossing a chosen
period boundary.

Candidate: the primitive periodic F-avoiders are exactly `01`, `001`,
`00001`, and `0000101` up to rotation. If true, the finite prefix-suffix
automaton would give a uniform terminal-period implication.

Kill condition: a recurrent strongly connected component contains branching,
and an explicit closed walk yields a periodic F-avoider with a different
primitive necklace. This kills only this finite-factor candidate, not the
target theorem. Any such word is a witness in a relaxed language until its
infinite right-realizability has been independently proved.

The graph is built directly from F, with no enumeration of necklaces past
h=15. Regress the candidate on all 4,720 necklaces in the existing range.
If the candidate fails, find return words witnessing an infinite pumping
family, and state precisely what this finite obstruction set cannot imply.

Strengthened candidate, registered before its graph construction: add the
15 distinct normalized sparse assumption-core masks from the 24 original
cones as eventual forbidden patterns. Normalization is justified only after
the core's recorded burn-in, not at a fresh alternating onset. A periodic
word must avoid them at every cyclic phase because any phase occurs
arbitrarily late. The candidate and kill condition remain the same, now
for this stronger eventual language. Generate only wildcard completions
which avoid previously established factors, with a cap of 100,000 new
completions per mask. This is a graph calculation, not a period census.
