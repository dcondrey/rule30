# Fixed-time saturation of finite zero-wall fibers

Date: 2026-09-27. **Written all-time theorem; independent finite controls.**
For every fixed elapsed time, almost all sufficiently wide finite inputs
have the maximum possible number of zero-wall predecessors with that same
initial width. Consequently no fixed initial time block gives a uniform
fractional saving in the collision energy. The diagonal width-equals-time
estimate needed for rooted orbital growth remains open.

## 1. Claim card and closest retained results

**Exact statement and quantifiers.** For every fixed integer `T>=0`, the
energy `E_(m,T)` defined below satisfies
`E_(m,T)/2^(m+T) -> 1` as `m -> infinity`. The stronger almost-sure
eventual maximal-fiber statement is proved as well. No convergence rate
uniform in T is asserted.

**Domain and retained information.** Inputs are all nonnegative integers
below `2^m`, with a fixed zero boundary at bit index minus one. Equality
means equality of the complete output integer after T steps, including
every bit above the initial width. The proof uses fair infinite streams
only to count finite inputs after a justified truncation.

**Closest results and controls.** The
[diagonal collision-energy implication](RESULTS-ORBIT-GROWTH-CONTROLS.md#2-diagonal-collision-energy-implies-polynomial-comparison-paths)
uses `T=m`; its consecutive inverse-branch control uses width seven and
time two. The
[deep finite-repair theorem](../deep-finite-repair/RESULTS.md#3-inverse-reset-and-finite-disagreement-pullback)
already uses inverse resets, preservation of fair product measure, and
finite-cone truncation for full-line Rule 30. Its conclusion constructs
common-exterior coordinate cubes of finite full-line images. The local
reset mechanism is not claimed as new here.

**What differs.** The present theorem concerns the zero-wall half-line,
all inverse branches of each fixed iterate, and the asymptotic proportion
of finite inputs in maximal fibers. Full-line finite-row injectivity does
not imply zero-wall finite-row injectivity. Whole-catalog searches for
asymptotically maximal fibers, coalescing inverse branches, finite-volume
Haar controls, and fixed-horizon collision energies located no equivalent
statement.

**Uncertainty resolved and consequence.** A width-independent positive
fractional loss over any fixed initial block of updates is false. A
diagonal proof must keep dependence on width and elapsed time, or use
additional properties of distributions produced by earlier updates.

**Smallest decisive tests and controls.** Check the eight-state reset
table, finite-prefix triangular bijections, the exact singleton-fiber
energy defect, and complete-output truncation on the retained four-leaf
inverse tree. Rule 90 preserves fair product measure in the analogous
half-line model but has injective finite-row evolution; it separates the
measure-preservation step from the essential synchronization step.

**Scaling and stopping condition.** The all-T argument is a written proof.
Finite controls do not establish the limit, and no larger width or time
census is needed. The open diagonal estimate is not inferred from this
fixed-T result.

## 2. Statement and finite-fiber bound

For nonnegative integers set

```text
H(x)=(x>>1) XOR (x OR (x<<1)),
f_(m,T)(y)=#{x:0<=x<2^m and H^T(x)=y},
E_(m,T)=sum_y f_(m,T)(y)^2.                              (1)
```

The sum is finite. On one-sided infinite streams, use the same map in
coordinates,

```text
(Hx)_j=x_(j+1) XOR (x_j OR x_(j-1)),  j>=0,
x_(-1)=0 at every time.                                 (2)
```

Write lambda for fair product measure on these streams, and
`X^[m]=sum_(0<=j<m) X_j 2^j` for the finite truncation.

**Fixed-time maximal-fiber theorem.** For every fixed integer `T>=0`,
for lambda-almost every X there is a finite `M(X,T)` such that

```text
f_(m,T)(H^T(X^[m]))=2^T       for every m>=M(X,T).         (3)
```

Consequently

```text
lim_(m->infinity) E_(m,T)/2^(m+T)=1.                     (4)
```

For every width and time, `f_(m,T)(y)<=2^T`. Indeed, for one inverse
step, choosing `x_0` reconstructs all later bits uniquely by

```text
x_(j+1)=y_j XOR (x_j OR x_(j-1)).                         (5)
```

There are exactly two infinite inverse streams of every y; some need
not be finite. Iteration gives exactly `2^T` infinite inverse streams,
and at most that many finite ones. Distinct infinite inverse streams
of `H^T` have different first T input bits, as proved next.

## 3. Triangular inverse branches and their probability laws

**Prefix bijection.** For every `n,T>=0`, the map from the first `n+T`
input bits to the pair consisting of the first T input bits and the
first n bits of `H^T(x)` is a bijection.

To prove this, iteration of (2) gives

```text
(H^T x)_j=x_(j+T) XOR Phi_(j,T)(x_0,...,x_(j+T-1)).       (6)
```

The assertion follows by induction on T: the only occurrence of the
new highest input bit at the next step is through the first summand of
(2), with coefficient one. Given the first T input bits and an output
prefix, (6) reconstructs `x_T,x_(T+1),...` in order. This proves the
bijection and its compatibility as n increases.

It follows that `H_*lambda=lambda`. For every fixed length-T word u,
let `R_(T,u)(Y)` be the unique `H^T` inverse stream with initial word u.
For a lambda-distributed Y, its law is exactly lambda conditioned on
that initial cylinder:

```text
(R_(T,u))_*lambda = 2^T 1_[u] lambda.                    (7)
```

For each n, the remaining n input bits are uniformly distributed by the
prefix bijection, which proves (7) on every cylinder and hence as a
measure identity. In particular every branch law is absolutely continuous
with respect to lambda.

Under lambda the word `1101`, read in increasing bit index, occurs
arbitrarily far out almost surely: the chance of avoiding it in k
disjoint four-bit blocks is `(15/16)^k`. The same almost-sure property
therefore holds for every branch law (7). For fixed T there are only
finitely many branches at depths `0,...,T`, so one common full-measure
set of outputs Y has this property for all those inverse streams.
No independence among different inverse branches or times is used.

## 4. Eventual output agreement forces eventual inverse agreement

**Input-reset lemma.** Suppose `Hx` and `Hz` agree at every index
`j>=K`. If x contains `1101` starting at some index at least K, then
x and z agree at all sufficiently large indices.

Let `d_j=x_j XOR z_j`. At every index where the outputs agree,

```text
d_(j+1)=(x_j OR x_(j-1))
        XOR ((x_j XOR d_j) OR (x_(j-1) XOR d_(j-1))).     (8)
```

For current input letter `a=x_j`, encode the state as
`(b,d,e)=(x_(j-1),d_j,d_(j-1))`. Its update is

```text
(b,d,e) -> (a, (a OR b) XOR ((a XOR d) OR (b XOR e)), d). (9)
```

Starting from all eight states, the successive possible state sets while
reading `1101` are

| Letters read | Possible states |
| --- | --- |
| `1` | `(1,0,0), (1,0,1), (1,1,1)` |
| `11` | `(1,0,0), (1,1,1)` |
| `110` | `(0,0,0), (0,0,1)` |
| `1101` | `(1,0,0)` |

At the end both current disagreement bits vanish. Continued output
agreement and (8) keep them zero forever. This proves the lemma for
outputs that agree only eventually, not merely for identical outputs.

**Coalescence at every fixed inverse depth.** Fix Y in the common
full-measure set constructed in Section 3. At depth zero there is just
Y. Inductively suppose the finitely many streams in `H^-k{Y}` all
agree beyond a common finite index `R_k`. Choose any two streams x,z
in `H^-(k+1){Y}`. Their images lie at depth k and therefore agree
above `R_k`. The stream x contains a reset `1101` beyond that index,
so the input-reset lemma proves eventual agreement of x,z. There are
finitely many pairs; taking the maximum of their finite agreement
cutoffs gives a common cutoff `R_(k+1)`.

Induction proves that all `2^T` streams in `H^-T{Y}` have one common
tail above a finite index R. The probability assertion used only the
explicit branch laws relative to the original Haar-distributed Y.
It did not assume that an arbitrary output law, conditioned on eventual
tail agreement or on prior reset successes, remains Haar.

## 5. Finite-cone truncation and collision energy

Since H preserves lambda, `Y=H^T X` belongs to the preceding full-measure
set for lambda-almost every X. Let `z^u`, over all length-T words u,
be its inverse streams. They include X, and agree at every index `j>=R`.

Choose `m>=max(T,R+2T)`, and truncate all these streams to m bits.
Any pair of truncations can differ initially only at indices below R.
The local rule has radius one on the half-line, so after T steps a
difference can occur only at indices below `R+T`. At such an index j,
the entire dependency cone uses input indices at most `j+T`, which
are strictly below `R+2T<=m`. Its output is therefore unchanged by
truncation, and the two original infinite outputs were identical.
At every index `j>=R+T` the initial dependency cones contain no pairwise
difference, so the truncated outputs agree there as well. Boundary bits
at negative indices are the same fixed zeros in both evolutions.

Thus all `2^T` truncations have exactly the same complete finite output.
They are distinct because their first T bits differ and `m>=T`.
The upper bound in Section 2 now makes the fiber size exactly `2^T`,
which proves (3).

For every m, `X^[m]` is uniform on the `2^m` finite inputs. Therefore

```text
E_lambda[f_(m,T)(H^T(X^[m]))/2^T]
    = (1/2^(m+T)) sum_y f_(m,T)(y)^2.                    (10)
```

The integrand lies in `[0,1]` and is eventually one almost surely by
(3). Bounded convergence proves (4). At `T=0` every fiber has size
one and the assertions hold directly.

## 6. Explicit one-step bound

**One-step exponential saturation.** For every integer `m>=0`,

```text
0 <= 2^(m+1)-E_(m,1)
  <= 2^m (15/16)^floor(m/4).                             (11)
```

Every fiber has size one or two. If their numbers are `a_1,a_2`, then
`2^m=a_1+2a_2` and `E_(m,1)=a_1+4a_2`, so the left-hand difference
equals `a_1`, the number of inputs lying in singleton fibers.

If an m-bit input x contains `1101` within its first m bits, reconstruct
the other infinite inverse of Hx by choosing the opposite first bit.
The reset lemma forces its two disagreement bits to vanish by the end
of that word. All later bits equal those of x, including every bit at
or above m. Hence the other inverse is also an m-bit input, and x is
not in a singleton fiber. Among uniform m-bit inputs, avoidance of the
word in the `floor(m/4)` designated disjoint blocks has probability
`(15/16)^floor(m/4)`. Avoidance everywhere is a subset of this event.
This proves (11), including m zero.

The bound (11) concerns one step. It is not iterated under unproved
independence or under an assumption that later finite-row laws are uniform.

## 7. Controls, reproducibility, and precise scope

The [checker](verify_fixed_time_fiber_saturation.py) independently evaluates
numbered Rule 30 gates, checks the eight-state reset against those gates,
and verifies finite-prefix bijections for `0<=T<=3` and `0<=n<=4`.
It checks the one-step fiber identities and reset protection through width
six. These finite computations validate formulas and indexing; the limit
and all-T quantifiers are supplied by Sections 2--5.

The retained inverse tree

```text
83,100 -> 222 -> 401,
101,102 -> 221 -> 401
```

is used with a common added exterior beyond the proof's cone margin.
Its complete outputs agree before and after safe truncation. Truncating
inside the disagreement region destroys that conclusion in an exact
negative control. No finite-prefix comparison is substituted for complete
output equality.

For Rule 90 the corresponding half-line map is
`H_90(x)=(x>>1) XOR (x<<1)`. It has the same triangular prefix
bijections and preserves fair product measure. Yet it is injective on
finite rows: the highest nonzero bit of a finite difference at index L
produces a nonzero output at index `L+1`. Thus every finite iterate is
injective and its normalized energy is `2^-T`, not one. The difference
recurrence is `d_(j+1)=d_(j-1)`, so no finite input word synchronizes
all inverse states. This shows why preservation of Haar measure alone
does not prove the theorem.

The [receipt](fixed_time_fiber_saturation_verification.json) records the
finite controls and hashes of this report, its closest source dependencies,
and the checker. It is not a finite certificate for an asymptotic assertion.

```sh
uv run --offline --no-project python experiments/rule30/nonstationary-entropy-rigidity/verify_fixed_time_fiber_saturation.py
```

**Consequence and remaining quantifier.** For every fixed `T>=1` and
every `epsilon>0`, the proposed bound
`E_(m,T)<=(1-epsilon)2^(m+T)` fails for all sufficiently large m.
This excludes uniform fractional energy loss over a fixed initial time
block. It does not exclude a saving tied to a growing time, the finite
boundary, or a nonuniform evolved distribution. In particular no estimate
is proved or refuted for
`E_(m,m)<=4^m exp(-c m^alpha)` with fixed positive `c,alpha`.
No convergence rate uniform in T, reset-time bound for all finite rows,
mortality conclusion, or actual-singleton entropy premise follows.
P1, P2, and P3 remain open.
