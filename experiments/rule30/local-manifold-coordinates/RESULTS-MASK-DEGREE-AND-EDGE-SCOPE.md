# Mask-degree growth, edge observables, and the singleton fiber

Date: 2026-09-26. No retained search or census is rerun.

## 1. The quarter-growth conjecture needs a maximum over centers

For a center prefix `c=C0...Ck`, let `S_k(c)` be its complete set of
right-realizable mask prefixes `Z0...Z_(k-1)`. Define `D_k(c)` to be the
least degree of a Boolean polynomial in these k mask coordinates that
represents `A_k(0)` on `S_k(c)`. Assign degree zero to every constant
function, including the zero function. Define

```text
D_k = max_c D_k(c),                 E_k = max_(1<=r<=k) D_r.         (1)
```

The proposed pointwise growth law is the following **conjecture**:

```text
D_k = ceil(k/4) = floor((k-1)/4)+1,     k>=1.                        (QG)
```

It is neither a proved upper bound nor a proved asymptotic lower bound.
The first essential depths `d2=5`, `d3=9`, and `d4=13` are established.
They do not by themselves show that `D_k` is nondecreasing, or provide
lower bounds at every intervening depth. Without such an additional
argument, a first-attainment formula `d_j=4j-3` is not equivalent to
the pointwise law (QG).

The maximum over centers is essential. Even a proof of (QG) would not
show `D_k(C)=Theta(k)` for each fixed prescribed center, or for any one
fixed finite-realizable center. The maximizing centers could vary with
k. On the unrestricted driven-right domain, the prescribed center
`C=1` forever gives the sole mask `Z=0` forever, so every reconstructed
coordinate has degree zero. This is a domain control, not a nonzero
finite-row realization of that center.

The conjecture concerns local polynomial representations in the first
k mask bits. It does not identify their minimal degree with the degree
of a representation allowed to inspect arbitrary future mask coordinates.
The retained degree-nine and degree-thirteen witnesses have separate
constant-one center completions that establish their stronger full-mask
obstructions. No general transfer of that kind is assumed.

## 2. What is exact: the cumulative envelope through thirteen

**Corollary of the retained certificates.** The quantity `E_k` in (1)
satisfies

```text
E_k = ceil(k/4),                     1<=k<=13.                      (2)
```

Proof: the uniform affine bounds through four, quadratic bounds through
eight, and cubic bounds through twelve give the upper bounds on these
three intervals. A nonconstant depth-one function exists: at `C0=C1=0`,
`A1=Z0` and both values of `Z0` are right-realizable. The retained
essential quadratic at five and cubic at nine give the lower bounds
for all later envelope entries within the respective intervals. At
thirteen the packing upper bound is four and the independently replayed
quartic cube attains four. This proves (2).

In particular, the results at depths eight, eleven, and twelve make
their cumulative envelope values tight. Their upper-bound certificates
alone are not three additional pointwise lower-bound witnesses for
`D8`, `D11`, and `D12`.

Sources: [affine and packing bounds](RESULTS-MASK-AFFINITY.md),
[depth-eight removal](RESULTS-MASK-CUBIC.md),
[first essential cubic](RESULTS-MASK-DEGREE-NINE.md),
[depth-eleven removal](RESULTS-MASK-DEGREE-ELEVEN.md),
[complete depth-twelve bound](RESULTS-MASK-CUBIC-SPAN.md), and
[first essential quartic](RESULTS-MASK-DEGREE-THIRTEEN.md).
No new numerical computation is required for (2). Neither (2) nor the
three first-attainment depths proves unbounded degree or linear growth.

## 3. LE concerns tail-presence indicators, not every initial bit

Fix a realizable complete center with `C0=1`. Write

```text
M_C = alpha_C(Fin) intersect beta_C(Fin),
B_k(Z) = A_k(0),
depth(Z) = max({0} union {k>=1 : B_k(Z)=1}).                         (3)
```

The [retained gluing theorem](RESULTS-MASK-FIBERS.md) gives the exact
statement

```text
LE for C  iff  depth is constant on M_C.                            (4)
```

For every m>=1 introduce a tail-presence indicator

```text
H_m(Z) = 1 iff some k>=m has B_k(Z)=1.                              (5)
```

Finite initial left support makes (5) well-defined. Since
`H_m(Z)=1 iff depth(Z)>=m`, it follows immediately that

```text
LE for C  iff  every H_m is constant on M_C.                        (6)
```

By contrast, requiring every `B_k` to be constant fixes the entire
initial left half. The triangular bijection then makes `M_C` a
singleton. That condition implies (4), but the reverse implication
does not follow from edge constancy: configurations at the same depth
can differ at smaller depths. For example, the abstract left rows with
supports `{2}` and `{1,2}` have the same depth and different `B1`.
These two rows are not asserted to belong to a common actual trace
fiber. Establishing that Rule 30 prohibits such variation within every
finite-origin fiber would require an additional theorem; it is not the
definition of LE.

Thus nonconstant `B_k` on an actual fiber gives different left rows,
but does not on its own give different edges. The unrestricted quartic
witness does not change this logical distinction.

If a common finite support bound `B_k=0` for k>N is imposed, the correct
observables have explicit polynomial form

```text
H_m = 1 + product_(k=m..N)(1+B_k),       1<=m<=N.                    (7)
```

LE on that restricted fiber is equivalent to all these functions being
constant. Without a common bound, (5) remains an exact Boolean
observable, but a representation by one finite polynomial is not
assumed. Assigning an algebraic degree to it without specifying a
representation class would conceal the unbounded-support issue.

The restriction to `C0=1` retains the previously proved reduction of
general LE to a common center-one time; it is not a restriction on
the global conjecture's validity.

## 4. The singleton fiber is a valid special case of degree collapse

Let `C*` be the singleton's full center trace, and let
`Z*=alpha_(C*)(0)` be its mask. This admissible mask has depth zero.
Consequently the following equivalences are valid for this one center:

```text
LE for C*  iff  every Z in M_(C*) has depth zero
           iff  every B_k vanishes throughout M_(C*)
           iff  M_(C*) = {Z*}.                                    (8)
```

The last step uses the retained triangular mask/left-row bijection.
The exact trace collision `{0}` versus `{0,1}` gives two different
finite right seeds but the same zero left seed and hence the same
mask `Z*`. It does not supply two elements of `M_(C*)`.

An actual finite row with the complete singleton trace and at least
one initial negative-position cell would therefore refute LE. This
special case preserves the proposed search's legitimate target. It
does not establish the incorrect general replacement of (4) by
constancy of every initial-left bit.

## 5. Unbounded prefix searches have guaranteed false positives

**Corollary of left permutivity.** For every m>=1, compare the finite
seeds `{0}` and `{-m,0}`. Their center traces agree at every time t<m
and differ at time t=m.

Proof: if two rows have rightmost discrepancy at coordinate q, they
agree at every coordinate greater than q. At the next step, all
coordinates greater than q+1 still agree. At coordinate q+1 the
center and right input bits agree between the rows, while their left
input bits at q differ. Left permutivity forces the output bits at
q+1 to differ. Hence the rightmost discrepancy advances exactly one
cell right each time. Initially q=-m, so its first arrival at zero is
exactly time m. This is the retained rightmost-discrepancy identity,
applied to the proposed singleton-prefix test; no new simulation is
used as evidence.

For mask matching `alpha_(C*)(B)=beta_(C*)(P)` at times `0<=t<T`,
the center constraint includes times `0..T` because alpha uses
`C_(t+1)`. Taking `B` with its sole one at depth `T+1` and `P=0`
therefore always passes these T equations, yet its center trace
differs from `C*` at time T+1. An unbounded-support finite-prefix
query is satisfiable at every horizon for this elementary reason.

These seeds converge in the product topology to `{0}` as m grows.
A compactness limit exists, but the property "has a nonempty negative
initial support" is lost in that limit. Thus growing-horizon matches
do not yield the desired finite-row counterexample. More generally,
limits of finite seeds can also have infinite support.

For a fixed common support interval `[-M,N]`, by contrast, the candidate
set is finite. The subsets matching progressively longer prefixes are
nested. If they remain nonempty for every horizon, some fixed seed
matches forever. This is a logical all-horizons statement, not a
certificate supplied by checking a large finite horizon. Without a
support-independent distinguishing-time bound or an all-time invariant,
finite persistence remains a candidate rather than a counterexample.

## 6. Existing coverage and the unresolved obligation

The [retained radius-eight census](../p1-period2-invariant/RESULTS-TRACE-LEFT-EDGE.md)
already enumerated all 131,071 nonzero initial rows supported in
`[-8,8]`. Its maximum common-prefix length between unequal-edge rows
is 24, so their first 25 center bits distinguish their edges. The
proposed singleton search within this support interval is a subset of
that completed test: there is no seed with a negative initial cell in
this interval matching the singleton's first 25 bits. The saved receipt
`../p1-period2-invariant/trace_left_edge.json` was read, not regenerated.

Matching a finite prefix measures a finite-horizon relaxation of `M_C`,
not the restriction of a coordinate function to the actual infinite
fiber. A match outside the retained corpus must be kept with its exact
support and horizon; it cannot be promoted merely by increasing both.

The live distinction is between uniqueness of the support depth and
uniqueness of the full initial left half. A useful LE transfer would
control the indicators (5), or exclude unequal-depth members of the
two-sided finite-origin intersection directly. A degree-growth law
on the larger right-driven image, even if proved, would not supply
that implication. LE, R1, P1, and BWH+/PSI remain open.

## 7. A singleton fiber at time zero does not cover eventual periodicity

Let `e` be the singleton, `y_T=F^T(e)`, and `C^T=Tr_0(y_T)`. If its
center trace is p-periodic from time T onward, then

```text
Tr_0(y_T) = Tr_0(y_(T+p)),
min supp(y_T) = -T,        min supp(y_(T+p)) = -T-p.                 (9)
```

LE applied to the trace `C^T` contradicts (9). This is the retained
all-period reduction in the
[left-edge report](../p1-period2-invariant/RESULTS-TRACE-LEFT-EDGE.md).
The unknown onset T matters. Uniqueness or edge constancy only in the
time-zero singleton fiber `M_(C*)` applies when T=0; it excludes pure
periodicity but does not by itself exclude a periodic tail beginning
later. A finite prefix may prevent `C*` from agreeing with its shift
even when its tail is periodic.

It would suffice to prove edge constancy for every orbit-tail trace
`C^T`, rather than every finite-row trace. A still narrower formulation
requires the implication only for the paired rows `y_T,y_(T+p)` in
(9). Because their edges are already unequal, that last formulation
is exactly P1 again, not an independently solved reduction.

The narrowing identifies information discarded by unrestricted mask
calculations: the second row must equal `F^p` of the first, and the
first must lie on the singleton orbit. Their paired mask discrepancy
is specifically `Z_(T+t)+Z_(T+p+t)`, not an independently chosen pair
of right-realizable masks. A proof may use these orbit and lag
constraints; the degree witnesses do not use them. The period-two
same-orbit defect recurrence and the general marked-pair mismatch
budget are already retained. Restating their domain does not close
their remaining uniform obligation.

## 8. Polynomial degree is not a bound on recurrence complexity

The Boolean function `f_n(z)=z_1*...*z_n` has degree n, but is computed
sequentially by a two-state recurrence

```text
q_0=1,          q_(i+1)=q_i*z_(i+1).
```

Its proof by induction is uniform in n. Thus even a proof of unbounded
mask degree would exclude bounded-degree polynomial representations,
not finite-state sequential representations, short recurrences, or
uniform inductive arguments in general. The depth-thirteen witness
refutes only the cubic representation class stated in its report.

The needed link to P1 is an exclusion on the actual autonomous orbit,
uniform in onset and period, or a stronger finite-origin theorem
that implies it. The retained
[inverse-trace report](../../../docs/rule30/RESULTS-other/RESULTS-inverse-trace.md)
already gives one exact target: reconstruct the left half from a
proposed periodic center and the actual right half of `y_T`, and force
a disagreement with its actual initial left row. Its first mismatch
equals the first temporal mismatch. A useful argument must force
that mismatch without merely recomputing the unknown trace. No such
forcing theorem is established by the degree calculation.
