# Primitive lag two has bounded front resets and a linear renewal budget

Date: 2026-09-26.

The unbounded-reset family compares rows four updates apart, although its
center drive has primitive period two. The distinction is substantive.
Combining the retained alternating-right-trace filter with the exact
disagreement-front return law bounds every interior reset by eight for
comparison at lag two. The cumulative renewal term nevertheless grows
linearly. This closes a restricted reset bound, not PT2, LE, or P1.

## 1. Existing hypotheses and the finite certificate to check

Let a Rule 30 diagram have `C_(T+t)=t mod 2` for all `t>=0`, and put

```text
rho_k = x_1(T+2k),
delta(t,i) = x_i(t) XOR x_i(t+2),
g_t = (1-C_t)*delta(t,1).
```

The [five-zero theorem](../../../docs/rule30/RESULTS-other/RESULTS-ladder-rung3-io-and-aperiodicity-audit.md)
already excludes `00000` in rho, independently of the right tail.
Also rho avoids `11`: if the first right bit is one at a zero phase,
the update with boundary zero leaves it one; the following update with
boundary one makes it zero, regardless of the other right inputs.
These are necessary local conditions, not a characterization of all
realizable right traces.

The [front-return theorem](../p1-period2-invariant/RESULTS-PAIRED-FRONT-RETURN.md)
gives, for two equal-center trajectories, `delta(t,-1)=g_t`. If the
nearest negative discrepancy has distance `l_t>1`, its next distance
is exactly `l_t-1`. The theorem's renewal identities retain the full
new distance after an event. They are used without alteration below.

The new finite check is limited to the five-state run automaton for
words avoiding `11` and `00000`: all eight transitions, a weighted
potential, and the longest path between flips. The existing Rule 30
five-zero cone, torus examples, reset-family trajectories, and seed
censuses are not regenerated. A corrupted potential must be rejected.
This certificate verifies the new combinatorial composition; its Rule 30
premises are the cited retained theorems.

## 2. Uniform primitive-lag reset bound

**Theorem.** Under the prescribed alternating center, successive nonzero
events of `g` are separated by exactly one of `2,4,6,8` ordinary updates.
For the same-orbit pair `x(t),x(t+2)`, at each such event e the nearest
left-disagreement reset satisfies

```text
l_(e+1) in {2,4,6,8}.                                      (1)
```

For a hypothetical nonzero finite-row orbit with that infinite center
tail, both nearest discrepancy distances exist. After the first event,

```text
1 <= r_t <= l_t <= 8,           0 <= l_t-r_t <= 7.           (2)
```

**Proof.** Directly from the definitions,

```text
g_(T+2k) = rho_k XOR rho_(k+1),       g_(T+2k+1)=0.           (3)
```

Every one-run of rho has length one, and every zero-run has length
between one and four. There are infinitely many runs, since either
eventual constant would violate a forbidden word. Consecutive flips
are separated by the length of the intervening run. Formula (3)
therefore gives the four possible ordinary-time gaps.

Let f be the event following e. From time e+1 through f-1 there is
no discrepancy in column -1; at f there is one. Left permutivity
forces a nearer negative discrepancy to count down by one until that
arrival. Thus its distance at e+1 is exactly f-e, proving (1).
The same countdown bounds l between events. For a nonzero finite row
the left support edges of its lag-two pair differ by two forever, so
the negative discrepancy set is nonempty. Infinite center agreement
also forces the positive discrepancy set to be nonempty and `r<=l`,
by the retained exact first-separation theorem. This proves (2).

The bound eight is sharp on full diagrams: the existing period-ten,
width-155 torus has `rho=(10000)^infinity`, giving event gaps eight
and two. Truncating its initial row outside a sufficiently wide finite
observation cone preserves an individual reset of eight and the
required finite alternating prefix. This supplies sharp finite-prefix
controls, not an infinite alternating finite-row counterexample.

## 3. A linear mismatch lower bound with an exact potential

**Theorem.** Write

```text
E_N = sum_(0<=k<N) (rho_k XOR rho_(k+1)).
```

Then for every N>=1,

```text
5*E_N >= 2*N-6.                                            (4)
```

Consequently the gated lag-two mismatch count has lower asymptotic
density at least `1/5` per ordinary time step. This strengthens the
general logarithmic lower bound only in this specific alternating,
lag-two setting. It does not extend to lag four or arbitrary periods.

**Proof.** State zero means the current symbol is one; states j=1,...,4
mean the current zero-run has length j. An initial zero-run is counted
from the start of the observed word. All transitions are

```text
0 -> 1;
j -> 0  for j=1,...,4;
j -> j+1 for j=1,2,3.
```

Let f(a,b) indicate a symbol flip, and assign the potential

```text
h(0),h(1),h(2),h(3),h(4) = 0,3,1,-1,-3.
```

Every one of the eight edges satisfies

```text
5*f(a,b)-2 >= h(b)-h(a).                                  (5)
```

Summation telescopes; the potential range is six, giving (4).
The cycle `0,1,2,3,4,0` has five transitions and exactly two flips,
so the coefficient `2/5` per sample transition is optimal for this
language. The retained torus realizes this cycle as an actual diagram.

## 4. Bounded resets do not make a finite resource

**Corollary.** For any interval `[u,v)` after the first event in the
hypothetical finite-row alternating tail, let

```text
d_t = r_(t+1)-r_t+1.
```

The retained renewal law and (2) give

```text
sum_(u<=t<v) g_t*l_(t+1) = (v-u)+l_v-l_u = (v-u) +/- 7,
sum_(u<=t<v) d_t         = (v-u)+r_v-r_u = (v-u) +/- 7.      (6)
```

The notation `+/- 7` denotes an absolute error at most seven. Thus the
total refill and total delay are both forced to grow at unit rate;
their difference is only the bounded distance advantage. Replacing
unbounded individual resets by (1) does not give a bounded cumulative
budget or a decreasing rank.

The finite automaton in section 3 is an over-approximation with explicit
cycles. Its state omits the remaining spatial row and is not proved to
determine the next actual zero-run length. A finite alphabet of gaps is
therefore not a finite autonomous description of the actual orbit.

The lag-four family remains valid: its gated mismatch occurs just once
before truncation becomes visible, so it is outside the primitive-lag
theorem's hypotheses. Conversely (1) does not repair that family by
changing its lag while keeping its reset calculation. The new bound
shows exactly which part of the earlier negative result is avoidable;
(6) identifies the cumulative obstruction that remains.

## 5. Lag multiplication can cancel a persistent event stream

**Identity.** Suppose C has period p after the onset, and for each
positive multiple q of p define

```text
g^[q]_t = (1-C_t)*(R_t XOR R_(t+q)) = Z_t XOR Z_(t+q).
```

For every positive integer m, cancellation of the intermediate mask
bits gives

```text
g^[mp]_t = XOR_(0<=j<m) g^[p]_(t+j*p).                       (7)
```

In particular `g^[2p]_t=g^[p]_t XOR g^[p]_(t+p)`. Event-count lower
bounds at the primitive lag do not transfer to its multiples: the XOR
can cancel every event in a tail.

The retained shield trace `R=0001(0011)^infinity`, with C alternating,
gives an exact illustration without another simulation:

```text
g^[2]_t = 1 exactly at even t>=4;
g^[4]_t = 1 exactly at t=2.                                 (8)
```

Indeed its zero-phase samples are `rho=000(10)^infinity`.
Their consecutive differences are `001111...`, while their lag-two
differences are `010000...`. This is why the same infinite completion
has persistent primitive-lag events and a single lag-four event. The
finite truncations inherit these statements only before their cutoffs
can influence the observations. Their arbitrarily large lag-four
reset is consistent with the bound in section 2.

The full missing scheduling issue can also be stated exactly. For a
fixed eventually p-periodic C,

```text
g^[p] is eventually periodic iff Z is eventually periodic.  (9)
```

The reverse direction is immediate. For the forward direction let q
be an eventual period of `g^[p]`, and set L=lcm(p,q). By (7), `g^[L]`
is eventually L-periodic. Applying (7) again with two L-shifts gives
`g^[2L]=0`, hence Z has eventual period 2L. Thus measuring many events,
or proving bounded gaps, does not settle the residual periodicity
question. The example in (8) has a periodic dense event tail. Finite
origin must supply additional information beyond that event frequency.

## 6. Other archive results that change the priorities

The [periodic-source inverse-orbit theorem](../p1-period2-invariant/RESULTS-PERIODIC-SOURCE-INVERSE-ORBIT.md)
already covers every source length for each of the ten hard-core
periodic templates of primitive period at most four, after applying
the actual-right filter. Its sole unfiltered long continuation contains
`22222`; the five-zero theorem excludes it. This is a uniform restricted
family theorem, not another finite-length census. The missing bridge is
coverage of arbitrary actual source words by those families. No such
coverage follows from their successful exclusion.

The [cross-method audit](../p1-period2-invariant/RESULTS-CROSS-METHOD-INVARIANT-AUDIT.md)
also retracts an independence claim: the survivor-population, flip-pairing,
and block-halving programs encode the same survivor sets. Agreement of
their rates is a consistency check, not three independent confirmations.
The audit's null-model discussion does not establish a uniform tail bound
or absence of exploitable structure. A finite measured degree likewise
cannot certify unbounded degree. These limitations matter when choosing
which apparent cross-experiment patterns deserve a new proof attempt.

The useful distinction is now explicit: local compatibility can supply
an exact event-gap bound and can eliminate a specific false continuation;
it has not supplied the global finite-origin restriction needed to exclude
all surviving trajectories. The new deductions here are (1)--(9). PT2, LE,
R1, BWH+/PSI and P1--P3 remain open.
