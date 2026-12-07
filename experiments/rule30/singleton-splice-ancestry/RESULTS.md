# Singleton ancestry does not give a monotone splice resource

Date: 2026-09-27.

The actual singleton orbit supplies more ancestry than the retained
arbitrary-row reset counterexamples. Nevertheless, joining the older left
half to the newer right half does not preserve that ancestry. A uniform
bound below quantifies the ancestry lost by this join. Two exact singleton
controls then refute the proposed decreasing front or coupled ancestry
resources, including the version corrected for unavoidable age growth.

These are statements about actual singleton rows and short matching center
prefixes. They do not give an eventually periodic singleton trace or exclude
every history-dependent amortized argument. P1, including arbitrary period
and onset, remains open.

## 1. Actual-orbit domain and the point-source identity

Let `F` denote Rule 30 and `x^t=F^t(delta_0)`. Fix arbitrary integers
`t>=0` and `p>=1`, and put `a=x^t`, `b=x^(t+p)`. Their support endpoints
are `[-t,t]` and `[-t-p,t+p]`. Write

```text
delta_t(i) = a_i XOR b_i,
l_t = min {j>=1 : delta_t(-j)=1}.
```

The different left edges ensure that `l_t` exists. When the positive
discrepancy set is nonempty, write its nearest distance as `r_t` and put
`A_t=l_t-r_t`.

Define two finite splices, retaining their exact observation point:

```text
H_t(i) = a_i for i<=0,  b_i for i>=1;
K_t(i) = b_i for i<=0,  a_i for i>=1.                 (1)
```

Their endpoint pairs are `(-t,t+p)` and `(-t-p,t)`, respectively. Each
has width `2t+p+1`.

**Point-source identity.** If `a_0=b_0=C_t`, then

```text
e_t = (1-C_t)*(a_1 XOR b_1),
H_(t+1) = F(H_t) XOR e_t*delta_0,
K_(t+1) = F(K_t) XOR e_t*delta_0.                    (2)
```

Only the update at zero can differ from the selected original trajectory.
At site one its left input is the common center, so the entire positive
half updates correctly. At zero,

```text
F(H_t)_0 XOR a'_0
  = (C_t OR b_1) XOR (C_t OR a_1)
  = (1-C_t)*(a_1 XOR b_1).
```

The calculation for `K_t` is identical. If the next centers also agree,
their original Rule 30 equations imply

```text
e_t = delta_t(-1) = [l_t=1].                         (3)
```

This is the retained gated-defect identity, now specifying the forcing of
both complete splices. The center-one gate suppresses the source; a
center-zero mismatch inserts the same source into both splices.

## 2. A uniform bound on the splice's finite ancestry

For a nonzero finite row `z`, let `d_fin(z)` be its maximum finite
predecessor depth, and define

```text
J(z) = max supp(z)-min supp(z)-2*d_fin(z).
```

The [retained ancestry criterion](../local-manifold-coordinates/RESULTS-CROSS-EXPERIMENT-ORIGIN.md)
gives `J>=0`, `J(Fz)=J(z)`, and `J(x^t)=0`.

**Theorem.** For every `t>=0,p>=1` whose current centers agree,

```text
2*d_fin(H_t) <= t+p-l_t,
J(H_t) >= t+l_t.                                    (4)
```

For the reverse splice, if additionally `t+l_t>p`, then

```text
2*d_fin(K_t) <= t+p-l_t,
J(K_t) >= t+l_t.                                    (5)
```

**Proof.** The [exact rightmost-disagreement transport law](../finite-ancestry-tail/RESULTS.md)
says that the last discrepancy of two finite rows advances one site right
under each update. Thus if both rows have `h` finite ancestors, a last
discrepancy at `b` pulls back to `b-h`.

The last discrepancy between `H_t` and `x^(t+p)` is exactly `-l_t`.
Put `h=d_fin(H_t)`. Endpoint expansion and the splice width give
`h<=t+floor(p/2)<=t+p`, so both rows have `h` finite ancestors. Their
left endpoints are `-t+h` and `-t-p+h`. The latter is a discrepancy,
because it lies strictly left of the former. Consequently

```text
-l_t-h >= -t-p+h,
```

which is the first inequality in (4). Substitution in the definition of
`J` proves the second.

For `K_t`, first suppose its depth were at least `t`. At depth `t` its
support endpoints would be `[-p,0]`, while the older original row has
ancestor `delta_0`. Their last discrepancy would be `-l_t-t`, which cannot
lie left of `-p`. This would require `t+l_t<=p`. Thus the additional
hypothesis in (5) makes `h=d_fin(K_t)<t`. Both rows now have `h`
ancestors; comparing `K_t` with the older row `x^t` gives the same
inequality as above. This proves (5).

In particular, the deficit of `H_t` is at least `t+1` whenever the
current centers agree. Zero ancestral deficit of the original rows does
not transfer to a deficit bounded independently of age for their splice.
The bound is a lower bound, not the upper bound that would close a
period-exclusion argument.

## 3. The candidate resource after removing age growth

The nonnegative residual

```text
Q_H(t)=J(H_t)-t-l_t                                  (6)
```

removes the lower bound forced by (4). Likewise define `Q_K` on the
domain `t+l_t>p`. Under an interval of center agreement, both residuals
are constant at every non-event step. Indeed, (2) then gives ordinary
evolution and constant `J`, while the retained front law gives
`l_(t+1)=l_t-1`.

The concrete attempted bridge was strict decrease of a splice residual,
or a coordinatewise nondecreasing function of the two residuals, at each
accepted cancellation event. Such a nonnegative integer rank would allow
only finitely many events. That would contradict the retained necessity
of infinitely many gated mismatches under an infinite equal-center tail.
It would therefore address all lags and all onsets.

The following actual-origin event refutes this finite-prefix version of
the bridge. No initial-row relaxation is involved.

## 4. Both splice resources increase on an actual cancellation

**Counterexample.** Take `t=6,p=5`. The two actual center words, including
the first unequal sample, are

```text
(c_6,c_7,c_8,c_9)       = 0011,
(c_11,c_12,c_13,c_14)   = 0010.
```

The centers agree for three consecutive samples and first separate three
steps later. At times 6 and 7 the front distances are both `(l,r)=(1,1)`.
There is an accepted source event at time 6. Exact finite ancestry gives:

| Quantity | Time 6 | Time 7 |
|---|---:|---:|
| `d_fin(H)` | 1 | 1 |
| `d_fin(K)` | 2 | 1 |
| `J(H)` | 15 | 17 |
| `J(K)` | 13 | 17 |
| `Q_H` | 8 | 9 |
| `Q_K` | 6 | 9 |

Both original rows, and their next iterates, have complete finite
predecessor chains to the singleton. Their deficits are zero. The
spliced deficit sum nevertheless increases from 28 to 34, and the
corrected residual sum increases from 14 to 18. A coordinatewise
nondecreasing function of either displayed pair cannot strictly decrease
at this event. The same applies if `A=l-r`, which remains zero here, is
added as another coordinate with that monotonicity requirement.

The exact terminal cores and all finite predecessor steps are recorded in
[`verification.json`](verification.json). The nonzero inverse terminal
states prove that each chain has the stated maximum depth; they are not
merely lower bounds obtained from a known forward construction.

## 5. The front advantage also increases on actual singleton rows

**Counterexample.** At `t=14,p=7`, the center words are `0110` and `0111`.
Again the first three samples agree, and separation occurs at the fourth.
At the accepted event,

```text
(l_14,r_14)=(1,1),
(l_15,r_15)=(2,1),
A_14=0, A_15=1.                                      (7)
```

Thus replacing arbitrary finite pairs by actual singleton lag pairs also
does not make the raw nearest-front advantage decrease at each
cancellation. Unlike the retained unbounded-reset family, these rows all
have `J=0`. The example establishes one increase, not an unbounded reset
family. No global minimality is claimed for either counterexample.

## 6. Verification, consequence, and remaining obligation

[`verify_splices.py`](verify_splices.py) imports no repository module or
solver. It checks the packed moving-frame singleton construction against
the numbered Rule 30 truth table through the final age required by the
two witnesses. It solves each inverse gate independently from that truth
table, verifies the complete predecessor chains, and checks all four
zero-output inverse-state transitions. A nonzero inverse state cannot
return to zero, proving maximality of the displayed depths.

The checker also verifies all 32 local source gates, both whole-row source
identities at the two steps needed for each witness, the inequalities
on these controls, and non-event constancy. It rejects the asserted
monotonicities and the false claim of four matching samples. The written
proof supplies the unbounded quantifiers in (2), (4), and (5); the finite
controls do not substitute for that proof.

```sh
uv run --no-project python experiments/rule30/singleton-splice-ancestry/verify_splices.py
```

The result changes the proposed ancestry bridge: even after subtracting
the unavoidable age/front contribution, a center source can increase
both residuals simultaneously. A successful resource must retain further
information or prove an amortized bound on the refills. An assertion
requiring the full infinite periodic tail is not refuted by these
finite-prefix witnesses. Neither are longer-history resources or
nonmonotone intermediate quantities. No finite-event upper bound, LE,
or all-period P1 theorem follows here.
