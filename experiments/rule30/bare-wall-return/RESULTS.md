# The bare wall at 0111: the trigger, the first-return problem, and a reduction to one component

Dated 2026-10-03. Setting as in `../entry-descent/RESULTS.md`: the 0111-driven right half-line,
rows as integers with bit `j - 1` = `x_j`, `G` four updates from the zero phase, a bad sample
`x_1(4k) = 1`. The relay-buffer theorem there covers rows that begin with relay blocks; this
document works on rows that do not. The open target is unchanged: finitely many bad samples for
every finite seed. It is not proved here.

## 1. The trigger and the first-return problem

**The next sample is bad exactly when the row begins `00010`, `00001` or `00011`.** Writing `H`
for the rows with `y mod 32` in `{8, 16, 24}`, `G(y) mod 2 = 1_H(y)` for every row, since cell 1
after one block reads only cells 1 to 5 and all 32 assignments are checked (`trigger_check.py`;
re-derived from Rule 30's eight-entry table in `adversary/adv_verify.py`). No row in `H` begins with
the relay block `0100110`. A bad row is odd and so outside `H`, which gives the earlier
no-two-consecutive rule at once, and every return to `H` takes at least two blocks. Each block adds
exactly four cells, so no row in `H` occurs twice on one orbit. Removing the first cell is exact if
the inner row keeps column 1's actual trace as its boundary, `G(y) = 1_H(y) + 2 Phi_W(y)(floor(y/2))`,
and after a trigger that trace is `0010` followed by `1100` or `1101`, so the inner row never sees a
fixed periodic drive. Finitely many bad samples for every finite seed is therefore the same as: the
first-return relation on `H` (next `H` row on the exact orbit) has no infinite chain. The trigger,
the return formulation and the peeling identity were proposed in an external note on 2026-10-02;
both checkers here are independent of it.

## 2. Every bad sample outside one component is bounded

**Outside one 14,179-state component of the window-20 graph a row has at most 19 bad samples,
whatever its tail, and it enters that component at most once.** Let `K_20` be the graph on 20-cell
prefixes outside `S20` with an edge for each of the 16 exteriors; since cell `j` after a block reads
only cells up to `j + 4`, every real row, finite or infinite, follows a path in it. Its condensation
has depth 42 and exactly two nontrivial components: `A` (14,179 states, 1,619 with `x_1 = 1`) and
`B` (44 states, 15 with `x_1 = 1`). The longest-path height to `S20` never increases along an edge,
so a row's prefix leaves each component once and for all, and `B` lies above `A`. At window 32 the
states whose 20-prefix lies in `B` form an acyclic graph of 180,224 states, so a stay in `B` lasts
at most 26 blocks with at most 9 bad samples; along any path at most 10 bad samples fall outside `A`
and `B`. Hence at most 19 bad samples, and at most 20 visits to `H`, happen before or after the
single stay in `A`. `B`'s core is the three-block cycle `000111000 -> 100111011 -> 011100111` on its
first nine cells, which no tail sustains past 26 blocks. Proved by exhaustive graph computation, with
two independent implementations (`proof/scc_height.py`, `proof/b_stay_kahn.py`,
`proof/outside_A.py`; `adversary/adv_theoremR.py`) that agree on every count. On real orbits of
width at most 22 the largest counts are 10 bad samples outside `A` and 17 blocks in `B`.

**Under Rule 90 the reduction is empty.** With the same drive and window, Rule 90's greatest closed
zero-safe set is empty and its whole window-20 graph is a single component (`proof/rule90_window.py`),
so its analogue of `A` is everything and the zero seed has bad samples without end. The reduction
uses the OR through the nonempty safe set: column 1 reads `x_2` only at times when `x_1 = 0`.

## 3. The open case is the stay in `A`

**The remaining lemma is that a finite seed has finitely many bad samples during its stay in `A`.**
A stay in `A` is not itself bad: the 20-prefix 825650 shared by every pumped-family member `C_m`
with `m >= 3` lies in `A`, so certified seeds stay there forever with no bad sample. Refining the
window does not separate the cases: at window 32 the bad core is one component of 794,849 states
(102,258 with `x_1 = 1`) whose 20-prefixes all lie in `A`, and two `H` rows on one real orbit share
their first 49 cells (seed 12002928, blocks 66 and 122), so no rank that reads a fixed window of at
most 49 cells can decrease along returns. Long chains are dominated by one motif in `A`: return gaps
3, 10, 2, 10, 3, five bad samples per 28 blocks, with the first 18 to 22 cells repeating exactly
while the rest of the row changes; its longest run grows from 15 returns at width 11 to 26 at width
22. Rows exactly periodic in time do not explain it: for temporal periods 4, 8, 12 and 16 the only
column-1 word carried by an infinite row is `(01)*`, which has no bad sample
(`adversary/adv_periodic_rigidity.py`, exhaustive).

**Every rank tried is refuted by a small first return.** Width, number of ones, lexicographic
`(leading zeros, inner row)`, number of one-runs, position of the first `11`, and inner-row prefixes
up to the first one, two or three zeros all fail on `8 -> 2128` or `56 -> 242872`. Height in `K_20`
fails inside `A` (`184 -> 770800`), core depth fails on `8 -> 2128`, the quiet prefix after a bad
block on `56 -> 242872`, and height of the wall then of the inner row rises on
`912 -> 15481011896`. Dropping the seed's last cell does not shorten the problem: seed 65 has
visits at blocks 1, 11, 14 and 17 where seed 1 has one. Every witness is a replayable file in
`adversary/` (`cex_*.json`, replayed by `adv_replay.py`).

## 4. A weaker sufficient target, and the step a word-independent proof is missing

**At `0111` it is enough that the 28-block firing pattern eventually stops changing.** The
per-word exclusion needs column 1 on the zero set to be eventually periodic with any period, not
eventually zero. With the phase slip `sigma_k = b_(k+28) XOR b_k`, finitely many slips for every
finite seed would exclude `0111`, and a persistent 28-block motif costs nothing under that count.
For seed 12002928 the two 49-cell reuse pairs (blocks 66 to 122 and 69 to 125) each carry 10 bad
samples and no slip; the seed enters `C_0` at block 156 (prefix 4260) with 28 bad samples and 11
slips in all, at blocks 1, 8, 9, 11, 12, 14, 136, 138, 148, 151 and 154. Since at most 19 bad
samples fall outside the stay in `A`, discarding them changes the slip sequence at no more than 38
indices, so the target again concerns only the stay in `A`. Under Rule 90 the zero seed slips in
every band `2^m - 28 <= k <= 2^m - 1` (checked from block 32 to 4096), so the target uses the OR.
The target and these counts were proposed in an external note on 2026-10-03 and are re-derived by
`phase-slip/check_slips_and_transport.py`.

**Extending the left half-plane theorem to two matched halves fails at its first step.** That
theorem starts from a time-shift defect `Delta_j(t) = x_j(t+q) XOR x_j(t)` that is zero in two
adjacent columns, and the inverse rule carries the zero defect to the moving edge. If only the
centre is periodic, the centre-cell rule gives `Delta_(-1) = (1 - w) Delta_1`: the OR kills the
right half's defect at the drive's one-times and passes it unchanged at its zero-times. Farther
left, `Delta_(-2)(t) = u(t) XOR u(t+1)` with `u = Delta_(-1)`, and from column -3 on the transport
depends on the reference trace as well as the defect (exact formulas checked on 5,785 windows of
real Rule 30 diagrams). Finite origin, exact matching and advancing edges also coexist under Rule
90: ones at -1 and +1 keep the centre zero forever with both halves finite. A word-independent
proof therefore needs an origin-sensitive reason that the transmitted defect cannot keep the two
halves glued; the moving-edge contradiction itself is still available once such a reason is found.

## Reproduction

```
uv run --offline --no-project python trigger_check.py
(cd ../safe-invariant && uv run --offline --no-project --with numpy python build_safe_set.py 20)
cd proof && uv run --offline --no-project --with numpy --with scipy python window_graph.py
uv run --offline --no-project --with numpy --with scipy python scc_height.py
uv run --offline --no-project --with numpy python b_stay_kahn.py
uv run --offline --no-project --with numpy python outside_A.py
cd ../adversary && uv run --offline --no-project --with numpy --with scipy python adv_theoremR.py
uv run --offline --no-project python adv_periodic_rigidity.py
uv run --offline --no-project --with numpy python adv_replay.py
cd ../phase-slip && uv run --offline --no-project --with numpy python check_slips_and_transport.py
```
