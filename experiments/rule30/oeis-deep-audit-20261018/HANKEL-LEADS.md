# Hankel and apwenian leads: an exact transfer obstruction

Reviewed October 18, 2026. **No new Rule 30 nonperiodicity, balance or query-work
theorem is established.** The useful result is an exact obstruction to a
tempting Hankel strategy: a published completion gives every binary sequence
perfect linear complexity, while preserving its automaticity and its possession
of a uniform sublinear query algorithm. Its Hankel nonvanishing therefore
cannot certify those properties of the input.

## 1. Existing interface, retained rather than rediscovered

Write `c_n = F^n(delta_0)(0)` and `C(z)=sum c_n z^n` over F_2. The current
state document and `experiments/rule30/hankel-lift/RESULTS.md` already give:

- P1 is equivalent to unbounded actual Hankel rank, hence to irrationality of
  C over F_2(z). A finite determinant or continued-fraction profile proves no
  unbounded-rank statement.
- The marked determinant bound is `rank H_N(c) >= N - nu_N/2`, provided the
  marked polynomial is nonzero. A bound making the right side unbounded is
  still missing. Rule 190 defeats inference from infinite marked rank.
- The source-basis congruence is exact:
  `H_(N+1)(c) ~ diag(1,S_N)`, with
  `S_N(i,j)=m_(i+j)+m_|i-j|+m_i m_j`. It supplies no rank lower bound.
- Continued-fraction computations already exist; another finite degree profile
  would repeat `r30-p3p-hankel-continued-fraction-random-null`.

Relevant catalog anchors are `r30-hl-marked-determinant-rank-bound`,
`r30-hl-source-formula-rule190-control`, `r30-hl-source-basis-congruence` and
`r30-hl-marked-source-basis`. The October 4 literature note already mentions
apwenian criteria and number walls. This audit examines their exact hypotheses;
it does not claim to discover those subjects.

## 2. OEIS entries and the theorem behind them

| Entry | Exact object | What would have to transfer |
|---|---|---|
| [A036987](https://oeis.org/A036987) | `r_n=1` exactly at `n=2^k-1`, starting at n=0 | Its dyadic moment identities, rather than a matching prefix |
| [A035263](https://oeis.org/A035263) | Period doubling; OEIS starts at 1, so use `p_n=A035263(n+1)` | Its substitution recurrences for the actual moments |
| [A265025](https://oeis.org/A265025) | Integer Hankel determinants of that period-doubling sequence | A determinant identity or rank-preserving map to actual center moments |
| [A274186](https://oeis.org/A274186) | Hankel determinants of its complement | The changed initial moment and zero determinants must be retained |
| [A331838](https://oeis.org/A331838) | Counts of a specified family of apwenian series | Enumeration of comparators gives no identity for C |

For a binary sequence b with b_0=1, Guo–Han–Wu prove

\[
\det H_N(b)=1\text{ in }\mathbb F_2\quad\forall N\ge1
\quad\Longleftrightarrow\quad
b_n=b_{2n+1}+b_{2n+2}\quad\forall n\ge0.
\tag{A}
\]

See [*Criteria for apwenian sequences*, Theorem 1.5](https://arxiv.org/html/2001.10246v5).
Allouche–Han–Niederreiter identify this with perfect linear complexity, with
the required indexing shift, in [Theorem 9](https://arxiv.org/html/2008.12160).
This is a sufficient *all-moment identity*, not a criterion based on large
finite linear complexity. The actual Rule 30 center is already known not to
satisfy (A): its third leading determinant vanishes. Retrying that failed
all-orders premise is not a research lead.

The period-doubling determinant formulas have a separate primary source:
[Fokkink–Kraaikamp–Shallit, Theorems 1–2](https://arxiv.org/html/1511.06569).
Their morphic block identities are essential hypotheses. No such identities
for the actual Rule 30 center have been established here.

## 3. A global obstruction: perfect Hankel rank can be manufactured

The following completion is the published selector bijection `phi_2` in
Allouche–Han–Niederreiter, Remark 10. For an **arbitrary** input c, define

\[
u_0=1,\qquad u_{2n+1}=c_n,\qquad u_{2n+2}=c_n+u_n.
\tag{B}
\]

Its children sum to u_n, so (A) gives `det H_N(u)=1` for every N. Neither the
Rule 30 local rule nor the singleton seed is used. With `U=sum u_n z^n`,
splitting the children into their odd and positive even positions gives the
exact formal identity

\[
U=1+zC(z^2)+z^2C(z^2)+z^2U(z^2)
 =1+z(1+z)C^2+z^2U^2.
\tag{C}
\]

This equation has a unique formal solution: the coefficient at a positive
index depends only on smaller indices. It is a completion of the input,
not a rank-preserving change of its moment basis.

**Rationality is not preserved.** For the identically zero input,

\[
U=1+z^2U^2=\sum_{k\ge0}z^{2^{k+1}-2}.
\]

The support follows by applying `e -> 2e+2` starting at zero. Its infinite
ones have unbounded gaps, excluding eventual periodicity. Yet the input is
constant, and every leading Hankel matrix of U is nonsingular. Thus even a
proved infinite Hankel-rank theorem for a completion of the center would give
no P1 theorem for the center itself.

**Automaticity is preserved.** If C is algebraic over F_2(z), (C) makes U
algebraic. Conversely,

\[
C^2=\frac{U+1+z^2U^2}{z(1+z)}
\]

makes C algebraic whenever U is algebraic. Christol's theorem then gives
automaticity in both directions; this agrees with the cited paper's Remark 13.
In particular, unbounded Hankel rank of U is compatible with a finite automaton.

**Uniform o(n)-work queries are also preserved.** This is a direct application
to the repository's charged multitape model, rather than an additional claim
from the cited paper. Since `c_n=u_(2n+1)`, a sublinear query algorithm for u
gives one for c. The converse follows from the exact recursive query below:

```python
def completed_bit(query_c, n):
    value = 0
    while n:
        parent = (n - 1) // 2 if n & 1 else (n - 2) // 2
        value ^= query_c(parent)
        if n & 1:
            return value
        n = parent
    return value ^ 1
```

Each continuing index at least halves. The work is bounded by
`sum_j T_c(n_j) + O(log^2 n)`, where the actual queried indices satisfy
`n_j <= floor(n/2^(j+1))`.
If `T_c(m)=o(m)`, split the sum at a fixed threshold: above it use
`T_c(m)<=epsilon*m`, whose geometric sum is at most `2*epsilon*n`; below it
only a bounded number of fixed inputs remain. The arithmetic term is o(n).
No advice or precomputed growing table is supplied. Hence this completion
cannot turn its perfect linear complexity into a P3 lower bound.

This is an infinite-domain obstruction, not a finite-prefix comparison.
The classical construction is credited; the query-work deduction spells out
why it does not supply the missing computational separation.

## 4. P2 also needs an independent bridge

The Rueppel sequence has density zero, all leading Hankel determinants odd,
and a logarithmic-work bit query: test whether n+1 is a power of two. Its
formal identity is `R=1+z R^2`.

Period doubling gives the opposite density example. In zero-based indexing,
`p_n=1` exactly when `v_2(n+1)` is even. The density of ones is therefore
`sum_(j>=0) 2^(-2j-1)=2/3`, while (A) holds and all leading Hankel determinants
are odd. The recursion or valuation formula also gives a logarithmic-work
query. Thus perfect linear complexity alone implies neither balance nor a
linear-work query lower bound. These are controls for an inference, not Rule
30 results.

## 5. A precise hypothesis that would transfer to the real moments

**Rational-correction lemma.** Suppose an explicitly proved rational series
`R(z)` makes `B=C+R` satisfy `b_0=1` and (A). If its Hankel rank is r, then

\[
\operatorname{rank}H_N(c)\ge
\operatorname{rank}H_N(b)-\operatorname{rank}H_N(R)\ge N-r.
\]

This follows from matrix rank subadditivity and proves P1. More generally,
an explicit nonsingular comparison matrix plus an error of rank r_N would
suffice along any unbounded orders with `N-r_N` unbounded. The error must be
bounded for the **actual** moments or the actual S_N from Section 1.

There is a concrete necessary test for rational correction. Define the dyadic
defect `delta(c)_n=c_n+c_(2n+1)+c_(2n+2)`. Since dyadic sections and shifts
preserve rationality over F_2, (A) for C+R would imply
`delta(C)=delta(R)` is rational. No rational R, all-n defect identity, or
bounded-rank error for Rule 30 was found. The selector construction (B)
establishes none of these hypotheses. This conditional lemma is a possible
transfer contract, not an asserted advance on the open rank bound.

## 6. Newer determinant recursions do not remove the hypothesis

[Sobolewski–Ulas, *Hankel determinants of weighted binary sums of digits*
(2026), Sections 3–4](https://arxiv.org/html/2607.09376) give exact recursions
for sequences with an additive binary-digit representation. Such a
representation forces the disjoint-digit mixed difference to vanish. Even an
affine F_2 version requires `c_0+c_1+c_2+c_3=0`, which the actual center
violates. Moreover their displayed rational recursions use division by two;
they cannot be specialized directly to characteristic two without first
establishing an integral identity. This is not a general nonlinearity theorem.

[Guo–Han, *On a family of automatic apwenian sequences* (2025)](https://irma.math.unistra.fr/~guoniu/papers/p120autoapw.pdf)
extends the comparator classifications. It provides no relation between those
families and the Rule 30 adjacent-11 source field. Classification of more
automatic sequences therefore leaves the same missing physical identity.

**Disposition:** retain the exact rational-correction/rank-error contract and
the selector nontransfer proof. Do not start another Hankel prefix sweep,
rename the completion as a Rule 30 invariant, or infer a prize result from
the comparator determinants. No closing transfer was found.

Source locators, review levels and dates are in `sources-hankel.json`.
