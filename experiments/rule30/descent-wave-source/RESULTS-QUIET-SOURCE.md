# A silent run-end source constrains the center trace

Date: 2026-09-24. An all-time density inequality and a finite-left
consequence. No prize problem is solved.

At any fixed Rule 30 column, if the run-end source is nonzero only
`o(T)` times up to time `T`, then the center's upper one-density is at
most `1/3`. If the source eventually vanishes and the initial row is
nonzero with a finite left tail, the temporal word `000` must occur
infinitely often in that column. These statements retain the exact
local source relation, rather than prescribing an independent wave.

The source is the one in the
[Rule 90 decomposition](RESULTS.md):

    a_t = c_t (1-r_t),
    c_t = x_i^t, r_t = x_(i+1)^t, s_t = x_(i+2)^t.

Here `i` can be the center, or any other fixed site. All counts and
inequalities below use ordinary integers.

## 1. A bounded potential and a temporal count inequality

Let `u_t=x_(i+3)^t`. The two right-neighbor updates are exactly

    r_(t+1) = c_t XOR (r_t OR s_t),
    s_(t+1) = r_t XOR (s_t OR u_t).                       (1)

Treat `u_t` and `c_(t+1)` as free bits. This is a relaxation containing
every actual Rule 30 trajectory. Define the integer potential

    h(c,r,s) = -s(1-r) - 2r - cr(1-s).                   (2)

Its values on `000,001,...,111` are

    0, -1, -2, -2, 0, -1, -3, -2,

so `-3<=h<=0`. For every choice of the five bits `c,r,s,u,c_next`,
the exact local inequality is

    3c - 1 - 5c(1-r)
       <= h(c_next, c XOR (r OR s), r XOR (s OR u))
            - h(c,r,s).                                 (3)

Summing (3) along (1) telescopes. On every interval of `T` consecutive
updates beginning at any time `N`, write

    C(N,T) = sum_(t=N)^(N+T-1) c_t,
    A(N,T) = sum_(t=N)^(N+T-1) a_t.

Then

    3 C(N,T) <= T + 5 A(N,T)
                  + h(c_(N+T),r_(N+T),s_(N+T))
                  - h(c_N,r_N,s_N)
              <= T + 5 A(N,T) + 3.                      (4)

This is an inequality at a fixed column. It is not a spatial additive
conservation law and is not contradicted by the
[interaction-width theorem](../additive-width-growth/RESULTS.md).

The coefficient five is optimal for this eight-state relaxation. Its
legal cycle

    111 -> 100 -> 110 -> 001 -> 111

has three center ones, four steps, and exactly one run-end source, so
`3C-T=5A=5`. A smaller coefficient would fail after repeating the
cycle. No full infinite Rule 30 extension of this controlled cycle is
needed for this relaxed claim. Section 6 identifies this cycle inside
an archived full Rule 30 torus and proves sharpness there as well.

## 2. Consequences for source activity

If `A(0,T)=o(T)`, (4) gives

    limsup_(T->infinity) C(0,T)/T <= 1/3.                 (5)

In particular, eventual source silence has this consequence. On any
interval where the source vanishes throughout, (4) gives the finite
bound `3C(N,T)<=T+3`.

Conversely, if the center one-density were proved to be `1/2`, then

    liminf_(T->infinity) A(0,T)/T >= 1/10.                (6)

Equation (6) is a necessary consequence of P2, not a proof of P2 or
an unconditional source-density estimate for the singleton orbit.

The one-third bound under silence is sharp among full Rule 30
diagrams without the finite-left restriction. In the previously verified
[spatially period-12 three-cycle](../../../docs/rule30/RESULTS-p2/RESULTS-p2-five-science-explorations.md),
the temporal columns at spatial positions one and two are both `010`
repeated. Their run-end source is always zero and their one-density
is `1/3`. This uses that existing control, without replaying its test.

## 3. Silence together with absence of `000` forces period three

When `a_t=0`, the observed three-bit state belongs to the six-state
set below. Keeping (1) and requiring the next source also be zero
gives exactly the displayed transition graph:

| Name | State `(c,r,s)` | Possible next states |
|---|---|---|
| A | `000` | A, B |
| B | `001` | D, F |
| C | `010` | C, D, E, F |
| D | `011` | C, E |
| E | `110` | A, B |
| F | `111` | A |

Now suppose the center also avoids three consecutive zeros. Augment a
state by the trailing number of center zeros, which is zero at E,F
and either one or two at A,B,C,D. The resulting graph has ten states
and seventeen edges. Its only recurrent strongly connected components
are the two simple cycles

    (F,0) -> (A,1) -> (B,2) -> (F,0),
    (E,0) -> (B,1) -> (D,2) -> (E,0).                     (7)

Here the integer is the trailing-zero count, not a spatial coordinate.
Every infinite path eventually stays inside one strongly connected
component: its projection to the finite acyclic component graph can
change components only finitely many times. A component supporting
that tail must contain a cycle. Within each component in (7), every
state has exactly one successor that stays in the component.
Consequently the whole observed triple, and in particular `c,r`, is
eventually three-periodic.

This is an all-time graph argument. It is not an extrapolation from
testing finite center words or from a finite trajectory horizon.

## 4. Consequence for a nonzero finite-left origin

Two adjacent eventually periodic columns with a common period are
impossible for a nonzero finite-left Rule 30 row. The familiar
left-permutive argument is short enough to include here.

If columns `i,i+1` have period `p` from time `N`, the inverse gate

    x_(j-1)^t = x_j^(t+1) XOR (x_j^t OR x_(j+1)^t)

propagates that same period and onset to every column left of `i`.
If the leftmost one at time `N` is at `L`, it is at `L-mp` at time
`N+mp`, because the left edge advances one cell left per update.
Choose `m>=1` so that `L-mp<=i`. That site was zero at time `N` and
is one at time `N+mp`, contradicting its period `p`.

Suppose now that the run-end source eventually vanishes. If `000`
occurred only finitely many times in the center, both silence and
avoidance of `000` would hold from a common time onward. Section 3
would make the first two columns eventually three-periodic, contrary
to the preceding argument. Therefore

    eventual a_t=0  =>  temporal 000 occurs infinitely often            (8)

for every fixed column of every nonzero finite-left Rule 30 origin.
The singleton satisfies this origin condition.

For the quiet-source branch of a hypothetical P1 counterexample, (5)
and (8) imply that its eventual center word has density at most `1/3`
and contains `000`. It also contains no `11`: source silence makes
`c_t=1` imply `r_t=1`, hence `r_(t+1)=0` and `c_(t+1)=0`.
These restrictions do not eliminate that branch. Sources of nonzero
frequency, including aperiodic ones, are also left unrestricted by
this exclusion. No conclusion about eventual center periodicity in
general follows.

### Why the local graph does not close the longer-zero-run case

The six-state graph itself permits an arbitrary hidden sequence even
with periodic center `1000` and a permanently silent source. The two
length-four returns

    E -> A -> B -> D -> E,
    E -> B -> D -> C -> E

have the same center block `1000`, while their right-neighbor blocks
are respectively `1001` and `1011`. Any infinite concatenation of the
two returns is a legal graph path. Its choices are recovered from the
third bit of each right-neighbor block, so a nonperiodic choice
sequence gives a nonperiodic neighbor beneath that periodic center.

Every displayed edge is in the already checked graph. This is a
counterexample to a period-forcing claim about this local relaxation,
not a Rule 30 prize counterexample: the farther-right inputs selected
along the path have not been given a full right extension or a
finite-left origin. Those missing constraints are essential for
extending (8) to center words containing `000`.

## 5. Verification

[QuietSourceBound.lean](QuietSourceBound.lean) kernel-checks (3) for
all local inputs and proves the telescoping bound (4) for every
natural time horizon. It also proves the silent-source count bound.
The shifted-interval form follows by applying the theorem to the
shifted sequences. The local inequality uses no axioms; the induction
and arithmetic use Lean's `propext` and `Quot.sound`, with no admissions.
The [Lean receipt](quiet_source_lean_verification.json) records the
checked source hash and compiler output.

[verify_quiet_source_graph.py](verify_quiet_source_graph.py) separately
builds the exact six- and ten-state graphs and checks the complete
recurrent-component classification (7). It rejects replacing five by
four in the relaxed density inequality and dropping the `000`
restriction in the two-cycle classification. Its
[receipt](quiet_source_graph.json) records the result. The graph-to-
infinite-path argument and the finite-left implication (8) are written
proofs, not claimed as part of the Lean formalization.

No old source-decoder test, period-three core census, seed-prefix
simulation, or conservation-law search was rerun.

## 6. Sharpness in full diagrams and the period-four overlap

The coefficient five in (4) is also sharp for full Rule 30 diagrams,
not just the eight-state relaxation. In the already verified
[space-seven/time-four torus](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-realization-scope.md#2-two-generic-right-half-realizations-already-occur-in-archive-tori),

    0000100
    0001110
    0011001
    1110111

the three spatial columns beginning at index four are successively
`100,110,001,111`. This is precisely the optimal four-cycle from
section 1, with a rotated starting time. Every four steps contribute
three center ones and one run-end source; the potential returns to
its initial value. Thus equality `3C-T=5A` holds over every number
of full periods. Any coefficient below five fails, even with any
fixed additive constant, on this full diagram. The torus evolution
was not tested again.

Truncating the torus outside arbitrarily long finite causal cones
also excludes a smaller coefficient with an additive constant
uniform over all finite initial rows. This does not exclude a
better inequality specific to the singleton orbit.

The hidden bit in the local quiet `1000` loops is already represented,
after phase rotation, by the unresolved `e_k` in the
[driven `0001` certificate](../../../docs/rule30/RESULTS-r1/RESULTS-r1-0001-boundary-certificate.md).
On that certificate's invariant set, `r_(4k..4k+3)=(0,e_k,1,1)` and
the run-end source is identically zero. This identifies the overlap;
it does not assert that every quiet graph path extends to that
invariant set or to a full diagram.

The [three-site observation theorem](RESULTS-SOURCE-BAND.md) supplies
a different all-time consequence: three adjacent source columns
cannot all have periodic tails for a nonzero finite-left origin.
The single-column quiet-source branch in this report remains open.
