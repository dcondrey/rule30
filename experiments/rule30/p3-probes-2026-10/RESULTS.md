# P3 probes from the 2026-10-04 literature sweep: prediction-matrix rank and Hankel continued fraction

Date: 2026-10-04. Code: `p3_probes.py`; data: `p3_probes.json`. Both probes follow leads in
`docs/references/literature-2026-10-04/cx-degree-and-circuits.md` (lead 1),
`prediction-complexity.md` (leads 1-2) and `hankel-determinants.md` (lead 4).

## Pre-registration

Fixed before the full run. Implementation checks at `n <= 6` and 4096 terms were run first to
validate the code against the controls; they did not display the growth exponents or the
periodicity statistics the criteria below concern.

**Probe 1 (prediction matrix).** Object: `M_n` for Rule 30, `n = 1..12`, definition in the next
section. Hypothesis H1, the Goles-Meunier-Rapaport-Theyssier 2009 observation that Rule 30 may
have "a high one-round communication complexity but a low matrix rank": the number of distinct
rows `d(M_n)` stays at or near `2^n` while `rank(M_n)` grows like `2^{cn}` with `c < 1`.
Null: a random `2^n x 2^{n+1}` 0/1 matrix has `d = 2^n` and full row rank `2^n` over both fields
(probability of a GF(2) rank defect is below `2^{-n}`). Success for H1: `d(M_n) >= 0.9 * 2^n` for
`n >= 6` and `log2 rank_Q(M_n) / n` decreasing for `n >= 6` with `rank_Q(M_12) < 2^11`. Kill:
`rank_Q(M_n) >= 0.9 * 2^n` for every `n <= 12` (the matrix is generic), or `d(M_n) < 0.5 * 2^n`
(the one-round complexity is not maximal either). Controls with predicted values: Rules 90 and
150 are linear, so the entry is `a(x) XOR b(y)` and the rank over GF(2) and over Q is at most 2
with `d = 2`; a control violating this voids the run. Rules 110 and 54 have no prediction and
are reported. Rule 86 (the mirror of 30) is the same probe with Alice and Bob exchanged, added
because Rule 30 is left-permutive and not right-expansive, so the two halves need not be
symmetric.

**Probe 2 (Hankel continued fraction).** Object: the H-fraction of `G(t) = sum c_n t^n` over
GF(2), `c` the Rule 30 centre column, with `2^16` terms. Hypothesis H2 (Han 2016): the sequence
of partial quotients is ultimately periodic, which is equivalent to `G` satisfying a quadratic
equation over GF(2)(t) and would refute P3 (a 2-automatic column). Success for H2: an ultimate
period with at least three full repetitions inside the certified prefix, detected on the
`(degree, polynomial)` sequence. Kill: no period, and the degree distribution consistent with the
random null, where partial quotient degrees are i.i.d. with `P(d) = 2^{-d}` (Niederreiter 1988):
chi-square `p > 0.01` against that law, the mean degree within three standard errors of 2, and
the maximum degree with null tail probability above 0.01. Controls with predicted values:
Thue-Morse, paperfolding, period-doubling and Catalan-mod-2 (all quadratic over GF(2)(t)) must
come out ultimately periodic; a 16-bit LFSR output (rational) must terminate; a seeded random
series must pass the null tests; Baum-Sweet (cubic) is reported without a periodicity
prediction. A control failing its prediction voids the run.

Neither probe is a lower bound in the P3 model (see Scope).

## Definitions and citations

**Probe 1.** Goles, Meunier, Rapaport, Theyssier, "Communication complexity and intrinsic
universality in cellular automata", TCS 412 (2011) 2-21 (conference version "Communications in
cellular automata", EPTCS 1 (2009) 81-92, arXiv:0906.3284): for an ECA `f` and `n >= 1`, the
prediction problem `PRED_n` gives Alice the left `n` cells and Bob the right `n+1` cells of a
configuration of length `2n+1`; the answer is the cell at position `n` after `n` steps. The
communication matrix `M_n` has `2^n` rows (Alice's inputs) and `2^{n+1}` columns (Bob's), entries
the answer bit. Their Fact 1: the deterministic one-round complexity is `ceil(log2 d(M_n))` with
`d(M_n)` the number of distinct rows (equivalently columns, up to the direction of the single
message), and the multi-round deterministic complexity lies between `log2 rank(M_n)` and
`rank(M_n)`, the lower bound being the Mehlhorn-Schmidt log-rank bound over any field, the
rational rank giving the strongest version. Goles, Guillon, Rapaport, "Traced communication
complexity of cellular automata", TCS 412 (2011) 3906-3916, excludes Rule 30 from every theorem
because it is not right-expansive. Here the configuration is `x_0 ... x_{2n}` with Alice holding
`x_0 ... x_{n-1}` and Bob `x_n ... x_{2n}`; the output is `x_n` after `n` steps, which depends on
all `2n+1` cells and on nothing outside them, so the boundary condition is irrelevant. Ranks:
GF(2) by bit-packed elimination; Q by elimination modulo the primes `2^31 - 1` and `10^9 + 7` on
the matrix with duplicate rows and columns removed (rank is unchanged), cross-checked by
floating-point SVD; the three agreed at every entry.

**Probe 2.** Han, "Hankel continued fraction and its applications", arXiv:1406.1593 (journal
version Adv. Math. 303 (2016), reference not verified offline; the arXiv text is the one relied on): every power series `F` over a field has a unique expansion
`F = v_0 x^{k_0} / (1 + u_1(x) x - v_1 x^{k_0+k_1+2} / (1 + u_2(x) x - v_2 x^{k_1+k_2+2} / (1 + ...)))`
with `k_j >= 0`, `v_j != 0` and `deg u_j <= k_{j-1}`, finite iff `F` is rational; the Hankel
determinant `H_N(F) = det(c_{i+j})_{0 <= i,j < N}` is nonzero exactly at
`N = s_j = k_0 + ... + k_{j-1} + j`, so a quotient with `k_j = d - 1` corresponds to a block of
`d - 1` consecutive vanishing leading determinants; and if `F` over a finite field satisfies a
quadratic functional equation then the expansion is ultimately periodic. Over GF(2) every
`v_j = 1`. The literal algorithm is the recursion `x^{k}/G = 1 + u(x) x - x^{k+2} G'` with
`k = ord G`, `u x` the degree-1-to-`(k+1)` part of the inverse series and `G'` the remainder;
`p3_probes.py` runs it at precision 2048 with Newton inversion over GF(2). The fast version is
the Euclidean algorithm on `(x^M, sum_{n<M} c_n x^{M-1-n})` in GF(2)[x] with bit-packed integers,
whose partial quotients `a_j` have degrees `d_j = k_{j-1} + 1` and partial sums
`D_j = d_1 + ... + d_j = s_j` (the convergents are the Pade approximants, and
`H_N != 0 iff N in {D_j}` is the classical statement, e.g. Niederreiter, "Sequences with almost
perfect linear complexity profile", EUROCRYPT 1987). The expansion of the length-`M` truncation
agrees with that of the infinite series for every `j` with `D_j + D_{j+1} <= M`; only those
quotients are counted ("certified"). Liu, Xin, Zhang, arXiv:2501.05182, give the
`O(n log^2 n)` version; at `2^16` terms the quadratic one runs in seconds. Random null:
Niederreiter 1988 ("The probabilistic theory of linear complexity", EUROCRYPT 1988), the partial
quotient degrees of a uniformly random series over GF(q) are i.i.d. with `P(d) = (q-1) q^{-d}`.

## Probe 1 results

| rule | n | rows 2^n | rank GF(2) | rank Q | distinct rows | distinct cols | log2 rank_Q / n | one-round A->B bits | one-round B->A bits |
|---|---|---|---|---|---|---|---|---|---|
| 30 | 1 | 2 | 2 | 2 | 2 | 2 | 1.000 | 1 | 1 |
| 30 | 2 | 4 | 3 | 3 | 4 | 3 | 0.792 | 2 | 2 |
| 30 | 3 | 8 | 4 | 4 | 8 | 4 | 0.667 | 3 | 2 |
| 30 | 4 | 16 | 7 | 8 | 16 | 9 | 0.750 | 4 | 4 |
| 30 | 5 | 32 | 10 | 11 | 32 | 11 | 0.692 | 5 | 4 |
| 30 | 6 | 64 | 19 | 19 | 64 | 20 | 0.708 | 6 | 5 |
| 30 | 7 | 128 | 26 | 26 | 128 | 26 | 0.671 | 7 | 5 |
| 30 | 8 | 256 | 39 | 39 | 256 | 42 | 0.661 | 8 | 6 |
| 30 | 9 | 512 | 53 | 53 | 506 | 54 | 0.636 | 9 | 6 |
| 30 | 10 | 1024 | 79 | 79 | 1010 | 85 | 0.630 | 10 | 7 |
| 30 | 11 | 2048 | 104 | 104 | 2026 | 108 | 0.609 | 11 | 7 |
| 30 | 12 | 4096 | 153 | 153 | 4052 | 167 | 0.605 | 12 | 8 |
| 86 | 1 | 2 | 2 | 2 | 2 | 4 | 1.000 | 1 | 2 |
| 86 | 2 | 4 | 2 | 2 | 2 | 4 | 0.500 | 1 | 2 |
| 86 | 3 | 8 | 4 | 4 | 4 | 8 | 0.667 | 2 | 3 |
| 86 | 4 | 16 | 5 | 5 | 5 | 16 | 0.580 | 3 | 4 |
| 86 | 5 | 32 | 9 | 9 | 9 | 38 | 0.634 | 4 | 6 |
| 86 | 6 | 64 | 12 | 12 | 12 | 78 | 0.597 | 4 | 7 |
| 86 | 7 | 128 | 19 | 19 | 20 | 182 | 0.607 | 5 | 8 |
| 86 | 8 | 256 | 26 | 26 | 26 | 390 | 0.588 | 5 | 9 |
| 86 | 9 | 512 | 39 | 39 | 42 | 832 | 0.587 | 6 | 10 |
| 86 | 10 | 1024 | 53 | 53 | 54 | 1750 | 0.573 | 6 | 11 |
| 86 | 11 | 2048 | 79 | 79 | 85 | 3638 | 0.573 | 7 | 12 |
| 86 | 12 | 4096 | 104 | 104 | 108 | 7506 | 0.558 | 7 | 13 |
| 90 | 1 | 2 | 2 | 2 | 2 | 2 | 1.000 | 1 | 1 |
| 90 | 2 | 4 | 2 | 2 | 2 | 2 | 0.500 | 1 | 1 |
| 90 | 3 | 8 | 2 | 2 | 2 | 2 | 0.333 | 1 | 1 |
| 90 | 4 | 16 | 2 | 2 | 2 | 2 | 0.250 | 1 | 1 |
| 90 | 5 | 32 | 2 | 2 | 2 | 2 | 0.200 | 1 | 1 |
| 90 | 6 | 64 | 2 | 2 | 2 | 2 | 0.167 | 1 | 1 |
| 90 | 7 | 128 | 2 | 2 | 2 | 2 | 0.143 | 1 | 1 |
| 90 | 8 | 256 | 2 | 2 | 2 | 2 | 0.125 | 1 | 1 |
| 90 | 9 | 512 | 2 | 2 | 2 | 2 | 0.111 | 1 | 1 |
| 90 | 10 | 1024 | 2 | 2 | 2 | 2 | 0.100 | 1 | 1 |
| 90 | 11 | 2048 | 2 | 2 | 2 | 2 | 0.091 | 1 | 1 |
| 90 | 12 | 4096 | 2 | 2 | 2 | 2 | 0.083 | 1 | 1 |
| 150 | 1 | 2 | 2 | 2 | 2 | 2 | 1.000 | 1 | 1 |
| 150 | 2 | 4 | 2 | 2 | 2 | 2 | 0.500 | 1 | 1 |
| 150 | 3 | 8 | 2 | 2 | 2 | 2 | 0.333 | 1 | 1 |
| 150 | 4 | 16 | 2 | 2 | 2 | 2 | 0.250 | 1 | 1 |
| 150 | 5 | 32 | 2 | 2 | 2 | 2 | 0.200 | 1 | 1 |
| 150 | 6 | 64 | 2 | 2 | 2 | 2 | 0.167 | 1 | 1 |
| 150 | 7 | 128 | 2 | 2 | 2 | 2 | 0.143 | 1 | 1 |
| 150 | 8 | 256 | 2 | 2 | 2 | 2 | 0.125 | 1 | 1 |
| 150 | 9 | 512 | 2 | 2 | 2 | 2 | 0.111 | 1 | 1 |
| 150 | 10 | 1024 | 2 | 2 | 2 | 2 | 0.100 | 1 | 1 |
| 150 | 11 | 2048 | 2 | 2 | 2 | 2 | 0.091 | 1 | 1 |
| 150 | 12 | 4096 | 2 | 2 | 2 | 2 | 0.083 | 1 | 1 |
| 110 | 1 | 2 | 2 | 2 | 2 | 3 | 1.000 | 1 | 2 |
| 110 | 2 | 4 | 3 | 3 | 3 | 5 | 0.792 | 2 | 3 |
| 110 | 3 | 8 | 4 | 4 | 4 | 8 | 0.667 | 2 | 3 |
| 110 | 4 | 16 | 5 | 5 | 5 | 13 | 0.580 | 3 | 4 |
| 110 | 5 | 32 | 7 | 7 | 7 | 24 | 0.561 | 3 | 5 |
| 110 | 6 | 64 | 11 | 11 | 11 | 41 | 0.577 | 4 | 6 |
| 110 | 7 | 128 | 14 | 14 | 14 | 69 | 0.544 | 4 | 7 |
| 110 | 8 | 256 | 19 | 19 | 19 | 114 | 0.531 | 5 | 7 |
| 110 | 9 | 512 | 26 | 26 | 26 | 181 | 0.522 | 5 | 8 |
| 110 | 10 | 1024 | 35 | 35 | 35 | 286 | 0.513 | 6 | 9 |
| 110 | 11 | 2048 | 51 | 51 | 51 | 446 | 0.516 | 6 | 9 |
| 110 | 12 | 4096 | 66 | 66 | 66 | 679 | 0.504 | 7 | 10 |
| 54 | 1 | 2 | 2 | 2 | 2 | 4 | 1.000 | 1 | 2 |
| 54 | 2 | 4 | 3 | 4 | 4 | 5 | 1.000 | 2 | 3 |
| 54 | 3 | 8 | 5 | 6 | 6 | 8 | 0.862 | 3 | 3 |
| 54 | 4 | 16 | 9 | 10 | 10 | 14 | 0.830 | 4 | 4 |
| 54 | 5 | 32 | 13 | 15 | 15 | 22 | 0.781 | 4 | 5 |
| 54 | 6 | 64 | 21 | 23 | 23 | 34 | 0.754 | 5 | 6 |
| 54 | 7 | 128 | 31 | 35 | 35 | 52 | 0.733 | 6 | 6 |
| 54 | 8 | 256 | 46 | 52 | 52 | 78 | 0.713 | 6 | 7 |
| 54 | 9 | 512 | 69 | 78 | 78 | 112 | 0.698 | 7 | 7 |
| 54 | 10 | 1024 | 100 | 111 | 112 | 161 | 0.679 | 7 | 8 |
| 54 | 11 | 2048 | 145 | 160 | 161 | 230 | 0.666 | 8 | 8 |
| 54 | 12 | 4096 | 208 | 227 | 230 | 322 | 0.652 | 8 | 9 |

Every rank over Q agrees with the two modular ranks and the SVD rank at all 72 entries. The
linear controls hit their predicted value exactly (`rank = 2`, `d = 2` at every `n`), so the
matrix construction is right. Runtime of Probe 1: 141 s for six rules to `n = 12` (the
`n = 12` matrices are `4096 x 8192`, built from `2^25` simulated configurations each).

**Rule 30.** The distinct-row count is maximal to within one per cent (`4052/4096` at
`n = 12`), so the Alice-to-Bob one-round complexity is the full `n` bits, while the rank is
`2, 3, 4, 8, 11, 19, 26, 39, 53, 79, 104, 153`: `153` of a possible `4096` at `n = 12`, with
`log2 rank / n` decreasing monotonically from `0.708` at `n = 6` to `0.605` at `n = 12`. The
pre-registered success condition for H1 holds and the kill condition does not fire. The local
growth exponent, measured over two steps as `log2(rank_n / rank_{n-2}) / 2`, is `0.519, 0.514,
0.509, 0.486, 0.477` for `n = 8..12`, so the rank grows like `2^{n/2}` or slower on this range,
not like `2^n`. The rank over GF(2) equals the rank over Q at every `n` except `4` (7 against 8)
and `5` (10 against 11).

The rank is pinned by the other side of the split. Bob's `n+1` cells produce only
`167` distinct columns at `n = 12` (`20, 26, 42, 54, 85, 108, 167` for `n = 6..12`, the same
`2^{n/2}` growth), and `rank <= distinct columns` always. The Bob-to-Alice one-round protocol
therefore costs `ceil(log2 167) = 8` bits at `n = 12`, against the log-rank lower bound
`log2 153 = 7.26` bits for any number of rounds: the communication complexity of `PRED_12` for
Rule 30 lies in `[7.26, 8]`, and at every `n <= 12` the Bob-to-Alice message is within one bit
of the log-rank bound. The asymmetry is the rule's one-sidedness: Rule 30 is left-permutive, a
change in Alice's cells reaches the centre with certainty, while a change in Bob's cells does
not. Rule 86, the mirror, shows the same numbers with the roles exchanged, its rank sequence
being Rule 30's shifted by one (`rank_86(n) = rank_30(n-1)` for `n = 7..12`, one larger for
`n = 3..6`), and its distinct
columns are maximal (`7506/8192`) while its distinct rows are few (`108`).

Read against the 2009 observation ("high one-round communication complexity but a low matrix
rank"): confirmed if one-round means Alice (left) to Bob, since that direction needs `n` bits
while the rank is near `2^{n/2}`; not confirmed if one-round means the cheaper direction, since
Bob's single message is already within one bit of the log-rank bound. Which direction the 2009
experiments fixed is not recorded in the sweep notes. In either reading the matrix is far from
generic.

**Controls.** Rules 110 and 54, the other nonlinear rules, also have rank far below `2^n`:
`66` and `227` at `n = 12`, local exponents `0.458` and `0.516`. Low rank is therefore not a
property that singles Rule 30 out among nonlinear ECA; Rule 110 is in fact cheaper on both
sides (`66` distinct rows). The pattern that does single Rule 30 out is the maximal count on one
side with the `2^{n/2}` count on the other.

**Proposition 12.** Goles et al. prove (Prop. 12 of the TCS version, Prop. 3 of the EPTCS one)
that for every `k >= 1` there is a CA with `CC(PRED) in O(n^{1/k})` whose `PRED` is
P-complete, so communication complexity and P-completeness are independent measures. The
reading for this table: a rank of `153` at `n = 12`, and the `[7.26, 8]`-bit communication cost
it implies, say nothing about the sequential cost of computing the centre cell, in either
direction. A low rank does not make `PRED_30` easy, and a proof that `PRED_30` is P-complete
(none exists) would not raise the rank. The rank measures how much the two halves of the input
must tell each other, which for Rule 30 is governed by the weak right-to-left influence and
not by the difficulty of the computation.

## Probe 2 results

| series | certified quotients | mean degree (null 2) | z | max degree (null E ~ log2 m) | P(max >= obs) | chi-square (dof) | p | ultimate period (preperiod, period) |
|---|---|---|---|---|---|---|---|---|
| Rule 30 centre column | 16339 | 2.0053 | +0.48 | 14 (14.0) | 0.864 | 15.5 (11) | 0.1596 | none |
| random, seed 20261004 | 16320 | 2.0074 | +0.67 | 13 (14.0) | 0.981 | 5.6 (11) | 0.8965 | none |
| Thue-Morse (quadratic) | 16383 | 2.0000 | +0.00 | 2 (14.0) | 1.000 | 49149.0 (2) | 0.0 | (1, 1) |
| Catalan mod 2 (quadratic) | 32767 | 1.0000 | -128.00 | 1 (15.0) | 1.000 | 32767.0 (1) | 0.0 | (1, 1) |
| paperfolding (quadratic) | 19659 | 1.6667 | -33.05 | 3 (14.3) | 1.000 | 15290.3 (3) | 0.0 | (1, 6) |
| period-doubling (quadratic) | 16383 | 2.0000 | +0.00 | 2 (14.0) | 1.000 | 49149.0 (2) | 0.0 | (1, 1) |
| Baum-Sweet (cubic) | 12043 | 2.7207 | +55.92 | 3 (13.6) | 1.000 | 59738.2 (3) | 0.0 | none |
| LFSR-16 (rational) | 3 | 3.3333 | +1.63 | 5 (1.6) | 0.176 | 0.0 (0) | - | terminates (direct recursion: remainder 0 after 4 quotients, 24 terms) |

Table: Rule 30 against the random null and the quadratic controls. Certified quotients are those
determined by `2^16` terms (`D_j + D_{j+1} <= 65536`); the last certified partial sum for Rule 30
is `D = 32765`. Runtime of Probe 2: 63 s for the eight series including the brute-force checks.

**Validation.** At every series the literal Han recursion at precision 2048 and the Euclidean
expansion agree on `k_{j-1} + 1 = d_j` for every quotient both produce (512 for Rule 30), the
H-fraction rebuilt from its quotients reproduces the input series over the terms it consumed,
and the orders `N <= 200` at which the brute-force GF(2) Hankel matrix `H_N` is nonsingular are
exactly the partial sums `D_j`. The rational control terminates (four quotients, remainder
identically zero over the remaining 2024 terms), and all four quadratic controls come out
ultimately periodic, as Han's theorem requires: Thue-Morse and period-doubling have every
quotient of degree 2 from `j = 2` (period 1), Catalan mod 2 has every quotient of degree 1
(all leading Hankel determinants nonzero), paperfolding has the degree pattern `1,1,3,3,1,1`
repeating with period 6 in the `(degree, polynomial)` pairs. Baum-Sweet, cubic, has degrees in
`{1, 3}` only and no period in 12043 quotients, consistent with its known bounded but
non-periodic expansion.

**Rule 30.** No ultimate period in 16339 certified quotients, on the `(degree, polynomial)`
sequence or on the degree sequence alone. The degree counts:

| degree d | Rule 30 count | null expectation `m 2^{-d}` | random control |
|---|---|---|---|
| 1 | 8148 | 8169.5 | 8169 |
| 2 | 4129 | 4084.8 | 4052 |
| 3 | 2040 | 2042.4 | 2056 |
| 4 | 996 | 1021.2 | 975 |
| 5 | 494 | 510.6 | 529 |
| 6 | 239 | 255.3 | 267 |
| 7 | 148 | 127.7 | 133 |
| 8 | 63 | 63.8 | 72 |
| 9 | 41 | 31.9 | 33 |
| 10 | 26 | 16.0 | 15 |
| 11 | 6 | 8.0 | 10 |
| 12 | 3 | 4.0 | 8 |
| 13 | 4 | 2.0 | 1 |
| 14 | 2 | 1.0 | 0 |

Mean degree `2.0053` (`z = +0.48`), chi-square `15.5` on 11 degrees of freedom (`p = 0.16`),
maximum degree 14 where the null expects about `log2 16339 = 14.0` and gives `P(max >= 14) =
0.86`. The seeded random series gives `2.0074`, `p = 0.90`, maximum 13. The pre-registered kill
for H2 fires on every criterion: the Rule 30 expansion resembles the random null and nothing in
it resembles the quadratic controls, whose degrees are bounded by 3 and periodic from the second
quotient. This is the continued-fraction form of the linear-complexity-profile result already in
the catalog (the quotient degrees are the jumps of the Berlekamp-Massey profile, so the
`2^25`-term profile battery is the same statistic at larger length); the new content is the
explicit Han correspondence with the Hankel zero pattern and the periodicity test, which is
the exact negative of Han's quadratic criterion.

**Cross-check with the Hankel zero pattern.** The H-fraction predicts that the leading
determinant `det H_N(c)` over GF(2) vanishes exactly at the `N` not of the form `D_j`. For
`N <= 65` the `D_j` are `1, 2, 4, 6, 9, 13, 14, 17, 20, 21, 23, 26, 27, 28, 33, 36, 37, 38, 39,
41, 44, 45, 46, 47, 48, 53, 62, 64, 65`, and `experiments/rule30/hankel-lift/
divisor_profile_30_T128.json` records nullity 0 at exactly these 29 orders and positive nullity
at the other 36 (`3, 5, 7, 8, 10, 11, 12, 15, 16, 18, 19, 22, 24, 25, 29, 30, 31, 32, 34, 35, 40,
42, 43, 49, 50, 51, 52, 54, 55, 56, 57, 58, 59, 60, 61, 63`): no mismatch at any of the 65
orders. The profile's ranks also equal the brute-force GF(2) ranks of `H_N(c)` at all 65 orders.
The largest zero block below 65 is `N = 54..61`, eight consecutive vanishing determinants, which
is the quotient of degree 9 at `D_j = 62` (`k = 8` in Han's indexing). Note that the rank of
`H_N` inside a block is not `D_{j-1}` (at `N = 8` the profile rank is 7 with `D = 6`); the
H-fraction fixes which determinants vanish, not the nullity. Over the full certified range the
largest blocks are of size 13 (`N = 32261..32273` and `N = 23291..23303`); a block that never
closes would be a finite Hankel rank and eventual periodicity of the column, and none opens.

## Scope

**Neither probe is a lower bound in the P3 model**, where the object is the cost of a uniform
procedure that outputs `c_n` for the one lone-seed orbit (the catalog's `p3_total_cost`), and
the two probes are not even lower bounds in their own models. Probe 1 measures the prediction
matrix of `PRED_n` over all `2^{2n+1}` inputs; its result is upper-bound-shaped (a rank of
`153` and an 8-bit protocol at `n = 12`), and a communication lower bound, had one appeared,
would bound the information the two halves of an arbitrary input must exchange, not the time
of a uniform algorithm on one input; by Proposition 12 the two measures are independent. To
become a lower bound of any kind it would need a proof that `rank(M_n) >= 2^{cn}` for all `n`,
which would give multi-round communication `Omega(n)` for `PRED_30`; to bear on P3 it would
further need a reduction from the single-orbit query problem to two-party prediction, and no
such reduction is known for any rule. Probe 2 is a finite non-periodicity statement to `2^16`
terms. A proof would need the quotient sequence shown non-periodic for all `N` (equivalently
`G` not quadratic over GF(2)(t)), and that still leaves the algebraic degrees three and above,
as Baum-Sweet shows a cubic series can have bounded quotient degrees; P3 needs `G`
transcendental (non-automatic, by Christol), and even non-automaticity is a structural
statement that implies no time bound in the uniform model. What each probe does establish is
negative evidence at the stated sizes: the prediction matrix is not generic, and the Hankel
continued fraction is indistinguishable from the random null and unlike any quadratic series.

Runtime: 204 s total on one core (`uv run --offline --no-project --with numpy python
p3_probes.py`, default arguments), 141 s for Probe 1 and 63 s for Probe 2.
