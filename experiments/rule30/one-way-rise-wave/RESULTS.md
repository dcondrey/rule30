# Directed waves: every fixed left-edge strip has a periodic center response

Date: 2026-09-24. Exact identities and an all-width theorem. No solution
of P1, P2, or P3 follows.

Rule 30 is Rule 60 plus a source at every `01` boundary. In this
decomposition, sources at positive spatial positions cannot propagate
back to the center. The response from any fixed number of diagonals
next to the left edge is eventually periodic, with odd period part
dividing three. Consequently, P1 is equivalent to nonperiodicity of the
response from the remaining sources, for every fixed strip width.

This differs from the [Rule 150 split](../../../docs/rule30/RESULTS-other/RESULTS-duhamel-left-edge-thue-morse.md),
whose mandatory edge response involves Thue-Morse, and the
[Rule 90 split](../descent-wave-source/RESULTS.md), whose edge response
is a Mersenne pulse. All three describe the same Rule 30 orbit.

## 1. The one-way propagator

All algebra below is over F_2. Let

    (Lx)_i = x_(i-1) + x_i,
    b_i(x) = (1+x_i) x_(i+1).

The usual Rule 30 polynomial gives exactly

    F30(x) = Lx + b(x).                                      (1)

Here `L` is Rule 60 and `b` marks rises `01`. With site `j` represented
by `z^j`, its propagator is `(1+z)^m`. Thus a source at `(s,j)`
contributes to center time `t>s` by

    binom(t-1-s, -j) mod 2.                                  (2)

A binomial coefficient is zero when its lower index is outside
`0,...,t-1-s`. In particular every source with `j>0` has zero center
response. The exponent `t-1-s` accounts for injection into row `s+1`.
The singleton's unforced center contribution is one at every time.

For the actual singleton orbit, the left edge is `-s`. The mandatory
rise source is just outside it, at `j=-s-1`, at every `s>=0`.
Every other rise source has `j=-s+d` for some `d>=0`.

## 2. Exact response of one ray

Consider a prescribed source of amplitude `alpha_s` at `j=-s+d`,
where `d>=0` is fixed. Only `s>=d` can affect the center. Define

    A_d(U) = sum_(k>=0) alpha_(k+d) U^k,
    q(T) = T^2/(1+T).

The center generating function of this ray is

    R_d(T) = T^(d+1)/(1+T) * A_d(q(T)).                       (3)

This identity holds for arbitrary source amplitudes, without periodicity.
To prove it, fix `s=k+d`. Summing (2) over target times and using
`sum_(n>=k) binom(n,k) T^n = T^k/(1+T)^(k+1)` gives

    sum_(t>s) binom(t-1-s,k) T^t
       = T^(2k+d+1)/(1+T)^(k+1).

Summing this expression with coefficient `alpha_(k+d)` proves (3).
All substitutions are formal: `q` has order two at `T=0`.

For the mandatory ray `d=-1`, with amplitude one at every time,
the same calculation gives

    R_-1(T) = T^2/((1+T)(1+T+T^2)).                          (4)

Adding the unforced singleton response yields

    1/(1+T) + R_-1(T) = 1/(1+T+T^2).                        (5)

The coefficients of (5) are the purely periodic sequence
`1,1,0,1,1,0,...`, namely the Fibonacci numbers `F_(t+1)` modulo two.
This is only the unforced-plus-edge contribution, not the Rule 30 center.

## 3. Why the actual ray histories have powers-of-two periods

Write the actual row in its left-moving frame as

    v_d(s) = x_(-s+d)^s,   d>=0,
    v_-2(s) = v_-1(s) = 0.

Then

    v_d(s+1) = v_(d-2)(s) + (v_(d-1)(s) OR v_d(s)).          (6)

Every finite prefix `v_0,...,v_m` is autonomous. Its eventual period is
a power of two. Here is the argument, without a finite trajectory search.
Assume the preceding prefix is periodic with period `p=2^k` from some
time. The update on the next bit `z` is either a toggle/identity when
its immediate predecessor is zero, or a constant map when that
predecessor is one. Over `p` steps the composed unary map is one of
the two constants, the identity, or the complement. A constant settles
after one such block; identity preserves period `p`; complement gives
period `2p`. Induction starts with the two zero exterior coordinates.

This is the existing [triangular-core period argument](../../../docs/rule30/RESULTS-p3/RESULTS-p3-triangular-core-power.md)
with the spatial coordinate reversed. It supplies eventual periods,
not an assumption that the transient has already ended at a center query.

For an actual source ray,

    alpha_s^(d) = (1+v_d(s)) v_(d+1)(s).                     (7)

It is an observable of a finite prefix, so is eventually periodic with
a power-of-two period. Its shifted generating function `A_d(U)` is
therefore rational with denominator a power of `1+U`.

## 4. A finite-strip response has odd period part dividing three

Suppose `A(U)=N(U)/(1+U)^p` for a polynomial `N` and a power of two
`p`. Every eventually periodic sequence of period dividing `p` has
this form; a transient changes the numerator. Since

    1+q(T) = (1+T+T^2)/(1+T),

equation (3) shows that the response denominator, after clearing
fractions and canceling, divides

    (1+T)^a (1+T+T^2)^b                                     (8)

for some nonnegative integers `a,b`. A finite sum of ray responses
has the same property. Choose a power of two `M>=max(a,b,1)`. In
characteristic two,

    (1+T)^M (1+T+T^2)^M = 1+T^(3M).

Multiplying the response by `1+T^(3M)` consequently gives a
polynomial. Its coefficients repeat with period dividing `3M` after
the polynomial's degree. Thus the minimal eventual period's odd part
is either one or three. No bound on the transient or `M` uniform in
the strip width is asserted here.

For each fixed `D>=0`, define the unforced-plus-strip response

    C_D(T) = 1/(1+T+T^2) + sum_(d=0)^D R_d(T),               (9)

where the amplitudes are the actual histories (7). The theorem applies
to `C_D`. It does not assert periodicity of the actual center.

## 5. The strip's eventual response uses two boundary histories

There is also a telescoping expression which retains the actual
compatibility between neighboring rays. Put

    V_d(U) = sum_(s>=0) v_d(s) U^s,
    B_d(U) = sum_(s>=0) alpha_s^(d) U^s,
    r(T) = (1+T)/T.

Rearranging (6), and using `v_(d+1)(0)=0` for `d>=0`, gives

    B_d(U) = V_(d+1)(U)/U + V_(d-1)(U) + V_d(U).           (13)

Here `V_-1=0` and `V_0=1/(1+U)`. The two rational identities

    r + 1/T = 1,       r/T = 1/q

imply the telescope

    H_D(T) = r(T)^D * (V_D(q(T)) + V_(D+1)(q(T))/T),
    H_D + H_(D-1) = r^(D-1) B_D(q),    D>=1.              (14)

The base is `H_0=1/(1+T+T^2)+r^(-1)B_0(q)`.
Although `r` has a pole at zero, `H_D` is a power series: finite
propagation makes `V_d` divisible by `U^ceil(d/2)`.

The factor `r^(d-1)B_d(q)` includes spurious contributions from the
early portion `s<d` of a ray, when its source is at a positive spatial
position and cannot reach the center. For an active such source the
spurious term is the polynomial

    T^(2s-d+1) (1+T)^(d-s-1).                             (15)

An actual rise satisfies `d<=2s-1`, so (15) has nonnegative exponents
and degree exactly `s<=d-1`. Let `P_D` be the sum of (15) over all
active sources with `0<=d<=D` and `s<d`. Equations (3) and (14) give

    C_D = H_D + P_D,       deg(P_D)<=D-1,                  (16)

with `P_0=0`. Thus at every target time `t>=D`, the strip response is
determined by just its two boundary histories `V_D,V_(D+1)` through
(14). This is a relation between entire temporal generating functions,
not a closed two-bit or four-dimensional state for Rule 30.

For a small exact example, (6) gives

    V_1=U/(1+U),  V_2=U,  V_3=U^3/(1+U^2),
    B_0=B_1=0,    A_2=U/(1+U^2).

Consequently, with `Q=1+T+T^2`,

    C_2 = 1/Q + T^5/Q^2.

These formulas follow by solving the first four triangular recurrences;
they do not use an observed period of a finite prefix.

## 6. Exact infinite expansion and the remaining P1 obligation

Let `C(T)=sum_(t>=0) c_t T^t` be the actual singleton center series.
The Duhamel expansion and the partition into rays give

    C(T) = 1/(1+T+T^2)
           + sum_(d>=0) T^(d+1)/(1+T) * A_d(T^2/(1+T)).     (17)

This infinite sum is well-defined coefficient by coefficient: its
`d`th summand has order at least `d+1`. In particular

    C(T) - C_D(T) is divisible by T^(D+2).                  (18)

Let `E_D` denote the coefficient sequence of `C-C_D`. Since `C_D` is
eventually periodic,

    c is eventually periodic iff E_D is eventually periodic (19)

for every fixed `D`. Either direction follows by adding two eventually
periodic binary sequences and taking a common multiple of their periods.
Thus a P1 proof may remove any fixed strip of regular left-edge sources
without changing its target. This precise transfer is unavailable from
nonperiodicity of the residual alone in the Rule 90 edge split, because
that split removes a nonperiodic Mersenne pulse.

The rays with increasing `d` still encode unknown interior dynamics.
Computing more of them is not a proved shortcut for the center query.

### Why the pole restriction does not prove P1

Periodic finite approximants and the restricted denominators in (8)
do not constrain their infinite limit by themselves. In fact even
prescribed rays with only one source pulse each can encode any binary series `H(T)`
with constant coefficient one. Define bits `a_d` by

    sum_(d>=0) a_d T^(d+1)
       = (1+T) * (H(T) + 1/(1+T+T^2)).                     (20)

Setting each `A_d(U)=a_d` makes the right side of (17) equal to `H`.
Here `A_d` is a constant polynomial: the corresponding shifted temporal
source has one possibly nonzero initial term and is zero afterward.
Every such source is eventually periodic with period one. These are
prescribed sources, not a claim that (7) holds for a Rule 30 orbit.

The missing information is the compatibility between the actual ray
histories imposed by (6)-(7) and the singleton initial prefix. Source
periodicity, pole locations, and formal convergence alone cannot replace
that information. P2 would additionally require control of correlations
with the periodic strip response; the reduction (19) is specific to P1.

## 7. Verification

[verify_directed_response.py](verify_directed_response.py) compares the
rational substitution with an independent finite path-count calculation
for prescribed rays, including transients and odd-period controls. It
checks the mandatory-edge rational identity and the denominator factors,
and rejects two off-by-one variants of the propagation formula. It also
checks the arbitrary-series construction (20) on explicit nonconstant
targets. No Rule 30 seed trajectory or old experiment is rerun.

The all-time statements follow from the displayed formal-series algebra
and triangular induction. The [receipt](verification.json) records the
finite checks and their scope; these statements are not Lean-formalized.

[verify_boundary_transfer.py](verify_boundary_transfer.py) separately
checks the exact rational identities behind (14), the base case, and
the displayed small-depth example, including a nonzero polynomial
correction at depth three. Its [receipt](boundary_verification.json)
is separate so the earlier directed-wave checks need not be repeated.

The [pole-transfer follow-up](RESULTS-POLAR-TRANSFER.md) proves that the
least eventual periods of the strip responses have odd part exactly
three and grow without bound. It also proves an actual dyadic family
of boundary transfers converges to `1/(1+T+T^2)` despite that growth.
The polynomial correction retains the difference from the center, so
pole growth alone cannot be transferred to P1.
