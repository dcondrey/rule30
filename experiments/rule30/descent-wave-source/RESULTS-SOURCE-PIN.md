# A single wave-source trace in the center pin

Date: 2026-09-24. **Exact identities and a conditional logarithmic
lower bound. P1, P2, and P3 remain open.**

Let `c_t=x_0^t`, `l_t=x_(-1)^t`, `r_t=x_1^t`, `s_t=x_2^t`,
and put

    b_t = r_t(1-s_t).

Thus `b` is the run-end source at site **one**, one site right of
the center; it is not the central source `c_t(1-r_t)` studied in
the [quiet-source report](RESULTS-QUIET-SOURCE.md).

For every full Rule 30 diagram,

    l_t = c_(t+1) XOR (c_t OR b_t OR b_(t+1)).            (1)

Consequently, if the singleton center were eventually periodic,
this particular source trace could not also be eventually periodic.
More quantitatively, for every positive multiple `P` of an eventual
center period, its shift disagreements satisfy

    #{T0<=t<N : b_(t+P) != b_t}
       >= floor(log2((N+P+1)/(T0+P+1))),                 (2)

where the center has period `P` from `T0`. This retains the actual
singleton origin. Neither source periodicity nor a sublogarithmic
upper bound is proved, so (2) is a necessary property of a P1
counterexample, not a contradiction.

## 1. The two-time identity

The [two-layer source scan](RESULTS-SOURCE-OBSERVABILITY.md) gives

    r_t = (1-c_t(1-r_t))
              * (c_t OR b_t OR b_(t+1)).                (3)

When `c_t=0`, this is exactly

    r_t = b_t OR b_(t+1).                               (4)

When `c_t=1`, both `c_t OR r_t` and
`c_t OR b_t OR b_(t+1)` are one. Thus in all cases

    c_t OR r_t = c_t OR b_t OR b_(t+1).                  (5)

Substitution into the inverse center gate proves (1). Equations
(4) and (5) also follow directly from the four bits `c,r,s,u` and
the two exact updates `r_next=c XOR(r OR s)` and
`s_next=r XOR(s OR u)`. The new Lean proof checks this identity
directly; the earlier scan experiment was not rerun.

This is a short observation relation involving a wave source. It
does not give an autonomous update of `b` from `c` or from a finite
state. The full right history still determines `b`.

## 2. Periodicity and the exact masked discrepancy

Suppose `c` has period `P` from `T0`. Write

    q_t = b_t OR b_(t+1),
    delta_P f(t) = f_(t+P) XOR f_t.

Equation (1) gives, for `t>=T0`,

    delta_P l(t) = (1-c_t) * delta_P q(t).               (6)

If `b` is also eventually periodic, take a common positive multiple
of its period and that of `c`, with a common onset. Equations (1)
and (6) make `l` periodic with that same period. A nonzero finite-left
Rule 30 diagram cannot have the two adjacent periodic columns `l,c`:
their period propagates left by inversion, while its leftmost one
moves left at every step. This is the existing
[finite-left obstruction](RESULTS-QUIET-SOURCE.md#4-consequence-for-a-nonzero-finite-left-origin).

Thus on such an origin the pair `(c,b)` cannot have an eventually
periodic vector trace. This does not establish nonperiodicity of
either component separately without an assumption on the other.

## 3. A local budget keeps the center-equation error visible

For the more general construction with independently driven left
and right halves, let

    e_t = c_(t+1) XOR l_t XOR (c_t OR r_t).

The right-half updates still prove (5), whether or not the center
equation holds. The corrected pin is therefore

    l_t = c_(t+1) XOR (c_t OR b_t OR b_(t+1)) XOR e_t.    (7)

When the center is `P`-periodic, subtracting its two pins yields

    delta_P l(t)
      = (1-c_t) * delta_P q(t) XOR delta_P e(t).         (8)

As an inequality of ordinary nonnegative integers,

    delta_P l(t)
      <= delta_P b(t) + delta_P b(t+1) + e_t + e_(t+P).  (9)

Indeed, disagreement of two OR outputs requires disagreement of
at least one corresponding input. An XOR of error bits is at most
their sum. Summing (9) over any interval gives the corresponding
four-term event-count budget. No independence assumption is used.

## 4. Disjoint intervals give the logarithmic lower bound

Use the independently driven halves with zero initial rows on their
sides, `c_0=1`, and a center drive that is `P`-periodic from `T0`.
The existing
[finite-origin mismatch proof](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-realization-scope.md#3-a-quantitative-corollary-of-the-driven-lhp-edge-proof)
guarantees a left mismatch at some

    t in [T,2T+P-1],   for every T>=T0.                  (10)

By (8), that mismatch has at least one of these causes:

- a source mismatch at `t` or `t+1`, hence somewhere in
  `J_T=[T,2T+P]`;
- a center-equation error at `t` or `t+P`.

Choose consecutive interval starts by

    T_(k+1)=2T_k+P+1,
    T_k=2^k(T0+P+1)-(P+1).                              (11)

Then `J_(T_k)=[T_k,T_(k+1)-1]` are disjoint. Define

    B_P(N) = #{T0<=t<N : b_(t+P)!=b_t},
    G(U)   = #{T0<=t<U : e_t=1}.

There are exactly

    K = floor(log2((N+P+1)/(T0+P+1)))

complete intervals of (11) ending by `N`, for `N>=T0`.
Each needs a source mismatch or an error cause. Every source
mismatch is counted at most once. Every error is counted at most
once unshifted and once shifted by `P`. Therefore

    B_P(N) + 2 G(N+P) >= K.                             (12)

This is an all-time counting proof. The additive one in (11) accounts
for the source observation at `t+1`. Simply summing (9) over the
older intervals would give a weaker factor-two source budget;
the disjoint enlarged intervals retain leading coefficient one.

For the actual singleton, `G=0`, and (12) is (2). An actual P1 proof
through this route would need, under the same origin and compatibility
hypotheses, `B_P(N)=o(log N)` for some fixed period multiple. No such
upper bound is available here. This sufficient condition is stronger
than the older upper bound for zero-set right-neighbor mismatches:
source changes can be hidden by the OR or by a center-one phase.

The error term cannot be dropped for an independently driven pair
of halves. A concrete control is `c_t=1` at every time, with both
halves initially zero. On the right, `(r,s)` at times zero, one,
and two is respectively `00,10,01`. Under this drive `01` is
invariant for every farther-right input, so `b=01000...` and
`B_1(N)=2` for `N>=2`. On the left `l_1=1`, giving `e_1=1`:
the prescribed next center bit already fails its rule equation.
Dropping `G` would incorrectly bound the fixed number two below
by an unbounded logarithm. These values follow from the local gate;
no driven trajectory scan is used.

## 5. The `0001` branch still has the same residual bit

The [existing driven `0001` invariant](../../../docs/rule30/RESULTS-r1/RESULTS-r1-0001-boundary-certificate.md)
has phase-zero prefixes `0010,0011,0111`, with `e_k=1` exactly for
the third prefix. Here `e_k` denotes that report's residual bit,
not the center-equation error above. Its source at site one is

    (b_(4k),b_(4k+1),b_(4k+2),b_(4k+3))=(0,0,e_k,1).   (13)

To see this without repeating its cone test, write the first four
right bits at phase zero as `(0,e,1,w)`, with `e=1` forcing `w=1`.
The first two right columns over the block are

    r=(0,e,1,1),
    s=(e,1,1-e,0).

The only last entry needing explanation is `s_3=0`. If `e=0`,
`s_2=1` makes this automatic. If `e=1`, the initial prefix is
`0111`; the third and fourth right cells at the next time are both
zero, so the third right cell two times later is one, again forcing
`s_3=0`. Taking `r(1-s)` proves (13).

Thus period-`4q` source mismatches are exactly shift-`q` mismatches
of the same residual sequence, observed one phase later than in
the old right-neighbor reduction. The wave-source coordinate has
not simplified or solved that sequence. No old cone, wake, basin,
or closure test was repeated.

## 6. Verification and scope

[SourcePin.lean](SourcePin.lean) kernel-checks (5), (1), the masked
observation (4), and the local event inequality (9). It also proves
the time-indexed count budget for every natural horizon, the
periodicity implication for the left column, and the two-time
source-disagreement witness. Lean 4.33.1 compiles it without warnings
or admissions. The local identities use no axioms; the time-indexed
theorems use `propext` and `Quot.sound`.

[The receipt](source_pin_lean_verification.json) records the exact
checked source and compiler output. The logarithmic count (12),
the finite-left contradiction, and (13) are written proofs, not
additional Lean claims. No source mismatch upper bound, single-column
aperiodicity proof, density limit, or faster query algorithm follows.
