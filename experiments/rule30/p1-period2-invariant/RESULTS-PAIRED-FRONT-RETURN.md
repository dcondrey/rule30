# Exact disagreement-front returns and an unbounded reset family

Date: 2026-09-24. **Uniform front identities and a uniform family refuting
bounded local resets. LE, PT2, and all three prize problems remain open.**

The marked-pair mismatch budget previously gave at least one event per
doubling interval. This report resolves the first event exactly and checks
whether the resulting distance advantage can be a rank. It cannot decrease
monotonically on the finite-prefix domain: a same-orbit family with a fixed
nonconstant drive produces arbitrarily large upward resets.

## 1. The nearest left disagreement fixes its first arrival

Assume two nonzero finite rows have equal infinite center traces c and
unequal left support edges. For times after their lesser left edge has
passed the origin, define

```
delta(t,i) = F^t(y)_i XOR F^t(z)_i,
l_t = min{j>=1 : delta(t,-j)=1},
r_t = min{j>=1 : delta(t, j)=1},
g_t = (1-c_t) * delta(t,1).
```

The left set is nonempty because the unequal left edges remain unequal
and move left by one each step. The right set is nonempty under the
infinite-trace hypothesis: otherwise the driven right halves would remain
equal forever, and the nearest left disagreement would force a center
mismatch in finite time.

When l_t>1, left permutivity gives

```
l_(t+1) = l_t-1.                                      (1)
```

At position `-l_t+1` the left input differs and the other two inputs agree;
all nearer negative outputs agree. Thus the first subsequent disagreement
in column -1 occurs exactly at

```
tau = t+l_t-1.                                        (2)
```

The center equation gives `delta(t,-1)=g_t`. Hence this is also the next
gated right mismatch time, and `l_tau=r_tau=1`, `c_tau=0`.

There is a useful finite version which does not assume infinite agreement.
If the centers currently agree and l_t<r_t (with r_t infinite if the right
halves agree), their first later center mismatch occurs **exactly l_t steps
later**. Before then both dependency cones contain only common inputs; at
that time the sole first difference is the extreme left input, in which the
iterated rule is permutive. Consequently any infinite equal-trace pair must
satisfy

```
l_t >= r_t.                                          (3)
```

These statements retain the observation point. They do not follow from a
translation-invariant shape rank.

## 2. An exact delay budget, including its renewal term

Put `d_t=r_(t+1)-r_t+1`. Propagation speed gives d_t>=0. For r_t>1,
d_t=0 exactly when the common cell at r_t-1 is zero: then the leading right
disagreement propagates left. A one there masks that propagation and costs
at least one unit of delay. When r_t=1, remaining at the boundary also
costs a unit; it is not a free waiting step.

Summing to the next event tau in (2) yields the exact identity

```
sum_(t <= s < tau) d_s = l_t-r_t.                     (4)
```

The apparent rank A_t=l_t-r_t therefore decreases between events. At an
event it has a new contribution. Define

```
e_t = l_(t+1)-l_t+1.
```

Equation (1) gives e_t=0 off an event; at an event l_t=1, so
`e_t=l_(t+1)`. Thus

```
e_t = g_t*l_(t+1),
A_(t+1) = A_t + g_t*l_(t+1) - d_t,                   (5)
sum_(u <= t < v) g_t*l_(t+1) = (v-u)+l_v-l_u.        (6)
```

The renewal term is the full distance to the next surviving left
disagreement. Removing it would manufacture a decreasing rank. Formula
(6) is an exact identity, not a bound charging the events to finitely many
initial tokens. The family below shows why that distinction matters.

## 3. One existing shield, now with a complete spatial certificate

Use the periodically driven right seed `0x010c`, whose ones are at cells
3,4,9, with boundary `c_t=t mod 2`. Its settling certificate was already
reported in `RESULTS-RIGHT-SEED-MARGIN.md` section 7 and
`forward-boundary/strengthen/strengthen_4.json`. Settling of this seed is
not a new result here.

For the present use the complete reachable graph was regenerated at the
frozen width 24, starting at time 8, with phase modulo 4. It has **1,848
states and 3,696 transitions** under the two possible exterior input bits.
Every reachable state has column 1 equal to `floor(phase/2)`. Closure,
together with the initial eight updates, proves the exact full right trace

```
r = 0001 (0011)^infinity.                            (7)
```

The left neighbor forced by the prescribed center is
`l_t=c_(t+1) XOR (c_t OR r_t)`. Reconstruct successive whole left columns
by `u_t=v_(t+1) XOR (v_t OR w_t)`. All columns admit a temporal preperiod
of four and period four, so each is represented by eight bits. Time
advance shifts those bits with the last future bit supplied by bit 4.

Starting with the center/left-neighbor pair `(170,191)`, the deterministic
spatial pair orbit has **11 transient states and a cycle of length 7**.
These are pairs of complete temporal columns, not just their time-zero
projections. Its time-zero projection gives the exact infinite initial
left half, read away from the center:

```
xhat = 10101000101 (1110011)^infinity.                (8)
```

The 18 whole-column states and the closing edge are stored and checked in
the certificate. The displayed scalar word's possible smaller transient
is immaterial; the whole-column transient is eleven. Each represented
column also has equal bits at times 3 and 7. Together with its periodic
tail, this proves that every left column has period four from time 3.

Let X be the configuration with this infinite left half, center zero,
and the finite right seed 0x010c. The reconstructed diagram satisfies
Rule 30 at every cell, hence X has center trace `(01)^infinity`.
It has infinitely many left ones and is outside the finite-row target.
For the comparison `X,F^4(X)`, equation (7) proves

```
(1-c_t)*(r_t XOR r_(t+4)) = 1 exactly at t=2.         (9)
```

Every negative cell of `F^3(X)` agrees with `F^7(X)`, by the complete
column certificate. This infinite-background cancellation is the source
of the long resets after finite truncation.

## 4. A same-orbit family with arbitrarily large reset

For every k>=0 put M=25+7k. Let y_M agree with X at all positions i>=-M,
and be zero for i<-M. Both the last retained bit xhat_M and the next
omitted bit xhat_(M+1) are one, by (8). Consequently:

* y_M is a finite row with left edge -M and right edge 9.
* Its center follows `(01)^infinity` through time M and first differs
  at time M+1. Indeed, the first initial difference from X is at
  position -(M+1); left permutivity determines the first arrival exactly.
* The pair `y_M,F^4(y_M)` therefore agrees at the center through time
  M-4 and first separates at time M-3.

Both initial rows are unguarded tail normal forms: y_M ends in `001`,
and that normal-form set is forward invariant, as proved in
`RESULTS-TRACE-LEFT-EDGE.md` section 7. Normalization does not remove this
family.

At comparison time 2 the two nearest disagreement distances are
`l_2=r_2=1`. The center is zero, and this is a cancellation event. At the
following time the exact distances are

```
l_3 = M-6,
r_3 = 5,
A_2 = 0,       A_3 = M-11.                          (10)
```

Here is an all-M proof of the long distance, without extrapolating a
table. Before the first center separation, both copies use the same
alternating drive, so their right halves equal the corresponding driven
right histories. By (9), their gated right mismatch occurs only at time 2.
Thus after time 2 the first disagreement in column -1 is exactly one
step before the first center separation, at time M-4. Applying (1) from
time 3 to that first arrival gives `l_3=(M-4)-3+1=M-6`.
The value r_3=5 is independent of M: the two right rows at times 3 and 7
have encodings 3871 and 64239, whose first differing positive cell is 5.
Their right evolution through those times is unaffected by the left cutoff.

The same calculation gives the exact center-prefix length M-3 for this
pair at every k. It is a family of finite matches followed by a known
mismatch, not a family of infinite trace collisions.

For any fixed spatial radius and any fixed finite lookahead, choose M
sufficiently large. The local paired state at the event, the drive phase,
comparison lag four, both complete right halves, and the observed center
prefix are then the same for arbitrarily many M. The reset l_3 nevertheless
tends to infinity. Therefore no function of only those fixed local data
can uniformly bound the reset. This also directly refutes monotone
decrease of the raw advantage A on the finite-prefix domain.

**Scope of the exclusion.** The common requested trace has primitive
period two, whereas the comparison lag is four. This does not refute a
rank restricted to comparison by the primitive period. Nor does it refute
a rank that retains the exact distant left support edge, the complete left
row, or an additional infinite-survival hypothesis. Finite examples cannot
refute a lemma whose premise is actual infinite center agreement.

## 5. Verification and remaining obligation

`verify_paired_front_return.py` independently implements the numerical Rule
30 truth table. It checks all 3,696 shield edges, reachability of all 1,848
states, the 18 complete spatial states and their seam, and rejection of an
altered edge. Scalar set evolution independently checks five family members
with M=25,32,39,95,137. Their reset distances are 19,26,33,89,131, and their
first center mismatches are 22,29,36,92,134. There are also 15 first-return,
31 exact-separation, and 308 renewal-identity checks.

The closure certificates prove (7) and (8) for all time and all left depths;
locality and the first-arrival proof supply the quantifier over M. The
five finite evolutions check the implementation and indexing only. This is
not an extension of the frozen left-edge collision census.

The extra Rule 30 coupling exposes an exact renewal term but does not
bound it. To prove LE by this route, a new argument must constrain the
successive resets using information about the distant finite left row,
or establish an obstruction specifically for infinite survival. No such
bound or obstruction is proved here. The logarithmic mismatch bound and
P1's status are unchanged.

```
uv run --no-project python -B experiments/rule30/p1-period2-invariant/paired_front_return.py --verify experiments/rule30/p1-period2-invariant/paired_front_return.json
uv run --no-project python -B experiments/rule30/p1-period2-invariant/verify_paired_front_return.py experiments/rule30/p1-period2-invariant/paired_front_return.json
```
