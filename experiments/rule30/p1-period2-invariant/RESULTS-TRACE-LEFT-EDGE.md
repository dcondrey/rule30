# Trace fibers, the left edge, and an exact right-tail quotient

Date: 2026-09-24. **A finite-state inclusion proves observable reversibility
of a right-tail quotient at every word length. The left-edge conjecture
and P1 remain open.**

## 1. A target that would settle all periods

For nonzero finite configurations write `a(y)=min supp(y)`. Consider

```
Tr_0(y)=Tr_0(z)  =>  a(y)=a(z).                         (LE)
```

This is weaker than one-cell trace injectivity, which is false. For example,
`{0}` and `{0,1}` have identical center traces, but both have left edge zero.

**Uniform reduction.** LE implies that no nonzero finite configuration
has an eventually periodic center trace. If the trace is p-periodic
from time T onward, take `y=F^T(x)` and `z=F^p(y)`. Their infinite
center traces agree. Rule 30 preserves nonzeroness and moves the left
support edge left by one per step, so `a(z)=a(y)-p`, contradicting LE.
The singleton case is P1. This implication has no bound on p or T.

LE is not proved. It is a stronger target than the singleton prize problem,
and no claim that it is easier is intended. Rule 90 refutes the analogous
statement: the seeds at -1 and +1 have identical center traces by spatial
reflection, while their left edges differ.

## 2. Two exact families of trace collisions

Words here are read from left to right and end at their rightmost one;
all subsequent cells are zero. An arbitrary common prefix `u` is allowed.
Consider these expansions:

```
E: u01 -> u011,
O: u11 -> u101.
```

Let R be the shorter row's right edge. In E the sole initial disagreement
is R+1. In O the disagreements are R and R+1. A direct local calculation
gives

```
F maps an E pair to an O pair with shorter right edge R+1;
F maps an O pair to an E pair with shorter right edge R+1.
```

For E, the two successor tails are `11` and `101`. For O they are
`01` and `011`. Cells farther left agree: in the potentially affected
O seam, the shared center value 1 masks the differing right neighbor.
The leftmost disagreement therefore never moves left. Induction proves
equality of the full center traces whenever all initially changed
positions are strictly positive.

These are genuine infinite-time identities. They do not follow from a
finite trace match. Both expansions preserve the left support edge,
because a shared one precedes their differing cells. The Rule 90 control
fails already after one step for `{0}` versus `{0,1}`.

## 3. A deterministic normal form

Reverse E or O only when the positions changed by the reverse rewrite
are positive. Each rewrite lowers the right edge by one. Its applicability
is mutually exclusive with the other's: the last three cells must be
`011` for reverse E or `101` for reverse O. Thus repeated reduction
terminates in a unique normal form N(y), under this specified procedure.

N changes no cell at a nonpositive coordinate, preserves the left edge,
and preserves the entire center trace. The two successor identities above
also prove

```
N(F(N(y))) = N(F(y)).                                  (1)
```

Consequently `T=N o F` is a well-defined deterministic evolution on
normal forms, with the same center output as the original finite row.
It still moves the left edge left by one per step.

## 4. An all-word theorem for this quotient

**Theorem (observable reversibility).** For finite nonzero y,z,

```
y_0=z_0 and N(F(y))=N(F(z))  =>  N(y)=N(z).             (Q)
```

The retained center bit is necessary. For `y={-1,0}` and `z={-1,1}`,
the two input normal forms differ but the successor normal forms agree;
the center bits are respectively 1 and 0.

Here is the complete finite-state proof method. Read a pair of arbitrary
finite initial rows from right to left, with the coordinate-zero position
marked. Rule 30 needs two buffered original bits and emits with one-cell
delay. The normalizer needs two buffered bits and an active/finished
flag. Before finishing, its transition emits zero and continues when
the current leading bit is zero, or when a permitted reverse E or O
rewrite removes the current rightmost bit. Otherwise it emits that bit
and finishes. The remaining input is then copied. These transitions
implement the literal terminating normal-form procedure at every length.

On reading coordinate j, the input normalizer emits coordinate j+2;
the successor normalizer emits j+3. A reverse E rewrite requires the
emitted coordinate to be positive, and a reverse O requires it to be
greater than one. Hence there are only four position classes: j>=0,
j=-1, j=-2, and j<=-3. The positive class permits any number of symbols
before the center marker. After the marker the first two negative
coordinates are consumed, followed by arbitrarily many further symbols.

The product machine retains both row streams, these position classes,
the two nonzero-input flags, and a flag saying that the emitted input
normal forms have differed. It rejects an edge as soon as the successor
normal forms differ, and requires equal input bits at the center marker.
At every possible finite ending, four zero pairs flush all delayed cells.
An accepted ending would be precisely a counterexample to Q.

Exhaustive closure from the zero-buffer initial state has **198 states
and 930 labelled transitions, with no accepting finite ending**. These
are full state-space counts, not a word-length cutoff. Every finite
pair of rows is represented by a path, padding with zeros as needed;
conversely every accepted path would describe finite rows. Nonacceptance
therefore proves Q.

The complete graph is saved in `trace_tail_quotient.json`.
`verify_trace_tail_quotient.py` independently rebuilds each transition
using the numerical Rule 30 truth table and an integer local rewrite
table, verifies closure and every finite ending, and rejects a corrupted
edge. The generator also checks 12,282 literal finite streams and 510
E/O transitions. These bounded controls validate the implementation of
the transducers; closure supplies the unbounded word-length quantifier.

**Consequence.** If two rows have the same first k center bits and their
normal forms agree after k evolutions, their initial normal forms agree.
Apply Q backward k times and use (1). Thus finite-time merging cannot
hide a new trace collision beyond the sound tail quotient.

## 5. The finite-support left-edge audit

The preregistered census contains all 131,071 nonzero rows supported in
[-8,8], grouped by their first 128 center bits. It has 63,149 trace groups,
and none contains two different left edges. It contains 65,919 distinct
normal forms. The difference in these counts is not an infinite-fiber
classification.

The exact maximum number of matching initial center bits for two rows
with *different* left edges is:

| Support radius | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Maximum common-prefix length | 2 | 6 | 6 | 14 | 14 | 23 | 23 | 24 |

Thus the first 25 bits distinguish different left edges throughout the
radius-eight corpus. Sorting by the full time word finds the longest
common prefixes at boundaries between adjacent distinct-edge groups;
an independent prefix-grouping pass verifies each reported upper bound.
Each maximizing pair is replayed with the opposite bit-packing orientation.
Twelve scalar truth-table controls also verify the evolution kernel and
left-edge expansion. The whole census has one implementation; its upper
bound is not independently re-enumerated with the scalar kernel.

A useful caution is provided by pairs with the *same* left edge. At radius
eight, the rows encoded by integers 2260 and 3636 (bit i is coordinate
i-8) share their first 128 center bits and have different initial left
halves. Their first mismatch is at time **177**. Twelve retained examples
of this kind all separate by time 193 under independent replay. They
are not counterexamples to infinite trace injectivity of normal forms,
and they illustrate why a long finite match is not a collision certificate.

## 6. The remaining gap

Q is a one-step statement about equal normalized successors. Equality of
infinite output traces does **not** imply that the normalized successors
ever coincide. Two unequal normalized orbits could continue to produce
the same bits forever without merging. Excluding such a pair when its
left edges differ is exactly the missing part of LE.

Likewise, the fact that T moves the left edge strictly left rules out a
cycle of full normalized rows, not a periodic one-cell output. No bound
on a trace-distinguishing time follows from Q or the finite census.
The radius is not being increased. The next structural question is
whether an infinite equal-trace pair of finite normal forms can have
different left edges, retaining the full paired evolution.

## 7. Scope audit: the singleton orbit is already irreducible

Let G be the same tail normalizer without the coordinate guards. It is
defined on finite rows at every spatial position. A reverse E or O step
still preserves the left edge. A row is irreducible exactly when its final
three cells, including implicit zeros if needed, are `001` or `111`:
the two cells immediately left of its rightmost one agree.

There is a closed form. If R is the rightmost one, find the largest
`j <= R-2` such that `y_j=y_(j+1)`. This j exists because of the zero left
tail. Retain the input through position j+1, put a one at j+2, and zero
every position to its right. This is G(y). Indeed, at every reduction the
current rightmost one is removed and the cell to its left is set to one;
the lower cells are unchanged. Reduction continues precisely while the
next pair of lower original bits differs.

For a right-edge triple `ab1`, one Rule 30 step produces `(1-a)(1-b)1`.
Consequently `001 <-> 111`, and the set of G-normal forms is forward
invariant. The E/O successor identities therefore sharpen (1) to

```
G(F(y)) = F(G(y)).                                      (2)
```

There is no further normalization on the right side of (2). In
particular, every row in a singleton orbit is already a G-normal form,
regardless of the singleton's spatial position. It is also an N-normal
form, since N permits fewer reductions.

**This limits the P1 relevance of Q.** On the singleton same-orbit pair
`F^T(delta), F^(T+p)(delta)`, Q reduces to ordinary injectivity of F on
finite configurations. That injectivity needs no center observation:
start from common zeros sufficiently far right and solve leftward by
`y_(i-1)=F(y)_i XOR (y_i OR y_(i+1))`. Thus the new quotient theorem does
not supply an additional obstruction for the actual prize orbit.

The unguarded quotient still gives a sound restriction of LE. If
`a=min supp(y)`, all disagreements between `F^t(y)` and `F^t(G(y))` lie in

```
[a+t, max supp(y)+t].                                  (3)
```

For one inverse E/O step this follows from the explicit two-phase glider;
for the finite reduction chain take the union of these intervals. Its
shorter right edges are at least a and at most the original right edge.
So y and G(y) have identical center traces once `t > -a`. If LE is proved
for pairs of G-normal forms, take this many common time steps for a
general equal-trace pair, use (2), and apply the restricted theorem.
Both left edges have moved by the same amount. This proves that LE on
all finite rows is equivalent to LE on the invariant irreducible subset.
It does not prove either version.

`trace_quotient_scope.py` checks the formula, commutation, and support
preservation on all 4,095 nonzero words of width at most twelve, with
69,615 checks of (3), 511 scalar truth-table controls, and 129 singleton
rows. These are controls of the symbolic identities above. They do not
extend the frozen trace census or establish a distinguishing-time bound.

## 8. Reproduction

```
uv run --no-project python -B experiments/rule30/p1-period2-invariant/trace_tail_quotient.py --output experiments/rule30/p1-period2-invariant/trace_tail_quotient.json
uv run --no-project python -B experiments/rule30/p1-period2-invariant/verify_trace_tail_quotient.py experiments/rule30/p1-period2-invariant/trace_tail_quotient.json
uv run --no-project python -B experiments/rule30/p1-period2-invariant/trace_left_edge.py --verify experiments/rule30/p1-period2-invariant/trace_left_edge.json
uv run --no-project python -B experiments/rule30/p1-period2-invariant/trace_quotient_scope.py --verify experiments/rule30/p1-period2-invariant/trace_quotient_scope.json
```
