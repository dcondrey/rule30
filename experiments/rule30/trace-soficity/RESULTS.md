# Soficity of the Rule 30 trace subshifts (Kopra Problem 3.1.13): finite data on the width-1 and width-2 column languages

Date: 2026-10-04. Target: J. Kopra, PhD thesis (Turku 2019), Problem 3.1.13, "Is W30
regular?", i.e. are all trace subshifts of Rule 30 on the full shift {0,1}^Z sofic. This is
a statement about the column traces of ALL configurations and is independent of P1 (the
single-seed centre-column problem). Scripts and JSON artifacts are in this directory; every
script is run with `uv run --offline --no-project --with numpy python <script>` and writes
one JSON artifact next to it.

## 0. Pre-registration (written before any computation)

Objects. W30 is Rule 30, x_i(t+1) = x_{i-1}(t) XOR (x_i(t) OR x_{i+1}(t)), on {0,1}^Z.
The width-w trace language at length n, L_w(n), is the set of n x w blocks
(x_0(t), ..., x_{w-1}(t))_{t=0..n-1} that occur in the space-time diagram of some
configuration. p_w(n) = |L_w(n)| is the factor complexity of the width-w trace subshift
Xi_[0,w). Kopra's Def 2.4.4 regularity requires every Xi_[0,w) to be sofic; since a factor
of a sofic shift is sofic and Xi_[0,1) is a factor of Xi_[0,2), width-2 non-soficity would
answer Problem 3.1.13 in the negative, and width-1 soficity says nothing about width 2.

Known before this work (validation targets, not findings). Rule 30 is left-permutive, so
every binary sequence is a width-1 column trace: L_1(n) = {0,1}^n, Xi_[0,1) is the full
shift, trivially sofic (NKS note 10-10 states "all 2^t single columns occur"). NKS note
10-10 states that "only about 2.25^t of the 4^t pairs of adjacent columns" of length t
occur. The catalogue records r30-srs-*, r30-onr-* and r30-rst-* concern the DRIVEN
half-line (cell 0 forced to t mod 2) and its decimated column-1 trace R (even times) and the
endpoint languages L_m(c); they are not the full-shift trace languages. R is the image of
the fibre of L_2 over the column-0 word 0101... under decimation to even times, so
"Xi_[0,2) sofic" implies "R regular" (regular languages are closed under intersection with
a regular set and under the decimation transduction); the contrapositive is the only
transfer, and it runs from the catalogued object to the thesis problem, not back.

Method (A). L_2(n) is enumerated by the exact height recursion proved in section 2:
(a, b) in L_2(n) iff there is c in {0,1}^(n-1) with (b[0..n-2], c) in L_2(n-1) and
a(t) = b(t+1) XOR (b(t) OR c(t)) for t < n-1, a(n-1) free. Validation: the recursion must
reproduce brute-force enumeration over all 2^(2n) initial windows for n <= 8, and the fibre
over the drive word decimated to even times must reproduce the catalogued |R_m| for every m
reachable. Pre-registered reading: the ratio p_2(n)/p_2(n-1) is reported; it is consistent
with the NKS figure if it lies in [2.20, 2.30] over the last five computed n. No claim about
soficity is read off p_2 (Kopra 2021 Thm 4.3: a sofic shift with the same complexity
function as a non-sofic trace exists).

Method (B). Jalonen-Kari (LNCS 10875, 2018) define, for a radius-r CA, X_n(F) as the set of
locally valid width-n strips (bi-infinite in time, local rule satisfied at every interior
column at every time) and Sigma_{i,n}(F) = pi_[i,i+2r)(X_n(F)) for n >= 2r, i in
{0, ..., n-2r}: the width-2r column words that extend i columns to the left and n-i-2r
columns to the right. F has the left-extension property if there exist i and N with
Sigma_{i,n} = Sigma_{i+m,n+m} for all n >= N, m >= 0 (left extension beyond i never cuts
the set further at fixed right extension). Theorem 2 there: a surjective ultimately
right-expansive CA with the left-extension property has the pseudo-orbit tracing property
and a transitive sofic canonical trace. Rule 30 is left-permutive, hence ultimately
LEFT-expansive, so the hypothesis that applies is the mirror image: the RIGHT-extension
property, Sigma'_{j,n} = Sigma'_{j+m,n+m} with j the right extension and n-2-j the left
extension. Pre-registered expectations. (B1) The original left-extension property holds for
Rule 30 with i = 0 by left-permutivity (a left column is determined by the two to its
right); this is proved in section 3 and verified to depth T = 10. (B2) For the mirrored
property, write P_j^T for the set of height-T width-2 blocks with a locally valid strip of
j further columns to the right, and j*(T) = min{j : P_j^T = L_2(T)}. If j*(T) is bounded
over the computed T (constant for the last four T), that is finite evidence for the
mirrored property and hence for soficity (not a proof: equality of subshift languages at
one length is not equality of subshifts). If j*(T) grows with T, then for every j <
j*(T_max) the subshift Sigma'_j strictly contains Xi_[0,2) (a proof, since the languages
differ), so the mirrored Theorem 2 cannot be invoked with any such j, and the route stays
open only through j >= j*(T_max); the statement "j*(T) -> infinity" would need a proof.
Kill for the soficity-by-extension route: j*(T) >= T - 2 for all computed T.

Method (C). For a fixed k, the k-truncated follower set of u is F_k(u) = {v in L_2(k) : uv
in L_2(|u|+k)}. N_l(k) = number of distinct F_k(u) over u in L_2(l), and N_<=l(k) over all
u of length <= l. Lind-Marcus Thm 3.2.10: X sofic iff finitely many (untruncated) follower
sets; distinct truncations are distinct follower sets, so N_<=l(k) is a lower bound on the
number of follower sets of Xi_[0,2), hence on the states of any right-resolving
presentation. Pre-registered reading: N_l(k) constant in l over the last three computed l
at every k is "consistent with sofic" (and, per the catalogued r30-rst-follower-sets-no-signal
and lead 8 of combinatorics-on-words.md, growth is also consistent with sofic at finite
k); the deliverable is the lower bound max N_<=l(k) and its growth per unit l. Minimal
forbidden factors MF_2(n) = words of length n not in L_2 whose two length-(n-1) factors are
in L_2; the count by length and its growth ratio are reported and compared with p_2 and
with the catalogued MFF counts of R.

Method (D). Kopra 2021 Def 1.6: w in L(X) is synchronizing if for all u, v in L(X), uw in
L(X) and wv in L(X) imply uwv in L(X). Bounded test at (p, q): for every w of length l,
every u of length p with uw in L_2 and every v of length q with wv in L_2, check uwv in
L_2(p+l+q). A violating pair (u, v) is a certificate that w is not synchronizing (the
definition quantifies over all u, v). A word with no violation at (p, q) is a survivor;
survivors can only shrink as p, q grow, because a violating u extends to the left and a
violating v to the right inside the factorial extendable language. Pre-registered
reading: the finite search PROVES "no word of length <= l_max is synchronizing" whenever
every such word has a certificate; survivors at the largest feasible (p, q) are reported
with their structure and are candidates, not synchronizing words. Kopra's Theorem 3.21
(multiplication automata) is the template for "not synchronizing"; the analogous theorem
for Rule 30 would need an argument that every word has a violating pair, which finite data
cannot supply.

What this work cannot establish. Soficity or non-soficity of Xi_[0,2). Cervelle-Formenti-
Guillon (STACS 2010, Thm 5.6) make soficness of traces undecidable, and no finite
antidictionary, follower-set count or complexity sequence decides it. Every numerical
statement below is a theorem about finite blocks of the stated lengths and nothing more.

## 1. Prior work this builds on

- `experiments/attack-series/frontier_attack/a10_trace_soficness/trace_soficness.md`
  (2026-08-30, not in the catalogue): the rightward-extendability chain Q_k with
  Xi_[0,2) = intersection of the Q_k (its Proposition 2), the automaton fixed-point run
  (|Q_k| minimal-automaton states 3, 8, 14, 42, 185, 1000, 7020, 90318 for k = 1..8, no
  fixed point, killed at k = 9), the measured depth law "Q_k agrees with Xi_[0,2) exactly on
  words of length <= k+3", the follower table f(n, m) on the exact language L_14 with the
  lower bound 492 distinct follower sets, and ten pumped candidate families x y^j with
  |y| = 3 verified pairwise-separating for j <= 3 only, capped by the window. Its named
  missing Lemma U is restated in section 7. Its `a22` follow-on produced no data (killed).
- Catalogue records on the driven half-line: r30-rst-* (|R_m| to m = 60, 4,189 minimal
  forbidden factors, 16-step follower counts, pumpable factors), r30-srs-* (Nerode classes
  of the endpoint languages L_m(c) grow 1.77x per symbol), r30-onr-* (DFA lower bound 2^18
  for L_1(c) by the 1^m anti-periodic suffix family; no uniform mechanism found). Section 2
  gives the exact relation between R and the width-2 language.
- Jalonen-Kari 2018, Kopra 2021 Def 1.6 / Thm 3.18 / Thm 3.21, Lind-Marcus Thm 3.2.10,
  Cervelle-Formenti-Guillon 2010 Thm 5.6, as quoted in
  `docs/references/literature-2026-10-04/dy-trace-subshifts.md` and
  `docs/references/literature-2026-09-17/combinatorics-on-words.md`.

## 2. Definitions and the two exact reductions used

Width-w trace language. L_w(n) = {(x_0(t), ..., x_{w-1}(t))_{t<n} : x in {0,1}^Z}, the
n-blocks of the trace subshift Xi_[0,w) = closure of the column traces. The block
depends only on cells -(n-1) .. w-1+(n-1) of x at time 0, every finite window extends to a
configuration, so L_w(n) is the set of blocks of the light-cone evolution of all
2^(w+2n-2) windows (brute force, used for validation at n <= 8).

Height recursion (Proposition A). For n >= 2, (a, b) in L_2(n) iff there exists c in
{0,1}^(n-1) with (b|_{t<n-1}, c) in L_2(n-1) and a(t) = b(t+1) XOR (b(t) OR c(t)) for
every t < n-1.
Proof. (=>) Take a configuration realising (a, b) at columns 0, 1 and let c be its column
2 at times < n-1; (b|_{t<n-1}, c) is realised by the same configuration shifted left by
one, and the rule at column 1 gives the stated identity. (<=) Let y realise (b', c) at
columns 0, 1 and shift it so that they sit at columns 1, 2, b' = b|_{t<n-1}. For t < n-2
the rule at column 1 forces column 0 at time t to equal a(t) (the identity solves for
the left input). Flipping the single cell x_j(0) changes, at time s, only cells at
positions <= j+s (the right front advances one cell per step, and a cell at the front
changes exactly, because its left input is the only changed input). Flip x_{-(n-2)}(0)
if needed: the front reaches column 0 at time n-2 and column 1 at time n-1, so it
leaves columns 0..2 at times <= n-3 and columns 1, 2 at times <= n-2 unchanged, flips
x_0(n-2) and hence sets b(n-1) to the required value (the identity at t = n-2 then holds
because the diagram is a real evolution). Then flip x_{-(n-1)}(0) if needed: its front
reaches column 0 only at time n-1 within columns 0..2 and times <= n-1, so it sets
a(n-1) without disturbing anything else. Cells to the left of the front may change, which
is irrelevant. QED (also validated by brute force for n <= 8, section 3).
Consequently |L_2(n)| <= 4 |L_2(n-1)|, and L_1(n) = {0,1}^n (choose c freely).

Conjugacy of the wider traces (Proposition B). For every k >= 2 the factor map
Xi_[0,k) -> Xi_[0,2), (c_0, ..., c_{k-1}) -> (c_{k-2}, c_{k-1}), is a topological
conjugacy; its inverse is the sliding block code c_{i-1}(t) = c_i(t+1) XOR (c_i(t) OR
c_{i+1}(t)) applied k-2 times (memory 0, anticipation 1 in time).
Proof. Left-permutivity: on a bi-infinite-in-time space-time diagram, two adjacent
columns determine every column to their left, and the inverse formula is the rule solved
for its left input; the image of the inverse is in Xi_[0,k) because it is a space-time
diagram column block by construction. QED.
Hence every trace subshift of width >= 2 is sofic iff Xi_[0,2) is, Xi_[0,1) is the full
shift, and with Kopra's remark that regularity of W30 is soficity of all its trace
subshifts, W30 is regular iff Xi_[0,2) is sofic. The a10 document had only the
unconditional direction (Xi_[0,2) non-sofic => not regular) and left the converse to
Blanchard-Maass / Di Lena; Proposition B makes both directions elementary. (The measured
|L_3(n)| = 2 |L_2(n)| of a10 is a corollary: c_0 at time n-1 is the only free cell.)

The driven half-line (Proposition C). R_m (catalogue) is the set of words
(s(2k, 1))_{k<m} of the half-line driven by s(t, 0) = t mod 2. By left-permutivity every
column-0 word is realisable by a choice of the left half, and the right half-line given
column 0 evolves as the driven half-line, so R_m = {(b(0), b(2), ..., b(2m-2)) : (p, b) in
L_2(2m-1), p = 0101...}. Regular languages are closed under intersection with a regular
set and under the even-position decimation transduction, so Xi_[0,2) sofic => R regular,
and a non-regularity proof for R would answer Problem 3.1.13 in the negative. R is the
catalogued object whose Nerode-class and forbidden-factor data exist (r30-rst-*). The
endpoint languages L_m(c) of r30-srs-* and r30-onr-* (and the 2^18 DFA bound of
r30-onr-dfa-lower-bound-two-to-the-eighteen) are defined through the endpoint transducer
of the driven half-line; their relation to R, and hence to Xi_[0,2), is NOT established
in this work and must not be assumed: a non-regularity theorem for L_1(c) answers
Problem 3.1.13 only after a regular-transduction link from L_1(c) to R or to L_2 is
written down. Validation of Proposition C: the decimated fibre computed from L_2(2m-1)
reproduces the catalogued |R_m| for every odd height 1..21 (m = 1..11), section 3.
Trace convention: Xi_[0,w) is taken on t >= 0; Rule 30 is surjective, so every finite
block has preimages and the language, hence soficity, is the same for the two-sided
(bi-infinite time) trace used by Jalonen-Kari.

Jalonen-Kari sets. For radius r = 1, X_n(F) is the set of locally valid width-n strips
(bi-infinite in time), Sigma_{i,n} = pi_[i,i+2)(X_n(F)) the width-2 columns with i
locally valid columns to the left and n-2-i to the right. Left-extension property:
exist i, N with Sigma_{i,n} = Sigma_{i+m,n+m} for all n >= N, m >= 0.
Proposition D. Rule 30 has the left-extension property with i = 0, N = 2: a locally valid
strip extends to the left by one column always (the left column is the rule solved for
its left input), so Sigma_{i,n} = Sigma_{0,n-i} for every i and the property holds with
m arbitrary. This is the wrong direction for Rule 30: Theorem 2 of Jalonen-Kari pairs
the LEFT-extension property with ultimate RIGHT-expansivity, and Rule 30 is ultimately
left-expansive (two space-time diagrams agreeing on columns 0, 1 agree on every column to
the left, so a difference anywhere on the left is seen in the window) but not shown to
be right-expansive (a 1 in column 1 masks column 2: c_1(t+1) = c_0(t) XOR 1 whatever
c_2(t) is). The applicable hypothesis is the mirror, the RIGHT-extension property:
exist j, N with Sigma'_{j,n} = Sigma'_{j+m,n+m}, j the right extension. By Proposition D
Sigma'_{j,n} depends only on j, call it Sigma'_j = the set of width-2 columns with j
locally valid columns to the right; Sigma'_0 is the full shift on {0,1}^2, Sigma'_j is
sofic (projection of a vertex shift on {0,1}^(j+2)), the chain is decreasing, its
intersection is Xi_[0,2) by compactness, and the mirrored property says the chain
stabilises: Sigma'_j = Sigma'_{j+1} for some j. That is exactly a10's chain Q_j and its
(U-pos), and stabilisation gives soficity directly, with Theorem 2 adding the
pseudo-orbit tracing property and transitivity. The finite test (Method B) compares the
height-T languages P_j^T of Sigma'_j with L_2(T); extension in time is free (forward:
the boundary columns of a strip are unconstrained; backward: every finite row has a
preimage of width two more by left-permutivity), so P_j^T is exactly the length-T
language of Sigma'_j, and P_j^T != L_2(T) proves Sigma'_j != Xi_[0,2).

## 3. (A) Width-1 and width-2 trace languages

Script `a_enumerate.py` (artifact `trace-languages.json`), library `trace_lang.py`
(self-test: recursion equals brute force for n = 1..8). Run to height 21 in 1240 s.

Validation (labelled validation, not findings): the recursion reproduces the brute-force
enumeration of all 2^(2n) cell windows for n <= 8; the projection to each single column is
all of {0,1}^n for n = 1..21 (width 1 is the full shift, the known fact); the decimated
fibre over the drive word 0101... reproduces the catalogued |R_m| at every odd height
(m = 1..11).

Width 1: p_1(n) = 2^n, minimal forbidden factors: none. Width 2:

| n | p_2(n) | p_2(n)/p_2(n-1) |
|---|---|---|
| 5 | 200 | 2.500 |
| 8 | 2,916 | 2.404 |
| 10 | 16,476 | 2.366 |
| 12 | 89,844 | 2.320 |
| 15 | 1,089,000 | 2.285 |
| 18 | 12,684,636 | 2.259 |
| 19 | 28,574,636 | 2.2527 |
| 20 | 64,200,720 | 2.2468 |
| 21 | 143,901,720 | 2.2414 |

The full sequence n = 1..21 is in the artifact. p_2(n)/4^n falls from 0.0445 (n = 8) to
3.3e-5 (n = 21). The ratio is strictly decreasing, with decrements 0.0076, 0.0063, 0.0059,
0.0054 over n = 17..21, so the NKS figure "about 2.25^t" is a snapshot of a ratio still
falling through 2.25 at n = 19..20, not a limit; the last five ratios lie in the
pre-registered [2.20, 2.30]. log2 of the last ratio is 1.164 bits per step. Reading the
limit of the ratio, hence the entropy of Xi_[0,2), from these 21 terms is extrapolation
(conjecture); p_2(n)^(1/n) = 2.446 at n = 21 is dominated by the prefactor. Entropy
of Xi_[0,2) is a topological invariant of the language growth (inference from the
definition); nothing here proves a limit exists below 2.24.

## 4. (B) The Jalonen-Kari extension property

Script `b_extension.py` (artifact `extension-property.json`, logs `b_extension*.log`).
Provenance: the definition of Sigma_{i,n} was read from the Springer chapter page text
(pi_[i,i+2r)(X_n(F)), "extendable left by i columns and right by n-i-2r columns without
violating the local rule"); the reading of X_n(F) as locally valid width-n strips is this
work's interpretation of that description, the PDF body was not available.
Exact objects: P_j^T, the height-T width-2 blocks with j locally valid columns to the
right, computed from the full 4^T universe by j applications of the right-extension
operator; Q_i^T the same on the left. Left side: Q_i^T = the whole universe for i = 0..4
and every T <= 12 (Proposition D, verified, not assumed). Right side:

| T | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| j*(T) | 1 | 2 | 2 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |

with j*(T) = min{j : P_j^T = L_2(T)} and P_j^T = L_2(T) for all larger j (each chain was followed to j = T, is monotone decreasing and constant from j*).
For T = 6..12, j*(T) = T - 3, i.e. P_{T-4}^T strictly contains L_2(T): width-2 blocks of
height T whose rightward extension fails first at depth T-3. This reproduces exactly the
depth law measured independently by a10 through automaton construction ("Q_k agrees with
Xi_[0,2) on words of length <= k+3"). Sizes of P_j^T, e.g. T = 12: 16,777,216; 708,588;
129,640; 108,848; 98,276; 93,204; 90,820; 89,976; 89,876; 89,844 (= |L_2(12)|).

What holds. (i) The original left-extension property holds for Rule 30 (every i, N = 2),
by left-permutivity; this is the hypothesis of Jalonen-Kari Theorem 2 whose other
hypothesis, ultimate RIGHT-expansivity, Rule 30 does not have (it is left-expansive).
(ii) The mirrored (right-extension) property fails at every j tested: for each j < T-3
the subshift Sigma'_j differs from Xi_[0,2) already at height T, a proof for those j. Since
T was computed only to 12, "fails for j <= 8" is the proved statement; "fails for every
j" is the conjecture j*(T) = T - 3 for all T (matches a10's depth law, measured to k = 7
there, to T = 12 here), unproved.
What it implies by the paper. Theorem 2 (quoted in section 0) gives soficity only when
the property holds; its failure is not a non-soficity theorem. The paper's Proposition
6 ("There exists a right-expansive cellular automaton with a non-sofic trace") shows
only that one-sided expansivity does not force soficity. The paper leaves open whether
(left-)expansivity implies the extension property (quoted in the sweep file). So: failure
of the mirrored property for every j would exclude the Theorem 2 route for Rule 30, would
establish Sigma'_j != Xi_[0,2) for every j (an infinite strictly decreasing chain of
sofic shifts, which a10 already noted can still intersect in a sofic shift), and says
nothing about soficity. The test therefore closes the Theorem 2 route if j*(T) -> infinity
and decides nothing else. Pre-registered kill (j*(T) >= T - 2 for all T): not met,
j*(T) = T - 3, but j*(T) grows linearly, so the bounded-j* soficity-by-extension reading
is refuted at T <= 12.

## 5. (C) Follower sets and minimal forbidden factors of the width-2 language

Script `c_followers.py` (artifact `follower-sets.json`, language to height 20, follower
horizon m <= 6, sets compared through two independent 64-bit additive hashes plus the set
size; the pumped families of section 5.3 use exact set comparison). f(n, m) = number of distinct F_m(u) over u in L_2(n); the values agree with
a10's independent table wherever they overlap (e.g. f(5,5) = 54, f(6,6) = 169,
f(7,6) = 267, f(8,6) = 416).

5.1 Saturation in the word length n. For fixed m the count stops growing in n:

| m | f(n, m) | saturated from n |
|---|---|---|
| 1 | 3 | 1 |
| 2 | 7 | 6 |
| 3 | 19 | 8 |
| 4 | 71 | 11 |
| 5 | 503 at n = 15, still rising by 31 per step (differences 57, 40, 40, 31) | not reached |
| 6 | 1,980 at n = 14 (pooled over shorter words: 1,984), rising by about 294 | not reached |

The saturation values 3, 7, 19, 71 grow with m (ratios 2.3, 2.7, 3.7). a10's value
66 at n = 10 for m = 4 is a not-yet-saturated figure; its guessed formula 2*3^(m-1)+1
(3, 7, 19, 55) is refuted again, 71 > 55. Lower bound on follower sets (words of length
<= 14, horizon 6): 1,984 distinct sets, versus a10's 492; it rises with both parameters
and is a lower bound on the number of follower sets of Xi_[0,2) (distinct truncations
imply distinct untruncated sets).
Reading. Saturation in n at each fixed m is what a sofic language shows, and the
saturation is reached later and at a higher level as m grows; a sofic language needs a
single bound over all m, so the sequence 3, 7, 19, 71 (m = 1..4) says only that the
quotient is not small. It cannot separate sofic from non-sofic (Kopra 2021 Thm 4.3;
combinatorics-on-words.md lead 8).

5.2 Minimal forbidden factors. MF_2(n) for n = 2..20: 4, 4, 4, 0, 8, 20, 40, 96, 208,
496, 1008, 2176, 4660, 9372, 19740, 39640, 83656, 171904, 362628 (total 695,664). The
words of length 2 are 20, 21, 32, 33 (letter a = c_0 + 2 c_1): after c_1 = 1 the next c_1
equals 1 - c_0 (c_1(t+1) = c_0(t) XOR 1 whatever c_2(t) is). MF_2(5) = 0. Growth ratio MF_2(n)/
MF_2(n-1) over n = 16..20: 2.11, 2.01, 2.11, 2.05, 2.11 (period-two sawtooth; two-step
ratios 4.34), about 2.08 per step, below the 2.24 growth of p_2. MF_2(n)/p_2(n) = 0.0056
at n = 20 and is falling. The count grows geometrically with no visible period or
plateau; by Crochemore-Mignosi-Restivo / Beal-Mignosi-Restivo (L regular iff MF(L)
regular) a regular language has an antidictionary of regular type, which constrains
MF_2(n) to a rational generating function, so a linear recurrence test is possible: no
recurrence was fitted here (19 terms, pre-registration did not include it), so this
remains an untested necessary condition, not a finding. Comparison with the catalogued
driven half-line R: its MFF counts grow about 1.1 per unit of m, an unlike object
(even times only, one fibre), so no rate equivalence is claimed.

5.3 Pumped candidate families of a10. Words x y^j with |y| = 3, follower horizon m = 3 and
4, extended to the window of this run (height 20). The a10 best family x = [0], y =
[0,1,3] (follower sizes 20, 12, 8 for j = 1..3, m = 3) has follower sets pairwise
distinct for j = 1..3 and then the word 0(013)^4 (length 13) has an empty follower
set at horizons 3 and 4, so it is not in the language: the family leaves the language at j = 4, so its
separation is a finite-length effect, not a pump. With x empty and the other nine y of
a10, every family has follower sets that coincide from j = 2 or 3 on (e.g. y = [0,0,3]:
12, 12, 12, 12, 12 through j = 5), so none separates indefinitely. This is the first
evidence about the family candidates beyond j = 3: the ten a10 candidates are
not pump families on the tested x. (Only x = [] and a10's x = [0] were tested; a10's
other x of length <= 2 were not re-enumerated.)

## 6. (D) Synchronizing words (Kopra 2021 Definition 1.6)

Script `d_synchronizing.py` (artifact `synchronizing-words.json`), language to height 21,
word lengths 1..8, bound (p, q) with p + l + q <= 21. Definition as pre-registered. A
word with a violating pair (u, v) is certified NOT synchronizing, an exact theorem about
that word. Number of surviving words at the largest symmetric bound:

| l | words | survivors at p = q = 1, 2, 3, 4, 5, 6, 7 | certified non-synchronizing |
|---|---|---|---|
| 1 | 4 | 2, 1, 0 | all, from p = q = 3 |
| 2 | 12 | 10, 9, 2, 1, 0 | all, from p = q = 5 |
| 3 | 32 | 32, 24, 7, 4, 0 | all, from p = q = 5 |
| 4 | 80 | 76, 58, 21, 10, 1, 0 | all, from p = q = 6 |
| 5 | 200 | 190, 150, 60, 31, 5, 1, 0 | all, from p = q = 7 |
| 6 | 496 | 476, 382, 168, 92, 23, 8, 2 | 494 of 496 at (7,7); window ends |
| 7 | 1,208 | 1160, 950, 468, 259, 87, 39, 14 | 1,194 of 1,208 at (7,7); window ends |
| 8 | 2,916 | 2812, 2337, 1244, 719, 290, 143 | 2,773 of 2,916 at (6,6); window ends |

Result. Every word of length 1..5 of the width-2 trace language is not synchronizing, each
by an explicit violating pair of context length at most 7. The certifying bound grows
with the word length (3, 5, 5, 6, 7 for l = 1..5). The window (p + l + q <= 21) cannot
certify l >= 6 at the bound those lengths need (about l + 2 on each side), so the
survivors at l = 6, 7, 8 (2, 14, 143) are bound-limited candidates, shrinking at every
step in the bound (l = 6: 476, 382, 168, 92, 23, 8, 2). Survivors at l = 6: 230010 and
230011.
Width 1: the trace language is the full shift, in which every word is synchronizing. So
"no synchronizing words" is a width-2 phenomenon, as expected from section 3.
Transitivity (script `e_transitivity.py`, artifact `transitivity.json`): for all pairs
of words of length l = 1..4 (up to 6,400 pairs) a connecting word exists, with
gap at most 1, 2, 2, 3 respectively. This is finite evidence that Xi_[0,2) is
transitive (irreducible), not a proof.
What it does and does not establish. Kopra's route (arXiv:2005.05112, sweep file
combinatorics-on-words.md lead 1): Theorem 3.18 proves a specific subshift not sofic by
pumping, and Theorem 3.21 states "The subshift Xi_{p/q} is not synchronizing"; for
transitive subshifts non-synchronizing forces non-soficity when combined with the fact
that a transitive sofic shift has a synchronizing word. That fact is Blanchard-Hansel
(TCS 44, 1986), cited in the sweep file but NOT read at the primary source here; it is
from memory and must be verified before use (the Fischer cover of an irreducible sofic
shift has a magic word, which is the standard route). If it is accepted, the missing
steps for Xi_[0,2) are (1) a proof of transitivity and (2) a proof, for every word of
every length, that a violating pair exists. The data support both and prove neither:
(2) is a statement about the unbounded family, whose certifying context bound grows
at least linearly in the word length in the data (3, 5, 5, 6, 7). A proof of (2) would need a
mechanism producing, for each w, contexts u, v with uw and wv in the language and uwv
not; no such mechanism is in hand.
Template caution. A survivor-free finite table cannot be turned into non-soficity
without that uniform argument, because the sofic shift with the same complexity
function (Kopra Thm 4.3) is not excluded by anything computed.

## 7. What a proof of non-soficity of Xi_[0,2) now needs

Equivalences established above: W30 is regular iff Xi_[0,2) is sofic (Proposition B plus
the quoted Kopra remark); Xi_[0,2) sofic implies R regular (Proposition C, validated at
11 lengths); the width-1 trace is the full shift. Obligations, merged with the catalogued
record r30-srs-non-regularity-proof-obligations (separation lemma for all p; the missing
statement (G) of r30-onr-no-uniform-mechanism-for-nonregularity):

O1 (uniform separating family, a10's Lemma U-neg). An explicit infinite family of words
w_j in L_2 with continuations v_j so that w_i v_j in L_2 iff i = j, proved for all j.
Status after this work: the a10 candidates fail as pump families (section 5.3); the
catalogued 1^m family is for the endpoint languages L_1(c), whose link to L_2 is not
established (Proposition C remark), but whose 2^18 DFA lower bound is the strongest
separation in the archive. Open.
O2 (the catalogued separation, transferred). Prove (G) for the endpoint family: for every
a a suffix whose membership function in m is not 2^a-periodic, AND write a regular
transduction from L_1(c) to R or to L_2 so that non-regularity of L_1(c) implies
non-regularity of Xi_[0,2). Neither part is proved; (G1) unbounded tower period is open
(r30-onr-no-uniform-mechanism-for-nonregularity).
O3 (Kopra route). Transitivity of Xi_[0,2) plus absence of synchronizing words of every
length plus the Blanchard-Hansel fact checked at the primary source. Finite status:
lengths <= 5 certified, longer lengths bound-limited, transitivity checked to gap <= 3
at l <= 4.
O4 (closing the sofic side). The Theorem 2 route needs Sigma'_j = Sigma'_{j+1} for some j;
the measured j*(T) = T - 3 (T <= 12) and a10's depth law (k <= 7) say the chain does not
stabilise at the heights computed, and a proof that it never stabilises is an
additional obligation, not a proof of non-soficity (a strictly decreasing chain of sofic
shifts can intersect in a sofic shift). A bound B with Q_B = Q_{B+1} would prove
soficity (U-pos); the data point against it without refuting it.
O5 (any route). A statement uniform over all lengths. Every number above is a finite
block count; Cervelle-Formenti-Guillon (STACS 2010 Thm 5.6, as cited in the sweep
files) make soficity undecidable in general, so a proof must use the structure of
Rule 30 itself (left-permutivity, the masking of column 2 by a 1 in column 1, the
pin of the rightward chain).

Route status. Closed: soficity by Jalonen-Kari Theorem 2 as stated (the right-extension
property fails at every tested j, linearly); the finite follower-set count as evidence
either way; the a10 pump families on x = [] and x = [0]. Open, with the missing step
named: O1/O2 (a uniform separating family, the only one on which non-regularity data of
size 2^18 exist), O3 (the uniform non-synchronizing statement together with transitivity).
No route to soficity is supported by any computation here: the chain does not stabilise,
and saturation at each fixed horizon is followed by growth in the horizon.

## 8. Files

| file | role |
|---|---|
| `trace_lang.py` | width-2 language by the height recursion; brute-force self-test |
| `a_enumerate.py` | (A) counts, validation; `trace-languages.json`; cache of arrays kept outside the repository |
| `b_extension.py` | (B) extension property; `extension-property.json` |
| `c_followers.py` | (C) follower sets, minimal forbidden factors, pumped families; `follower-sets.json` |
| `d_synchronizing.py` | (D) bounded synchronizing-word test; `synchronizing-words.json` |
| `e_transitivity.py` | finite transitivity check; `transitivity.json` |

Reproduce: `uv run --offline --no-project --with numpy python a_enumerate.py 21 CACHE.npz`, then
`c_followers.py CACHE.npz 20 6`, `d_synchronizing.py CACHE.npz 21 8`, `e_transitivity.py
CACHE.npz 21 4`, `b_extension.py 12`. The array cache is about 2 GB; the full a_enumerate
run takes about 20 minutes and 4 GB.
