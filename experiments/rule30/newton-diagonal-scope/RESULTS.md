# Newton support permits arbitrary diagonals

**Status: written all-index proof with independent finite controls.** The
construction below falsifies a support-and-strip-period inference, not an actual
Rule 30 claim. It establishes no prize result.

## Claim card

Candidate: singleton finite-cone support plus the pure dyadic periods of right-edge columns force unbounded temporal Hankel rank on the center diagonal, perhaps because some expanding column pole survives diagonal extraction.

Domain retained in the initial relaxation: an array E_j(t) of binary entries for j,t>=0, singleton initial row, E_j(t)=0 for j>2t, exact expanding edges, pure period dividing2^j for columnj, and arbitrarily large fixed-prefix agreement with the actual orbit. The desired conclusion must exclude every eventual period and onset, not only pure periodicity.

Closest results: [the polar-transfer report](../one-way-rise-wave/RESULTS-POLAR-TRANSFER.md) already gives actual compatible boundary transfers with unbounded poles and a rational dyadic limit. Its transient corrections retain the unknown center. [Rule 90 and Rule 210](../additive-width-growth/CONTROL-210.md) give finite-origin controls with a rational center. The [earlier rationality report](../../../docs/rule30/RESULTS-followup/RESULTS-followup-rationality-obstruction.md) records the nonclosing correlation hierarchy. Catalog searches for Newton/binomial basis, Mahler, arbitrary diagonals, support gaps and Hankel diagonal interpolation found no exact diagonal-extension statement below; this is not a literature-priority claim.

Different test: retain the full finite-origin cone and even the entire actual left half-plane, then ask whether these support and column-period hypotheses alone constrain the diagonal. No period census or rank measurement is required. The outcome is an exact arbitrary-diagonal extension, identifying the coefficient recurrence that the relaxation loses.

## 1. Exact Newton coefficients for the actual Rule30 array

Let E_j(t)=x_(t-j)(t), with E_j=0 for j<0. The exact update is

    E_j(t+1)+E_j(t)=E_(j-1)(t)+E_(j-2)(t)
                       +E_(j-1)(t)E_(j-2)(t)       over F2.

For j>=1, E_j has pure period dividing2^j. It therefore has a unique finite expansion

    E_j(t)=sum_(k=0)^(2^j-1) a_(j,k) binom(t,k) mod2.

Uniqueness can be seen either from the unit lower-triangular evaluation
matrix at times `0,...,2^j-1`, or from the binary monomial basis. The
binomial functions are the binary monomials of t: factorization of
(1+z)^t into the factors (1+z^(2^r)) proves that binom(t,k) is the product
of the time bits selected by the bits of k. Consequently

    binom(t,r)binom(t,s)=binom(t,r OR s) mod2,
    Delta binom(t,k)=binom(t,k-1) mod2.

The actual Rule30 Newton array satisfies the exact triangular recurrence

    a_(j,k+1)=a_(j-1,k)+a_(j-2,k)
             +sum_(r OR s=k) a_(j-1,r)a_(j-2,s),       (N)
    a_(j,0)=[j=0].

This is an elementary coordinate derivation from the [retained right-front
Rule 30 update and pure-period theorem](../quarter-wave-global-energy/RESULTS.md#2-right-front-dynamics-and-completion-of-time), together with Pascal’s identity and the displayed binomial-product identity. No novelty or
priority claim is made for this coefficient recurrence. The sum is finite
because r,s<=k. Initial zero values before the first
birth give a_(j,k)=0 for k<ceil(j/2), and the first-birth coefficient is1
for every j>=1. For even j=2m this is the actual left edge at time m;
for odd j=2m-1 it is the next left-edge cell, which is one from its birth.

Thus (N), not merely triangular support, contains the Rule30 interaction.
The center is

    c_t=sum_(k subseteq t) a_(t,k).

At t=2^m+s with 0<=s<2^(m-1), the lower indices k<=s vanish by the
support gap, leaving

    c_(2^m+s)=sum_(r subseteq s) a_(2^m+s,2^m+r).       (D)

The surviving coefficients lie near j=k, strictly inside the allowed
wedge j<=2k. The forced first-birth coefficients lie near j=2k and do not
supply a unique surviving term in (D).

## 2. Arbitrary-diagonal extension theorem

Let E be the actual singleton right-frame array, fix N>=2, and prescribe
any binary sequence b_j for j>=N. Define

    Etilde_j(t)=E_j(t)                         for j<N,
    Etilde_j(t)=E_j(t)+(b_j+c_j)binom(t,j)      for j>=N,

with addition modulo2.

Then all the following hold.

1. Etilde_t(t)=b_t for every t>=N, while the earlier center prefix is
   unchanged. Hence the center tail can be chosen with any desired period
   or onset, including an eventually-zero tail.
2. Every full row before time N is unchanged: binom(t,j)=0 when j>t.
3. The initial row remains the singleton, and Etilde_j(t)=0 for j>2t.
   In fact every cell with j>t is unchanged, so the entire physical left
   half x_i(t), i<0, agrees with the actual Rule30 orbit for all time.
4. The complete right-front prefix j<N is unchanged for all time.
5. Every fixed column j>=1 still has pure period dividing2^j; column zero
   stays constant. Indeed,
   binom(t,j) mod2 has period dividing the least power of two strictly
   larger than j, and that power divides2^j for j>=1.
6. Both expanding support edges are unchanged. The first-birth values
   Etilde_(2m)(m)=Etilde_(2m-1)(m)=1 remain exact, including m=1 because
   N>=2. The first-birth support gap is unchanged as well.
7. Column periods and their F2 pole orders remain unbounded. The first
   one of column j occurs at m=ceil(j/2), so any pure period exceeds m.
   Equivalently, its largest nonzero Newton index is at least m. Since
   sum_t binom(t,k)z^t=z^k/(1+z)^(k+1), the unique largest Newton index
   gives a pole of order at least m+1 at z=1 over F2. Over C the fixed
   columns have simple root-of-unity poles; their unbounded minimal
   dyadic periods require primitive poles of unbounded root orders.

**Proof.** At `t=j`, the inserted binomial equals one, so the new diagonal
is `c_j+(b_j+c_j)=b_j`. If `j>t`, that binomial is zero. This proves the
unchanged initial rows, the physical left-half agreement, and the finite
cone assertion. The definition itself protects every fixed column `j<N`.

For an altered column `j>=N>=2`, let `ell` be the binary length of `j`.
The binary-monomial formula shows that `binom(t,j)` depends only on the
lowest `ell` time bits. Its period therefore divides `2^ell`, which divides
`2^j` because `ell<=j`. Adding it to the original column preserves the
stated pure-period bound. At the first-birth time `m=ceil(j/2)`, one has
`m<j` whenever `j>=2`, so the inserted term is zero. Column one is
protected by `N>=2`; column zero is protected as well. All earlier zeros
and both expanding support edges are therefore unchanged.

For any `j>=1`, if the new column had pure period `P<=m`, its one at time
`m` would imply a one at the earlier nonnegative time `m-P`, contrary to
the first-birth zeros. Hence its least pure period exceeds `m`. Its finite
Newton expansion has coefficient one at index `m`, by lower triangularity,
so its largest nonzero index `D` is at least `m`. In the generating function
over F2, the term `z^D/(1+z)^(D+1)` has a pole of order `D+1`, and every
other term has strictly smaller order. The highest pole cannot cancel.
Over C, a binary column of least period `2^h` has a generating function
with denominator dividing `1-z^(2^h)`. If it had no primitive `2^h` root
as a pole, its reduced denominator would divide `1-z^(2^(h-1))`, which
would give the smaller pure period. Thus root orders are unbounded as
well. No trajectory measurement is involved. QED.

The construction uses the actual `c_j` as mathematical constants; it is
not asserted to be an efficient algorithm.

This addresses a different support-only inference from the rational limit of
strip transfers: the full diagonal itself is arbitrary, even though the initial
cone, whole actual left half-plane, any specified finite right-front strip,
and unbounded fixed-column poles are retained.

It is deliberately not a Rule30 space-time diagram. The local equations
can fail at the center-left seam and in the altered right region. All
local equations at physical sites i<=-2 remain true because those cells
and all three predecessors are unchanged. This does not construct an
actual periodic center or refute P1.

## 3. Small decisive control and lost recurrence

Choose N=2 and b_j=0 for every j>=2. The first changed actual center bit
is c_3=1. Actual E_3(t)=binom(t,2) mod2; the modified column is

    Etilde_3(t)=binom(t,2)+binom(t,3) mod2.

The actual earlier columns are E_1(t)=E_2(t)=t mod2. At (j,k)=(3,2),
recurrence (N) forces a_(3,3)=0, since a_(2,2)=a_(1,2)=0 and the
product of the two k=1 monomials has OR-index1, not2. The modified
coefficient is1. This is the exact first failed dynamical obligation,
not a hidden failure of finite-origin support or strip periodicity.

Rule90 and Rule210 are additional actual-CA controls, with the latter
already sharing nonlinear local interaction-width growth. The arbitrary
extension also preserves mandatory Rule30 nonlinear activity throughout
the actual left half-plane, so edge-source activation alone is insufficient.

## 4. Remaining proof obligation

A successful Hankel or generating-function route must use (N), or an
equally strong retained part of the nonlinear intercolumn dynamics, to
exclude every rational diagonal. The first-birth support gaps do not force
an infinite determinant: arbitrary diagonal tails are compatible with them.
Nor does noncancellation of each fixed-column pole survive diagonal
extraction under these hypotheses, over either F2 or C.

Formula (D) localizes a possible further attack to the coefficients near
j=k at dyadic temporal blocks. No noncancellation invariant for that region,
no determinant recursion with a nonzero initial condition, and no uniform
bound on allowable rational diagonal rank has been derived. Simply requiring
unbounded diagonal rank again would restate P1. This particular support-only
bridge is therefore rejected; the full nonlinear Newton route remains open.


## 5. Verification and reproducibility

```bash
uv run --no-project python experiments/rule30/newton-diagonal-scope/verify.py
```

The checker verifies the binomial product identity on 512 complete small
triples, compares scalar physical-coordinate Rule 30 with packed right-frame
evolution through time eight, and checks three prescribed diagonal tails
on that finite control. It independently obtains Newton coefficients by
finite differences and checks the first altered coefficient against (N).
It also verifies the exact first seam failure and rejects extending the
unchanged-equation claim to physical site -1. These finite controls do not
stand in for the all-index proof in section 2. In particular no Hankel-rank,
large-period, or growing-prefix measurement is used to claim nonrationality.
