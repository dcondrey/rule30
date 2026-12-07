# Rooted orbit growth: diagonal fibers and two exact controls

Date: 2026-09-27. **Written conditional implication; exact finite controls.**
A stretched-exponential saving in the diagonal collision energy of the
finite zero-wall map would imply stretched-exponential growth of the carry
group's orbit of zero and polynomial degree-zero path lengths. The
required collision-energy estimate remains open. Two explicit controls
refute simpler proposed inductions without refuting that estimate.

## 1. Claim card and closest retained results

The target is the orbit of `0^infinity` under the three carry generators
and their inverses, with every ordinary generator occurrence charged.
Distinct complete automorphisms need not have distinct values at zero.
The [retained signed-graph criterion](RESULTS.md#10-signed-graph-stability-and-a-conditional-polynomial-improvement)
explains why sufficiently rapid growth of this particular orbit would
weaken the reverse-kernel regularity premise for invariant-measure
rigidity. It does not establish that growth or actual-singleton regularity.

The [constructive finite-entry theorem](../tp3-image-rank/RESULTS-CORE-DUALITY.md#every-finite-integer-enters-the-signature-image)
supplies the exact interface to finite signature sets. The
[reset-group localization](../../../docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md)
supplies the finite support of the conjugated boundary group and
preservation of signed degree under sections. The
[signed-geodesic theorem](../tp3-image-rank/RESULTS-SIGNED-GEODESIC.md)
counts the cost of representing a single finite signature; it does not
count how many different signatures have a given radius.

The proposed counting target keeps initial width equal to elapsed time.
A worst-fiber bound is sufficient, but a collision-energy bound is weaker
and suffices as well. The smallest controls below test fresh-block
branching and prohibition of consecutive inverse branching. Their failures
stop those two inductions; they do not justify a larger census or a
general impossibility claim.

## 2. Diagonal collision energy implies polynomial comparison paths

Use the exact zero-wall update on nonnegative integers

```text
H_0(x)=(x>>1) XOR (x OR (x<<1)).
```

For each positive integer `m`, define

```text
f_m(y)=#{x:0<=x<2^m and H_0^m(x)=y},
E_m=sum_y f_m(y)^2,
Sig_m={g_w(0): w in {0,1,2}^m}.
```

All sums are finite. Words in `Sig_m` act chronologically, and have
exactly `m` forward generator occurrences, including possible initial
generators fixing zero.

**Conditional collision-energy theorem.** Suppose there are constants
`c>0`, `0<alpha<=1` and `m_0` such that for every `m>=m_0`,

```text
E_m <= 4^m exp(-c m^alpha).                                (1)
```

Then

```text
|Sig_m| >= exp(c m^alpha),
|B_Gamma(0^infinity,r)| >= exp(c' r^alpha) for large r,
D_n^0 = O(n^(1+1/alpha)),                                  (2)
```

for some `c'>0`. Here the ball uses the signed alphabet
`{g_0,g_1,g_2,g_0^-1,g_1^-1,g_2^-1}`. The quantity `D_n^0` is the
largest shortest-path distance between two binary words of length `n`,
restricting to words whose total signed generator count is zero.
Degree is attached to the complete group word, not to its permutation
on one finite level.

**Proof of the image bound.** Every `x<2^m` has binary length at most
`m`. The finite-entry theorem, applied with the constant boundary zero,
therefore puts `H_0^m(x)` in `Sig_m`. If `N_m` is the size of this image,
Cauchy--Schwarz gives

```text
4^m=(sum_y f_m(y))^2 <= N_m E_m.
```

Thus `|Sig_m|>=N_m>=exp(c m^alpha)`. These signatures are distinct
points of the radius-`m` root orbit ball. Taking `m=floor(r)` gives
the second assertion, after changing the positive constant.

**Proof of the degree-zero bound.** For each `j>=0`, choose
`m_j>=m_0` with `exp(c m_j^alpha)>2^j` and
`m_j=O((j+1)^(1/alpha))`. Two distinct points of `Sig_(m_j)` have
the same first `j` bits. Their positive representing words have the same
degree `m_j`. If their complete actions are `v,w`, then
`v^-1 composed with w` has degree zero, length at most `2m_j`, fixes
the first `j` zero bits, and moves the zero ray. The common prefix is
sent back to zero because `v` permutes that level.

Let its first changed bit have index `k>=j`. Taking its section after
the first `k-j` input zeros produces a degree-zero word of length at
most `2m_j` which fixes `0^j` and flips the next bit. Sections preserve
signed degree and do not increase expanded word length. Its action at
that next bit is a binary transposition, so it also changes `1` to `0`
whenever the preceding `j` bits are zero, independently of the later tail.

Starting at any length-`n` word, correct its bits from left to right with
these words. Earlier zeros remain fixed, and the total length is at most
`2 sum_(j<n) m_j`. Two words can therefore be joined through zero by a
degree-zero path of length at most `4 sum_(j<n) m_j`, proving (2).
The argument asserts the existence of short paths. Finding the colliding
representatives by enumeration is not claimed to take polynomial work.
QED.

**Worst-fiber sufficient condition.** In particular, if for some fixed
`0<epsilon<1` and every sufficiently large `m`,

```text
max_y f_m(y) <= (2-epsilon)^m,                              (3)
```

then

```text
E_m <= 2^m max_y f_m(y)
    <= 4^m exp(-m log(2/(2-epsilon))).
```

Consequently `|Sig_m|>=(2/(2-epsilon))^m`, the root orbit grows
exponentially, and `D_n^0=O(n^2)`. Condition (1) can hold without a
comparably strong bound on the largest individual fiber, so (3) is not
the necessary target.

Via the retained signed-graph estimate, (1) would replace the exponential
reverse-kernel criterion by
`liminf_(m->infinity) m^(1+1/alpha) v_m=0`, with the same full-support
left-limit hypothesis. No bound (1) or (3), and no required property of
the actual singleton empirical limits, is established here.

## 3. A whole boundary group can miss the next high pair

Write `A=g_0`, and let `D=<tau,sigma>` be the retained eight-element
group acting only on the first two bits. A natural proposed induction
would use `Ad_A^j(D)` to create a fresh choice in bits `2j,2j+1`,
uniformly over lower prefixes. This fails already in the exact case

```text
(A^2 D A^-2) . 1 = {1,8,10,11}.                            (4)
```

Every listed point has bits four and five equal to zero. To verify the
whole orbit, `A^-2(1)=9 mod64`; this is a congruence and does not assert
that the inverse image is the finite integer nine. The action of `D`
varies its first two bits through all four possibilities. The complete
prefix table is

| Intermediate prefix | 8 | 9 | 10 | 11 |
| --- | --- | --- | --- | --- |
| `A^2(prefix) mod64` | 8 | 1 | 10 | 11 |

Localization proves that every conjugate in `A^2 D A^-2` fixes every
bit of index at least six. Thus this six-bit table proves the full
infinite-stream equality (4), not just finite-prefix agreement.
It refutes uniform one-step fresh-pair branching. It does not refute a
multistep orbit-volume argument or polynomial degree-zero diameter.

## 4. Consecutive finite inverse branching occurs

The exact finite zero-wall updates are

```text
83  -> 222 -> 401,
100 -> 222 -> 401,
101 -> 221 -> 401,
102 -> 221 -> 401.                                        (5)
```

For completeness, every `H_0` output has at most two nonnegative integer
preimages. Once bit zero of an input `x` is chosen, the output `y` and
the fixed boundary `x_(-1)=0` reconstruct it uniquely by

```text
x_(j+1)=y_j XOR (x_j OR x_(j-1)),      j>=0.
```

The reconstructed stream might not be finite, but there are only the
two choices for its first bit. Hence (5) is a full two-level finite
binary inverse subtree: both parents split again. Prohibiting consecutive
splits cannot yield a Fibonacci upper bound on arbitrary finite fibers.

The four initial integers in (5) require seven bits, whereas only two
updates are used. Therefore this control does not refute the diagonal
width-equals-time premise (3), or its weaker energy form (1).
It also supplies no reset-time or mortality bound for a fixed finite orbit.

## 5. Verification and remaining quantifier

The independent [checker](verify_orbit_growth_controls.py) compares the
packed formulas with numbered Rule 30 gates, reconstructs the six-bit
inverse using a complete finite permutation, and independently checks
that inverse with the literal carry Mealy table. It verifies (4), all
six distinct updates in (5), and the separate degree-zero/path-growth
scope is supplied by the written proof. Short diagonal controls through
`m=6` only check the width/time convention and the counting identities;
they are not evidence for an asymptotic bound. Changed-gate and
fresh-high-bit controls are rejected. The
[receipt](orbit_growth_controls_verification.json) retains exact tables
and dependency hashes.

The remaining statement is an estimate such as (1) with fixed positive
`c,alpha` for **every sufficiently large diagonal width `m`**. Neither
bounded measurements nor the size of the complete automaton group
discharges that quantifier. P1, P2 and P3 remain open.

```sh
uv run --offline --no-project python experiments/rule30/nonstationary-entropy-rigidity/verify_orbit_growth_controls.py
```
