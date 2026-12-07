# Boundary poles survive, but their growth does not prove center nonperiodicity

Date: 2026-09-24. All-width consequences of the
[directed-wave boundary transfer](RESULTS.md). P1, P2, and P3 remain open
in this work.

The boundary transfer has no cancellation of its highest-order pole at
`1+T+T^2`. It follows that every finite left-strip response has least
eventual period `3` times a power of two, and these periods grow without
bound with strip width. Nevertheless, an explicit subsequence of the
actual compatible boundary transfers converges coefficientwise to the
period-three series `1/(1+T+T^2)`. The polynomial correction in the
directed-wave formula carries the difference from the center sequence.

These statements separate an exact result about the boundary histories
from an invalid inference about their infinite limit.

## 1. Definitions and a quadratic coordinate

Use the previous report's actual singleton histories

    v_d(s) = x_(-s+d)^s,
    V_d(U) = sum_(s>=0) v_d(s) U^s,
    q(T) = T^2/(1+T),  r(T) = (1+T)/T,
    Q(T) = 1+T+T^2,
    H_D(T) = r(T)^D [V_D(q(T)) + V_(D+1)(q(T))/T].          (1)

Each `V_d` is rational, with finite poles only at `U=1`. Write `e_d`
for its pole order there, or zero when `V_d` is a polynomial. Let

    e = max(e_D,e_(D+1)).

The exact strip response satisfies

    C_D = H_D + P_D,    deg(P_D)<=D-1.                     (2)

Thus `C_D` and `H_D` have the same finite poles and the same eventual
coefficient sequence. The correction cannot be discarded when comparing
their initial coefficients with the center.

The substitution `q` has the rational involution

    iota(T) = T/(1+T),
    iota(iota(T))=T,   q(iota(T))=q(T).                    (3)

It exchanges `1/T` and `1+1/T`. In particular, writing
`A=V_D(q)` and `B=V_(D+1)(q)` gives the exact norm identity

    H_D(T) H_D(iota(T))
       = q^(-D) [A^2 + AB + B^2/q].                      (4)

This is an algebraic coordinate change on temporal series. The two
histories in (1) remain whole functions; (3)-(4) supply no closed
finite-dimensional state for the Rule 30 center.

## 2. The highest pole cannot cancel

**Theorem.** The pole order of `C_D` at the irreducible polynomial `Q`
is exactly `e`, and `e>=1`.

Let `zeta` be either root of `Q` in F_4. Since

    1+q(T) = Q(T)/(1+T),

the substitution preserves the pole order at `U=1` when transferred to
`T=zeta`. Also `r` is finite and nonzero there.

Multiply each of `V_D,V_(D+1)` by `(1+U)^e` and evaluate at `U=1`.
The resulting coefficients `a,b` belong to F_2, and at least one is one.
The leading coefficient of their combination in (1), apart from common
nonzero factors, is

    a + b/zeta.

It is nonzero: the three possible nonzero pairs give `1`, `1/zeta`,
and `1+1/zeta`. Since `zeta` is neither zero nor one, none vanishes.
Equivalently their norm is `a^2+ab+b^2=1` over F_2. This proves exact
preservation of the highest pole. Adding `P_D` cannot alter it.

If `e` were zero, both temporal columns `v_D,v_(D+1)` would eventually
be zero. Rearranging the exact update gives

    v_(j-1)(s) = v_(j+1)(s+1)
                  + (v_j(s) OR v_(j+1)(s)).              (5)

Repeatedly applying (5) would make all preceding columns eventually
zero, contradicting `v_0(s)=1`. Thus `e>=1`.

The coefficient `1/T` matters. Replacing it by one would allow two
identical histories to cancel completely. That altered expression is
not the directed-wave transfer.

## 3. Exact eventual periods and their unbounded growth

Let `p_D` be the least eventual period of the entire temporal prefix
`v_0,...,v_(D+1)`. It is a power of two. Equation (5) shows that it is
also the least common eventual period of its last two columns: a period
of those two columns propagates backward through the prefix.

A nonpolynomial rational binary series with reduced denominator
`(1+U)^e` has least eventual period equal to the smallest power of two
at least `e`. Indeed, a proposed period `n` is equivalent to its
denominator dividing `1+U^n`, whose multiplicity at one is `2^v2(n)`.
Taking the common denominator of the last two histories therefore gives

    p_D = min{2^k : 2^k>=e}.                              (6)

By the preceding report and section 2, the reduced denominator of
`C_D` is exactly

    (1+T)^a Q(T)^e                                       (7)

for some `a>=0` and this same positive `e`. Since the roots of `Q`
have order three, its least eventual period is

    ell_D = 3 * min{2^k : 2^k>=max(a,e)}.                 (8)

In particular `3*p_D` divides `ell_D`. The odd part is exactly three,
strengthening the previous report's bound that it divides three.

For completeness, the existing finite-prefix counting argument gives

    D+3 <= 4^(p_D).                                      (9)

At a common periodic tail, encode each column by its `p_D`-bit word.
An ordered pair of adjacent columns has a unique predecessor pair by
(5). The spatial path begins with the two zero exterior columns and
then leaves them through `v_0=1`. No later pair is the zero pair, and
no pair repeats: iterating the unique predecessor would otherwise
propagate that occurrence or repetition backward to the initial zero
pair, whose only predecessor is itself. There are only `4^(p_D)-1`
nonzero pairs, while the prefix supplies `D+2` distinct pairs. This
proves (9), also recorded in the
[finite-core theorem](../../../docs/rule30/RESULTS-p3/RESULTS-p3-triangular-core-power.md).

Consequently `p_D`, `e`, and `ell_D` are unbounded as `D` grows. This
is a theorem about the actual singleton boundary histories, not an
extrapolation from a finite period census.

## 4. An exact dyadic return to a rational limit

**Theorem.** For every integer `k>=1`,

    H_(2^k-1)(T) = 1/Q(T)  modulo T^k.                    (10)

Hence these actual boundary transfers converge coefficientwise to the
period-three series `1/Q`, although their least eventual periods and
their pole orders at `Q` grow without bound.

Let

    E_j(s) = x_(s-j)^s

be the right-moving-frame columns. The known pure-periodicity theorem
gives a period dividing `2^j` for each `E_j`, with no transient. It
also follows directly by induction from

    E_j(s+1) = E_j(s) + (E_(j-1)(s) OR E_(j-2)(s)),
    E_j=0 for j<0, E_0=1.

This is the standard right-diagonal result, not a new claim; see
[Rowland, Lemma 2 and Theorem 1](https://ericrowland.github.io/papers/Local_nested_structure_in_rule_30.pdf).

Put `N=2^k` and write `s=N/2+h` in (1). Finite propagation and the
coordinate change `v_d(s)=E_(2s-d)(s)` give exactly

    H_(N-1)(T) = (1+T)^(N/2-1)
       * sum_(h>=0) [E_(2h)(N/2+h)
                       + T E_(2h+1)(N/2+h)] q(T)^h.      (11)

Modulo `T^k`, only right-column indices `j<k` contribute. Their
periods divide `N/2=2^(k-1)`. They can therefore be evaluated at time
`h` instead of `N/2+h`. At that time, finite support and the left
edge give

    E_(2h)(h)=1,        E_(2h+1)(h)=0.

The sum in (11) is consequently congruent to `1/(1+q)` modulo `T^k`.
Finally,

    (1+T)^(N/2-1) = (1+T^(N/2))/(1+T)
                  = 1/(1+T) modulo T^k,

because `N/2>=k` for `k>=1`. Thus (11) is congruent to
`1/((1+T)(1+q))=1/Q`, proving (10).

## 5. Where the center information resides

The full center series satisfies `C=C_D modulo T^(D+2)`. Combining
this with (2) and (10) gives the further exact identity

    P_(2^k-1)(T) = C(T) + 1/Q(T)  modulo T^k.             (12)

Thus the polynomial correction, which only alters a finite initial
part at each fixed width, retains successively longer portions of the
unknown center sequence as the width grows. Treating it as negligible
in a growing-width limit would discard the target information.

This does not prove that `C_D` has a rational limit: its limit is the
unknown `C`. The rational-return theorem concerns `H_D`, and (12)
explicitly displays their difference. It does rule out a proof that
infers a nonrational coefficientwise limit of `H_D` merely from its
unbounded pole orders, their noncancellation within each transfer, and
compatibility with the actual Rule 30 histories: (10) satisfies all
three premises and has a rational limit. It does not rule out an
argument that additionally controls `P_D` and hence the limit of `C_D`.

The remaining P1 task is to prove nonrationality of `C` while retaining
the correction (12), or equivalently to control the compatible interior
source response identified in the directed-wave report. No such
nonrationality or asymptotic density estimate is obtained here.

## 6. Verification and scope

The [exact-algebra checker](verify_polar_transfer.py) verifies the
involution, its norm identity by comparing the coefficients of the
formal variables `A,B`, the three nonzero leading coefficients over
F_4, and directed rational examples with transients. It rejects the
altered transfer with coefficient one in place of `1/T`.

It also checks the rational congruence after the proved right-edge
periodicity reduction in (11). It does not rerun any Rule 30 trajectory,
diagonal-period search, or earlier wave checker. The all-width and
all-`k` conclusions are the written proofs above; the finite checks
are recorded in [polar_verification.json](polar_verification.json).
