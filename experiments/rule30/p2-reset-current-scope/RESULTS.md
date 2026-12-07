# Reset blocks preserve a nonzero coupled current charge

**Status: written proof with an independent finite gate checker.** A periodic
wall with a proved uniform reset can produce linear centered
potential-plus-current drift, even from an initially zero right half-line.
This is an exact obstruction to deriving P2 cancellation from the right-side
reset alone. It is not a counterexample to P2 on the singleton orbit.

## 1. Claim card and retained inputs

- **Statement and domain:** for the prescribed wall `(10^22)^infinity`, every
  right row eventually enters reset blocks with four-cell potential returning
  to zero and centered boundary-plus-current charge `-21/2` per block.
  The right row can initially be all zero; no rule equation is imposed at
  the wall itself.
- **Closest results:** the [quarter-wave cutoff identity](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md)
  retains an unknown boundary column; the [singleton moving-block theorem](../quarter-wave-moving-blocks/RESULTS.md)
  gives linear compensated drift on the second moving block; and the
  [long-zero reset theorem](../long-zero-basin-entry/RESULTS.md) proves the
  all-tail return used here. Small local current corrections already have
  [actual-singleton collision controls](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-collision.md).
- **Different question:** does the newly available reset force signed
  cancellation of the *combined* cutoff current and boundary term?
- **Decisive control:** one certified 23-step reset block. No growing-time
  density measurement is used.
- **Outcome and scope:** it does not. The exact block charge survives every
  right continuation. A P2 argument using resets needs an additional
  singleton/left-origin cancellation estimate.

## 2. Exact cutoff accounting

Use Rule 30 on sites `i>=1`, with prescribed wall `x_0(t)=c_t`. Define the
ordinary integer quantities

\[
P_4(t)=x_1(t)-x_3(t),\qquad
q_i(t)=2x_i(t)(x_{i+1}(t)\lor x_{i+2}(t))
       +x_{i+1}(t)x_{i+2}(t),
\]

\[
K_4(t)=q_0(t)-q_2(t).
\]

The retained cutoff identity is

\[
\boxed{c_t-x_4(t)=P_4(t+1)-P_4(t)+K_4(t).}             \tag{1}
\]

It uses only the updates at sites one and three, so it holds for a driven
half-line without any left completion. It is also verified directly on all
32 assignments to `(c,x_1,x_2,x_3,x_4)`. Thus the centered expression relevant
to a cutoff estimate is

\[
P_4(T)-P_4(S)+\sum_{t=S}^{T-1}
       \bigl(K_4(t)+x_4(t)-\tfrac12\bigr).             \tag{2}
\]

Dropping `x_4` changes the quantity being estimated.

## 3. An all-tail reset block with nonzero signed charge

**Uniform block theorem.** Start with right prefix `10101`, and apply one
boundary-one update followed by at least 22 boundary-zero updates. Let
`J>=22` be the zero-run length, so the block duration is `J+1`.
Every actual infinite right continuation has

\[
P_4(0),\ldots,P_4(J)=(0,-1,-1,1,0,\ldots,0),
\]

\[
\boxed{K_4(t)+x_4(t)=
       \begin{cases}2&t=0,\\-2&t=2,\\1&t=3,\\0&\text{otherwise},\end{cases}}
                                                               \tag{3}
\]

and returns to prefix `10101` at time `J+1`. Consequently

\[
\boxed{P_4(J+1)-P_4(0)+
 \sum_{t=0}^{J}\bigl(K_4(t)+x_4(t)-\tfrac12\bigr)
       =-\frac{J-1}{2}.}                              \tag{4}
\]

**Proof.** The first four updates have the forced five-cell prefixes

```text
time       0       1       2       3       4
prefix   10101   00101   01101   11001   10111
input       1       0       0       0
```

Every predecessor displayed in these four arrows ends in one. Its last
output is therefore independent of the next exterior bit; the other four
outputs already lie inside the known prefix. These are universal prefix
updates, not selected exterior histories.

Under wall zero, prefix `101` is invariant: its three outputs are `1,0,1`
regardless of cell four. Hence `P_4=0` from time four until the end of
the zero run. In that prefix, `q_0=0`, `q_2=x_4`, and therefore
`K_4+x_4=0`, even when the two summands vary. Direct substitution at
times zero through three gives the remaining values in (3).

The [proved reset return](../long-zero-basin-entry/RESULTS.md#3-a-five-cell-return-determines-the-entire-neighbor-trace)
returns `10101` after `1^1 0^J` for every `J>=22` and every continuation.
In particular the endpoint potential is zero. Summing (3) gives uncentered
charge one and proves (4). The numerical threshold is inherited; no
sharpness or improved threshold is claimed. QED.

The first-neighbor word on this block is

\[
(x_1(0),\ldots,x_1(J))=100\,1^{J-2}.                 \tag{5}
\]

It has `J-1` ones. Thus the case `J=22` has neighbor density `21/23`,
while its prescribed wall has density `1/23`. Periodic response is not
balanced response.

## 4. Finite zero origin and the endpoint obstruction

**Finite-origin corollary.** Prescribe `(10^22)^infinity` and start with
the zero right row. At time 23 the right row has ones exactly at
`1,3,...,23`; in packed notation it is `5592405`. In particular it has
prefix `10101`. Every subsequent 23-step block therefore satisfies

\[
P_4(23+23N)-P_4(23)+
\sum_{t=23}^{23+23N-1}
       \bigl(K_4(t)+x_4(t)-\tfrac12\bigr)
       =-\frac{21N}{2} \qquad(N\ge0).                \tag{6}
\]

The entry row follows from one injection into the zero row, followed by
22 zero-wall steps. For completeness, under wall zero a singleton at site
one has support `{1,3,...,2k+1}` after `2k` updates, and that same set
together with site `2k+2` after `2k+1` updates. The local Rule 30 gates
prove these two forms by induction. Taking `k=11` proves the stated entry.
The checker independently computes these 23 steps in scalar and packed
coordinates.

For arbitrary initial infinite right rows, the long-zero entry theorem
instead supplies an eventual `10101` block boundary, uniformly by three
periods. Equation (6), with that boundary as its start, is unchanged.

No additional endpoint functional that is bounded along this trajectory
can absorb (6). If its endpoint difference equaled the left side, that
difference would be `-21N/2` for every `N`, contradicting boundedness.
The same argument excludes a bounded endpoint difference plus an `o(N)`
error on this driven domain. It does not exclude a deliberately linear
correction, which would retain rather than establish the missing balance.

The distinction from the singleton is essential: the prescribed wall and
right row have not been completed to a compatible finite-left Rule 30
history. Indeed, the long-zero center-period exclusion proves that such a
completion cannot exist. Finite right origin alone does not supply that
missing left-origin condition.

## 5. Exact run counts and the remaining P2 gap

The retained reset response formulas also apply to any consecutive run
pairs `1^L 0^J`, with `L>=1` and `J>=22`, after a reset has been entered.
They do not require the successive run lengths to be periodic. The
neighbor has `f(L)` ones in the one-run and `J-d(L)` in the zero-run, where

| `L` | 1 | 2 | 3 | 4 | at least 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `f(L)` | 1 | 1 | 2 | 2 | 3 |
| `d(L)` | 2 | 0 | 4 | 0 | 1 |
| `b(L)=f(L)-d(L)` | -1 | 1 | -2 | 2 | 2 |

Consequently, over any `m` complete reset blocks of total duration `T`,

\[
\sum(c_t+x_1(t))=T+\sum_{j=1}^{m}b(L_j),\qquad
\left|\sum(c_t+x_1(t))-T\right|\le2m.                 \tag{7}
\]

This is a relation between two columns, not density one-half for either.
Even if `m=o(T)`, it gives only that their averages sum to one; equality
of their averages is another unproved hypothesis. The singleton is not
known to follow this eventual run grammar, and no signed bound for its
intervening short-run blocks is provided here.

The actual-singleton moving-block counterexample remains stronger in its
origin scope, while this control addresses the newly proved reset premise.
Neither reset nor bounded potential can replace an independent estimate
of the combined current and boundary charge along the actual singleton.
No P1, P2, or P3 closure follows.

## 6. Verification

```bash
uv run --no-project python experiments/rule30/p2-reset-current-scope/verify.py
```

The checker exhausts (1) on all 32 gates, checks the four universal
five-cell arrows with both exterior values, and checks the persistent
three-cell prefix with both exterior values. A separate finite-prefix
set propagation over both possible exterior values verifies all 23
observations in (3) and (5); this overapproximation is used only to prove
common observations, not to infer realizability of its paths. The
23-step zero-origin entry is independently computed by a literal Rule 30
table and packed integer evolution. Positive and negative controls retain
the cutoff boundary, reject omission of centering and of `x_4`, and
distinguish Rule 90. The all-length return and arbitrary-origin entry are
imported from the existing eight-cone RUP certificate and its written
all-length lift, not inferred from the finite control.

## 7. Oriented checkerboard walls also refill on actual singleton cones

A proposed repair of the reset-to-balance argument was to propagate a
sparse set of checkerboard mismatches without increasing its charge,
then charge a nearly checkerboard left wedge to the finite-origin
boundary. Counting mismatches already fails when one mismatch expands
into a consecutive block. Counting its two endpoints instead retains
more information. The following exact test rules out a fixed positive
additive endpoint charge, even when the charge retains wall orientation
and spatial parity. It does not rule out signed or history-dependent
accounts, nor compensation elsewhere on the actual orbit.

This differs from the retained
[all-width additive theorem](../additive-width-growth/RESULTS.md), which
excludes conservation and linear evolution of finite-width additive
functionals. The tested assertion here is local nonincrease. No larger
graph, correlation, or trajectory census is needed.

Write `s_i=i mod 2` for the fixed checkerboard, `d_i=x_i XOR s_i`, and

    e_i=d_i XOR d_(i+1)=1[x_i=x_(i+1)].

Thus e marks a checkerboard domain wall; retain whether the equal pair
is 00 or 11. Directly from Rule 30,

    e'_i=e_(i-1) XOR ((1-x_(i+1))(e_i XOR e_(i+1))).       (8)

For example, expanding the two neighboring output gates over F_2 gives
`e'_i=x_(i-1)+x_(i+2)+x_i*x_(i+1)+x_(i+1)*x_(i+2)+1`;
substituting `e_j=1+x_j+x_(j+1)` proves (8).

There are two decisive isolated-wall cones:

    010010 -> 1111,       101101 -> 0100.                  (9)

The six input cells determine the four interior output cells. In the
first cone the sole input wall is 00 at i, and the output has three 11
walls at `i-1,i,i+1`. In the second the sole input wall is 11 at i,
and the output has one 00 wall at `i+1`. The outer input edges contain
no walls, so no unobserved incoming wall is being discarded.

Let `a_p>0` weight 00 walls of spatial parity p, and let `b_p>0` weight
11 walls, for p in {0,1}. Local nonincrease on these cones would require

    a_p >= b_p+2 b_(1-p),       b_p >= a_(1-p).            (10)

Summing over p gives `A>=3B` and `B>=A`, where
`A=a_0+a_1>0` and `B=b_0+b_1>0`, an impossibility.
The same obstruction applies to a globally nonincreasing such charge
on all finite checkerboard perturbations. Flip a long odd-length
interval of checkerboard bits. Starting the interval at an odd site
gives two separated 00 walls, one of each parity; starting at an even
site gives two separated 11 walls. Their causal images are disjoint,
so the same two inequalities for A and B follow without boundary flux.

**The local branching occurs on actual singleton ancestry.** All four
orientation/parity cases in (9) occur in finite interior cones of the
singleton, as follows. The listed wall is the middle input edge.

| Time | Six input sites | Input word | Wall site i | Four-cell image |
| ---: | --- | --- | ---: | --- |
| 15 | -4 through 1 | 010010 | -2, even | 1111 |
| 22 | -2 through 3 | 101101 | 0, even | 0100 |
| 23 | 9 through 14 | 010010 | 11, odd | 1111 |
| 23 | 13 through 18 | 101101 | 15, odd | 0100 |

The checker verifies all sixteen gates of (8), both isolated-wall
rules, the two finite-perturbation controls, and these four actual
windows by independent set-based and packed singleton evolution.
Consequently merely restricting the local nonincrease claim to
singleton/J=0 cones does not repair it. This does not imply that the
global charge on the singleton always grows: other regions can lose
walls. A P2 argument still needs a bound on that combined creation,
annihilation and boundary account, rather than a no-refill assertion
at each local cone. No new asymptotic density conclusion follows.

## 8. No bounded-increment finite-width additive repair on this domain

**Claim card and scope.** The natural repair of section 7 adds nearby
wall interactions, a fixed-width nonlinear correction, or a fixed
amortization duration. The question is whether the resulting spatially
periodic additive energy can have a uniformly bounded increment on
every finite perturbation of the checkerboard. The answer follows from
periodic approximation, uniform local block counts, and the retained
all-width conservation obstruction; no search over larger candidate
energies is necessary. The passage between periodic energies and finite
perturbations is standard: compare Taati,
[Conservation Laws in Cellular Automata, Theorems 1 and 2](https://siamak.isoperimetric.info/articles/handbook09.pdf),
after blocking the spatial period and the checkerboard phase. The proof
below states the precise specialization rather than claiming a new
general conservation principle.

Let `a_i=i mod 2`, fix positive integers m,p,k, and let real-valued local
densities `rho_i:{0,1}^m -> R` satisfy `rho_(i+p)=rho_i`. On configurations
x differing from a at finitely many sites, define

    E_a(x)=sum_i [rho_i(x_[i,i+m-1])-rho_i(a_[i,i+m-1])].  (11)

This sum is finite. No sign or positivity condition is imposed on the
densities or on E_a.

**Corollary.** If there is a constant `C<infinity` such that
`E_a(F^k x)-E_a(x)<=C` for every finite perturbation x of a, then
`E_a(x)=0` for every such x. Consequently every nonzero functional of
this class has k-step increments unbounded both above and below.

In particular this excludes a nontrivial universally nonincreasing
charge, including fixed-width quadratic or multisite corrections and
any fixed amortization duration. The two-sided unboundedness follows
by applying the same statement to E_a and to -E_a.

**Proof.** Choose any L divisible by `lcm(p,2)` with `L>m+2k`. For an
arbitrary L-cell cyclic word w, repeat w n times between checkerboard
tails. Let `Delta_ring(w)` be the change under k cyclic Rule 30 steps
in `sum_(0<=i<L) rho_i(w_[i,i+m-1])`, with cyclic windows. Locality and
the matched spatial periods give

    E_a(F^k x_n)-E_a(x_n)=n Delta_ring(w)+O(1).             (12)

Only a bounded number of anchors near the two interfaces differ from
the tiled cyclic calculation. The densities have finitely many values
and phases, so this error is bounded independently of n. The uniform
upper increment bound, divided by n, therefore gives
`Delta_ring(w)<=0` for every cyclic word w.

Under a uniformly random input word on this ring, each input m-block
and each output m-block is uniform. To see the latter, F^k has radius
k and is permutive in its leftmost input, by induction along the unique
leftmost dependency path. The `m+2k` input bits feeding the block are
distinct. Choose their rightmost 2k bits arbitrarily and solve the
prescribed outputs successively from right to left. This gives exactly
`2^(2k)` preimages of each output m-word on those inputs. Thus the
expectation of each density is unchanged, and the average of
`Delta_ring(w)` over all `2^L` words is zero. Every summand is
nonpositive, so every summand is zero. This argument does not require
the full cyclic Rule 30 map to be a bijection.

Now embed an arbitrary finite perturbation x of a in a sufficiently
large compatible ring, placing the seam in a checkerboard region with
the required local margins. Since `F^k(a)=a`, the ring energy change is
exactly `E_a(F^k x)-E_a(x)`. Therefore this difference is zero for every
finite perturbation.

To use the retained conservation theorem with its zero background,
define, for finitely supported z,

    E_0(z)=sum_i [rho_i(z_[i,i+m-1])-rho_i(0^m)].          (13)

Take two finite perturbations of a with the same large zero plateau:
one has z inserted inside the plateau, and the other leaves it zero.
Keep the support of z farther than m+2k from the plateau interfaces.
Subtract their two conservation identities. All interface terms
cancel by locality, and `F^k(0)=0`, giving
`E_0(F^k z)=E_0(z)` for every finite z. The
[all-width additive theorem](../additive-width-growth/RESULTS.md)
allows these spatially varying real coefficients and explicitly
excludes nontrivial conservation by F^k. It forces E_0 to be zero.

Finally cut x and a to the same large interval, padding both by zeros.
Call the resulting finite rows z_x and z_a, and put the cuts farther
than m from the defect set. Terms affected by either cut are identical
and cancel. Hence
`E_a(x)=E_0(z_x)-E_0(z_a)=0`, as claimed. QED.

A local additive score of any fixed finite forward row history also
composes to a finite-width, spatially periodic functional of its
starting row. The same corollary applies if its increment bound is
asserted for every finite checkerboard perturbation. This is not a
claim about unrestricted or nonlocal history-dependent quantities.

The checker audits the uniform output-block count without assuming a
bijective ring map, and checks an explicit seam subtraction for a
period-three two-cell density. Two controls separate the assumptions.
The identity cellular automaton preserves a nontrivial mismatch energy,
so the final Rule-30-specific all-width theorem is essential. Conversely,
the spatially period-two radius-zero map sending every row to a fixes
the same checkerboard and strictly decreases mismatch count on every
nonempty finite perturbation; it is not surjective and does not preserve
uniform local marginals.

The periodic-coefficient hypothesis is essential for the bounded-increment
statement. With arbitrary spatial weights,
`E(x)=sum_i 2^(-|i|)(x_i XOR a_i)` is nontrivial and lies in [0,3] on
every finite checkerboard perturbation. Hence
`|E(F^k x)-E(x)|<=3` for every fixed k. The retained conservation theorem
allows arbitrary weights, but the tiling argument establishing the
present corollary requires periodic coefficients.

This closes the proposed universal finite-width additive repair on all
finite checkerboard perturbations, including any uniformly bounded
refill allowance. It does not exclude an estimate restricted to the
actual singleton's histories, an error budget depending on the size of
the perturbation, a nonadditive or unbounded-width account, or a global
change with a separately controlled boundary term. In particular it
does not establish cancellation of the singleton center discrepancy.
