# Period-two proof-state capsule

Updated: 2026-09-24

Status: **COMPRESSED SYNTHESIS.  THE NONCONSTANT PERIOD-TWO EXCLUSION
AND P1 REMAIN OPEN.**

This file is the shortest authoritative summary for the active period-two
work.  It is an index and logical audit, not a source for publication claims.
Use the linked result reports for proofs, controls, and counterexamples.

Evidence labels:

```text
U = uniform all-length proof or identity
R = uniform reduction to a named open statement
C = finite exact certificate or exhaustive census
K = exact counterexample killing the stated mechanism
```

## 1. Exact objective and proof-state DAG

The immediate target is

```text
Tr_0(y) != Tr_0(F^2(y)) for every nonzero finite y.              (PT2)
```

The constant traces are already excluded.  The opposite alternating phase
shifts to `0101...`, so only that phase remains.  The proved reduction chain
is:

```text
(PT2) counterexample
  => alternating Gray/OR frontier with a hard-core endpoint
  => reachable inverse-terminal cut of finite Peel rank
  => rank-zero hard-core endpoint                         [U/R]
  => first infinite shifted cut with tail c^omega,
       c in {2,3}                                        [U/R]
  => endpoint-derived source orbit meets I(HC_omega).    [R, OPEN]
```

For `c in {2,3}`, let `O_c` be the orbit of `c^omega` under finite valid
endpoint shifts, retaining the complete reversed dependency frontier.  The
exact remaining separator is

```text
O_c intersect I(HC_omega) = empty,  c=2,3.                       (SEP)
```

Proving `(SEP)` closes `(PT2)`, but not arbitrary periods and not full P1.

Three later targets must not be confused with `(SEP)`:

```text
arbitrary normalized queue mortality  => SEP              stronger
binary-wedge horizon BWH+              => DLP => SEP       stronger
rotated wedge RW                       <=> DLP              equivalent
```

Thus a counterexample to arbitrary-queue mortality or `BWH+` need not refute
period-two exclusion.

## 2. Smallest sufficient statements

### DLP / rotated wedge

For `n>=1`, `r in {0,1,2}`, and `c in {2,3}`, DLP is equivalent to excluding
a binary word `f` of length `2n+r+2` such that

```text
f[n:] is hard-core across the junction,
f[-3:-1] = 12,
P^n(I(f)) = c^(n+r+2).                                           (RW)
```

The suffix condition `12a` is the nonfinal pull.  DLP is currently the
weakest explicit finite-word statement known to imply `(SEP)`.  It has no
failure in the complete hard-core corpus through length 23, all binary
sources through length 20, or the recorded long falsifiers `[C]`; it has no
all-length proof.

### Binary-wedge horizon and deterministic defect

The cleaner but stronger target is

```text
no binary f of length 2n+2 has P^n(I(f))=c^(n+2), n>=7.          (BWH+)
```

The finitely many smaller lengths are exactly decidable.  `(BWH+)` implies
DLP because a DLP witness supplies at least `n+2` binary continuation
symbols.  Its exact census has no failure through `n=20` `[C]`.

The high-bit constraint in `(BWH+)` is solved uniformly.  For each binary
source `W in {1,2}^n`, affine `D8` triangularity uniquely determines a binary
continuation `Q_n(W)` of length `n+2` making every cell of
`G_n=P^n o I` have high bit one.  Define

```text
Psi_n(W)_j = 1 + H(G_n(W Q_n(W))_j) + L(G_n(W Q_n(W))_j).
```

Then `(BWH+)` is exactly

```text
Psi_n(W) is neither 0^(n+2) nor 1^(n+2).                         (PSI)
```

There are no free suffix variables left.  `(PSI)` is the cleanest current
all-length algebraic target.

The originally preregistered sharper bound is false `[K]`:

```text
n=15, c=3, W=111122211212112,
Q=12211111122111211,
G_15(WQ)=33333333333333332,
Psi_15(W)=11111111111111110.
```

It saturates the repaired `n+1` horizon and then fails; it does not falsify
`(BWH+)`.  The word contains `11`, so it is outside the original hard-core
scale domain.

### Forward form of the left obligation

With the centre pinned to `s(t,0) = t mod 2`, the left half-plane is Rule 30
on `i <= -1` run forward with that boundary, and the period-two hypothesis
on the left is exactly

```text
s(2k,-2) != s(2k,-1) for every k >= 0          (L1)
```

(equivalently column `-1` is 1 at every odd time).  `(PT2)` follows if no
finite word satisfies `(L1)` forever; the right half-plane adds only that the
even-time column-1 word is hard-core.  The forward map is exactly two-to-one
on the full sequence space; restricted to finite-width rows the in-degree is
0, 1, or 2; choosing the boundary-adjacent predecessor bit determines the
whole predecessor, which need not have finite width (correction, 2026-09-17,
`r-structure/theory-s3/refute-backward-tree.md`).

Proved 2026-09-16 `[U]` (`RESULTS-FORWARD-HALVING-LEMMA.md`): `C_k = s(2k,-2) XOR
s(2k,-1)` is affine with coefficient 1 in the seed bit at `-(2k+2)`, so survivors halve
exactly at every even step while the seed arrives, and the survivors of `k+1` conditions
are in triangular bijection with the free `rho` prefixes of length `k+1`: the controllable
phase is exactly "the source `W` is free".

The two forms are one object `[U]` (`RESULTS-FORWARD-ENDPOINT-DICTIONARY.md`, refereed):
`T[u][d] = 2 x(t,i) + x(t,i-1)` at `(t,i) = (u-d-1, -(u+d+2))`; `e_u = (1 - rho_u, rho_u)`;
the H-forcing sets one cell to 1 on the anti-diagonal `t+i = -(2n+3)`; constant cut `c` at
depth `n` is exactly a finite time-0 row of width `2n+3` (`c=2`) or `2n+4` with leading
`11` (`c=3`); `run_c(W) = S_n(seed(W))`, the consecutive even steps from `k = n` keeping
the pin and the hard-core junction. Hence `n + D_n^hc(c) <= M_HC(w) <= n + 2 + D_(n+1)^hc(c)`
with `w = 2n+3` or `2n+4` `[C to w = 40]`: the archive's constant-cut run and the forward
hard-core free phase are one statistic up to one scale and two steps. The unfiltered
`(L1)`-only census (`M(30) = 25`, `M(40) = 35`, free phase up to 18 at `w = 39`) is attained
by seeds whose `rho` contains `11`, which the right half forbids; it is not the `(PT2)`
statistic. The hard-core one has `M_hc(w) = 19..26` and free phase `5..8` on `w = 30..40`
(`RESULTS-FORWARD-SURVIVOR-W40.md`). In these coordinates `RW` reads: a hard-core seed of
width `w` keeps the pin for fewer than about `w` even steps; measured `M_hc(w)` is about
`w/2 + 5`.

Proved 2026-09-16 `[U]` (`RESULTS-RIGHT-SEED-MARGIN.md`, prefix lemma): for a finite right seed
`y` let `xhat(y)` be the left row reconstructed by left-permutivity from the driven trace
`rho(y)`; then the finite configuration `(W, 0, y)` keeps the pin exactly for
`t < min{m : W_m != xhat_m(y)}`. So `(PT2)` at period two is "`xhat(y)` is never finite", the
pin survival of every finite configuration is a zero run of one row, and the right side is
handled by simulation with no SAT and no forcing. `[C]` Over all `2^16` width-16 seeds to
`M = 4096` the longest zero run is 26 (tail run 17), fair-coin deep against three nulls, and
the two-sided count is a lower bound on the joint run of `RESULTS-REALIZABLE-RUN.md`, tight
at 14 of 56 `(n, c)` cells; 96.9 percent of trace positions lie in the period-5 word `00001`
and the deep runs are single displaced symbols in it. `[C]` 377 seeds have a trace that is
period 2 for all time (robust-shield certificate: adversarial reachability over the near-wall
columns closes), `xhat` period 7 with a nonzero block, so `(PT2)` holds for them exactly.

## 3. One local kernel in several coordinate systems

The apparently separate carry, Peel, queue, frontier, and affine approaches
are curries or rotations of the same four-state inverse-cone rule `phi`.
This is the main archive-wide correlation.

For state `q=(H,L)`, put `E=1+H+L`.  Binary endpoint symbols `{1,2}` have
`E=0`; equality symbols `{0,3}` have `E=1`.  The complete local rule is

```text
H(phi) = H_R + 1 + E_L + E_L H_L,
E(phi) = E_R + H_R(H_L + E_L).                                  (1)
```

The boundary action is `(H,E)->(1+H,E)`.  Fixing the queue input in `phi`
gives the eight affine `D8` permutations

```text
(h,l) -> (h+alpha, l+beta*h+gamma),
```

while fixing the Peel output gives the 13-element inverse-lift monoid with
only one- and two-cycles.  Consequences already proved uniformly:

- a new frontier coordinate is transported reversibly, not contracted;
- strict period doublings cannot occur on consecutive endpoint shifts;
- the carry/phase cannot be discarded from an induction;
- high-bit continuation is uniquely eliminable, leaving only `Psi`;
- binary source legality is exactly the zero-defect condition `E=0`.

This identifies the likely proof object: an ordered ancestry of the `E`
defect with its `D8` phase, not another scalar count.

## 4. Uniform theorem kernel worth reusing

| Result | Level | Reusable conclusion |
|---|---:|---|
| Gray/OR macro and four-state carry | `U` | Exact alternating frontier; actions generate `D8` |
| Actual-right constraints | `U` | The real endpoint avoids `11` and `00000` |
| Dyadic exceptional-family separator | `U` | Reachable zero-ray cuts are never eventually `(12)^omega`; eventually-`2` endpoints are excluded |
| Rotated Peel identity | `U` | `P(I(sigma e))=sigma^2 I(e)` with exact rank drift |
| Peel lift monoid | `U` | Exact doubling language; no consecutive strict doublings |
| Rank descent | `U/R` | Every positive finite rank reduces to rank zero |
| First-infinite shift | `U/R` | Only tails `2^omega` and `3^omega` remain |
| Endpoint event grammar | `U` | Off the singleton credit: `A=21`, `B=22`, `C=12`; finitely many pulls means eventually `2` |
| Queue/frontier construction | `U/R` | Exact endpoint-derived inverse system and target `(SEP)` |
| High-bit elimination | `U/R` | `BWH+` reduces exactly to deterministic one-bit `(PSI)` |
| Endpoint restart fiber | `U/R` | Exact mod-four restart and a pure-period-32 five-symbol quotient eliminate the extremal gap; successive zero-tail endpoint defects satisfy `k_(i+1)<=2k_i` |
| Forward halving lemma | `U` | Survivors of the controllable phase biject with free `rho` prefixes; both forms place the freedom identically.  `RESULTS-FORWARD-HALVING-LEMMA.md` |
| Forward/endpoint dictionary | `U` | `T` is the pinned half-plane in an affine chart; constant cut is a finite seed; `run_c(W)` is a survival count; `D_n^hc` and `M_HC(w)` agree up to one scale and two steps.  `RESULTS-FORWARD-ENDPOINT-DICTIONARY.md` |
| `(PSI)` on `(12)^k` | `U/C` | Endpoint state is one period-28 sequence indexed by `2k+d`; the first seven cut cells are `1792`-periodic in `k`; `k_E(2) <= 3`, `k_E(3) <= 6` for every `k >= 2` (the census bound 5 fails first at `k = 144`).  `RESULTS-PSI-ALTERNATING-PROOF.md` |
| `1^m` Nerode classes of `L_1(c)` | `U/C` | Every pair `m != m' (mod 2^18)` is separated; any DFA has at least 262,144 states; non-regularity itself open.  `RESULTS-ONES-NONREGULARITY.md` |
| Prefix lemma (right-seed margin) | `U` | Pin survival of `(W, 0, y)` is the length of the common prefix of `W` and the row `xhat(y)` reconstructed from the right trace; `(PT2)` at period two is "`xhat(y)` is never finite".  `RESULTS-RIGHT-SEED-MARGIN.md` |
| Zero-wall lemma | `U` | Under the pin the left half-line never sees the boundary (even times: boundary 0; odd times: the wall cell is 1 and masks it), so a counterexample's left half is Rule 30 on the half-line with a permanent zero wall.  `(PT2)` follows from the left-only statement "on the zero-wall half-line no finite seed has `s(2k+1,-1) = 1` for all `k`", or from its weakening by the two proved right constraints (`s(2k,-4) = 0` at all even times, no five consecutive even times with `s(2k,-1) = 1`).  `RESULTS-RIGHT-SEED-MARGIN.md` 1 |
| Eventually periodic traces are safe | `U` | A right seed whose trace is eventually periodic has no finite (or left-finite) left partner: the two-column theorem of Jen 1990 (Physica D 45, Prop. 3) and Kopra 2023 (TCS 946, Thm 3.5, width 2) on the pin and its forced neighbour; the left edge moves one cell per step.  Literature check 2026-09-17: the single constant column is Condrey arXiv:2609.09431, not Jen/Kopra; period two is open in print (Kopra 2023 Problem 3.10 for the single cell).  `RESULTS-RIGHT-SEED-MARGIN.md` 7 |
| Robust-shield certificate and traps | `C` | 377 width-16 seeds have columns `1..j*` (`j* = 6..17`) time-periodic for all `t` against any exterior (adversarial reachability closes at `J <= 28`); the eleven merged reachable sets are traps (closed under both inputs, re-checked) that 1,895 of the 65,536 seeds enter by `t = 147` and none later to `t = 16384`; certificates at `J <= 32` from the settling time add late settlers and three period-7 shields (`L = 14`), for 1,803 certified and 1,905 decided seeds, each with `xhat` periodic and nonzero; seed-independent classification: for `j* <= 17`, periods 2, 4, 8, buffer 16, exactly 30 robust shields (blocking words in the sense of Blanchard and Tisseur), all with period-2 traces, two minimal (widths 3 and 6). `(PT2)` holds exactly for the 1,905.  `RESULTS-RIGHT-SEED-MARGIN.md` 7 |
| Entropy of the trace language `R` | `C` | `h(R) <= log2 lambda_60 = 0.124` bits per symbol from the SFT of the 4,189 minimal forbidden factors through length 60 (gate: golden mean 0.6942 at `L = 2`, 0.6174 at `L = 5`); the bound is below the finite-length growth `0.15` at `m = 48`.  `RESULTS-R-STRUCTURE.md` |

## 5. Killed mechanism classes: do not rename and retry

| Lost information / mechanism | Exact obstruction |
|---|---|
| Fixed-radius additive energy | Farkas contradictions for localities 1--4; radius-seven negative cycles |
| Fixed finite quotient of the frontier | Same summary with different legal successors; carry actions are permutations.  Source side: the Nerode classes of the pooled run language `{W : rho_c(W) >= m}` equal the endpoint states modulo `CONE[1] = CONE[3]` at every prefix length `p <= 11` (`12, 20, 37, 69, 123, 219, 391, 701`, growing 1.77x per symbol), that identification being the only quotient of the process, and again `1257, 2255` at `p = 12, 13` (horizon 7, `c = 3`), so any DFA for the run language has at least 2255 states and a bounded-memory certificate sees the whole retained state.  `RESULTS-SOURCE-RESIDUALS.md` |
| Raw dyadic period mismatch | `2^omega` maps to accepted `(12)^omega`; reachability is essential.  Measured consequence for `RW`: with source and forced continuation confined to the exact actual-right language, the constant-cut run is 3 to 7 at every `n = 13..41` (exact, SAT-decided; 6 at `n = 41` where the superset lens gave 9) and at most 10 through `n = 46` on supersets, against the need `n + 2`, within 2.3 below and 0.4 above the independence null `log2|R_n|/(2-h)` of 4.5 to 7.6, where `h`, the language's local entropy estimate, falls from 0.39 to 0.15 by `m = 49` and whose limit (0.04 bits or zero) the exact counts cannot separate; 811 of the 856 recorded deepest sources are unrealizable inside `W`.  `RESULTS-REALIZABLE-RUN.md`, `RESULTS-R-EXACT-GROWTH.md` |
| Bare holonomy-defect word | Anchored identical profiles have different next rows at length 8; two-ended repair fails at 13 |
| Fixed queue end windows plus total phase | For every radius, the neutral interior blocks `00` and `11` give equal length, end windows, endpoint/event data, and total `D8` action but unequal successor actions |
| Static formula/DFA rank contraction | Survivor DFA size expands as `4^(h+1)+1` through the checked range |
| Literal final local patch | A hard-core length-12 DLP control survives with six constant final cut cells |
| One backward source defect | Single-coordinate four-state relaxations usually remain UNSAT; the obstruction is branched/global |
| Count pulls by initial endpoint `12` | Endpoint `22222222` has no `12` but its exact event word is `AC` |
| Count arbitrary-queue pivots/features | `3001 0^382 2` reaches pull depth 3; `3001 0^390 2` reaches depth 4 |
| Pointwise scale derivative/matching | Exact failure first appears at length 21 |
| Sharp binary-wedge bound `M_c(n)<=n` | `M_3(15)=16` witness displayed above |
| Static right-boundary penetration | Structured information reaches only `O(log t)` depth while the center is `Theta(t)` away.  **The rate is right-boundary only:** with period `<= P` the left frame reaches depth `3,8,29,400,87867,>2.1e9` for `P=2..64` (NKS p. 871), super-exponential in `log P`.  Same verdict, different rate; still unbounded period at depth `Theta(t)`.  `../../../docs/rule30/RESULTS-ordered-wedge-glide.md` 3 |
| Larger bounded SAT/GA tables | They falsify candidates but cannot supply the missing all-length quantifier |
| Single-source-flip injection between RW survivor levels | A flip at any depth but the first three source symbols is a fresh coin on every forced level (`0.4^j` alive at level `j`, flat in the flip position); coverage decays like `0.4^j`, the nearest partner sits at depth `n-1`, and per-level halving is itself false at deep levels (`99 -> 54 -> 28 -> 18`, `n=16`).  `RESULTS-FLIP-PAIRING.md` |
| Exact symbol congruence on the retained state | `CONE[1] == CONE[3]`, so the append factors through `q: 3 -> 1`.  A true congruence, but a 5.7 percent constant-factor collapse: base `1.7671` against `1.7681` at `u=19`.  `RESULTS-COLUMN-DECOMPOSITION.md` 1a |
| Counting the RW levels by `F_2` rank | Branch survivor sets are not affine subspaces: 420 of 516 classes fail, and all 96 that pass have size 4 or 8.  The carry action contains an `OR`.  `RESULTS-COLUMN-DECOMPOSITION.md` 1b |
| Induction on single-position column richness | 99.3 percent of merging parents have IDENTICAL columns and differ only in the diagonal; the merge mechanism is diagonal collapse, not column variation.  `RESULTS-COLUMN-DECOMPOSITION.md` 2 |
| Column memory as a rate mechanism for RW | The `ceil((L+1)/2)` law is proved, but the column is not a sufficient statistic for survival: from `n=10` every column class contains sources with different RW death levels (spread to 10 levels), and the least augmentation restoring uniformity is the entire diagonal (`t=n`).  `RESULTS-COLUMN-DECOMPOSITION.md` 10 |
| Conditional block contraction at any exact prefix state | A uniform per-state contraction exists at each fixed `n` and `p`, but the rate DECREASES monotonically with conditioning depth (`1.121` at `p=2` to `0.231` at `p=16`, `n=17..19`) and with `n`, against the `1.0` bits per level `(RW-alpha)` needs.  The only depths clearing `1.0` have 4 and 8 states and are the aggregate in disguise.  `RESULTS-CONDITIONAL-BLOCK-LOSS.md` 4, 4b, 4c |
| Any symbol quotient of the anti-diagonal | Exhaustive over all 15 partitions of the four-state alphabet: zero nontrivial full congruences.  Only one-sided closures exist (`CONE[1]==CONE[3]` on the driving word; the high bit on the trajectory), neither of which compresses.  `RESULTS-DIAGONAL-MEMORY.md` 8 |
| Additive position-indexed weight on the anti-diagonal (subinvariant / Lyapunov certificate) | `t = 0` on the RW survivor edges for every window size through the full diagonal length, `n = 10..15`, both `c`, with exact integer Farkas certificates; the `K = 0` core is one survivor edge whose symbol counts move by `(1,0,0,0)`.  Relaxing to signed coefficients bounded below only on the survivor sublanguage is feasible, but its unique feasible direction is the diagonal LENGTH, whose `alpha_hat` equals the observed longest run over `n` in all ten cells; excluding that one direction restores `t = 0`.  `RESULTS-SUBINVARIANT-CERTIFICATE.md` |
| Left-edge permutivity via anti-diagonal `D`-lines identified with the abstract cut tails | The identification of the cut tails `2^omega`, `3^omega` of `RESULTS-RANK-ZERO-REDUCTION.md` 166-175 with the `D`-lines touching the left edge is proved nowhere and false on the archive's own frontier: on the control seed `{-8,-1,6}` the deep carry tail is `0^omega` at `T=20,30,40` (rank zero), the `2^omega/3^omega` tails arise only at the first infinite shifted cut over an artificial 2-prefix, and the adjacent lines `a-2..a+1` carry tails `0,2,3,1`, every symbol.  The anti-diagonal recurrence and its eventual-period profile `(1,1,1,2,1,2,2,1,4)` are correct and restate the left-frame half of "Static right-boundary penetration" above.  `RESULTS-PT2-PANEL-2026-09-15.md` 3 |
| `P=2` mismatch budget against the zero right row of the driven right half-plane | Measured to a finite horizon, not `[K]`: `M_2(2^20) = 224,662 = 0.2143N`, minimum `0.0356N` at `q*=5` over all even lags `P <= 2048`, both linear in `N`, where budget (3) of `../../../docs/rule30/RESULTS-r1-mismatch-followup.md` needs a sublogarithmic count (`M_P(N) >= floor(log2((N+2)/2)) = 19` at `N=2^20`) to contradict.  The byproduct, 40 right rows of width `<= 10` excluded by prefix certificates closed under the 4-step driven map, touches neither the zero row nor the 984 and 989 unlocked rows.  `RESULTS-PT2-PANEL-2026-09-15.md` 4 |
| Guarded seam from finite history (endpoint grammar, terminal pull, first `m` constant cut cells) | Four guards fail on two exact words, cuts `3333231` (`n,r,c = 3,2,3`) and `222213000` (`7,0,2`), each with one admissible prepend whose seam is `31` against the required `33`, and `33` against `22`.  No finite `m` works either: run inheritance `(L1)` and seam-equals-inheritance `(L2)` are uniform, so a seam-passing prepend forces `rho_c(W') + 2 = rho_c(vW'[:-2]) <= D_(n-1)(c)`, every `W'` with `rho_c(W') > D_(n-1)(c) - 2` is an orphan, and the exhaustive census `n = 3..16` finds the narrow-grammar maximum hard-core orphan run equal to `D_n(c)` at every `n = 5..16`: an `m`-guarded seam lemma is false for `m <= D_n(c)` and vacuous above it, and the only guard that works is the full constant cut, `RW`'s own hypothesis.  Four `n=16` orphans of length 34, in grammar, terminal `12a` pull, no prepend `[K]`.  Given `(L1)`, `(L2)` and `(C1)`, a uniform-in-`n` guard at level `m` is equivalent to `sup_n D_n(c) < m`, i.e. `(RW-alpha)` at `alpha = 0`, strictly stronger than `RW`; the exact narrow run reaches `D_34(2) = 14`.  `RESULTS-RW-GUARDED-SEAM-DESCENT.md` 3; `RESULTS-SEAM-HISTORY-GUARDS.md` 2-5 |
| Bounded-degree `F2` certificate over raw seed bits for the finite alternation systems, Nullstellensatz or polynomial calculus | Polynomial-calculus refutation degree equals the axiom floor at all 266 (placement, generator set) pairs through `w = 14`, and its per-width maximum is the full number of free seed bits `n = w-2` at every `w = 4..14`: a refutation must load a generator of degree `n` and then closes at that degree, so the degree grows as `w-2` in both proof systems and no bounded-degree family exists on this range.  The panel's staircase `0,0,0,1,1,1,2,2,2,3,3` (`RESULTS-PT2-PANEL-2026-09-15.md` 2) counted multiplier degree only.  Two independent implementations agree on all 117 placements `w <= 13`, and the axiom floor alone, a lower bound for every degree-bounded proof system, is `n` at every `w = 4..27`.  `RESULTS-PT2-PC-DEGREE.md` |
| `F_2`-linearization of the pinned left half-plane by the hard-core condition | In the even-time column-1 word `rho`, the left half-plane is affine over `F_2` on the hard-core domain through column `-7` (the OR's products are adjacent pairs, which `rho_k rho_(k+1) = 0` kills), needs non-adjacent products from column `-8`, and reaches degree 3 from column `-14` at even `t` and from `-15` at odd `t`, where column `-16` drops back to degree 2 before degree 3 resumes from `-17` (all 46,368 hard-core words of length 22, rows `t = 0..3`, `j = 1..35`).  One light-cone width, then the degree climbs about one per seven columns; the finiteness constraints are not a linear system.  `RESULTS-HARDCORE-AFFINE-DEPTH.md` |
| Finite phase carried across a source defect (closed form on the alternating family) | On `(12)^k` the endpoint state is exact: anti-diagonal `D[2k-4 : 4k-4]` of a period-28 sequence, column a period-14 pair stack over a fixed bottom, `k_E <= 5` (`k <= 60`), the endpoint-process form of the period-28 inverse-cut census of `RESULTS-DYADIC-PERIODICITY.md`.  One inserted `2` (`(12)^a 2 (12)^b`) breaks it for good: the column's prepend law fails exactly for `1 <= b < a`, the disturbance retreating two entries per period, and re-periodizes with a different 14-cycle; the anti-diagonal is never again a factor of the periodic sequence, no shift relates consecutive periods, and consecutive diagonals share at most 4 symbols.  `k_E <= 11` through `n = 271` with no residue structure in `(a, b)`.  The defect's history lives in the anti-diagonal, which is rewritten in full every step, so there is no finite phase to induct on even at one defect.  `RESULTS-ALTERNATING-FAMILY.md` |
| Demand-orbit transient plus periodic tracking of the fibre (`tau <= beta n + C` with `beta < 1`, then `rho <= tau + K`) | The pinned-cut recursion `G_c` on the fibre is autonomous, but its pre-period over the `2^n` reachable fibres is `n + 9` or `n + 10` at `n = 10..15` and about `2n` by `n = 20..22` (least-squares slope 1.65 per unit `n` over `n = 10..18` at `c=2`, 1.62 at `c=3`), attained by narrow sources as well as wide, so on this range the transient exceeds the scale and bounds nothing.  Every run ends within one period of the transient (`rho <= tau + pi`, `pi in {4, 8}`, all 8.4 M sources through `n = 22`) and every recorded deepest word dies inside it, so the extremal runs are transient phenomena, not periodic tracking.  `RESULTS-DEMAND-TRANSIENT.md` |

| Charge (12) by injection of forced steps into single-flip `2`-tokens | On the tight word `12212121212121212` (`n = 17`, `c = 2`, run 10, nine `2`s) the ten steps' single-flip dependency sets reach only eight distinct `2`-positions (the first `2` of the `22` is in no `D_j`), so the maximum matching is 8 and the `+[22]` credit leaves a deficit of 1; the sibling `22212121212121212` has Hall deficiency 1 before the credit.  Two implementations and a brute-force Hall check.  `RESULTS-CHARGE-INJECTION-TOKENS.md` |
| Step-by-step fresh-token mechanism ("step `j` reads a `2` that steps `< j` did not need") | Fails at `n = 4` on `1212` (`c = 2`) with the matching saturating, and on 458 of 2819 words at `n = 18`; where the injection exists it exists only globally, by Hall.  The exact single-flip propagation law (P1), (P2) is proved and yields no bounded-window description of `D_j`.  `RESULTS-DEPENDENCY-LAW.md` |
| The `(L1)`-only forward free phase as a bound target | Its extremal seeds have `11` in `rho` at most widths (`M(12) = 14` against `M_HC(12) = 6`); no bound on `D` controls it and `(PT2)` does not need it.  `RESULTS-FORWARD-ENDPOINT-DICTIONARY.md` I10 |

| The pin as a condition on the periodic blocks of the left-frame diagonals | The left-moving diagonals `D_d(t) = s(t, -w_L - t + d)` obey the exact reset chain `D_d(t+1) = D_{d-2} XOR (D_{d-1} OR D_d)` and are eventually periodic (first periods 2, 4, 8, 16 at depths 3, 8, 29, 400, reproduced), and the pin says `D_d(d - w_L) = (d - w_L) mod 2` at each crossing; but `tau_d = 1.30 d` for the single seed and `1.25..1.33 d` on the pinned half-line for every seed, so every crossing happens about `0.3 d` steps before the diagonal settles, and the regular region (depth `0.77 t` at time `t`) never contains the centre.  `RESULTS-DIAGONAL-TRANSIENTS.md` |
| Left-only zero-wall statements S3 / S3-hc / S3-hc5 by edge-inward, wall-outward, backward-tree or density arguments | Four attempts with refuters (2026-09-17, `r-structure/theory-s3/`): every wall-outward argument stops before the edge (the aligned-pair bound holds only to pair 4), every edge-inward one stops before the wall, no finite wall state bounds the free phase independently of `w_L`, and no counterexample exists to width 62 with the free phase at or below the fair-coin median.  Small exact lemmas survive (`RESULTS-RIGHT-SEED-MARGIN.md` 12); no uniform statement does. |
| The right trace as a favourable partner (deeper zero runs, suffix cylinders) for a finite left | Over all `2^16` width-16 seeds the reconstructed row's zero runs have exactly the fair-coin law (median 11, p99 17, max 26 at `M = 4096`, against max 27 to 29 for three nulls of the same size); run ends split half even, half odd (0.519 against 0.504); the shared windows among the deepest runs are one displaced symbol in the period-5 word, not a cylinder.  The right side is a period-5 word with chaotic defects, not a chaotic sequence, and that does not make the row finite.  `RESULTS-RIGHT-SEED-MARGIN.md` |

All these failures have the same cause: a growing ordered dependency diagonal
stores phase in long gaps.  A bounded annotation loses it; a complete state
transports it reversibly and grows.

## 6. Cross-analysis: combinations that genuinely fit

1. **Peel plus source reachability.**  Dyadicity alone failed, but dyadicity
   plus the zero-ray source orbit proved the exceptional-family separator.
   This is the model successful hybrid: add a load-bearing hypothesis.

2. **Scale placement plus endpoint events.**  An absolute pull at
   `m=3n+r` is placed at row `n+r` of the block `e[n:2n]`.  This is why only
   the three DLP rows matter; earlier survival rows are dispensable.

3. **High-bit elimination plus source defect.**  Affine `D8` transport
   uniquely fixes `Q_n(W)`, while (1) identifies binary legality as `E=0`.
   The remaining obstruction is exactly whether the forced output `E` word
   can be constant.  This joins the former affine and CNF/source-core routes
   without retaining their existential variables.

4. **Pull ancestry plus ordered zero-prefix tokens.**  Any finite bound on
   one pull-chain depth suffices; the former sharp half-density bound is
   unnecessary.  A phase-decorated injection into the `n` ordered source
   tokens would close `(SEP)`.  Measured 2026-09-16: on every hard-core
   source `n <= 16`, `c = 2`, the forced steps can be matched injectively to
   distinct source `2`s whose flip changes that step's cut (Hall's condition
   holds; deficit at most 3 at `c = 3`, the slack of charge inequality (12)),
   but no positional rule ("the `(j+1)`-th `2` from either end", even within
   three ranks) is the injection.  `RESULTS-CHARGE-INJECTION-PROBE.md`.
   Killed later the same day at `n = 17`: the maximum matching is 8 for 10 steps
   on the tight word even with the `22` credit, and no fresh-token law exists
   from `n = 4` (section 5).  A charging proof of (12) needs a dependency notion
   other than single flips, or is not a matching at all.

5. **Actual-right constraints only after finite prefixes.**  Rank descent
   prepends artificial endpoint `2`s, so conditioning the entire endpoint on
   actual-right realizability is unsound.  Scale blocking moves beyond that
   prefix and is the compatible place to use exact right-cone information.

6. **Period-three equality-subgraph ranking is a transferable method, not a
   transferable invariant.**  The `011` zero-tail dual has an all-length
   lexicographically nonincreasing trigram-count vector, proved by restricting
   an exact weighted graph successively to equality edges.  This suggests the
   correct workflow for a second component after a genuine nonincrease law is
   known.  It does not apply directly to `Psi`: the period-two sequential
   residual state has not been reduced to a fixed graph.  Deriving that exact
   graph or seam law is a prerequisite, not a technicality.

7. **Craig sections plus the zero-cut fiber retain boundary phase exactly.**
   The endpoint morph has exact leading-`0` and leading-`2` sections, giving
   `12 -> 03 -> 10 -> 00 -> 12`.  In the sole phase that could attain the
   old gap bound, injectivity and row-permutativity force the entire residual
   to `T(2^omega)`.  Its five-symbol moving-tail quotient is purely periodic
   with period 32 and has no hard-core favorable state.  Hence a hypothetical
   rank-zero endpoint obeys `k_(i+1)<=2k_i`, not merely `2k_i+2`.  This is an
   exact adaptive finite quotient that works because its fiber is fixed; it
   does not justify a bounded quotient for the unrestricted growing queue.

## 7. Next proof program

**2026-09-24 all-period trace target and exact quotient.**
`RESULTS-TRACE-LEFT-EDGE.md` isolates the open statement LE: equal infinite
center traces of two nonzero finite rows imply equal left support edges.
LE would settle full P1 by comparing a row with any positive time iterate.
Two exact right-tail rewrites, `u01 <-> u011` and `u11 <-> u101`, explain
escaping trace collisions and define a terminating normalizer N when all
changed positions are positive. A complete 198-state, 930-transition
certificate, independently replayed, proves at every word length that
`y_0=z_0` and `N(F(y))=N(F(z))` imply `N(y)=N(z)` [U/C]. Thus finite-time
merging with matching outputs adds no collisions beyond this quotient.
It does not exclude unequal quotient orbits emitting the same bits forever.
The frozen radius-eight census has no different-left-edge collision after
25 bits; same-left-edge finite matches can separate as late as time 193
in the retained examples. No finite distinguishability bound for arbitrary
support follows, and LE, PT2, and P1 remain open. Do not enlarge this census;
the missing claim concerns infinite non-merging paired evolutions.
The scope audit in section 7 proves that unguarded normal forms end in
`001` or `111`, form a forward-invariant set, and already contain every
singleton orbit row. On the actual same-orbit P1 pair, Q reduces to ordinary
finite-row injectivity and contributes no new obstruction. LE is equivalent
to its restriction to this irreducible subset; that restriction remains open.

**2026-09-24 paired-rank domain audit.**
`RESULTS-PAIRED-TRACE-RANK-DOMAIN.md` proves that no translation-invariant
well-founded rank can decrease on every unequal-left-edge pair with a
fixed finite matching center prefix: translating any finite pair away from
the observation point supplies the prefix and would force an infinite
descending chain. This covers even the complete ordered pair if its
absolute position is discarded; it does not exclude a marked rank or a
rank restricted by an infinite-trace hypothesis. The existing causal
mismatch budget extends to a general equal-trace pair: with minimum left
edge a and `g_t=(1-c_t)*delta(t,1)`, every `[T,2T-a)` contains a mismatch
for `T>=max(0,a+1)`. Rule 90 saturates the logarithmic order, so this alone
does not close LE. The old `RESULTS-R1-ZERO-SET-INVENTORY.md` over-read of
finite period searches as a refutation of eventual right-side settling is
corrected: universal settling remains open, alongside the exact certified
settling families in `RESULTS-RIGHT-SEED-MARGIN.md` section 7.

**2026-09-24 exact paired-front returns and unbounded resets.**
`RESULTS-PAIRED-FRONT-RETURN.md` proves that nearest left disagreement
distance l fixes the next left-emission time t+l-1. Infinite center
agreement requires l>=r, where r is the nearest right distance. The
advantage A=l-r obeys `A'=A+g*l'-d`, with `d=r'-r+1>=0`: the reset
term cannot be discarded. For the known settling right seed 0x010c, a
regenerated 1,848-state shield and an 18-state whole-column spatial orbit
prove the infinite left completion `10101000101(1110011)^omega`.
Truncations at M=25+7k give finite same-orbit pairs y,F^4(y), both tail
normal forms, with alternating common center prefix and first mismatch at
M-3. At their time-2 event, l=r=1; at time 3, l=M-6 and r=5. Thus marked
local event data, fixed lag, and even the complete right halves cannot
bound the reset without distant left information. This does not refute
primitive-period-only ranks (the trace period is 2, lag is 4), ranks using
the full left row, or lemmas assuming infinite survival. LE and P1 remain
open; the route still needs a bound on the unbounded renewal term.

**2026-09-24 restricted-family result.**
`RESULTS-PERIODIC-SOURCE-CERTIFICATE.md` gives an exact full-path formula
for periodic sources and returning finite-state certificates at fixed append
depth. For every prefix of `(1222)^infinity`, a hard-core constant-cut run
has length at most 3 for tail 2 and 6 for tail 3; the finite small-n remainder
is checked, so RW is excluded on this source family at every length.
The broader eight-cell exclusion fails in 16 phase/tail cases, including an
odd-length prefix of `(12)^infinity`; the witnesses are preserved.
The method proves eventual periodicity in source length for every fixed
periodic source and fixed append depth. It does not bound the growing-depth
case, and extremal sources are already known not to form a bounded-period
family. PT2 and P1 remain open.

**2026-09-24 inverse-orbit continuation.**
`RESULTS-PERIODIC-SOURCE-INVERSE-ORBIT.md` derives the unique four-state
constant-cut continuation `I^(-1) J_path^(-1)(c^m)` and uses complete
permutation orbits to cover source-length progressions. Nine of the ten
cyclically hard-core templates of period at most four have uniform
unfiltered bounds below sixteen. For `221`, tail 3, the only sixteen-cell
class is `n=53221 mod 2752512`, with continuation `1212222212222212`.
Exact coordinate lifts retain one class through depth 21; they do not prove
all-depth survival or extinction. That sixteen-symbol prefix contains
`22222`, so the proved actual-right five-zero constraint excludes it.
Together with the finite small-n remainder, this excludes RW with the right
constraint on all ten templates at every length. It applies only beyond
rank descent's artificial prefix and does not address arbitrary sources.

**2026-09-24 backward-profile transfer audit.**
`RESULTS-BACKWARD-TAIL-PROFILES.md` makes explicit a consequence of the
existing positive rank drift: from a constant 2 or 3 tail, the absolute-phase
periodic profile after j endpoint shifts has first-zero time j+1 under
`B(v)_t=phi(v_(t-2),v_(t-1))`. Thus `j+2 <= 4^(p_j)` and an immortal orbit
has unbounded tail periods even when the lift branches. Complete rings of
periods 1,2,4,8 reproduce the known maximum nilpotent depths, reaching 200
at period 8. This is a quantitative restatement of an existing mechanism;
the periodic profiles do not determine the transient prefix read by the
hard-core decoder. No period cap or new separator follows.

Do not extend the horizon census. The exact composition/ancestry law for
the deterministic pair

```text
W -> (Q_n(W), Psi_n(W)).
```

is already derived in `RESULTS-PSI-ANCESTRY-LAW.md`. Use it as an input to
the remaining all-length exclusion. Section 11 of that report corrects the
inference from high algebraic degree to unbounded sequential state; degree
alone does not justify abandoning a sequential proof.

A remaining target is a useful recursion for adjacent output defects

```text
Delta_j(W)=Psi_n(W)_j + Psi_n(W)_(j+1).
```

`(PSI)` is equivalent to `Delta(W)` containing a `1`.  A useful recursion
must retain the entering affine `D8` phase and an ordered source interval;
without those data the closure counterexamples in Section 5 apply.  Test the
derived seam law on the existing exhaustive corpus, but the deliverable must
be a symbolic two-branch induction.

In forward coordinates (`RESULTS-FORWARD-ENDPOINT-DICTIONARY.md`) the target is one
sentence: a finite seed of width `w` on the pinned left half-line whose `rho` is
hard-core keeps the pin for fewer than about `w` even steps.  Measured `M_hc(w)` is
about `w/2 + 5` to `w = 40`.  Any proof must bound the free phase of a hard-core seed
after the whole seed has arrived, in plain Rule 30 with the boundary `0101...`; nothing
in the archive bounds it, and the endpoint machinery adds no structure the half-plane
does not already have.

If the complete-state recursion necessarily fans out, weaken immediately to
RW/DLP and retain its two facts discarded by `BWH+`: the hard-core suffix and
the terminal `12a` pull.  The proof target then becomes a forced adjacent
`E` change only at rows `n,n+1,n+2`, not for every arbitrary binary source.

An independent rank-zero continuation is to extend the exact moving-tail
quotient of `RESULTS-ENDPOINT-RESTART-COCYCLE.md` from the eliminated equality
fiber to a scale-sensitive band below equality.  A useful extension must
improve the factor `2`, not merely subtract another fixed constant; otherwise
a doubling sequence remains possible.

## 8. Minimal reading order

1. This file.
2. `RESULTS-BINARY-WEDGE-HIGH-ELIMINATION.md`.
3. `RESULTS-DLP-ROTATED-WEDGE.md`.
4. `RESULTS-LATE-PULL-DIAGONAL.md`.
5. `RESULTS-ENDPOINT-RESTART-COCYCLE.md` for the sharpest direct rank-zero
   gap theorem.
6. Read `RESULTS-ROTATED-PEEL-IDENTITY.md` and
   `RESULTS-RANK-ZERO-REDUCTION.md` only when auditing the implication back
   to period two.
7. Use `README.md` or `docs/rule30/REFERENCE/EXPERIMENT-ATLAS.md` only to investigate a
   collision with older work.

This order replaces the chronological 800-line running summary for
ordinary resumption.
