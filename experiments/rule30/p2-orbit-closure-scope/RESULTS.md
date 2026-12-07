# Temporal orbit closure is too strong for a uniform P2 coboundary route

Date: 2026-09-27. **Written scope theorem and an exact Rule 30 control.**
Requiring balance for every invariant measure on the singleton's temporal
orbit closure is not a weaker replacement for the empirical-limit Gibbs
route. If that Gibbs route succeeds, this whole-closure requirement is
false. The same obstruction applies to uniform continuous coboundary
approximations of the combined cutoff current. No assertion about the
singleton's actual density, orbit closure, or empirical limits is proved.

The compact-dynamical equivalences used below are standard. Their purpose
here is to audit the quantifiers of a proposed Rule 30 proof strategy, not
to claim a new general ergodic theorem.

## 1. Claim card and the objects kept separate

- **Question:** can the requirement that actual singleton temporal empirical
  limits have fast-decaying Gibbs potentials be weakened to balance of all
  invariant measures supported on its temporal orbit closure, perhaps after
  replacing the center bit by the combined current?
- **Domain:** ordinary Rule 30 on `X={0,1}^Z`, with the product topology;
  the observation point stays at physical coordinate zero.
- **Closest results:** the retained [empirical-limit Gibbs implication](../exponential-gibbs-rigidity/RESULTS.md#8-consequence-and-exact-remaining-singleton-obligation),
  [quarter-wave cutoff identity](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md#2-a-finite-cutoff-exposes-the-boundary-term),
  [actual-seed finite-window correction obstructions](../p2-history-window-horizon/RESULTS.md),
  and [driven reset/current counterexample](../p2-reset-current-scope/RESULTS.md).
  The full catalog was searched for coboundaries, cohomology, occupation,
  orbit closure, invariant measures, temporal means and combined currents.
- **Different issue:** initial-prefix empirical measures, all invariant
  measures on an orbit closure, and empirical measures of arbitrarily late
  windows have different quantifiers. The proposed weakening interchanges
  them.
- **Decisive result:** the whole-closure condition is equivalent to uniform
  balance over every starting time. A full-support initial-prefix empirical
  accumulation point instead forces a closure containing biased fixed
  measures. The two sufficient strategies are incompatible.
- **Controls:** an explicit balanced sequence has arbitrarily long biased
  windows; the retained triangular inverse realizes it in actual Rule 30
  with zero initial right half, but with a left bit different from the
  singleton. No independently refreshed boundary data are used.
- **Stopping condition:** no larger window, current radius, or trajectory
  census can repair this quantifier mismatch. A replacement must retain
  initial-prefix occupation information or a genuinely nonuniform bound.

For a row `a`, write

    K_a = closure{F^t a : t>=0},
    mu_T^a = (1/T) sum_(t=0)^(T-1) delta_(F^t a),
    V(a) = {weak accumulation points of mu_T^a},
    f(x) = x_0 - 1/2.

The compact set `K_a` is forward invariant. Every member of `V(a)` is an
`F`-invariant measure supported on `K_a`. The reverse inclusion need not
hold. In particular, a measure obtained from an interval `[S,S+N)` with
`S` depending on `N` need not belong to `V(a)`.

These are **fixed-center temporal** objects. No spatial translates
`sigma^j F^t a` have been added. The spatially translated space-time orbit
closure can be larger and is not substituted for `K_a` anywhere below.

For the singleton `a=delta_0`, P2 is equivalent to

    integral f dmu = 0 for every mu in V(delta_0).             (P)

Indeed each scalar subsequential limit of the prefix averages can be
realized along a weakly convergent subsequence of empirical measures,
and integration of the continuous function `f` passes to that limit.

## 2. What a whole-closure assertion really requires

**Uniform-start theorem.** For any row `a`, the following are equivalent:

1. Every `F`-invariant probability measure supported on `K_a` integrates
   `f` to zero.
2. The center is balanced uniformly over all starting times:

       lim_(N->infinity) sup_(S>=0)
       |(1/N) sum_(t=S)^(S+N-1) f(F^t a)| = 0.               (U)

3. The function `f|K_a` is in the uniform closure of the continuous
   temporal coboundaries:

       inf_(h in C(K_a)) || f - (h-h o F) ||_(infinity,K_a)=0. (C)

**Proof.** Put `A_N f=(1/N)sum_(j=0)^(N-1) f o F^j`. The forward orbit
is dense in `K_a`, and `A_N f` is continuous. Therefore its supremum in
absolute value on `K_a` equals the supremum over starts `S` in (U).

Assume condition 1 but not (U). There are `N_j->infinity`, points `y_j`
in `K_a`, and `epsilon>0` with `|A_(N_j)f(y_j)|>=epsilon`. Retain one sign
and pass to a weakly convergent subsequence of

    rho_j=(1/N_j)sum_(r=0)^(N_j-1) delta_(F^r y_j).

For every continuous test function `v`,

    |integral(v o F-v) drho_j| <= 2||v||_infinity/N_j.

Thus the limit is invariant and supported on `K_a`, but its `f` integral
has absolute value at least `epsilon`, a contradiction. Conversely,
integrating `A_N f` against any invariant measure and using (U) gives
condition 1.

There is an explicit coboundary construction, so no functional-analytic
separation theorem is needed. For `N>=1`, define

    h_N=(1/N)sum_(j=0)^(N-1)(N-1-j) f o F^j.

Collecting coefficients gives

    h_N-h_N o F = f-A_N f.                                (1)

Consequently (U) implies (C). Conversely, invariant measures integrate
every continuous coboundary to zero, so (C) implies condition 1. QED.

Ordinary P2 concerns only start `S=0`. Shell maxima and the retained
ordered-energy criterion preserve a relation between the window and its
elapsed time. They do not ask for the unrestricted supremum over `S` in
(U). This theorem does not invalidate those P2 reductions.

## 3. Full-support empirical limits obstruct the proposed weakening

**Full-support obstruction.** If some measure in `V(a)` has full support
on `X`, then `K_a=X`. In particular the whole-closure condition in section
2 is false for Rule 30.

**Proof.** Every empirical measure is supported on the closed set `K_a`,
so every weak limit is supported there. Alternatively, every finite
cylinder with positive limiting probability must contain an ordinary
iterate. Full support therefore makes the orbit meet every cylinder,
and its closure is `X`.

Rule 30 fixes the all-zero configuration `z=0^Z`. Hence `delta_z` is an
invariant measure on `K_a=X`, and `integral f ddelta_z=-1/2`. QED.

Only membership of `z` in `K_a` is needed for the following sharper
statement. It is not asserted for the actual singleton.

**Sharp coboundary-distance obstruction.** If `0^Z in K_a`, then

    inf_(h in C(K_a)) || f-(h-h o F) ||_infinity = 1/2.      (2)

At the fixed point `z`, every coboundary is zero and `f(z)=-1/2`, proving
the lower bound. Taking `h=0` gives the matching upper bound because
`|f|=1/2` everywhere. Thus uniformly smaller residuals are impossible,
even with arbitrary continuous, nonlinear and nonlocal potentials.

The [proved fast-variation Gibbs theorem](../exponential-gibbs-rigidity/RESULTS.md)
would make every member of `V(delta_0)` fair Bernoulli if its still-open
regularity premise held for every such limit. Fair Bernoulli has full
support. That premise would therefore imply simultaneously:

- the actual initial-prefix empirical measures converge to fair Bernoulli,
  giving P2 and the retained conditional temporal-normality/P1 consequence;
- `K_(delta_0)=X`, so the whole-closure balance condition and (C) fail.

There is no contradiction between these conclusions. The biased fixed
measure in the closure is not an initial-prefix empirical accumulation
measure of a fair-generic orbit. The attempted weakening is not weaker:
it demands balance for additional measures that the Gibbs route need
never classify. No actual singleton Gibbs regularity or full-support
empirical limit is claimed here.

## 4. The combined cutoff current has the same obstruction

Fix `L=4m>=4` and use ordinary real arithmetic. Define

    P_L(x)=sum_(j=0)^(m-1)(x_(4j+1)-x_(4j+3)),
    q_i(x)=2x_i(x_(i+1) OR x_(i+2))+x_(i+1)x_(i+2),
    K_L(x)=sum_(j=0)^(m-1)(q_(4j)(x)-q_(4j+2)(x)),
    g_L(x)=K_L(x)+x_L-1/2.

These are continuous finite-window functions even on infinite rows. The
retained local cutoff identity gives

    x_0-x_L=P_L(Fx)-P_L(x)+K_L(x),
    g_L=f+P_L-P_L o F.                                   (3)

It follows for every invariant measure, without spatial stationarity,
that `integral g_L=integral f`. More strongly, translating the candidate
potential by `P_L` gives the exact equality of uniform distances

    inf_h ||g_L-(h-h o F)||_infinity
      = inf_h ||f-(h-h o F)||_infinity.                    (4)

All functions and norms in (4) are on the same `K_a`. In particular, if
`0^Z in K_a`, the distance is exactly `1/2` for **every** cutoff `L`.
Increasing `L` and changing the continuous potential cannot make a
uniform whole-closure residual tend to zero.

The boundary term `x_L` is essential in (3). The theorem does not exclude
initial-prefix estimates with `L=L(T)=o(T)`, where
`|P_L(F^T delta_0)-P_L(delta_0)|/T` is negligible and the remaining
time average is controlled only along the prescribed singleton prefix.
Such an occupation estimate remains an open sufficient target; it is
not established by this identity.

## 5. Balanced prefixes and biased late windows: an actual Rule 30 control

Let the binary sequence be

    c = 1 (0^1 1^1)(0^2 1^2)(0^3 1^3)... .               (5)

After its first bit and `k` complete pairs, its length is `1+k(k+1)`
and its centered count is exactly `1/2`. During the next pair the
uncentered-pair discrepancy lies between `-(k+1)/2` and zero. Thus, for
every prefix length `T>=1`,

    |sum_(t<T)c_t-T/2| <= (sqrt(T-1)+2)/2.                 (6)

This proves density one-half. But the zero run of length `k` starts at
`S_k=1+k(k-1)`, and the following one run has the same length. Hence
windows of every length can have mean zero or one, arbitrarily late.
Condition (U) fails maximally. This does not model an empirical estimate:
all lengths follow from the definition of the sequence.

The distinction can be realized within actual Rule 30 dynamics, while
keeping the precise initialization limitation visible. Fix `a_0=1` and
`a_i=0` for all `i>=1`. The retained
[triangular inverse theorem](../../../docs/rule30/RESULTS-other/RESULTS-boundary-ensemble-transfer-obstruction.md)
states

    (F^t a)_0=a_(-t) XOR H_t(a_(-t+1),...,a_t).

Choose `a_(-t)` successively to obtain the prescribed bit `c_t`. Later
choices cannot change an earlier center bit by finite propagation.
This constructs one complete initial row whose genuine Rule 30 center
trace is (5) at every time. The full rule holds at every site, including
the center; the boundary is not externally refreshed.

Its right half is exactly zero initially, but its left half is
unrestricted. In fact `a_-1=1`, since `c_1=0` and `a_0 OR a_1=1`, so this
row is certainly not the singleton. No finite-left-support claim is made.

Take empirical measures on its zero-run windows of lengths `k`, and
separately on its one-run windows. Compactness and endpoint telescoping
produce invariant measures supported on this **fixed-center temporal**
orbit closure, with origin marginals zero and one respectively. Its
initial-prefix center averages still tend to one-half by (6). The control
therefore refutes the implication from ordinary center balance to the
whole-closure condition inside Rule 30 itself, even with zero initial
right half. It does not refute that condition for the singleton.

## 6. Verification and the remaining obligation

The written compactness and coefficient arguments establish the
unbounded quantifiers. The focused checker constructs the explicit
control's initial left bits by the triangular recurrence, then checks
its center trace with independent scalar numbered-Rule-30 evolution.
It also verifies the exact block endpoints, biased windows and finite
coefficient form of (1). These finite controls can falsify a transcription
or orientation error; they do not replace the all-length proof.

    uv run --no-project python experiments/rule30/p2-orbit-closure-scope/verify.py

The result removes a proposed weakening of the singleton bridge. A valid
P2 argument still needs an estimate for `V(delta_0)` or for the actual
initial-prefix occupation averages, rather than all measures supported
on the row orbit closure. Neither spatial stationarity, Gibbs regularity,
nor signed cancellation along those actual averages has been established.
