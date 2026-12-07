# Activation delays turn period defects into paired events

Date: 2026-09-24. **Exact all-period identities and a conditional
finite-origin lower bound. P1, P2, and P3 remain open.**

Suppose the singleton center were eventually periodic and nonconstant.
Each zero run of its period has one right-neighbor activation delay.
Comparing two periods, a changed delay produces one interval of mismatches
in column minus one and exactly two mismatch events in column minus two.
The interval length is the absolute change in delay; the number of events
does not depend on that length.

Combining this with the established advancing-left-edge argument gives

```
#{t<N : x_(-2)(t+P) != x_(-2)(t)} >= 2 log2 N - O(1)  (1)
```

for every fixed positive multiple `P` of the hypothesized center period.
An explicit finite-horizon version appears below. This is a necessary
property of a hypothetical counterexample. No conflicting upper bound is
proved, and the activation coordinates have no asserted autonomous update.

## 1. Exact coordinates on the center's zero runs

Let `c=x_0`, `l=x_(-1)`, `m=x_(-2)`, and `r=x_1`. Let `p>=1` be an
eventual center period, and choose a time `T*` past its onset with `c_(T*)=1`.
Use `T*` as phase zero. Write the maximal zero runs within one period as

```
R_j=[a_j,b_j],       g_j=b_j-a_j+1.
```

Because phase zero is one, every zero run lies wholly within a period block;
its following one may be the phase-zero entry of the next block.

During a zero boundary update the right-neighbor rule is

```
r_(t+1) = r_t OR x_2(t).                             (2)
```

Thus on the `j`th zero run in block `k`, the observed word is uniquely

```
0^(d_(k,j)) 1^(g_j-d_(k,j)),       0<=d_(k,j)<=g_j.   (3)
```

The extreme value `d=g_j` means there is no one in that observed zero run.
It does not specify the neighbor's value at the following center-one phase.
The vector `D_k=(d_(k,1),...,d_(k,s))` takes values in the finite alphabet
`product_j {0,...,g_j}`. It is an observation of the full evolving row;
finiteness of this alphabet does not make its update autonomous.

For `P=q p`, define

```
E_q(K) = #{(k,j): 0<=k<K, d_(k+q,j) != d_(k,j)},
M_q(K) = sum_(0<=k<K,j) |d_(k+q,j)-d_(k,j)|.         (4)
```

Here `E` counts changed zero-run activation times, not the number of changed
vectors and not the number of individual mismatching samples. Equation (3)
immediately gives the exact identity

```
M_q(K) = #{T*<=t<T*+Kp : c_t=0, r_(t+P)!=r_t}.       (5)
```

In particular, with `g_max=max_j g_j`,

```
E_q(K) <= M_q(K) <= g_max E_q(K).                    (6)
```

At a fixed center period, sublogarithmic bounds for `E` and `M` are therefore
equivalent. This change of coordinates is not asserted to make that missing
estimate easier.

## 2. Two left-side events for each changed activation time

Write `delta_P f(t)=f_(t+P) XOR f_t`. The true center equation and its
period shift give

```
delta_P l(t) = (1-c_t) delta_P r(t).                 (7)
```

Consequently, on a zero run beginning at absolute time `A`, two delays
`d,e` give

```
delta_P l(t)=1 exactly when
    A+min(d,e) <= t < A+max(d,e).                    (8)
```

At center-one times it is zero. Distinct nonempty intervals (8), including
those in neighboring period blocks, are separated by a center-one time.

The next identity is **already proved** in the
[mismatch sharpness report](../../../docs/rule30/RESULTS-r1/RESULTS-r1-mismatch-sharpness.md#3-what-the-rule-30-pin-adds-and-what-remains-missing):

```
delta_P m(t) = delta_P l(t) XOR delta_P l(t+1).       (9)
```

It follows from `m_t=l_(t+1) XOR(l_t OR c_t)` and the center-one pin,
which makes `delta_P l=0` whenever `c=1`. No old defect-identity test is
rerun here.

The new count follows from (8)--(9). If `d!=e`, the only two events generated
by this zero run occur at

```
A+min(d,e)-1,       A+max(d,e)-1.                    (10)
```

They are distinct, separated by exactly `|d-e|`, and both lie between the
preceding center-one phase and the final zero phase of this run. Events
belonging to different zero runs do not overlap. If `d=e`, there is no event.
Since both endpoints of the full interval `[T*,T*+Kp]` are center-one times,
there is no boundary correction:

```
#{T*<=t<T*+Kp : l_(t+P)!=l_t} = M_q(K),
#{T*<=t<T*+Kp : m_(t+P)!=m_t} = 2 E_q(K).            (11)
```

Thus the second-left column distinguishes the number of changed activation
times from the total displacement of those times. Under a periodic-center
hypothesis its lag defects arrive in these pairs, whose separations are at
most `g_max`.

[DelayMetric.lean](DelayMetric.lean) checks the Hamming distance between
threshold words for arbitrary lengths and unordered delays, the exact two
event locations, and their count. It also proves the more general fact
that a binary path with zero endpoints and a nonzero interior point has at
least two transitions. These are all-length count theorems, not samples of
Rule 30 trajectories.

## 3. The finite singleton origin forces logarithmically many pairs

The existing
[finite-origin theorem](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-realization-scope.md#3-a-quantitative-corollary-of-the-driven-lhp-edge-proof)
states that, under the hypothesized eventual center period `P`, every
interval

```
[T,2T+P-1],       T beyond the center-period onset,   (12)
```

contains a mismatch of `l`. Its proof retains the singleton origin:
absence of such a mismatch propagates equality leftward to a site that
is zero at time `T` and is the advancing leftmost one at `T+P`.

To count paired events rather than isolated witnesses, choose the interval
endpoints at a center-one phase. Let

```
h = the unique integer in {0,...,p-1} with T*+h=0 (mod p),
A = P+h,
T_0=T*,        T_(n+1)=2T_n+A.
```

Then

```
T_n=2^n(T*+A)-A,       T_n=T* (mod p).               (13)
```

Every endpoint is a center-one time. Each half-open interval
`[T_n,T_(n+1))` contains (12), because `A>=P`. It therefore contains a
nonzero value of `delta_P l`, while that sequence is zero at both interval
endpoints. By (9), there are at least two mismatches of `m` in this interval.
The intervals are disjoint.

For every integer `N>=T*`, exactly

```
B(N)=floor(log2((N+A)/(T*+A)))                       (14)
```

of these intervals end by `N`. Hence the explicit finite-horizon bound is

```
#{T*<=t<N : m_(t+P)!=m_t} >= 2 B(N).                (15)
```

At `N=T*+Kp`, (11) also gives

```
E_q(K) >= floor(log2((T*+Kp+A)/(T*+A))).             (16)
```

These bounds apply at every positive multiple `P=q p`. They do not establish
an optimal constant for Rule 30. The prior Rule 90 control establishes a
logarithmic scale in a different setting; it does not prove sharpness of
the paired-event bound here.

Equation (16) in particular excludes eventual periodicity of the activation
vector `D_k`. At least one of its finitely many component delay sequences
must be aperiodic, since otherwise a common multiple of their eventual
periods would make the vector periodic. This remains conditional on an
eventually periodic singleton center, not a proof that such a center exists.

## 4. Independent halves still require the center equation

For independently driven halves, retain the error bit

```
e_t = c_(t+1) XOR l_t XOR(c_t OR r_t).
```

Put `z_t=(1-c_t) delta_P r(t)` and `epsilon_t=delta_P e(t)`. The correct
versions of the equations are

```
delta_P l(t)=z_t XOR epsilon_t,
delta_P m(t)=z_t XOR z_(t+1)
               XOR epsilon_(t+1) XOR (1-c_t)epsilon_t.       (17)
```

The right-side activation delays still exist by (2), but the second identity
in (11) is not available unless the center equation holds.

There is nevertheless an event version of the existing error budget. Start
the left half with the singleton's negative zeros and `c_0=1`, and define

```
G(U)=#{T*<=t<U : e_t=1}.
```

In each interval of (13), the finite-origin left mismatch requires either
a changed right activation delay or an error at its witness time or that
time plus `P`. At a period-aligned `N=T*+Kp`, every zero run in a completed
interval is included in (4). Each error is counted at most once at its
unshifted time and once at its shifted time. Thus

```
E_q(K) + 2 G(N+P) >= B(N).                          (18)
```

In particular, an independently driven right example with a regular delay
sequence does not contradict (16): it can incur center-equation errors.
On the genuine singleton diagram those errors vanish and (16) follows.

## 5. Relation to the existing pulse and `0001` results

For an isolated-one period `0^(p-1)1`, there is just one zero run of length
`p-1`. The activation alphabet is `{0,...,p-1}`. The
[isolated-pulse theorem](../isolated-pulse-bound/RESULTS.md) limits consecutive
zero samples but does not limit how frequently this delay changes between
period blocks. A bound on one kind of count cannot be substituted for a
bound on the other.

For the existing driven `0001` invariant, its neighbor block is

```
(0,b_k,1,1),       b_k b_(k+1)=0.
```

The corresponding zero-run activation delay is `d_k=2-b_k`. Thus each
shift disagreement of that old residual bit is exactly one changed delay.
If the halves also obeyed the center equation, it would create exactly two
lag defects in column minus two, as in (11). No new observer closure,
periodicity theorem, or residual-bit test is asserted. The old three-state
invariant and the old residual remain unchanged.

## 6. What this does not finish

The exact coordinates describe how a hypothetical periodic center would
transfer its remaining irregularity to neighboring columns. They do not
bound the production rate of new activation-delay changes. In particular:

* No autonomous finite-state map for `D_k` has been derived.
* No compatible finite-origin upper bound `E_q(K)=o(log K)` has been proved.
* No cancellation estimate or limiting density for the actual center follows.

A sublogarithmic upper bound in the **same seed-compatible domain** would
contradict (16) and settle the corresponding periodic-center hypothesis.
For fixed `p`, this is equivalent to the earlier right-mismatch target by
(6); the recoding does not change the outstanding logical obligation.
P1, P2, and P3 therefore remain open.

## 7. Verification

[DelayMetric.lean](DelayMetric.lean) compiles under Lean 4.33.1 without
warnings or admissions, using at most `propext` and `Quot.sound`.
[The receipt](lean_verification.json) records the checked source hash and
compiler output.

[FiniteOrigin.lean](FiniteOrigin.lean) now checks the finite-origin chain
as well. It uses `x t j` for the ordinary cell at coordinate `-j`. Its
hypotheses state the Rule 30 equations at every negative site, `x 0 0=1`
with all negative initial cells zero, and the actual center equation with
some right-neighbor sequence `r`. The right sequence is not assumed to
evolve autonomously; the lower-bound argument does not need that additional
hypothesis. Every actual singleton diagram meets these local hypotheses.

The checked theorems are:

* `advancing_edge`: `x t t=1` and `x t j=0` for `j>t`.
* `mismatch_window`: an eventual center period `P>0` forces a
  column-minus-one mismatch in `[T,2T+P)`.
* `left_derivative` and `paired_window`: the center equation supplies the
  one-phase pin and the prior derivative identity, yielding at least two
  column-minus-two events between suitably spaced center-one endpoints.
* `period_multiple_bound`: if the center has period `p>0` from `T`,
  `c_T=1`, `q>0`, `T+q p<=k p`, and

  ```
  T+(2^n-1) k p <= N,
  ```

  then the number of column-minus-two lag-`q p` mismatches in `[T,N)`
  is at least `2n`.

For (15), take `T=T*`, `P=q p`, and `k p=T*+A`.
Then its horizon condition is exactly `2^n(T*+A)<=N+A`.
Taking the largest eligible `n` gives (14)--(15). This last conversion to
real logarithm notation is ordinary integer arithmetic, not a Lean
real-analysis claim.

[The finite-origin receipt](finite_origin_verification.json) records the
successful compiler output and hashes of both modules. The extended proof
uses at most `propext`, `Classical.choice`, and `Quot.sound`; there are no
admissions or warnings. The unchanged threshold module was built once as
an import dependency. No previous trajectory experiment was rerun.

The extraction of activation delays from the right half-plane, the exact
block-count connection (11), and the independent-halves error budget (18)
remain written proofs. The formal lower-bound theorem does not assume or
prove a conflicting upper bound. P1, P2, and P3 remain open.
