# A sharp finite-ancestry threshold for recovering the seed from its right half

Date: 2026-09-24. **An all-width origin theorem. P1, P2, and P3 remain open.**

Write `F` for Rule 30 on finite configurations and `x^n=F^n(delta_0)`.
The support endpoints of `x^n` are `[-n,n]`. Finite ancestry of depth h
means h consecutive predecessors, each having finite support.

**Right-half rigidity theorem.** Suppose y has support endpoints `[-n,n]`
and agrees with `x^n` at every nonnegative coordinate. If y has at least
`floor(n/2)` finite predecessor steps, then `y=x^n`.

The threshold is sharp for every `n>=2`. One fewer predecessor step
allows a different finite row with exactly the same right half.
More precisely, among rows admitting at least h finite predecessors,
the number of such completions is exactly

```text
2^N,                    N = max(0,n-2h-1).                         (1)
```

Their next N center bits give a bijection with all binary words of
length N. The h+1 center bits from their chosen ancestor through the
present row already agree with the corresponding actual seed history.

This sharpens the earlier
[maximal-ancestry criterion and prescribed-future construction](../../../docs/rule30/RESULTS-p2/RESULTS-p2-seed-geometry-audit.md).
The known entire right half is essential. There is no claim that
`floor(n/2)` predecessors alone identify a seed row, or that the theorem
computes that right half cheaply.

## 1. Exact transport of the last disagreement

For distinct finite configurations u and v, let

```text
b = max{i : u_i != v_i}.
```

At position b+1 the two center and right inputs agree; only the left
input differs. Rule 30 is XOR-permutive in that input. All outputs farther
right have identical input triples. Therefore

```text
max supp(F(u) XOR F(v)) = b+1.                                    (2)
```

Iterating gives b+h after h steps. This is the same elementary fact used
in the existing proof of finite injectivity, now retaining its exact
location. It immediately gives an equivalence for every integer r:

```text
F^h(u)|[r,infinity) = F^h(v)|[r,infinity)
              <=> u|[r-h,infinity) = v|[r-h,infinity).             (3)
```

In the forward direction of (3), a contrary rightmost initial difference
would reach `[r,infinity)` by (2). In the reverse direction, all initial
differences lie strictly left of r-h and their last position advances by h.
Equal u and v satisfy (3) separately.

Thus knowledge of an entire right tail propagates backward exactly along
a line of slope one. An unobserved finite disagreement cannot lose its
rightmost front, even though other disagreement sites can merge or disappear.

## 2. The general suffix-fiber count

Fix integers `0 <= h <= n` and `-n <= r <= n`. Let `C(n,h,r)` consist of
the finite rows y such that:

* Their support endpoints are `[-n,n]`.
* They have at least h finite predecessor steps.
* Their tail on `[r,infinity)` equals that of `x^n`.

**Theorem.** With `N=max(0,n+r-2h-1)`,

```text
|C(n,h,r)| = 2^N.                                                 (4)
```

Furthermore the map

```text
y -> ((F y)_r, (F^2 y)_r, ..., (F^N y)_r)                         (5)
```

is a bijection from this set to `{0,1}^N`.

**Proof of (4).** Both support endpoints move outward by one at every
Rule 30 update. The unique h-step finite ancestor z of y has endpoints
`[-m,m]`, where `m=n-h`. Finite injectivity follows from (2), so distinct
ancestors give distinct rows and every y under consideration has exactly
one such ancestor.

Apply (3) to z and `x^m`. Their tails must agree on `[r-h,infinity)`.
Their endpoint ones and exterior zeros are fixed. Since `r<=n`, the
tail includes the right endpoint. If m>0, the only free coordinates are

```text
-m+1, -m+2, ..., r-h-1,
```

when that interval is nonempty. Its length is `n+r-2h-1`. When it is
empty there are no free coordinates. For m=0 the ancestor is necessarily
the singleton and the formula also gives N=0. Every assignment to the
free coordinates is a valid finite ancestor with the required endpoints,
so it gives exactly one element of `C(n,h,r)`. This proves (4).

**Proof of (5).** For j>=1, the iterated local rule is permutive in its
extreme left initial input:

```text
(F^(h+j) z)_r = z_(r-h-j) XOR G_j(z_(r-h-j+1),...,z_(r+h+j)).     (6)
```

For `1<=j<=N`, the bit `z_(r-h-j)` is precisely the next free coordinate,
read from right to left. No farther-left free coordinate can affect that
output. Successively choosing these N bits therefore produces any requested
word in (5), uniquely. This proves the bijection.

At intermediate ancestor time `0<=j<=h`, the two histories agree on
`[r-h+j,infinity)` by (3). In particular their column-r histories agree
through the present time. Hence the free future words do not arise by
discarding the preceding h observed bits at the same column.

## 3. Uniqueness, a sharp depth bound, and explicit sharpness

Setting r=0 in (4), uniqueness begins exactly when

```text
n-2h-1 <= 0  <=>  h >= floor(n/2).                               (7)
```

There is a more localized form. Let y differ from `x^n`, have endpoints
`[-n,n]`, and have rightmost disagreement b. If `d_fin(y)` is its full
finite-ancestry depth, then

```text
d_fin(y) <= floor((n+b-1)/2).                                    (8)
```

To prove this, take d finite predecessors of y and of `x^n`. Both
ancestors have endpoints `[-n+d,n-d]`. Their last disagreement cannot
be the shared left endpoint, so it is at least `-n+d+1`. Equation (2)
makes it exactly b-d. Thus `b-d >= -n+d+1`, giving (8).
Nonidentical y cannot have d=n, since both ancestors would then be the
same singleton. The maximum d is consequently finite and the argument
applies to `d_fin(y)`.

The bound is attained by a simple family. Whenever
`n+r-2h-1 > 0`, put m=n-h and define

```text
z = x^m with the bit at -m+1 flipped,
y = F^h(z).
```

Here m>=1. Every nonzero finite Rule 30 image begins with `11` at its
left edge. The actual `x^m` therefore begins with `11`, and z begins
with `10`. Thus z has no finite predecessor. Finite injectivity and the
h displayed ancestors give

```text
d_fin(y) = h,
max supp(y XOR x^n) = -n+2h+1 < r.                               (9)
```

The support endpoints of y remain `[-n,n]`, and its required right tail
is unchanged. Taking `r=0` and `h=floor(n/2)-1` proves the claimed sharpness
for every n>=2. At the last nonunique depth there is exactly one nonseed
completion when n is even and exactly three when n is odd.

## 4. What the origin condition now requires

For the present data class, the amount of unconstrained future is exactly
`N=max(0,n-2h-1)`. Below the half-age threshold, arbitrary N-bit futures
are compatible with the actual right half, the exact endpoints, h finite
predecessors, and the corresponding actual recent center history. At the
threshold those data specify the actual row uniquely.

Equivalently, suppose a right-edge strip of d cells is known, including
the right endpoint, where `1<=d<=2n+1`. Set `r=n-d+1` in (4). The
completion count is

```text
2^max(0,2(n-h)-d).                                               (10)
```

For h<n, knowing `2(n-h)` cells at the right edge therefore suffices to
identify the actual row among rows with h finite predecessors. This is
an exact tradeoff; it is not a claim that those cells are easy to calculate.

These facts identify an origin condition that is stronger than a short
history and weaker than requiring all n finite predecessors when the
right half is already known. They do not control the actual center's
discrepancy or give a contradiction to a periodic center. A periodic-trace
argument would still need to show that its reconstructed finite left
partner cannot meet this ancestry threshold, using the actual right half.
That is not proved here.

The logic cannot rely on ancestry rigidity alone: (2)--(7) also hold for
Rule 90, which is left-permutive and has the same endpoint expansion,
while its singleton center trace is eventually zero. Rule 30's nonlinear
rule must enter any further period-exclusion or cancellation argument.

## 5. Verification scope

The symbolic proofs above supply the unbounded quantifiers. The new
implementation controls use only the fixed cases in [SCOPE.md](SCOPE.md).
[`build_witnesses.py`](build_witnesses.py) uses packed rows;
[`check_witnesses.py`](check_witnesses.py) independently evaluates the
numbered Rule 30 truth table on sets of occupied integer coordinates.

The checker verifies eight suffix fibers, 52 distinct completion/future
pairs, and four sharpness witnesses. It checks complete binary future-word
coverage in each fiber. The four nonunique examples have exact ancestry
depths 3, 3, 8, 8 at nominal ages 8, 9, 18, 19, respectively; their last
disagreements are at -1, -2, -1, -2. The argument from their `10` ancestral
left edge proves that they have no further finite ancestor.

The checker rejects an extra purported free future bit and an altered
future output bit. The stored [verification report](verification.json)
binds to [witnesses.json](witnesses.json) and the checker by SHA-256.
No prior center scan, finite-ancestry census, or prescribed-tail sweep was
rerun. The small controls do not establish any asymptotic center property.

```sh
uv run --no-project python -B experiments/rule30/finite-ancestry-tail/check_witnesses.py
```
