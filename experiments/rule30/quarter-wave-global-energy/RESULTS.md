# Perfectly coherent right-edge strips in a fixed finite-seed orbit

There is an explicit eleven-one finite Rule 30 seed whose forward orbit
contains perfectly quarter-wave-coherent right-edge strips of arbitrarily
large width. Its right-front orbit closure contains an infinite coherent
word at the 2-adic time -19. This supplies an exact obstruction to a
compactness approach that would try to exclude all coherent limit words
from every finite seed.

There is also a singleton-specific result: its completed-time orbit
closure contains an eventually periodic row with quarter-wave mean
`-1/12`. This gives exact logarithmic-width spatial-strip discrepancies
at infinitely many ordinary times. Neither result controls strips of
width comparable to elapsed time or refutes a global mass-energy bound.
No P1, P2, or P3 conclusion follows.

## 1. The mechanism under investigation

The retained potential is

\[
P(x)=\sum_{m\ge0}(x_{4m+1}-x_{4m+3}).
\]

A global estimate `P(F^t a)^2 <= C t mass(a)` for finite seeds supported on
the nonpositive half-line would imply the singleton spatial milestone
`P_t=o(t)`. Existing finite-origin extremizers refute one-step scalar and
vector energy inductions, including fixed bounded local additive
corrections, but do not refute that global estimate. For the singleton,
even a weaker estimate such as `P_t^2 <= C t log^2(t+2)` would suffice.
The centered-current estimate in the exact identity
`A(T)-T/2 = P_T + sum_(t<T)(K_t-1/2)` would still remain.

The sparse-coherence report proves that origins of mass at most two can
produce a fully coherent positive half-row at times `n=1 mod 4` only for
`n=1,5,9`. A possible extension is to suppose that the minimum required
mass stayed bounded while n grew, pass to a convergent subsequence of
seeds and times, and exclude the resulting infinite coherent image.
The last exclusion is false, as shown below. This does not refute growth
of the minimum mass in the original moving-width problem: the converse
passage from a limiting coherent word to coherence through depth n is
not valid.

## 2. Right-front dynamics and completion of time

Let `E_j(t)=x_(t-j)(t)` for `j>=0`, with `E_-1=E_-2=0`. Then

\[
(RE)_j=E_j\mathbin\oplus(E_{j-1}\lor E_{j-2}).
\]

On every finite prefix this is a bijection: recover each input bit from
the output and the two already recovered preceding bits. Coordinate zero
is fixed. Induction shows that coordinate j, and hence the entire prefix
through j, has a period dividing `2^j`, uniformly over the initial row.
Indeed the forcing at coordinate j repeats after `2^(j-1)` steps; its
XOR accumulation returns after twice that period.

Consequently `R^alpha E` is well-defined for every 2-adic integer alpha:
on the prefix through j, choose any ordinary integer congruent to alpha
modulo `2^j` and apply that power of the finite permutation. The definition
is independent of the choice and compatible between prefixes. Negative
integer alpha agrees with repeated application of the triangular inverse.

For completeness, the compactness implication motivating the attempt is
valid. Suppose `n_l -> infinity`, `n_l=1 mod 4`, and finite seeds `a_l`
have mass at most m and produce fully coherent positive half-rows at
time `n_l`. Pass to a subsequence whose initial bits converge coordinate
by coordinate and whose times converge modulo every power of two. The
limit seed a has at most m ones: m+1 surviving ones would already occur
in a fixed prefix of all sufficiently late seeds. Ones whose positions
escape to infinity disappear in the limit. The time limit alpha satisfies
`alpha=1 mod 4`. At each even depth j, coherence holds eventually because
`j<n_l`; finite-prefix continuity gives

\[
(R^\alpha a)_j=\mathbf1_{\{j=0\pmod4\}}
\quad\text{for every even }j\ge0.
\]

The following finite seed satisfies precisely this necessary limiting
condition, so the proposed uniform exclusion of such limits cannot be
used to complete the argument.

## 3. A general finite-seed realization lemma

**Nilpotent periodic tails enter finite-seed orbit closures.**
Let b be a spatially periodic binary row on the full integer line, and
suppose `R^s b=0` for some ordinary `s>=0`. Write `b^+` for its restriction
to nonnegative depths, padded by zeros at negative depths. For any
integer `k>=s`, the row `a=R^k b^+` has finite support contained in
`[0,2k-1]`, and

\[
R^{-k}a=b^+.
\]

To prove finite support, a cell at depth j after k steps depends only on
initial depths `[j-2k,j]`. If `j>=2k`, this interval is nonnegative, so its
value equals the corresponding value in the periodic full-line evolution,
which is zero. Invertibility on every finite prefix proves the displayed
backward equality. If `b_0=1`, coordinate-zero invariance also proves that
a is nonzero and has its rightmost physical one at zero.

For every `r` with `2^r>k`, the ordinary nonnegative time
`t_r=2^r-k` satisfies

\[
(R^{t_r}a)_j=b_j\quad(0\le j\le r),
\]

because `R^(2^r)` fixes the prefix through r. Thus `b^+` lies in the
closure of the ordinary forward orbit of a. This assertion has a fixed
finite seed and unbounded ordinary times; it concerns finite-prefix
convergence, not agreement on a prefix comparable to `t_r`.

## 4. An explicit coherent periodic tail

Read every word here in increasing depth order. On a ring of length 12,
the word

\[
b=(110011011000)^\infty
\]

has `b_j=1` for `j=0 mod 4` and `b_j=0` for `j=2 mod 4`. Its odd-depth
bits are irrelevant to quarter-wave coherence. Direct application of the
periodic R gate gives the following complete certificate:

```text
 0  110011011000
 1  101110100110
 2  010001011101
 3  101101100010
 4  010010011011
 5  101111110100
 6  110000001011
 7  001100001100
 8  001011001011
 9  111100111100
10  100011100011
11  011010011010
12  110101110101
13  001010001010
14  101101101101
15  010010010010
16  111111111111
17  000000000000
```

These rows are reproduced in `completion-verification.json`. The
certificate checker verifies the table printed here against those rows.

Taking `k=19`, the half-line calculation gives the finite seed

\[
\operatorname{supp}(a)=
\{0,2,3,5,6,8,11,14,16,19,20\}
\]

in depth coordinates. In physical coordinates its ones are at the
negatives of those positions. It has mass 11 and width 21. The previous
lemma proves the all-depth identity `R^(-19)a=b^+`; the finite verifier
also reconstructs 256 bits directly by 19 inverse scans.

For every `r>=5`, put `t_r=2^r-19`. Then `t_r=1 mod 4`, and at time
`t_r` the first `r+1` right-front bits agree with b. In physical
coordinates this is the interval `[t_r-r,t_r]`, which is positive. Every
odd physical site in this interval equals one at residue 1 modulo 4 and
zero at residue 3 modulo 4. Hence this one finite-seed orbit has
arbitrarily long perfectly coherent right-edge strips. In particular,
there is no finite function B(m) bounding coherent right-front prefix
length at every time for every seed of mass m: this one mass-11 seed
already violates any proposed value B(11).

## 5. The singleton has a phase-biased completed-time image

**Exact singleton backward image.** With depth zero written first,

\[
\boxed{R^{-15}\delta_0=111(000010101011)^\infty.}
\]

This is an identity of infinite one-sided rows. A finite certificate
suffices to prove it. The period-12 tail reaches zero after 15 periodic
R steps, as recorded in `completion-verification.json`. The initial row
agrees with that periodic tail from depth 3 onward, so after 15 steps
it is zero at every depth `j>=33` by causality. Direct finite-prefix
evaluation at depths 0 through 32 yields exactly `100...0`. Thus its
image under `R^15` is the singleton everywhere. The triangular inverse
is unique, proving the identity. The verifier independently recovers the
same 256-bit prefix by 15 inverse scans.

For a prefix of length L define the depth-quarter charge

\[
Q_L(E)=\sum_{0\le j<L}
 (\mathbf1_{j=0\pmod4}-\mathbf1_{j=2\pmod4})E_j.
\]

The initial three bits contribute zero, and every subsequent period of
12 contributes -1. Therefore the displayed backward image b satisfies

\[
Q_{3+12m}(b)=-m\quad(m\ge0),\qquad
\lim_{L\to\infty}Q_L(b)/L=-1/12.
\]

For each `m>=1`, take `r=12m+2` and

\[
T_m=2^{12m+2}-15.
\]

The prefix-period theorem gives `R^(T_m)delta_0=b` through depth r.
Since `T_m=1 mod 4`, the physical quarter-wave weights on the right-edge
interval `[T_m-r,T_m]` equal the displayed depth weights. Its ordinary
integer spatial potential is consequently **exactly `-m`**. This proves
unbounded right-edge strip discrepancy on the actual singleton orbit.
The interval length is `12m+3`, logarithmic in elapsed time. Contributions
from the rest of the positive row may cancel it, so no lower bound for
the full half-row potential P follows.

This also disproves a possible singleton-specific strengthening of the
compactness approach: not every row in the completed-time right-front
orbit closure has zero quarter-wave spatial mean. It does not disprove
the retained criterion concerning spatial empirical measures averaged
over the entire growing positive half-row. Those are different limits:
prefix length is taken after a completed-time limit here, while the
spatial criterion couples observation depth directly to ordinary time.

## 6. Quantitative scope and verification

The guaranteed strip length is `r+1`, while elapsed time is `2^r-19`.
Finite direct calculations give first differing depths

| r | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| t_r | 13 | 45 | 109 | 237 | 493 | 1005 | 2029 | 4077 |
| First differing depth | 10 | 13 | 14 | 18 | 20 | 21 | 25 | 26 |

These values are finite controls, not a proved upper return-depth law.
They supply no linear-size coherent interval and no violation of the
global mass-energy estimate. The original singleton is not this seed.

The verifier also exhausts coherent words on rings of lengths 4, 8, 12,
and 16. Exactly three such words on the length-12 ring reach zero, all at
time 17; the other three tested lengths have none. This finite search
locates the witness. The unbounded conclusion rests instead on the
finite periodic certificate, the causal-cone lemma, and the uniform
prefix-period proof.

Independent controls include physical-coordinate Rule 30 evolution
against packed right-front evolution through time 96; the length-three
positive controls `111 -> 000` and `100 -> 111 -> 000`; the non-nilpotent
length-four eight-cycle; and explicit ordinary-time prefix returns.
Reproduce with:

```bash
uv run --no-project python experiments/rule30/quarter-wave-global-energy/verify_completion.py
```

The remaining positive target must retain the relationship between
elapsed time and observation depth. Finite mass and membership in the
2-adic forward-orbit closure alone do not exclude perfect phase
coherence. Neither a global potential estimate nor growth of the minimum
mass for coherence through the entire positive half-row is proved here.

## 7. Actual-singleton zero rectangles obstruct bounded perimeter cancellation

**Claim card and comparison.** The proposed geometric bridge is a uniformly
bounded space-time current whose divergence equals the centered bit on the
actual singleton interior. Such an identity would bound the signed charge
of every rectangle by its perimeter. Section 2 supplies exact prefix
returns; the uncertainty is whether those returns produce interior tiles
that refute this bridge. The single-column-blindness result in
`p_geometric_attack/GEOMETRIC-TRIAGE.md` permits diagrams outside the Rule 30
domain. The moving-block result in `quarter-wave-moving-blocks/RESULTS.md`
concerns fixed depths, while Section 5 above concerns spatial prefix charge.
The additive-width theorem concerns local conserved totals on all finite
rows, and `p2-orbit-closure-scope/RESULTS.md` treats fixed-center temporal
coboundaries. The following statement instead retains the actual singleton
and allows arbitrary bounded currents. A single small direct evolution
checks the coordinate convention; the unbounded conclusion must follow
from prefix periodicity and causality, without enlarging a census.

**Zero-rectangle theorem.** For every integer `m>=1`, put

\[
d=4m+1,\qquad T=2^d,\qquad i=T-2m-1.
\]

In the actual singleton orbit,

\[
\boxed{x_j(T+s)=0\quad
       (|j-i|\le m,\ 0\le s\le m).}
\tag{7.1}
\]

Indeed, Section 2 gives `R^T delta_0=delta_0` through depth d. Thus at
time T all physical cells in `[T-d,T-1]=[i-2m,i+2m]` are zero. The
radius-one dependence cone of each cell in (7.1) stays in this interval.
Since the all-zero neighborhood updates to zero, induction proves (7.1).
This is an all-m proof on one fixed orbit, not a finite-prefix inference
about an unspecified infinite trace.

The rectangle has `(2m+1)(m+1)` cells. Every point satisfies

\[
0<j<t,\qquad m+1\le t-j\le4m+1.
\]

Consequently these rectangles eventually avoid every fixed-width strip
along the right edge, while their positions still satisfy `i/T -> 1`.
Their dimensions are logarithmic in T. They do not lie in any fixed
interior cone `j<=v t` with `v<1` for all sufficiently large m.

**Bounded two-current obstruction.** Write

\[
(\mathop{\rm div}(U,V))_j(t)=
 U_j(t+1)-U_j(t)+V_{j+1}(t)-V_j(t).
\]

There are no uniformly bounded real currents U,V for which
`1-2x_j(t)=div(U,V)_j(t)` throughout the right interior `0<j<t`.
The currents may depend on the entire orbit, time, or a nonlocal history;
only their uniform bound is used. They must be defined and bounded at
the adjacent faces appearing in the differences.

To prove this, suppose `|U|,|V|<=B`. For `a=i-m` and `b=i+m`, summation
over (7.1) gives the exact face convention

\[
\begin{aligned}
\sum_{t=T}^{T+m}\sum_{j=a}^{b}\mathop{\rm div}(U,V)_j(t)
={}&\sum_{j=a}^{b}\bigl(U_j(T+m+1)-U_j(T)\bigr)\\
 &+\sum_{t=T}^{T+m}\bigl(V_{b+1}(t)-V_a(t)\bigr).
\end{aligned}
\]

The absolute value is at most `2B(3m+2)`, whereas the sum of `1-2x`
is `(2m+1)(m+1)`. This is impossible as m tends to infinity. More
precisely, with the uniform norm on `0<j<t`,

\[
\inf_{U,V\ \mathrm{bounded}}
 \left\|x-\tfrac12-\mathop{\rm div}(U,V)\right\|_\infty
 =\tfrac12.
\tag{7.2}
\]

The rectangle averages give the lower bound for each fixed pair of
bounded currents; zero currents attain the upper bound. The same
obstruction persists after removing any fixed-width edge strip.

This rules out a uniform area-to-perimeter cancellation argument on all
actual right-interior tiles. It does not rule out currents growing with
time, estimates on a cone bounded away from the right edge, cancellation
between tiles, or a center-specific temporal estimate. In particular,
these translated rectangles do not put the zero row in the fixed-center
orbit closure, and give no counterexample to P2.

The focused verifier independently evolves the numbered Rule 30 truth
table through time 33. For `m=1`, the initial zero interval at time 32 is
`[27,31]`, and `[28,30]` is zero at both times 32 and 33. The same five
cells at time 31 are all one, rejecting a shifted-onset control. A
separate integer-current calculation checks the face signs in the exact
summation identity and rejects the reversed spatial-face convention.
Only these changed-model controls are needed; run:

```bash
uv run --no-project python experiments/rule30/quarter-wave-global-energy/verify_completion.py --rectangles-only
```

## 8. No fixed amortization interval repairs the quadratic-energy induction

The global bound in Section 1 might still be approached by averaging its
energy increments over several steps. In particular, the retained
[eight-cycle of spatial period-four templates](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-coherence-barrier.md#3-a-local-rule-30-history-certificate-near-maximal-energy)
makes an eight-step repair a distinct candidate after the known
[one-step scalar and vector obstructions](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-origin-obstruction.md).
The following corollary of the retained
[all-width pullback theorem](../additive-width-growth/RESULTS.md)
rules out every fixed amortization interval. It does not rule out the
global mass-energy estimate itself.

**Claim card and comparison.** The proposed inequality is a bound on an
energy increment from age t to age t+k by a constant times the original
seed mass, uniformly over finite seeds supported on nonpositive sites.
The same seed and its exact ancestry are retained at both ages. The new
quantifier is every fixed k, rather than the previously refuted k=1.
The decisive mechanism is a zero-fiber argument for two additive
quadratures, followed by finite-origin programming. The only new finite
control needed is k=8; no search over growing horizons supplies the
all-k assertion. Identity and spatial-shift dynamics distinguish the specific
Rule 30 width-growth input. Failure leaves scale-dependent amortization,
nonlocal corrections, and singleton-only estimates available.

For a finite row x define the full-line functionals

\[
S(x)=\sum_{i\in\mathbb Z}\sin(\pi i/2)x_i,
\qquad C(x)=\sum_{i\in\mathbb Z}\cos(\pi i/2)x_i,
\]

and write C_+(x) for the cosine sum restricted to i>=1. Let

\[
Q(x)=\sum_{i\in\mathbb Z}\phi_i(x_i,\ldots,x_{i+r-1}),
\quad \phi_i(0^r)=0,\quad \sup_{i,w}|\phi_i(w)|\le B<\infty,
\]

where r is fixed. Spatial periodicity of these correction coefficients
is unnecessary. Restricting the sum to a half-line is also allowed.

**Theorem (every fixed k).** For either epsilon=0 or epsilon=1, set
`E(x)=P(x)^2+epsilon C_+(x)^2+Q(x)`. For every fixed integer k>=1,

\[
\sup_{\substack{t\ge0,\ a\text{ finite}\\
                 \operatorname{supp}(a)\subseteq(-\infty,0],\ a_0=1}}
\frac{E(F^{t+k}a)-E(F^t a)}{\operatorname{mass}(a)}=+\infty.
\tag{8.1}
\]

Thus no finite constant, even one depending on k, r and the correction
functions, bounds these increments by initial mass. The same failure
holds with initial support span in place of mass.

### A neutral finite pattern must acquire quarter-wave charge

Fix k>=1 and put T(x)=S(F^k x). The all-width theorem gives
`w(T)=2k+1`, whereas S and C have width one. Consequently there is a
finite row z such that

\[
S(z)=C(z)=0,\qquad \beta:=S(F^k z)\ne0.
\tag{8.2}
\]

Here is the zero-fiber step needed for this consequence. Suppose instead
that T vanished whenever both quadratures vanished. Put g_j=T(delta_j)
for the four spatial phases j=0,1,2,3. Translations by a multiple of four
preserve S, C and T. Unions of finite rows separated by more than 2k
have additive T, because their first k light cones are disjoint. A pair
of sufficiently separated singletons in phases 0,2 has zero quadratures,
so g_2=-g_0; phases 1,3 similarly give g_3=-g_1. For any finite x, append
sufficiently distant singletons in the required phases to cancel the two
integer values S(x),C(x). These compensators are mutually separated and
separated from x. The assumed zero-fiber property then implies

\[
T(x)=g_1 S(x)+g_0 C(x).
\]

The right side has interaction width at most one, contrary to the
strict pullback width. This proves (8.2), including arbitrary k, without
computing its witness by an increasing search.

Translate z by a multiple of four into one period interval [1,L], where
L is a multiple of four and sufficiently large that both z and F^k z
lie strictly inside the interval. Copies in adjacent intervals have
initial supports separated by more than 2k. Let b be the resulting
bi-infinite L-periodic row. Then, over each period,

\[
\sum_{i=1}^L\sin(\pi i/2)b_i=
\sum_{i=1}^L\cos(\pi i/2)b_i=0,
\qquad
\sum_{i=1}^L\sin(\pi i/2)(F^k b)_i=\beta.
\tag{8.3}
\]

The zero guards ensure that the evolution inside one period is exactly
that of the isolated z. In particular b_L=0.

### Realization by nonpositive finite origins

For N>=1 set t=NL. Prescribe the positive row at age t by

\[
y_i=b_i\quad(1\le i<t),\qquad y_t=1.
\]

The value at physical site zero is not prescribed. In right-front
coordinates, this is a length-t target with depth-zero bit one. Apply
`R^{-t}` to that prefix, as in Section 2 and the finite-origin extremizer
construction, and extend the recovered prefix by zero. The corresponding
physical seed a has

\[
a_0=1,\qquad\operatorname{supp}(a)\subseteq[1-t,0],
\qquad \operatorname{mass}(a)\le t.
\]

Its initial support span is also at most t. Triangular prefix closure
proves exactly `(F^t a)_i=y_i` for every i=1,...,t; finite propagation
excludes ones at i>t. Since t is a multiple of four, the sole forced
endpoint changes only the cosine quadrature. Therefore

\[
P(F^t a)=0,\qquad C_+(F^t a)=1.
\tag{8.4}
\]

At age t+k the actual row agrees with F^k b throughout
`k+1<=i<=t-k-1`. Only the first k positive sites, the last k+1 sites of
[1,t], and at most k newly occupied sites beyond t can affect comparison
with the period sum in (8.3). Consequently

\[
\left|P(F^{t+k}a)-N\beta\right|\le3k+1.
\tag{8.5}
\]

This deliberately loose bound remains valid if the indicated interior
is empty. No information about the unspecified x_0 or the negative
half-row is used there.

The complete rows at the two ages are supported in intervals of lengths
at most 3t and 3t+2k. At most the support length plus r-1 density windows
contribute to Q. Hence

\[
|Q(F^{t+k}a)-Q(F^t a)|\le B(6t+2k+2r-2).
\]

For either permitted epsilon this gives

\[
E(F^{t+k}a)-E(F^t a)
\ge (N|\beta|-3k-1)_+^2-1-B(6NL+2k+2r-2).
\tag{8.6}
\]

The numerator grows quadratically in N, while mass and initial span are
at most NL. For sufficiently large N the numerator is positive, so
replacing either denominator by NL only weakens the lower bound.
Division proves (8.1).

### Controls and exact scope

The smallest possible nonempty quadrature-neutral support span is three:
one singleton has a nonzero quadrature, and two adjacent ones occupy
perpendicular phases. The row z={0,2} attains span three and at k=8 has

\[
F^8z=\{-8,-7,-4,0,1,2,8,10\},\qquad S(F^8z)=2.
\]

Thus the eight-step repair already fails on this elementary neutral
pattern. Shifting it to {12,14} permits L=24 in the construction above.
The independent verifier checks that pattern, three programmed origins
(N=1,2,3), all positive-half and support conventions, the boundary-error
bound, and a nonzero finite-window correction. Its physical evolution
uses the numbered Rule 30 table and is compared with packed right-front
evolution. An intentionally incorrect inverse time is rejected.

For contrast, identity dynamics preserves both neutral quadratures,
and a spatial shift rotates their pair, preserving its zero fiber.
Thus (8.2) is false for those rules. These controls identify the
indispensable Rule 30 pullback theorem; no real Fourier multiplier is
being substituted for a Boolean additive cellular-automaton update.
Run the focused check with:

```bash
uv run --no-project python experiments/rule30/quarter-wave-global-energy/verify_fixed_amortization.py
```

The old completed-time strips and zero rectangles still have only
logarithmic width at their specified ordinary times, so neither they nor
this new fixed-k increment obstruction refute `P(F^t a)^2<=C t mass(a)`.
The constructed seed varies with N, and its mass is bounded above, not
below. A global bound can accommodate a large late injection after a
long history of low energy. No singleton-only, time-dependent block, or
nonlocal-history estimate is excluded by (8.1); P2 remains open.
