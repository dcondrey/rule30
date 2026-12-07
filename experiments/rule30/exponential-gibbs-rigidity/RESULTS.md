# Exponential-memory Gibbs rigidity from quantitative width peeling

**Status: complete written proof, with a finite independent checker for the
local estimates.** Rule 30 has no nonfair invariant Gibbs measure admitting
one of the sufficiently rapidly decaying potentials specified below. The
constants are sufficient, not optimal. P1, P2, and P3 remain open.

## Claim card

**Exact theorem:** let f be a real one-sided potential on the binary full shift, with variations v_M bounded by C rho^M for some rho<1/25. If its Gibbs measure is invariant under Rule 30, its Hamiltonian is trivial and the measure is fair Bernoulli. Neither spatial stationarity nor full support is required as an additional hypothesis; the proof applies to any invariant Gibbs measure of the stated class. This is not a theorem identifying singleton empirical measures.

Domain: the actual Rule 30 map on the whole binary spatial full shift, and Gibbs potentials with an explicit uniform tail bound. Infinite memory is allowed. The proof does not select a widest interaction of f. Instead it quantitatively controls each finite truncation and sends the truncation width to infinity.

Closest results: the retained [additive-width-growth theorem](../additive-width-growth/RESULTS.md) proves strict width growth for every nonzero finite-range functional; [finite-memory Gibbs rigidity](../markov-gibbs-rigidity/RESULTS.md) applies it to all finite-order Markov measures. Catalog-wide searches for Gibbs/summable/exponential memory/variation decay did not locate this quantitative peeling lemma. The positive external input is Kari–Taati, Statistical Mechanics of Surjective Cellular Automata (2015), Corollary 10: an invariant Gibbs measure for a summable-variation potential forces conservation of its Hamiltonian. The exact input is [Kari and Taati, Corollary 10](https://link.springer.com/article/10.1007/s10955-015-1281-2), applied to the binary full shift. The proof below supplies the additional infinite-width estimate; that estimate is not an assertion of the cited paper.

What is different: a width-uniform defect estimate replaces the nonexistent maximal interaction width of an infinite potential. A naive fixed-width test domain costs a factorial. Shrinking the test interval after each peel gives the constant factor 25 instead.

Decisive controls: width-one mass gives defect `2c`; the endpoint density requires both endpoints occupied, so it has at most two and four anchors on the two smaller test rows. Rule 210 has the same real endpoint-width argument and an eventually-zero singleton center, showing this invariant-measure classification alone cannot imply singleton P2. The invariant fair-plus-delta mixture lacks continuous nonnull conditional regularity.

## 1. Quantitative finite-width lemma

Let E be a translation-invariant real local additive functional, normalized to vanish on the zero row, with canonical interaction width at most M. For m>=1 and a functional Q of width at most m, set

    delta_m(Q)=max |Q(Fx)-Q(x)|,

where the maximum is over finite binary rows whose support lies in an interval of length at most m+2. Translation invariance makes this a finite maximum up to shift; including the zero row is harmless.

**Peeling lemma.** For m>=2 there is a translation-invariant density q_m of literal width m, with q_m=0 unless both endpoint bits are one, such that

    E_(m-1)=E_m-H_m has width at most m-1,
    H_m(x)=sum_i q_m(x_i,...,x_(i+m-1)),
    ||q_m||_infinity <=4 delta_m(E_m),
    delta_(m-1)(E_(m-1)) <=25 delta_m(E_m).             (P)

Here E_m may already have smaller width, in which case q_m=0.

Proof. Use the [retained canonical Boolean-monomial expansion and endpoint back-solve](../additive-width-growth/RESULTS.md#2-isolating-a-widest-interaction). Group the terms of E_m by their leftmost anchor, with common density h_m. Its endpoint mixed difference is

    D_m(v)=h_m(1,v,1)-h_m(1,v,0)-h_m(0,v,1)+h_m(0,v,0).

The density q_m(a,v,b)=ab D_m(v) is exactly the collection of all width-m terms. Removing it leaves width at most m-1.

For every interior word v, the retained Rule 30 back-solve gives four input rows supported in [-1,m], obtained by varying x_-1=a and x_m=b, with the two rightmost interior inputs zero. Their output window `[0,m-1]` is

    (a XOR sigma, v, b),

for sigma independent of a,b. The mixed difference of E_m(Fx) in a,b therefore equals plus or minus D_m(v). Every other translated summand omits at least one of the two input endpoints. The mixed difference of E_m(x) itself is zero, since the endpoints are m+1 apart. Thus the mixed difference of the conservation defect has magnitude |D_m(v)|. Its four values each have absolute value at most delta_m(E_m), proving ||q_m||<=4delta_m.

For the next test take x with support span at most m+1, not the previous larger test interval. Because q_m requires both endpoints occupied, H_m(x) has at most

    (m+1)-m+1=2

nonzero anchors. The Rule 30 image has span at most m+3, so H_m(Fx) has at most four. Hence

    |H_m(Fx)-H_m(x)|<=6||q_m||<=24delta_m(E_m).

The same x was admitted in the previous test domain, so its E_m defect is at most delta_m(E_m). Subtract and take the smaller-domain maximum to get `25 delta_m`, proving (P).

At width one, E_1(x)=c sum_i x_i. The singleton has one particle and its Rule 30 image has three. Therefore

    |c|<=delta_1(E_1)/2.                              (B)

Iterate (P) from M down to one. Every encountered delta is bounded by 25^(M-1)delta_M(E). For a fixed row x with support span s, a width-m endpoint density contributes at most (s-m+1)_+||q_m||. Summing m>=2 and using (B) gives

    |E(x)| <= [2s(s-1)+s/2]25^(M-1)delta_M(E)
           <= 2s^2 25^M delta_M(E).                   (Q)

This holds for every M>=1 and every finite x; s need not be at most M. The zero row is immediate. The constants are sufficient and not claimed optimal.

## 2. Infinite one-sided potentials and truncation error

Let f:{0,1}^Z->R depend only on coordinates i>=0. Define

    v_n=sup{|f(x)-f(y)|:x_i=y_i for 0<=i<n},

and suppose sum_(n>=1)v_n<infinity. Set

    f_M(x)=f(x_0,...,x_(M-1),0,0,...),
    r_M=f-f_M,
    E_f(x)=sum_i [f(sigma^i x)-f(0)]

for finite rows. The energy is absolutely convergent. If x has support in [0,s-1], then

    |E_(r_M)(x)| <= (s+M-1)v_M + sum_(n>=M)v_n.        (T)

Indeed for anchors -M+1,...,s-1 the pointwise truncation error is at most v_M, and there are s+M-1 of them. At an earlier anchor -n, n>=M, the first n inputs are zero, f_M=f(0), and the error is at most v_n. Anchors to the right of s-1 contribute zero. Since the variations are nonincreasing and summable, M v_M tends to zero: the last half of the first M tail indices bounds (M/2)v_M. Thus (T) also proves E_(f_M)(x)->E_f(x).

Assume H_f is conserved under F. In particular E_f(Fx)=E_f(x), since F(0)=0. If x has span at most M+2, Fx has span at most M+4. Applying (T) to both rows gives

    delta_M(E_(f_M)) <= (4M+4)v_M +2 sum_(n>=M)v_n
                      =:epsilon_M.                  (E)

Therefore (Q) proves E_f(x)=0 for every finite row whenever

    liminf_(M->infinity) 25^M epsilon_M=0.             (C)

Taking a subsequence is sufficient because E_(f_M)(x)->E_f(x) along the full sequence. In particular (C) holds if

    v_M<=C0 rho^M with 0<=rho<1/25.                    (EXP)

It also holds at suitable faster-decaying critical tails, for example v_M=O(25^-M M^(-1-epsilon)). Ordinary exponential decay with unspecified rate is NOT proved sufficient here.

## 3. From finite rows to arbitrary finite-difference pairs

For x,y differing only on a finite set D, define

    H_f(x,y)=sum_i[f(sigma^i x)-f(sigma^i y)].

The sum is absolutely convergent. The case x=y is immediate; otherwise put a=minD and b=maxD. For i>b there is no contribution, because f only reads the future. For i<a, the two shifted configurations agree in their first a-i bits, so the summand is bounded by v_(a-i). The remaining indices a,...,b are finite.

Truncate x,y identically to zero outside [-R,R], with R containing D. The truncated pair differs only on D. Its Hamiltonian equals the difference of its two zero-normalized finite-row energies, hence is zero by section 2. Each summand converges to the original summand by continuity of f, and the just-displayed summable bound is uniform in R. Dominated convergence therefore gives H_f(x,y)=0.

Thus condition (C) forces a conserved Hamiltonian to be trivial, not merely its restriction to finite rows.

## 4. Invariant Gibbs corollary and scope

Rule 30 is surjective on the binary full shift by left-permutive back-solving; that full shift is strongly irreducible. The exponential bound implies summable variations. Kari–Taati Corollary 10 therefore applies to any invariant Gibbs measure for H_f and yields conservation of H_f. Sections 1–3 make it zero. A Gibbs measure for the zero Hamiltonian has uniform conditional distributions on every finite set, so it is exactly fair Bernoulli.

**Conclusion.** Every Rule 30-invariant Gibbs measure admitting a one-sided real potential satisfying (EXP), or the more general criterion (C), is fair Bernoulli. In particular it includes every spatially stationary Gibbs measure of this regularity. Infinite memory is permitted. Fair Bernoulli itself satisfies the condition via a constant potential.

This is a sufficient rate criterion, not an optimal threshold and not a statement that all invariant Gibbs measures are fair. No assumption or claim is made that a singleton temporal or spatial empirical limit has such a Gibbs potential. The theorem therefore removes the finite-memory restriction for a concrete infinite-memory class without establishing P2.

## 5. Two-sided version

For a potential with summable symmetric variations

    w_n=sup{|f(x)-f(y)|:x_[-n,n]=y_[-n,n]},

truncate to [-n,n], of literal width M=2n+1. For a finite row of span s, the residual energy is bounded by

    (s+2n)w_n +2 sum_(k>=n)w_k.

There are s+2n nearby anchors; each far side is bounded by the displayed variation tail. On the width-M defect test s<=M+2=2n+3, the two row errors give

    delta_M <=(8n+8)w_n +4 sum_(k>=n)w_k.

The same peeling estimate now proves triviality if 625^n times this quantity tends to zero along a subsequence. In particular w_n<=C0 rho^n with rho<1/625 suffices. The finite-row to arbitrary-pair passage also remains valid: for an anchor at distance d from the finite difference set, the two shifted rows agree on radius d-1, so its Hamiltonian summand is bounded by w_(d-1). This gives a summable bound on both spatial tails and the same dominated-convergence argument. This is the same conservative width-based estimate expressed in symmetric radius, not a competing sharp threshold.

## 6. Controls

The invariant mixture theta delta_(0^Z)+(1-theta)beta_(1/2), 0<theta<1, is full-support but is not a counterexample. Given n zeros of the past, its next-one conditional probability is

    ((1-theta)2^(-n-1))/(theta+(1-theta)2^-n) ->0,

whereas a past containing a one identifies the fair component and gives 1/2. There is no continuous nonnull version of this g-function. More directly, conditional on the entire exterior being zero (positive mixture probability), the origin is deterministically zero, which cannot be a Gibbs conditional for a finite-valued continuous summable potential.

The retained [Rule 210 endpoint construction](../additive-width-growth/CONTROL-210.md) has the same width-m extraction for m>=2, hence the same factor 25. Its singleton image has two particles, so the width-one bound is |c|<=delta_1 instead of delta_1/2; inequality (Q) with 2s^2 still holds. Surjectivity and quiescent zero also hold. Therefore the same sufficient-rate Gibbs classification applies to Rule 210, whose actual singleton center is eventually zero. This verifies that the measure-regularity-to-singleton bridge is a substantive additional hypothesis, not supplied by this rigidity proof.


## 7. Genuinely infinite interactions and a fair control

Fix `0<rho<1/25` and consider

    f(x)=sum_(k>=1) rho^k x_0 x_k.

Its variations satisfy `v_M<=rho^M/(1-rho)` for every `M>=1`. It is
not merely a finite-range density written as an infinite sum: the mixed
finite-row energy at sites zero and n is exactly `rho^n` for every
`n>=1`. Nevertheless it is not conserved. The singleton has energy zero,
whereas its Rule 30 image has three ones at `-1,0,1`, and therefore
energy `2rho+rho^2>0`. This gives a nonlocal potential inside the theorem's
regularity class that fails precisely its conservation requirement.

For a positive control, put `u(x)=sum_(k>=1)rho^k x_k` and
`f=u-u o sigma`. This is an infinite-range density with the same
exponential rate, but its Hamiltonian is zero. Finite partial spatial
sums telescope; on a finite-difference pair their endpoint terms tend
to zero by continuity. The Gibbs specification is therefore uniform,
as required. Infinite literal range is not the same as a nontrivial
Hamiltonian.

## 8. Consequence and exact remaining singleton obligation

The temporal empirical measures of the singleton are

    nu_T=(1/T)sum_(t=0)^(T-1) delta_(F^t(delta_0)).

Every weak accumulation point is F-invariant, by the usual endpoint
telescoping of continuous test functions. If every such accumulation
point is Gibbs for some potential satisfying the one-sided criterion (C),
or its bilateral counterpart, the theorem makes every accumulation point
fair Bernoulli. Then `nu_T` converges to that measure and its coordinate-zero
average tends to one-half, proving P2. No spatial-stationarity assumption
is needed for this implication.

The same conditional convergence also gives temporal normality: by the
retained [fresh-left triangular ensemble theorem](../../../docs/rule30/AUDIT/AUDIT-rule22-sparse-sector-and-ensemble.md),
under fair Bernoulli spatial input each length-k center trace word has
probability `2^-k`. Its indicator depends on a finite spatial cone and is
continuous, so convergence of `nu_T` gives every such word frequency
`2^-k` along the singleton trace, hence P1 as well as P2.

The unproved premise is this Gibbs regularity of the actual empirical
limits. It includes conditional-probability regularity and a quantitative
tail rate, not merely continuity of the cellular automaton or apparent
randomness of a finite prefix. The sufficient premise is stronger than
density one-half, and other P2 routes can bypass it. The theorem alone
does not establish any convergence rate or singleton cancellation bound.

## 9. Verification

```bash
uv run --no-project python experiments/rule30/exponential-gibbs-rigidity/verify.py
```

The standalone checker uses the numbered Rule 30 truth table to verify
the endpoint back-solve at small widths, audits the endpoint anchor counts
and peeling inequality on explicit rational canonical functionals, and
checks the width-one mass base. Exact rational infinite-interaction and
coboundary controls are evaluated from their closed formulas. The
all-width factor 25 and infinite-tail conclusions rest on the written
proof, not on extrapolation from these finite checks. No trajectory
census or numerical entropy estimate is used.
