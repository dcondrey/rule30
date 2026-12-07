# The n^alpha and polylog nodes: catalog audit, decimation to R = 27, and where every candidate lemma fails

Date: 2026-10-12. Nodes `p3_power` and `p3_polylog`. **Neither node closes. No status changes.**
Pre-registration: [PREREGISTRATION.md](PREREGISTRATION.md). Labels: **proved** (proof here or
machine certificate, with a control that fails), **computed** (exact finite range stated),
**conjectured**, **refuted**, **standard** (a textbook theorem applied, cited, not re-proved).

Notation: c is the singleton Rule 30 centre column, ell(n) the binary length of n, and
L_c = {n : c_n = 1} the corresponding language on ell-bit inputs. The controls are those named
in the node success criteria: d_log(n) = c_(floor(log2 n)), computable in O(log^2 n), and
d_pow(n) = c_(floor(n^beta)) with beta = alpha/2, computable in O(n^alpha) by simulation. Also used:
the singleton centres of Rules 90 and 210 (1,0,0,...) and Rule 150 (1,1,1,...)
(`r30-control-rule-family`); the binary Champernowne word, which has an O(log^3 n) query
(`r30-p3-chaotic-query-control-query`); Thue-Morse; and
e_n = bit floor(ell(n)/2) of n, computable in O(log n).

## 1. Catalog audit: "untried" is confirmed for the general model and is wrong inside restricted models

The catalog (`data/research-metadata/rule30_research_db.jsonl`, 2,583 lines on 2026-10-12) was
searched in every problem's records for n^alpha, power, polylog, sublinear, decimation,
time hierarchy, hierarchy, query, oracle, advice, p3_power, p3_polylog, cell probe, decision tree,
floor(log, P/poly, SIZE(, Impagliazzo, derandomization, relativization, natural proof, Kolmogorov,
non-uniform and eventually constant.

- No record targets a specific exponent alpha < 1 or a specific (log n)^k bound in the uniform model.
  The only matches to `p3_power` are `r30-p3-power-node-sections-law` and `-construction`. They are
  about a power node (U^n) in the itinerary section evaluator, not n^alpha, and are correctly
  left unattached. Zero records mention time hierarchy, P/poly, derandomization, relativization
  or Kolmogorov complexity. The circuit, AC0 and decision-tree records
  (`r30-p3ca-fixed-input-category-error`, `r30-p3ca-exact-degree-no-ac0-bound`,
  `r30-p3ca-decision-tree-corollary`, `r30-anf-decision-tree-lower-bounds`) all concern the
  variable light-cone input f_t, never the index function n -> c_n. A grep of every `.md` under
  `docs/` and `experiments/rule30/` for P/poly, Impagliazzo, time hierarchy, Hennie and
  relativisation finds only an unrelated proof-complexity citation (`docs/rule30/REFERENCE/PATH.md`).
  `docs/references/literature-2026-10-04/cx-degree-and-circuits.md` records that no circuit
  lower bound for iterated ECA exists in print. **For the general model, "untried" is confirmed.**
- Inside restricted models the node is already covered, though by records attached elsewhere.
  `r30-p3-local-evaluation-barrier-quadratic` (Omega(n^2) local inferences, valid even with a
  free boundary oracle of width o(n)) and `r30-p3-macroblocks-barrier` (Omega(n^2/log^2 n) for
  exhaustive macrotable tiling) each exclude every n^alpha and every polylog at once, inside their
  models. Section 4 explains why that does not count: both bounds also hold for Rule 90, whose
  centre takes O(log n) (`RESULTS-p3-local-evaluation-barrier.md` section 4).
- `p3_polylog`'s three attached records are the R <= 8 decimation collision, its conditional
  converse (a fixed-radius law gives a polylog query) and the Champernowne control.
  `p3-unmeasured/SCOPE.md` adds that any omega(log n) lower bound implies P1: an eventually
  periodic c has an O(log n) query. So p3_polylog alone is at least as hard as P1.
- `p3_core_decimation_pairs.py` and `RESULTS-p3-core-decimation-pairs.md` concern pair-blocking of the
  section machine's core words (`r30-p3-core-decimation-pairs-projection`, refuted). They are a
  different object from the centre-window law of section 2. `p3-probes-2026-10/` (prediction-matrix
  rank, Hankel continued fraction) and `p3-unmeasured/` (decoder valuations, refutation width,
  ARM5 groupings) state that they give no P3 lower bound. Nothing in either bears on alpha.

## 2. Decimation-window exclusion extended from R <= 8 to R = 27 (computed; generic)

**Law family.** This is (1) of `RESULTS-p3-decimation-window.md` with the residue modulus as a
parameter: x_(2n+b) = F_b(ell(n), n mod 2^k, x_(n-R), ..., x_(n+R)) for all n >= R, with F_b
arbitrary. **R is the half-width of the centre window read at the half index.** A refuting pair
n != n' has equal ell, equal residue, equal radius-R window and x_(2n+b) != x_(2n'+b). It refutes
branch b at radius R and at every smaller radius, because the windows nest.

**Method.** [decim_collide.cpp](decim_collide.cpp) works on each (ell, residue) bucket of half
indices n with 31 <= n and 2n+1 < N. It sorts the centre-out interleaved 63-bit key
(x_n, x_(n-1), x_(n+1), x_(n-2), ...) and scans adjacent entries whose outputs differ. Within a
common-prefix block that holds both outputs, some adjacent pair differs, so the largest common
prefix over differing-output pairs is attained by an adjacent pair. The radius cap is 31.
Reported value: R*_b(x, N), the largest refuted radius. Here -1 means pairs differing only in
x_n were found, and -2 means no differing pair exists.

**Data.** The Wolfram Data Repository 1e9-bit column (`a20_deep_simulation/ref/wdr_billion.bin`,
offset 239, MSB-first) is the primary source. It agrees with the in-repo gmpy2 column
`depth24h_column.bin` on all 33,464,991 overlapping bits. It agrees with
`rule30_center_8388608.bin` on 8,388,608 bits, and with a fresh big-integer simulation on 20,000
bits ([verify.py](verify.py), [verification.json](verification.json)). Witnesses with
2n+1 < 33,464,991 are confirmed by two sources. The 1e9 witnesses rest on WDR plus that overlap
agreement.

**Results for c (computed).** k = 2 is the record's n mod 4.

| N | k | R* branch 0 | R* branch 1 | witness pair, branch 0 | witness pair, branch 1 | sources |
|---:|---:|---:|---:|---|---|---|
| 33,464,991 | 2 | 23 | 24 | 8514239, 14261031 | 14261030, 8514238 | two |
| 33,464,991 | 6 | 19 | 19 | 14699338, 13756682 | 14699336, 13756680 | two |
| 33,464,991 | 10 | 15 | 15 | 1688261, 1540805 | 15890513, 14290001 | two |
| 1,000,000,000 | 2 | 26 | 27 | 346018728, 371197916 | 371197915, 346018727 | WDR |

All witness pairs have ell = 24 (N = 33.46M) or ell = 29 (N = 1e9), except the k = 10 branch-0
pair (ell 21). The verifier re-checks every per-ell witness in `runs/c_*.jsonl` from the raw bits:
ell, residue, window and differing output. **The no-law statement of
`r30-p3-decimation-window-collision` therefore extends from R <= 8 to R <= 23 / 24 (branch 0 / 1,
two sources) and R <= 26 / 27 (WDR), with n mod 4.** The R <= 8 witness 1863/2011 is
reproduced.

**Null comparison (computed; the pre-registered kill does not fire).** Seeded Bernoulli(1/2)
sequences were run at the same N and k: 20 seeds for k = 2, and seeds 1 to 5 for k = 6 and 10
([summary.json](summary.json)).

| N | k | c (branch 0, 1) | Bernoulli R*, median and range | seeds with R* >= c (of 20 or 5) | Champernowne |
|---:|---:|---|---|---|---|
| 33,464,991 | 2 | 23, 24 | 20.5, 20; range 19..22 / 19..23 | 0, 0 (of 20) | 18, 18 |
| 33,464,991 | 6 | 19, 19 | 19, 19; range 18..20 / 17..20 | 3, 4 (of 5) | 18, 18 |
| 33,464,991 | 10 | 15, 15 | 17, 16; range 15..19 / 15..19 | 5, 5 (of 5) | 18, 18 |
| 1,000,000,000 | 2 | 26, 27 | 25, 25; range 24..28 / 24..30 | 3, 1 (of 20) | 23, 23 |

The pre-registered kill compared c with the Bernoulli median at the largest N: a gap of more than
2 counts as a difference. The gap there is 1 (branch 0) and 2 (branch 1), so the kill does not fire. One seed reaches 28 / 30,
above c on both branches. The tail histograms of adjacent differing-output pairs by common radius
(not pre-registered) show c within 1.2 seed standard deviations of the null at every R <= 18 at
1e9. The top tail is mildly high. At R >= 20, c has 2,309 and 2,299 pairs against 2,195 +- 62
and 2,193 +- 59, about 1.8 sd. At 33.46M and k = 2, c's maximum exceeds all 20 seeds, carried by
one index-shifted witness pair, (n, n') and (n-1, n'-1). It has 7 / 8 pairs at R >= 20 against
3.0 +- 2.4, while R >= 14..16 sits 1 to 1.5 sd below the null. At k = 6 and 10, c is at or below
the null.

**Reading.** The radius reached is set by the data length: R* is about log2 of the indices per
bucket, and Champernowne, with an O(log^3 n) query, comes within 3 to 4 of c. The extreme-tail
excess (one or two radius steps above the median, a top-tail bin about 1.8 sd high in both branches) is not
resolved by 20 seeds, is not robust across k, and was not pre-registered. It is recorded as an
open observation, not as Rule 30 structure. Either way, the extension says nothing about query
complexity (section 3).

**Controls (computed at N = 33,464,991, k = 2, 6, 10; every prediction met):**

| sequence | query cost | R* | prediction |
|---|---|---|---|
| Thue-Morse | O(log n) | -1 (no window radius refuted) | exact law at R = 0 |
| d_log | O(log^2 n) | -2 (no differing pair at all) | law with no window |
| Rule 90, Rule 210, Rule 150 centres | O(log n) | -2 | trivial law |
| d_pow, beta = 1/3, 1/4 (alpha = 2/3, 1/2) | O(n^alpha) | 31 = cap, first reached at ell 7 to 13 (by beta and k) | refuted at cap |
| e_n | O(log n) | 31 = cap, first reached at ell 14 to 22 (by k) | refuted at cap |
| Champernowne | O(log^3 n) | 18 (33.46M), 23 (1e9) | no prediction; null-like |

A second implementation in `verify.py` matches `decim_collide` at every (ell, branch) cell for
c, Bernoulli seed 1, Thue-Morse, Champernowne, Rule 90, d_log, d_pow(beta = 1/4) and e_n at
N = 2^21, k = 2. It groups by explicit window and has no sorting, interleaving or bit packing.
The match holds in both the default mode and the forced sub-bucket mode that the 1e9 runs use.

## 3. Why decimation exclusion cannot be the polylog lemma (proved)

**B1a (proved).** d_log satisfies a law of form (1) with no window at all:
d_(2n+b) = c_(ell(n)) for n >= 1, because floor(log2(2n+b)) = floor(log2 n) + 1 = ell(n). So the
property "no law (1)" separates c from d_log. Machine check:
[check_controls.py](check_controls.py), 8,488,606 instances, including random n < 2^200.

**B1b (proved).** For every R >= 0 and k >= 0, the O(log n)-computable sequence e_n has no law of
form (1). Proof: take M = max(k, bitlen(R)) + 3 and L = 2M. Let n have ell(n) = L, bit M equal to
0, bits M+1..L-2 equal to 0, bit M-1 equal to u, and low part z = 2^(M-2). For |j| <= R the sum
z + j stays in [0, 2^(M-1)), so n+j has the same bits from M-1 upward. That gives ell(n+j) = L
and e_(n+j) = bit M of (n+j) = 0 for both u. The residue n mod 2^k = z mod 2^k does not depend
on u. Also ell(2n+b) = L+1 and floor((L+1)/2) = M, so e_(2n+b) = bit M of (2n+b) = bit M-1 of
n = u. The choices u = 0 and u = 1 refute both branches. The construction is checked literally
for all R <= 2000 and k <= 16 (34,017 pairs).

**Consequence (proved).** "No fixed-radius decimation law, for every R and every k" holds for a
sequence computable in O(log n). So no strengthening of section 2, including a proof for all R,
can imply p3_polylog. The implication in `r30-p3-decimation-window-conditional` runs one way only:
a law gives a polylog query, and the absence of a law gives nothing. d_pow behaves like e_n
(computed: refuted at the cap for beta = 1/3 and 1/4). A proof for general beta needs value
coincidences of c along floor(2^beta m) and is not attempted. e_n already settles the question
for p3_power as well, because O(log n) is below every n^alpha.

**The node's own falsifier fires (proved).** The `p3_polylog` success text names "c patched to
zero past some N" as a falsifier. Every refuting pair in section 2 has 2n+1 < 1e9, so the
exclusion holds verbatim for c patched to zero past 1e9. That sequence has a uniform constant-time
query: a fixed table, then zero. The same holds for any exclusion certified by finitely many
pairs.

## 4. Barrier triangulation: what each candidate lemma does on the controls

A key lemma P(x) with P(c) is useful only if P(x) is false for every sequence x that has a fast
query. Each row below gives the controls that defeat P, meaning P holds on them despite their
fast query.

| candidate property P | c | defeated by | label for the defeating fact |
|---|---|---|---|
| not eventually periodic | open (P1) | d_log, d_pow, Champernowne | proved: c is not eventually constant (`72eeb498d347f11a`), so d_log and d_pow change value infinitely often with unbounded run lengths |
| not 2-automatic | open | Champernowne (normal, so superlinear factor complexity); also d_log if P1 holds | standard (automatic sequences have factor complexity O(n), Cobham) |
| density 1/2, normality, full factor complexity | open (P2) | Champernowne | standard (Champernowne 1933, binary normality) |
| kernel or residual counts at the Bernoulli null | computed only | Champernowne-type and random-like sequences; the count is the null (`r30-arm6-kernel-bounds-match-bernoulli-null`) | computed (catalog) |
| no fixed-radius decimation law (1), every R, k | computed to R = 27 | e_n (proved, section 3), d_pow (computed), Champernowne (computed) | proved |
| local lazy derivation needs Omega(n^2) | proved in model | Rule 90 centre (O(log n), same bound) | proved (catalog doc section 4) |
| exhaustive macrotable tiling needs Omega(n^2/log^2 n) | proved in model | Rule 90 (the model statement uses only cone geometry and table sizes) | by inspection of `r30-p3-macroblocks-barrier` |
| large MSB-first OBDD width of f_ell | computed at Bernoulli level, ell <= 22 | Champernowne (computed, same widths) | computed; a proof would imply P1 (section 5) |
| non-uniform circuit lower bound for f_ell(y) = c_(2^(ell-1)+y) | open | none of the controls (d_log constant per length; d_pow size 2^((beta+o(1)) ell)) | proved in section 5, but it implies an open separation |

The table splits the candidates three ways. Index-reparametrisation-invariant and statistical
properties fail on d_log, d_pow or Champernowne. Model bounds that ignore the dynamics fail on
Rule 90. Only computational statements about c survive every control, and section 5 places those.

## 5. The non-uniform and uniform boundaries

**B3 (proved from standard theorems).** L_c is in E = DTIME(2^(O(ell))): simulation computes
c_n in O(n^2) = 2^(O(ell)). Consider any non-uniform model that simulates circuits with
polynomial overhead and charges the computation: circuits themselves, or Turing machines taking
ell-dependent advice with the advice decoding charged. A lower bound in such a model is a circuit
lower bound for f_ell(y) = c_(2^(ell-1)+y):

- If, for some eps > 0, f_ell needs circuits of size 2^(eps ell) for all large ell, then E has a
  language of a.e. circuit complexity 2^(eps ell). By Impagliazzo-Wigderson (STOC 1997) this gives
  P = BPP. The every-alpha form of p3_power, stated non-uniformly, is this with eps arbitrarily
  close to 1.
- If f_ell has no circuits of size ell^O(1), then E is not contained in P/poly. Excluding polylog
  queries non-uniformly is this statement.

Both conclusions are open. The best unconditional results of this type stop at classes such as
MA_EXP and NEXP versus ACC0; the citations are from memory and were not re-verified. In the
other direction, a non-uniform model that does not charge the computation on n trivialises: the
fixed input makes every such measure zero (`r30-p3ca-fixed-input-category-error`). The controls
behave correctly here. f_ell for d_log is constant, and d_pow has circuits of size
2^((beta+o(1)) ell) (an integer root of n, then a lookup in c_0..c_(2^(beta ell))). **Consequence: a key lemma
for either node must use uniformity, meaning one fixed machine for all n. Otherwise it proves a
circuit lower bound for an explicit E function, which would itself be a breakthrough.**

**Weak non-uniform models (proved implication, computed widths).** Weak models do not simulate
circuits, and B3 does not apply to them. Decision-tree depth over n's ell bits is at most ell
trivially. The natural width measure is the MSB-first OBDD width of f_ell. At level j it equals the
number of distinct aligned blocks of length 2^(ell-1-j) in c_(2^(ell-1)) ... c_(2^ell - 1).
*Proved:* if c is eventually periodic with preperiod T and period p, then for 2^(ell-1) >= T the
width is at most p. The OBDD tracks the prefix value mod p by Horner's rule and reads c through
the periodic tail. So any unbounded-width lower bound implies P1. *Computed*
([obdd_width.py](obdd_width.py), [obdd_width.json](obdd_width.json), ell = 4..22): the maximum
width for c is 3, 4, 7, ..., 25772, 41368, 65536 (ell = 20, 21, 22). Bernoulli gives
25769, 41469, 65536 and Champernowne 31269, 32768, 65536. d_log has width 1 and e_n and
Thue-Morse width 2. d_pow reaches at most 6 (beta = 1/4) and 16 (beta = 1/3) at ell = 22. Large
width therefore separates c from the d controls but not from Champernowne, whose query is
O(log^3 n). A width lower bound is P1-hard to prove and implies no time bound.

**B4 (standard plus one proved observation).** In the uniform model, lower bounds exponential in
the input length do exist. By the deterministic time hierarchy (Hennie-Stearns: DTIME(t) is
strictly contained in DTIME(t') when t log t = o(t')), some sequence s in c's own class
DTIME(n^2) has no multitape algorithm in time O(n^2/log^2 n), and in particular none in o(n).
That fact is about diagonal sequences and says nothing about c. A Rule-30-specific lemma must
supply what diagonalisation supplies there. The only known mechanism is a reduction: a language K
outside DTIME(t), and a map rho computable in time o(t(|x|)) with K(x) = c_(rho(x)) and
rho(x) = O(t(|x|)). Then an o(n) query for c would decide K in time o(t). The linear bound on
rho is essential: the reduction must place the answers to a hierarchy-hard problem in the
singleton column at indices proportional to the problem's own time bound. That amounts to linear-overhead
simulation of arbitrary computation by the one fixed orbit. Rule 30 is not known to be
computationally universal, and universality over arbitrary finite seeds would not supply it,
because the seed here is fixed. **Proved observation:** no proof of either node can relativise.
Relative to the oracle A = L_c, the query takes O(log n) time.

**B5 (proved by combining catalog records).** The existing in-model bounds already meet the
"every alpha at once" clause. Applied to the d controls they give cost Theta(g(n)^2), which is
n^alpha for d_pow and log^2 n for d_log, so they correctly fail to give Omega(n) there. They fail
only the Rule 90 control. A restricted model that would count needs three properties. It must
contain the O(log n) Frobenius shortcut for Rule 90 (F_2-linear multi-generation jumps), contain
arithmetic on n (so the d controls stay cheap), and still exclude o(n) for Rule 30. No such model
is defined in the catalog or here.

## 6. Effect on the ladder

- `p3_polylog`: "decimation exclusions reach only R <= 8" becomes R <= 23 / 24 (branch 0 / 1)
  with two sources and R <= 26 / 27 on the 1e9-bit WDR column (computed). The
  success text should add e_n and the Champernowne word as controls. The proved B1b shows that no
  decimation-law exclusion, at any radius, implies the node.
- `p3_power`: untried in the uniform model (confirmed). The every-alpha clause is met by the
  existing local and macrotable model bounds, which fail the Rule 90 control. Any key lemma must
  be uniform (B3), non-relativising and tied to the dynamics strongly enough to separate Rule 30
  from Rule 90 (B4, B5).

## Files

`decim_collide.cpp` (search; `DECIM_SUB_THRESHOLD` forces its sub-bucket path, which `verify.py`
checks against the second implementation), `run_all.sh` (N = 33.46M runs for every sequence),
`run_extra_seeds.sh` (Bernoulli seeds 6..20), `run_n2.sh` (every N = 1e9 run), `obdd_width.py`,
`runs/*.jsonl` (per-ell results and histograms), `summarize.py` and `summary.json`, `verify.py`
and `verification.json` (source agreement, witness re-check, second implementation),
`check_controls.py` and `check_controls.json` (constructions of section 3).
Reproduce from `13-rule30`:

```sh
cd experiments/rule30/p3-power-node && c++ -O2 -std=c++17 -o decim_collide decim_collide.cpp
./run_all.sh && ./run_extra_seeds.sh && ./run_n2.sh
cd ../../.. && uv run python experiments/rule30/p3-power-node/summarize.py
uv run python experiments/rule30/p3-power-node/verify.py
uv run python experiments/rule30/p3-power-node/check_controls.py
uv run python experiments/rule30/p3-power-node/obdd_width.py
```
