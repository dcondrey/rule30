# Fibre counts do not price repeats; the paired-front refill is not a flux combination

Date: 2026-09-29. **Two obstructions, one exact finite certificate, and a
measured census. The repeat budget (C), finite-frontier mortality, P1, P2 and
P3 remain open.**

Pre-registration: [SCOPE.md](SCOPE.md). Auxiliary Z-frontiers are the legal
words of the [composition report](../../../docs/rule30/RESULTS-other/RESULTS-variable-length-episode-composition.md);
none is asserted to arise from the lone-seed orbit. Task F uses only the
actual singleton orbit `x^t=F^t(delta_0)`.

## Status by claim

| Claim | Status |
|---|---|
| Fibre repeat-blindness | proved (corollary of the suffix-fibre bijection plus locality); brute-forced n<=16 |
| No injective intertwining of Z with Rule 30 | proved |
| Synchronization reduction of count-plus-tape inequalities | proved (one line from synchronization) |
| Post-synchronization repeat edges, r<=12 | computed and independently re-verified for r<=10 |
| Per-guard excess E | max E per r listed for r<=12; no monotone trend; pre-registered kill did not fire |
| Refill defect is not a constant-coefficient flux combination | proved by exact integer certificate, lags 1, 2, 4 |
| Flux terms do not bound the refill up to a bounded error | measured only |
| (C), any finite B(r), mortality | neither proved nor refuted |

Catalog context used and not re-derived: I+H=2r-1 (`be1bbe7b5a408a42`),
synchronization at |alpha|>=r (`9a6eaa6eadbb212d`, `da2572c4de6d3350`), (C)
certified for r<=20 (`r30-rbc-c-exhaustive-r1-20`), zero-cost repeat edges
at every r in 3..20 (`r30-rbc-zero-cost-edges-sync-r1-20`), and the suffix-fibre
theorem `r30-finite-ancestry-suffix-fibers`.

## A. Can a fibre count pay for repeats?

The target is conjecture (C), `log2|C_r(alpha)| + D(alpha) <= 2r-1`. The
proposed mechanism was that each repeat, at least after synchronization, costs
about one bit of ancestor information. The ancestor-class and fibre counts
below cannot deliver this. The first result shows why the fibre count cannot,
and the second shows that no count-preserving transfer from Z exists.

### A1. The suffix-fibre count is blind to every right-side tape

**Fibre repeat-blindness theorem.** Fix `0<=h<=n`, `-n<=r<=n` and put
`N=max(0,n+r-2h-1)`. For every `k<=N` and every word w of length k, the rows of
the suffix fibre `C(n,h,r)` whose column-r bits at times 1..k equal w number
exactly `2^(N-k)`. All of them have the same history in every column j>r
through time k+1. Consequently

```
log2|{y in C(n,h,r) : column r prescribed on 1..k}| + k = N        (A1)
```

holds with equality whatever the prescribed word, and every statistic of any
column j>r, including its count of repeated adjacent symbols, is constant on
each such class.

*Proof.* The count is the bijection (5) of `r30-finite-ancestry-suffix-fibers`
restricted to a cylinder. For the second statement, `(Fy)_j` depends only on
`y_(j-1),y_j,y_(j+1)`, so columns `>r` at time s+1 are functions of columns
`>=r` at time s. At time 0 all columns `>=r` equal the seed suffix. At times
1..k column r is prescribed. Induction on s gives every column j>r through
time k+1. QED.

For a hypothetical alternating centre, the forced left half-plane is a
function of the trace and of column 1 on the centre's zero set
([alt-trace fibre](../../../docs/rule30/RESULTS-other/RESULTS-alt-trace-fiber.md),
line 35), and the Z-frontier is that left data in reversed coordinates. The
exact index map from Z macros to column-1 times is not re-derived here. The
theorem needs only that the relevant feed is a right-side column statistic:
with r=0, every such statistic is fixed on each class. The count (A1) prices each prescribed centre bit at exactly one bit,
whether or not the induced tape repeats. The only repeat bound it implies is
the trivial `D<=k-1<=N-1`.

`fibre_blind.py` checks the count, the bijection and the column-1 constancy
over every `(n,h)` with `n<=16` and r=0: 174,750 classes. On alternating
prescriptions the column-1 repeat count varies (for example 1, 2 and 3 at
n=5..8) across classes of equal size.

### A2. No injective intertwining of Z with a power of Rule 30

**Intertwining obstruction.** There is no injective map Phi from the legal
Z-words of a fixed length r to finite Rule 30 rows with
`Phi(Z w) = F^q(Phi w)` for some fixed q>=1 and all surviving w, whenever Z
identifies two surviving words of length r. Such identifications already occur
at r=3.

*Proof.* Finite injectivity of Rule 30 (the rightmost-disagreement transport
in the suffix-fibre theorem) makes `F^q` injective on finite rows. If
`Z w = Z w'` with `w != w'`, then `F^q Phi(w) = F^q Phi(w')`, hence
`Phi(w)=Phi(w')`, contradicting injectivity of Phi. At r=3 the six words
`201,211,220,221,230,231` all map to `2103` with scalar 0 (the sector-zero
part of the C_3(0) plateau, `eaf345cb7e12de9b`); the verifier re-derives it. QED.

Not excluded: dictionaries that also take the right feed as input,
many-to-one or weighted maps, and a variable power q.

This is where the two identities part. In a suffix fibre the class shrinks
by exactly one bit per step until it is a single row, because every new
centre bit reads a fresh extreme-left free coordinate. After that the count
says nothing about how the single row continues. Z instead merges words, so
a class keeps G>1 members that share one endpoint. By the synchronization
theorem, those members have identical futures once |alpha|>=r. Under both
maps, repeats that occur after the count is exhausted are unpriced.

**Synchronization reduction.** Let f be any function of the class size and
g any function of the tape. If alpha is a surviving tape with |alpha|>=r, then
G(alpha beta)=G(alpha) for every surviving continuation beta. Hence the
inequality `f(G(alpha beta)) + g(alpha beta) <= K` for all beta is equivalent
to `g(alpha beta) <= K - f(G(alpha))`. That is a bound on g along the single
deterministic Z-orbit of the common endpoint.

*Proof.* This is immediate from the synchronization theorem
`da2572c4de6d3350`, since C_r(alpha beta) is in {empty, C_r(alpha)}. QED.

With f=log2 and g=D, this is (C). Interpretation, not a theorem: an argument
that counts ancestor classes or fibre members supplies f. The part of (C) or
of a finite B(r) that governs arbitrarily long survival is the bound on g.
No count constrains that bound. This does not refute (C). It places the
missing input in the post-synchronization dynamics, which is the
synchronized-continuation conjecture `e9de8b56d6122a11`.

### A3. Census of post-synchronization repeats, r<=12 (computed)

**Post-synchronization repeat census.** The census enumerates every legal
start of length 1..12, 11,184,810 starts in all. It records every accepted
prefix and confirms a single endpoint for every class with |alpha|>=r. It
finds no violation of (C). Every repeat edge whose preceding prefix already
has length >=r leaves G unchanged. The ten such edges are:

| r | tape | G | D | margin I-D |
|---:|---|---:|---:|---:|
| 5 | 0010100 | 6 | 2 | 4.415 |
| 6 | 1011100 | 36 | 3 | 2.830 |
| 7 | 0001101011 | 60 | 4 | 3.093 |
| 8 | 001101011 | 432 | 3 | 3.245 |
| 9 | 0100101111 | 588 | 4 | 3.800 |
| 9 | 01001011111 | 588 | 5 | 2.800 |
| 9 | 0100101111100 | 588 | 6 | 1.800 |
| 10 | 000101111100 | 162 | 7 | 4.660 |
| 10 | 100101111100 | 108 | 6 | 6.245 |
| 11 | 001011101111 | 216 | 6 | 7.245 |

Each row satisfies I+H=2r-1. The r=9 class of 588 originals has three
post-synchronization repeats, and each uses one full unit of (C) margin, from
3.80 to 1.80. That final value is the smallest (C) margin with D>=1 for
r>=5 in the census. The minima at r=3 and r=4 are 1.0 (tape `00`) and 1.415
(tape `11`). The controls reproduce:
`C_3(0)=C_3(00)` with 8 members, and `C_6(101)=C_6(1011)=C_6(10111)` with 36.
The census gives N_max(1..12) = 2,1,3,3,7,7,10,9,13,12,12,11, matching
`r30-rb-exhaustive-budget-r1-10` and `r30-rbc-c-exhaustive-r1-20`. No edge at
r=12 is post-synchronization.

**Per-guard excess (measured).** The census also tests the literal Z analogue
of (A1), `E(alpha)=log2 G+|alpha|-(2r-1)`. Its maximum over r=1..12 is 1,
-1, 0, -0.415, 0.585, 1.170, 2.907, 2.755, 5.200, 0.340, 1.124, 0.441. The
pre-registered kill, a strictly increasing maximum across r=6..11, did not
fire. The largest value, 5.2, comes from the same r=9 post-synchronization
class. By synchronization, `E<=c` for all prefixes is equivalent beyond time
r to "lifetime after synchronization `<= r-1+c-log2 G(alpha_r)`", a linear
mortality statement. It is recorded as data, not as a conjecture supported
by counting.

## F. Paired-front refill versus the P2 flux identities

Setup (pre-registered): lag p, pair `(x^t,x^(t+p))`, l_t and r_t are the
nearest left and right disagreement distances, and `g_t=(1-x^t_0)delta(t,1)`.
The refill is `R(t)=J(t)-t-l_t` with `J(t)=sum_(s<t) g_s l_(s+1)`, and its
defect is `eps_t=R(t+1)-R(t)=g_t l_(t+1)-(l_(t+1)-l_t+1)`. Identity (6) of
`r30-paired-front-exact-renewal-law` says eps=0 under equal centre traces.

**Indexing check (computed, and implied by equations (1)-(2) of the renewal
law).** Through T=32,000, eps_t=0 at every t with centre agreement at t and
t+1, for p=1,2,4. On the actual orbit the lag-p centre mismatch density is
0.4985 at p=2, 0.5015 at p=1 and 0.4973 at p=4. eps is nonzero at 18,217
of 32,000 times (p=2).

**Refill-flux mismatch certificate.** For p in {1,2,4}, eps_t is not a
constant-coefficient rational linear combination of the flux increments
`c_s`, `P_(s+1)-P_s`, `K_s`, `2J_L(s)` and `R_L(s)-R_L(s-1)` at
`s in {t,t+1,t+p,t+p+1}`, taken for `L in {0,1,2,4,8,16,32}` and for the moving
support. A constant is included, giving 77 columns. The quarter-wave terms
P and K are those of `aec10b5b09559ca1` and `0e974aca4fb8f4f5`; J_L and R_L
are those of `r30-black-path-flow-singleton-bias-control`. There is no such
identity valid from any fixed time t_0<=16,000 onward either. Later t_0 are
not covered. The certificates are
integer vectors y supported on 29 to 42 times with `y^T Phi = 0` and
`y^T eps != 0`. They are given for the window starting at t=1 and for the
window starting at t=16,000, and are stored in `refill_flux_p{1,2,4}.json`.
Both flux identities themselves hold at every t (0 violations).

Structural reason: eps vanishes off the lag-mismatch set
`m_t=x^t_0 XOR x^(t+p)_0`, which is quadratic in centre bits, and its values
there involve the nonlocal distance l_(t+1). The flux identities are linear in
single-row centre bits.

**Bounded difference (measured, not proved).** Let R(t) be fitted by least
squares on the cumulative sums of the same 77 features over [0,T/2] and
tested on [T/2,T]. The flux fit does no better out of sample than a pure
linear drift:

| p | drift slope | sup test residual, flux fit (T=2k/8k/32k) | same, drift only |
|---:|---:|---|---|
| 1 | -0.741 | 37.6 / 60.8 / 163.8 | 33.7 / 52.6 / 162.2 |
| 2 | -0.508 | 52.5 / 106.2 / 249.7 | 41.3 / 47.1 / 261.9 |
| 4 | -0.485 | 33.3 / 109.3 / 161.4 | 27.1 / 94.8 / 159.2 |

The residual grows roughly like `T^(1/2)`, while `max l_t` stays at 11-15
through T=32,000. No bounded-difference relation to these flux terms is
supported. No bound transfers from P2 flux estimates to the refill through
these linear identities; nonlinear relations are untested. The
measured drift slope of R at p=2 is close to -1/2. That is an observation
about the actual orbit, not a proved rate.

## Files and reproduction

- `z_census.py` builds `z_census.json` (log `z_census.log`). The numpy scan is
  cross-checked against the frozen `panel/cert33.py` on all 10,922 starts of
  length <=7.
- `fibre_blind.py` builds `fibre_blind.json`.
- `refill_flux.py --p {1,2,4} --T 32000` builds `refill_flux_p{p}.json` (logs
  alongside).
- `verify.py` builds `verification.json`. It independently recomputes the census
  for r<=10 using the separate scan in `fixed_origin_history_count.py`, the
  fibre counts for n<=12, and every certificate from an independent
  array-based Rule 30 orbit. Two corrupted-input controls must fail: a
  perturbed certificate weight and an altered post-synchronization G.

```
uv run --no-project python -B experiments/rule30/entropy-budget-bridge/z_census.py --rmax 12
uv run --no-project python -B experiments/rule30/entropy-budget-bridge/fibre_blind.py
uv run --no-project python -B experiments/rule30/entropy-budget-bridge/refill_flux.py --p 2 --T 32000
uv run --no-project python -B experiments/rule30/entropy-budget-bridge/verify.py
```
