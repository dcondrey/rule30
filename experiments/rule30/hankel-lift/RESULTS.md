# Hankel minors of the centre column as parities of disjoint monomial histories

Dated 2026-10-04. An exact interface between Rule 30's local rule and the Hankel determinants of the
lone-seed centre column `c`. Unbounded Hankel rank over GF(2) is equivalent to P1; nothing here proves it.
The construction was proposed in an external note on 2026-10-04 and is checked independently by
`lift_check.py`.

**The centre bit is one coefficient of an exact symbolic evolution.** On Boolean polynomials in the cells
`X_j` (with `X_j^2 = X_j`), let `K(P) = P o F`, so `K(X_j) = X_(j-1) + X_j + X_(j+1) + X_j X_(j+1)` and `K` is
multiplicative on monomials. Then `c_n = [X_0] K^n X_0`, since at the lone seed every nonempty monomial but
`X_0` vanishes. Checked for `n <= 6` for Rules 30, 90, 150 and 210; the Rule 30 polynomial has 1, 4, 10, 30,
122, 346 and 1,360 monomials at `n = 0..6`.

**A Hankel minor is the parity of vertex-disjoint path systems in the monomial graph.** With an edge
`A -> B` whenever `m_B` occurs in `K(m_A)`, `c_n` is the parity of length-`n` walks from `{0}` to `{0}`, and by
Lindstrom-Gessel-Viennot over GF(2) the leading `N x N` Hankel determinant is the parity of the number of
vertex-disjoint path systems from the sources `({0}, -j)` to the sinks `({0}, i)` in the time-layered graph.
Checked by enumeration: Rule 30 has 3 systems at `N = 2` (determinant 1) and 112 at `N = 3` (determinant 0);
Rules 90, 150 and 210 have even counts and determinant 0 at both. At `N = 2` the survivor that separates
Rule 30 is the branch-and-merge history `X_0 -> X_0 X_1 -> X_0`; in Rule 210 the branch exists and the merge
does not. Rule 30's leading determinants are 1, 1, 0, 1 at `N = 1..4`, so no induction on consecutive orders
can work.

**A selection rule at every order: only excursion counts `N - 1, N + 1, N + 3, ...` can contribute.** Mark by a
formal `u` each edge from a one-cell monomial to a multi-cell one, and let `c_n(u)`, `C(u, z)` and `D_N(u)` be
the marked returns, their series and the marked leading Hankel determinants. A path between one-cell
monomials is a sequence of one-cell steps and complete multi-cell excursions, so by translation invariance
`C = CT_x 1 / (Q + u E)` with `Q = 1 + z (1 + x + 1/x)` and `E(x, z)` the excursion series. Then
`(1 + u d/du) G = Q G^2` for `G = 1 / (Q + u E)`; in characteristic two `G^2` has only even powers of `x`, so
taking constant terms gives `C + u dC/du = (1 + z) C^2`, hence `J = 1/C` satisfies `J + u dJ/du = 1 + z` and
`J = 1 + z + u z^2 R(u^2, z)`. With the Hankel reduction `H_N(1 / (1 - a z - b z^2 B)) = b^(N-1) H_(N-1)(B)`
this gives `D_N(u) = u^(N-1) H_(N-1)(R(u^2, z))`. Proposed in an external note on 2026-10-04; the algebra was
re-derived and `excursion_check.py` confirms through duration 8, with an independent Moebius-transform
engine (24,167 marked monomials at the last step): `c_n(1)` is the centre column; `J = 1 + z + u z^2 + u z^5
+ u z^6 + (u + u^3) z^8`, odd powers only; `D_1..D_5 = 1, u, 0, u^3, u^4 + u^6`; the reduction holds on 300
random series; and Rule 210 has no marked return at all, since a departure enters the mixed-parity monomials
for good. `D_6` was not recomputed here.

**The even-excursion classes are self-similar copies of the whole.** Since squaring is the Frobenius map,
`C + u dC/du = (1 + z) C^2` says the even-marker part of `C(u, z)` is `(1 + z) C(u^2, z^2)`: the parity of
returns of length `n` with `2a` excursions equals the parity of returns of length `floor(n/2)` with `a`.
Summing, the parity `O(n)` of returns with an odd number of excursions is `c_n XOR c_floor(n/2)`, and
`c_n = 1 + sum_k O(floor(n / 2^k))`. Both hold on the computed data through `n = 8`. The identity is true for
any excursion series, so it carries no Rule 30 content by itself: every universal consequence of the
decomposition is this one relation, and Rule 30 enters only through the multi-cell excursion series `E`,
where the Frobenius step has no analogue because multi-cell monomials carry internal gaps.

**The excursion series is the inverse of the diagram's own generating function, which makes the marked
determinants cheap.** The parity of paths `{0} -> {j}` of length `n` is `[X_j] K^n X_0`, the centre cell at time
`n` from a seed at `j`, so the unmarked one-cell-to-one-cell series `G(x, 1, z)` is the lone-seed diagram read
as a bivariate series, and `E = 1 / G(x, 1, z) + Q`. Then `C(u, z) = CT_x 1 / (Q + u E)` needs no monomial
enumeration. `marked_from_diagram.py` agrees with the monomial engine on every `c_n(u)` for `n <= 8` and
gives `D_6 = u^5 + u^7 + u^9` and `D_7 = u^14 + u^16`, as the external note reports.

**A vanishing determinant still certifies rank, and through order 33 the marked determinant never vanishes
identically after order 3.** If `D_N(u)` is not the zero polynomial and vanishes to order `nu_N` at `u = 1`,
the rank of the actual `N x N` Hankel matrix is at least `N - nu_N / 2`: the reduction makes that matrix
congruent to `1 + u L B(u^2) L^T`, a nullity `d` of `B(1)` puts `(v + 1)^d` into `det B(v)`, and
`v + 1 = (u + 1)^2` (external note, 2026-10-04; the proof was re-read). With durations to 64
(`marked_from_diagram_fft.py`): `D_N(u)` is nonzero for every `N` from 4 to 33, the actual determinant is
nonzero at 13 of those orders, `nu_N` takes the values 0, 2, 4, 6, 8 and 14 with no upward trend (14 at
`N = 12`, 8 at `N = 24`), and the certified bound never exceeds the true rank, which stays within 2 of `N`.
An eventually periodic centre of Hankel rank `r` would need `nu_N >= 2 (N - r)` at every such order. Whether
`D_N(u)` is nonzero for all `N >= 4`, and whether `nu_N` can be bounded, are open; the remainder `R` cannot
be another one-species marked walk, since `[z^2] R(0, z) = 0` and `[z^4] R(0, z) = 1` violate `a_(2n) = a_n`.

**A skein-type involution exists but is vacuous at the enumerable orders.** Two one-cell strands at adjacent
positions that occupy the same pair of positions one step later, crossed or both staying, visit the same
vertices either way; swapping the two at the first such event is an involution preserving disjointness and
markers, so every system with such an event cancels mod 2. This is the one place braid-style reasoning
attaches to the Hankel path systems. At orders 2 and 3 no system has such an event (`skein_check.py`): the
strands of a leading minor live on staggered time windows and barely overlap, so the 112-system cancellation
at order 3 is not explained by it, and larger orders are beyond enumeration here.

**The marker is the adjacent-11 field, and Rule 190 is the sharp control.** With `B` the diagram series and
`P` the series of adjacent pairs `s_t(j) s_t(j+1)`, Rule 30's polynomial gives `Q B = 1 + z P`, so
`C(u, z) = CT_x B / (1 + (u + 1) z P)`: the whole marker dependence runs through the actual 11-pairs. The
Hasse coefficients at `u = 1 + eps` are `A_m = z^m CT_x(B P^m)`; `A_1` is the odd-excursion parity
`c_n XOR c_floor(n/2)`, and `[z^n] A_2` is the parity of 11-pairs in row `t` overlapping a dilated sample of
row `n - 2 - 2t` (external note, 2026-10-04; all checked here through duration 36,
`source_control_check.py`). Rule 190, `(a XOR b) OR c`, has the same one-cell terms, the explicit diagram
`s_t(j) = 1` iff `j + t != 3 mod 4`, centre `(1110)^inf` of Hankel rank 4, and a marked series that is a
degree-three algebraic function of `z` over `GF(2)(u)`, hence of infinite marked rank
(`rule190_check.py`: the cubic reproduces the marked series through duration 36). Its marked determinants
are nonzero for `N = 3..14` with `ord_(u+1)` equal to 0, 0, 2, 4, 8, 10, 10, 12, 18, 38, 38, 36: at least
`2 (N - 4)` as the rank bound demands, and growing. Rule 30's stay at most 14 through `N = 33`. So infinite
marked rank proves nothing by itself, and the Rule 30 statement that would prove P1 is that
`N - ord_(u+1) D_N / 2` is unbounded, a bound on the vanishing order at `u = 1` that Rule 190 violates.
For P3, a sublinear exact query for the odd-excursion parity is equivalent to one for the centre bit, since
`c_n = 1 XOR sum_j o(floor(n / 2^j))` costs `o(n)` total if each term does.

**The rule does not decide any determinant.** At `u = 1` the identity `D_N = H_(N-1)(R(1, z))` is the first
step of the continued-fraction expansion of the centre series, valid for every sequence with `c_0 = c_1 = 1`.
At order five the two allowed classes, four and six excursions, are both odd and cancel, so the surplus
classes carry weight and a nonzero marked polynomial can vanish at `u = 1`. Iterating the reduction would
need a translation-invariant model of `R`, which the first-return description does not supply.

**What it does not give.** Evaluated on the lone seed, `K^i m_A` is the product of the diagram's cells at
positions `A` in row `i`, so the observable quotient is the span of the shifted centre sequences and the rank
identity is a restatement. The content would be an involution on the disjoint path systems with an odd number
of fixed points at unboundedly many orders, and none is known. The linear-complexity profile is already
catalogued (records ea4c789fd2294772, 7a656f9e4beb60b0 and the 2^25 battery) with the caveat that no finite
profile certifies unbounded rank.

**Through order 65 the vanishing order reaches 22, and it sits on one invariant factor at one order, where
Rule 190's grows on a staircase of persistent kernel directions.** With durations to 128
(`marked_from_diagram_T128.json`), `D_N(u)` is nonzero for every `N` from 4 to 65, the actual determinant is
nonzero at 27 of those orders, the rank stays within 4 of `N`, and `nu_N` takes the values 0, 2, 4, 6, 8, 10,
14 and 22, the 22 at `N = 58` where the rank is 54. Localized at `u + 1` the marked Hankel matrix is
equivalent to `diag((u+1)^(e_1), ..., (u+1)^(e_N))` with `sum e_i = nu_N` and `#{e_i = 0}` the actual rank
(`divisor_profile.py`, Smith elimination over `GF(2)[[u+1]]`; its sums and ranks agree with the determinant
table at every order). Every exponent is even, as the `(u+1)^2 = u^2 + 1` structure demands. For Rule 30 the
excess `nu_N - 2 (N - rank)` is nonzero at 17 of the 62 orders and never exceeds 14; it is carried by a
single factor at a single order (14 at `N = 12`, 16 at `N = 58`, 6 or 8 elsewhere), while a kernel direction
that persists across consecutive orders keeps exponent 2 (`N = 55..59`: three directions at exponent 2
throughout, the deep factor appearing and vanishing at 58). For Rule 190 (`divisor_profile_190_T36.json`)
the rank is 4 from `N = 4` on, and the `N - 4` exponents form a staircase, six at 2, then 6, then 20, growing
with the age of the kernel direction: the excess is 22 at `N = 12` and 40 at `N = 19`. So the Rule 190
mechanism is that permanent kernel directions deepen under the marking, and the statement to prove for
Rule 30 is that a kernel direction of the centre Hankel matrix does not survive long enough to deepen, which
is again a statement about the linear-complexity jumps and not a new handle; the one-order deep factors (12
and 58) are the feature no bounded-persistence argument explains.

**The deep factor is decided by no Hasse coefficient: it is a cancellation between the kernel direction's own
quadratic form and its coupling through the invertible block, and Rule 190's deep factors arise the same
way.** Write `H(v) = sum_k v^k H_k` with `v = u + 1` and `H_k` the Hankel matrix of the Hasse coefficient
`A_k`; for Rule 30, `A_k = z^k CT_x(B P^k)` with `P` the adjacent-11 field, and `kernel_hasse_probe.py`
checks that route against the generic `E = 1/B + Q` route at every `k < 128` and duration to 128 (for
Rule 190 `Q B = 1 + z P` fails, `source_control_check.json`, and only the generic route applies). The nonzero
elementary-divisor exponents are the Smith exponents of the Schur complement of `H(v)` on `ker H_0`, and the
probe recovers the profile at every order tried. For the direction `n` carrying the deep exponent, the first
`k` with `n^T H_k n != 0` is 2 at `N = 12` (exponent 14), 3 at `N = 24` (exponent 8) and 7 at `N = 57` and
`58` (exponents 4 and 16, the same direction `n` at both orders); `H_1 n != 0` always, and `H_k n` leaves
`im H_0` at `k = 2` at every one of these orders. So the quadratic form `n^T H(v) n` and the correction
`n^T H_KR(v) H_RR(v)^(-1) H_RK(v) n` have the same low valuation and cancel through order 13 at `N = 12` and
15 at `N = 58`; at `N = 57` the correction alone sets the exponent 4 below the quadratic form's 7. The
exponent-2 directions at `N = 57, 58` have first nonzero form at `k = 2` or `3`. Rule 190 (durations to 48,
precision 96) behaves identically: its deep direction at `N = 12` and `15` has exponent 20 with first nonzero
form at `k = 4` and `5`, and at `N = 19` the largest exponent is 10 with first nonzero form at `k = 5`, so the
Rule 190 top exponent is not monotone in `N` either. Consequently the depth of a deep factor is not a property
of the direction against any finite set of 11-pair correlations `B P^k`: for both rules it is the valuation
of a determinant-sized cancellation that involves every `H_k` up to the exponent, and the one-order deep
factors at `N = 12` and `58` have no more local description than `ord_(u+1) D_N` itself. What does separate
the rules in this probe is only what the profile already said: Rule 190's directions persist and Rule 30's
do not.

**Exponent is not a function of age, and persistence does not separate the rules either: in both, every
exponent above the floor sits on a direction at most two orders old, and Rule 190's excess grows because the
number of persistent directions grows, not because any direction deepens.** `kernel_persistence_probe.py`
follows every kernel direction of `H_N(c)` across orders. A direction survives to `N + 1` iff its zero-padded
extension lies in `ker H_(N+1)`, which is one linear condition (row `N`), so the age of a direction is its
number of trailing zeros; the Smith column matrix of the Schur complement gives the exponent filtration
`F_e = {n : some lift of n is annihilated mod v^e}` with `dim F_e = #{exponents >= e}`. Every nonzero kernel
vector is enumerated with its age and exponent while the nullity is at most 12: Rule 30 at every `N <= 65`
(durations to 128, nullity at most 4) and Rule 190 through `N = 16` (durations to 48, filtration dimensions
to `N = 24`). Rule 30 has 35 lineages and none lives longer than eight orders (born at 54, gone after 61,
exponents 6, 2, 2, 2, 2, 2, 2, 4). Leaving aside `N = 3`, where `D_3 = 0` and the exponent is the precision,
the largest exponent at age 0 is 8 (`N = 24`), at age 1 it is 16 (`N = 58`), at age 2 it is 14 (`N = 12`),
and at ages 3 to 7 it is 2 or 4. Along a lineage the exponent is not monotone (6, 2, 14 from `N = 10`;
4, 16 from 57; 8, 4 from 24; 4, 6 from 15 and from 50), and both one-order deep factors are the last
exponent of a lineage that dies at that order. Rule 190 has the same shape. Its kernel vectors, read as
polynomials `sum n_i z^i`, all have `ord_(z=1) >= 4` (the minimal polynomial of `(1110)^inf` is
`(1 + z)^4`), the direction born at `N = 5` keeps exponent 2 through the twelve orders followed and the
only vector with `ord_(z=1) < 10` and exponent above 2 is one born at `N = 7` with exponent 4 at ages 0
and 1, a vector has exponent at least 6 iff `ord_(z=1) >= 10` (`dim F_6 = N - 10` for `N >= 11`, the
count of such vectors, through `N = 24`), and the deep exponents are transients of age at most 1: 20 then
14 on `z (1 + z)^10` at `N = 12, 13`, then 6 through `N = 16`, and 20, 20 at `N = 15, 16` with no exponent
above 6 at `N = 17`. The largest exponent at any age `a >= 2` is 6 (enumerated through `N = 16`; by the
filtration no level above 6 holds a direction older than 1 through `N = 24`). So exponent against age is
bounded in both rules, and what grows without bound in Rule 190 is `dim F_6`, the number of persistent
directions, which is the nullity less a constant: the persistence lever reduces to rank boundedness itself
and is not an independent handle on P1.

**An exact congruence removes the additive background from the actual Hankel matrix: `H_(N+1)(c)` is
congruent over `GF(2)` to `diag(1, S_N)` with `S_N(i, j) = m_(i+j) + m_|i-j| + m_i m_j`, so
`rank H_(N+1) = 1 + rank S_N` at the physical rule, and every `m_n` is an explicit sum over the adjacent-11
field.** With `q_0 = 0`, `q_1 = Y`, `q_(n+1) = Y q_n + q_(n-1)` (so `q_n(x + 1/x) = x^n + x^(-n)` and
`q_i q_j = q_(i+j) + q_|i-j|`) and `Lambda(Y^n) = c_n`, put `m_0 = 0` and `m_n = Lambda(q_n(Y + 1))`. The
basis `1, q_1(Y + 1), q_2(Y + 1), ...` is unit triangular, the Gram matrix in it is
`[[1, m^T], [m, (m_(i+j) + m_|i-j|)]]`, and eliminating the first row and column leaves `S_N`. The moments
satisfy `M(z) = sum_(n>=1) m_n z^n = 1 + (1 + z^2) C(z / D) / D` with `D = 1 + z + z^2`; since
`(1 + w (x + 1 + 1/x)) B = 1 + w P` and at `w = z / D` the free propagator is
`(1 + z^2) CT_x x^j / ((1 + z x)(1 + z / x)) = z^|j|`, this is
`M(z) = sum_(t, j) eta_t(j) z^(t + |j| + 1) / D^(t + 1)` with `eta_t(j) = s_t(j) s_t(j + 1)` the 11-pairs of
the diagram (external note, 2026-10-04; the derivation was re-read). `source_basis_check.py` verifies the
congruence as a matrix identity `L H_(N+1) L^T = diag(1, S_N)`, not a rank comparison, at every `N <= 63`
for Rules 30, 190, 158 and 150 with durations to 128, and the moments from the source sum agree with the
polynomial moments through degree 126. For Rule 30 `m = 0, 0, 1, 1, 0, 1, 1, 1, 0, ...` and `rank S_N` is
`0, 1, 1, 3, 3, 5, 5, 6, 8, ...`; the controls have `S_N` of rank at most 3 (Rules 190 and 158) or zero
(Rule 150). The same note proves that a finitely supported row evolved by Rule 90 or 150 has an eventually
periodic centre iff it is mirror-symmetric about the observed cell: with `w rho^2 + (1 + alpha w) rho + w = 0`
the centre series is `(a_0 + sum_(j>=1) (a_j + a_(-j)) rho^j) / (1 + alpha w)`, and the conjugation
`rho -> 1/rho` of the quadratic extension fixes the numerator only when it is constant. The Rule 30 row at
every `t >= 2` is asymmetric (it reads 110 inward from its left edge and `1, t mod 2, t mod 2` from its
right), so every Rule-30-then-Rule-150 hybrid switched at `T >= 2` has an aperiodic centre; the edge
identities and six hybrids are checked here (`source_basis_check.json`). Rule 158, `a + b + c + bc + abc`,
shows this means nothing for P1: its rows are `(1110)^k 1` and `111 (0011)^k`, asymmetric from `t = 2`,
every hybrid aperiodic, and its own centre `(1110)^inf` periodic. What the basis buys is a rank-exact object
built from the actual 11-pairs with no marker to specialise; what it does not give is any lower bound on
`rank S_N`, and nonperiodicity of every finite shutdown is not such a bound.

**A fixed-slice involution pairs most path systems, including ones through multi-cell monomials, and
leaves the determinant in the unpaired middle states; it is generic and does not separate Rule 30 from
Rule 190.** In a system of the leading `N x N` minor, strand 0 is the point at `({0}, 0)` and every other
strand `r` has monomials `A_r` at time -1 and `C_r` at time +1. Give each candidate middle state `B != {0}`
the signature `Gamma(B)_r = w(A_r, B) w(B, C_r)` (0 off an edge, `u` on a one-cell to multi-cell edge, 1
otherwise), sort the states of each equal-signature class by size then positions, pair them consecutively,
and swap the first pair with an occupied member at time 0 in every strand. Equal signatures keep every
changed strand legal with the same marker, swapping both labels keeps the system disjoint, and the pair
list depends only on times -1 and +1, so the map is an involution preserving `D_N(u)` coefficient by
coefficient (external note, 2026-10-04; the proof was re-read). `slice_pairing_check.py`, on the
enumeration of `lift_check.py`: Rule 30 has 3, 112 and 283,239 systems at orders 2, 3 and 4, of which 1,
42 and 28,055 are fixed, with departure histograms `{1: 1}`, `{0: 8, 1: 18, 2: 16}` and
`{0: 100, 1: 3528, 2: 11610, 3: 11915, 4: 886, 5: 16}`, parities `u`, 0 and `u^3` as `D_2, D_3, D_4`
require; Rule 190 has 4 and 309 systems at orders 2 and 3 with 0 and 43 fixed, parity 0 and `u^2`. Where
the skein swap moved no system this moves most, but the fixed systems are those using only the unpaired
representative of each odd signature class, there are up to `3^(N-1) - 1` signatures for given outer
histories, and nothing here describes their parity at any order beyond enumeration.

**The source-basis congruence lifts to the marked matrix, and the marked moments have a Hasse expansion in
products of the source field alone; the Smith exponents are unchanged and the Hasse index that decides a
deep factor moves with the basis.** With `v = u + 1`, `Lambda_v(Y^n) = c_n(v)` and `m_n(v) = Lambda_v(q_n(Y + 1))`,
the same unit triangular basis change and one elimination give `L(v) H_(N+1)(v) L(v)^T = diag(1, S_N(v))` over
`GF(2)[v]`, since the pivot is `Lambda_v(1) = 1` and `q_i q_j = q_(i+j) + q_|i-j|` is rule-independent; so the
Smith exponents of `H_(N+1)(v)` are those of `S_N(v)` plus one zero and `det S_N(v) = D_(N+1)(u)`. For the
moments, let `Q B = 1 + w P` define the source field `P` (`eta_t(j) = s_(t+1)(j) + s_t(j-1) + s_t(j) + s_t(j+1)`,
the adjacent-11 field for Rule 30) and `Phi(x^j w^t) = z^(t+|j|) / D^t`, `D = 1 + z + z^2`, so that `M(z) = Phi(w P)`
is the source formula above. Since `C(v, w) = CT_x (1 + w P) G_0 / (1 + v w P)` with `G_0` the free propagator
and `(1 + z^2) / D * CT_x(F G_0)` at `w = z / D` is `Phi(F)`,
`M(v, z) = 1 + Phi((1 + w P) / (1 + v w P)) = u sum_(k>=0) v^k T_(k+1)` with `T_k = Phi(w^k P^k)`: the `k`-th
Hasse coefficient of `M / u` is the `(k+1)`-fold product of the source field under the geometric weight, with
neither the diagram `B` nor the free propagator present, where `A_k = z^k CT_x(B P^k)` carries `B`.
`marked_source_basis_check.py` checks both as exact polynomial identities for Rules 30, 190, 158 and 150 with
durations to 128: the congruence matrix at order 63 (its leading blocks are every smaller order), the Smith
exponents of `S_N(v)` against `H_(N+1)(v)` at every `N <= 63`, and the Hasse identity coefficientwise through
degree 126. For Rule 30 `T_k` has `z`-order exactly `2k`, so `deg_v m_n <= n / 2`, with equality at every even
`n` from 2 to 32; Rules 190 and 158 have `T_k` orders 0, 3, 6, 8, 12, 15, ...; Rule 150 has `P = 0` and
`M = 0`. The Schur probe rerun on `S_N(v)` at the deep orders returns the same exponents (14, 8, 4, 16 at
`N = 11, 23, 56, 57`, matching `H_12, H_24, H_57, H_58`) and the same direction at 56 and 57, but the deep
direction's first `k` with `n^T S_k n != 0` is 4, 2, 6, 6 against 2, 3, 7, 7 for `H`, and its first `k` with
`S_k n` outside `im S_0` is 4, 2, 2, 2 against 2, 3, 2, 2; the three exponent-2 directions at 56 and 57 have
both indices equal to 2 in either basis. Rule 190 at the same orders: exponents 20 and 6 at `N = 11, 23` with
first indices 4, 4 in both bases at 11, and 14, 14 top exponents at 56, 57 with first indices 10, 7 in `S`
against 10, 8 in `H`. So the lift costs nothing and buys a diagram-free Hasse series for the rank-exact object,
but the index at which a deep factor is decided is a property of the basis, not of the direction, and the
determinant-sized cancellation of the previous section is still what sets the exponent: no rank bound follows.

**A recurrence on the centre does not propagate through the source, so finite Hankel rank gives no contradiction by
local algebra alone.** If the centre satisfies `sum_k a_k c_(t+k) = 0` for `t >= T` (equivalent to eventual
periodicity over `GF(2)`), apply the same coefficients at every site, `Delta_j(t) = sum_k a_k s_(t+k)(j)`. The rule
gives exactly `Delta_j(t+1) = Delta_(j-1)(t) + Delta_j(t) + Delta_(j+1)(t) + Xi_j(t)` with
`Xi_j(t) = sum_k a_k s_(t+k)(j) s_(t+k)(j+1)`, so at the centre `Delta_(-1) = Delta_1 + Xi_0`, and nothing in
the hypothesis makes `Xi_0` vanish or satisfy the recurrence. An exact Rule 30 orbit shows the inference is
false in general: the spatially period-7 configuration with rows `1 -> 67 -> 100 -> 63 -> 1` (one period
packed as an integer, bit `j` = cell `j`) is a 4-cycle whose observed position has centre `(01)^inf`, right
neighbour `(0011)^inf` and source `cr = (0001)^inf`; `(1 + E^2)` annihilates the centre and not the source,
and their Hankel ranks are 2 and 4 (external note, 2026-10-04; `check_closure.py` verifies the cycle from the
truth table and the 64 local difference identities, `closure_results.json`). The configuration is infinite and
periodic, so it is no counterexample to P1; it shows that a recurrence argument must use the singleton origin
at the source-cancellation step. Specialised to a period `p`, `Xi_0(t) = c_t Delta_1(t)` and the identity
becomes `Delta_(-1)(t) = (1 + c_t) Delta_1(t)`, the masked-defect obstruction already catalogued: neither
"finite centre rank implies finite neighbour rank" nor "finite centre rank forces eventual source
non-cancellation on the singleton" is proved, and the source basis above expresses the same freedom in a
different coordinate.

**The extreme-degree bound on the marked determinant is vacuous from order 12 on.** With `a_N = ord_u D_N`,
`d_N = deg_u D_N` and `nu_N = ord_(u+1) D_N`, factoring out the whole power of `u` gives `nu_N <= d_N - a_N`
and hence the valid all-order inequality `rank H_N(1) >= N - (d_N - a_N) / 2` whenever `D_N` is nonzero
(external note, 2026-10-04). Had `d_N - a_N` stayed small this would have certified rank growth without
deciding any determinant. `degree_closing_test.py` (two independent series routes, Bareiss against permutation
expansion through order 7, durations to 64) gives `(a_N, d_N)` = (4, 6), (14, 16), (9, 29), (11, 43), (32, 380)
at `N` = 5, 7, 10, 12, 33, so the bound is 4 and 6 at orders 5 and 7 (equal to the rank), 2 and 3 at orders
8, 9 and 11, and 0 at order 10 and at every order from 12 to 33, where `D_33(1) = 1` and the actual rank is
33 (`degree_closing_results.json`). The information is in the cancellation at `u = 1`, not in the size of the
polynomial; the remaining obligation on this route is to contradict `(u + 1)^(2 (N - r)) | D_N(u)` for
arbitrarily large `N` using the actual histories, which no degree count does.

## Reproduction

```
uv run --offline --no-project python lift_check.py
uv run --offline --no-project --with numpy python excursion_check.py 8
uv run --offline --no-project --with numpy --with scipy python marked_from_diagram.py 30
uv run --offline --no-project --with numpy --with scipy python marked_from_diagram_fft.py 64
uv run --offline --no-project --with numpy --with scipy python marked_from_diagram_fft.py 128
uv run --offline --no-project --with numpy --with scipy python divisor_profile.py 30 128
uv run --offline --no-project --with numpy --with scipy python divisor_profile.py 190 36 192
uv run --offline --no-project --with numpy --with scipy python kernel_hasse_probe.py 30 128 128 12 24 57 58
uv run --offline --no-project --with numpy --with scipy python kernel_hasse_probe.py 190 48 96 7 8 10 12 15 19
uv run --offline --no-project --with numpy --with scipy python kernel_persistence_probe.py 30 128 128 65
uv run --offline --no-project --with numpy --with scipy python kernel_persistence_probe.py 190 48 96 24
uv run --offline --no-project python source_basis_check.py 128
uv run --offline --no-project python slice_pairing_check.py 4
uv run --offline --no-project --with numpy --with scipy python marked_source_basis_check.py 128 11 23 56 57
uv run --offline --no-project python check_closure.py
uv run --offline --no-project python degree_closing_test.py
```
