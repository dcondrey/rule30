# A nondoubling singleton prepend refills the Newton defect

Date: 2026-09-27. **Exact finite counterexample to a proposed scalar
potential. P1, P2 and P3 remain open.**

## 1. Target and exact counterexample

The [longer-zero-cycle question](RESULTS.md#6-longer-zero-cycles-exact-block-identity-and-remaining-target)
would close the sofic rigidity argument for zero cycles of lengths at most
two if every nonzero finite island had arbitrarily late pairs of consecutive
prefix-period doublings. The retained three-prefix holonomy lemma excludes
three consecutive doublings; it does not force pairs to recur.

Consider `G=sigma F`, so `(Gx)_i=x_i XOR(x_(i+1) OR x_(i+2))`, and the
actual finite right tails

\[
 z_n=0^n1\,0^\infty,\qquad a_n(t)=(G^t z_n)_0.
\]

Let `P_n` be the least period of the **whole right tail**. Expand its leading
temporal column in the binomial basis over `F_2`:

\[
 a_n(t)=\sum_{k=0}^{P_n-1}b_{n,k}\binom tk\pmod2,
 \quad d_n=\max\{k:b_{n,k}=1\},\quad
 \delta_n=P_n-1-d_n.
\]

All finite-tail periods are powers of two. The binomial expansion is exact
for all time: Lucas's identity makes each basis sequence with index below
`P_n` periodic with period dividing `P_n`, and the first `P_n` values determine
its coefficients. The degree here is the largest **binomial index**, not
algebraic degree in the binary digits of time and not a computational bound.

**Exact refill counterexample.** One zero prepend gives

| Tail | Least whole-tail period | Leading-column degree | Defect |
|---|---:|---:|---:|
| `z_20` | 256 | 255 | 0 |
| `z_21` | 256 | 254 | 1 |

Thus `P_21=P_20` but `delta_21>delta_20`. These are realizable finite
singleton tails, not freely prescribed temporal driver sequences.

## 2. Why this defeats the candidate potential

The attempted nonrefill claim was `delta_(n+1)<=delta_n` at every
nondoubling prepend. Its proposed use was the following local calculation.
If a tail of period `P>1` and nonconstant leading-column degree `d` first
doubles on a prepend, the new leading degree is `P`. On the next prepend
the leading degree is `P+d+1`: the new highest temporal bit multiplies
`1+a(t)` in the OR driver, and discrete integration raises the binomial
index by one. If this second prepend does not double, its defect is
`P-2-d`, one less than the original defect `P-1-d`.
The nonconstancy condition holds for every finite tail with `P>1`: a
constant leading column forces the next two columns identically zero by
its `G` update equation. Their equations propagate zero through the
entire strict right tail, which would make the full tail have period one.

Consequently, if no refills occurred between doublings, infinitely many
isolated doublings would repeatedly decrease a nonnegative defect. Together
with the retained unbounded-period theorem, that hypothetical estimate would
force arbitrarily late adjacent doublings. The table disproves exactly the
needed nonrefill estimate. It neither disproves adjacent doublings at
arbitrarily late depths nor excludes a different coupled potential.

## 3. Reproducible finite certificate

For the two indicated values of `n` only, encode the finite right tail in
reverse spatial order, so bit `j` represents physical position `n-j`.
Then

\[
 W_0=1,\qquad
 W_{t+1}=\bigl(W_t\mathbin\oplus((W_t\ll1)\lor(W_t\ll2))\bigr)
             \bmod 2^{n+1},\qquad
 a_n(t)=\operatorname{bit}_n(W_t).
\]

The strict right zero suffix stays zero, and `G` uses no input from the
left of the observed right tail. These `n+1` bits therefore form the entire
autonomous nonzero part of that right tail, rather than a sampled projection.
The checker independently applies the numbered Rule 30 table at every site
and compares it with this integer recurrence. For both tails it finds the
first full-state return exactly at 256. The coefficients are obtained from
the complete period by the subset transform
`b_k=XOR_(j subseteq k) a_n(j)`. The coefficient lists at indices 250 through
255 are respectively `010111` and `111010`, giving the displayed degrees.
Full-state return and absence of earlier returns certify the periods;
neither period nor degree is extrapolated from an incomplete prefix.

The duplicate-work comparison used the full catalog's period-doubling,
holonomy, consecutive-doubling and odd-weight records. The only new retained
claim is this counterexample to nonrefill. No additional depth or seed census
is part of the certificate.

```sh
uv run --no-project python experiments/rule30/invariant-sofic-zero-rigidity/verify_newton_defect_refill.py
```

The receipt `newton_defect_refill_verification.json` fingerprints this report
and checker and records the two full-period trace hashes and exact results.
