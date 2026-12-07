# Primitive-period-four exclusion for the lone-seed Rule 30 centre column: canonical proof draft

Dated 2026-10-09. Status: INCOMPLETE. This document is the single canonical draft for the target below. It references
the archive rather than copying it; every implication not proved here or in a cited source is labelled OPEN.

Conventions. `F(x)(i) = x(i-1) XOR (x(i) OR x(i+1))`, `delta_0` the lone seed, `c(t) = F^t(delta_0)(0)`. The cascade
`d_(-1) = 0`, `d_0 = 1`, `d_k(t+1) = d_k(t) XOR (d_(k-1)(t) OR d_(k-2)(t))` is the right-edge diagonal structure of a
finite seed (`experiments/rule30/strip-driven-cone/RESULTS.md`, section 8; `LEMMA_M_NOTES.md` in this directory);
all its periods are powers of two. `tau` is the shift by half a period, `tau'` by a quarter.

## 0. Target and the bridge used by every representative

**Target.** For every rotation `v` of each word in `{0001, 0011, 0111}` and every `T >= 0` there is `n >= 0` with
`c(T+n) != v[n mod 4]`. (Period two, which also has period four, is a separate P1 subcase and is not claimed.)

**Bridge (proved; `r30-rsm-eventually-periodic-traces-safe`, needs only finite support).** If `c` has tail `w^inf`
from onset `T`, the right half-line at time `T` is a finite seed `y` driven by `x_0 = c`; with
`h(t) = (1 XOR c(t)) x_1(t)` the column `x_(-1) = c(t+1) XOR c(t) XOR h(t)` is eventually periodic whenever `h` is,
left permutivity propagates that period to every column `i <= -1`, and the advancing left edge of a finite
configuration contradicts it. Rotations of `w` are time shifts of the onset. Hence each representative is closed by

  (Aux_w) for every finite right seed `y`, the masked response `h^w_y` is eventually periodic,

a statement over all finite seeds (stronger than the singleton target, weaker than settling). The transfer to the
singleton is the identity: the singleton's right half-line at the onset is one of the finite seeds quantified over.

## 1. Dependency skeleton (from `CLOSURE_MATRIX.md`, catalog ids in `data/research-metadata/rule30_research_db.jsonl`)

| | `0001` | `0011` | `0111` |
|---|---|---|---|
| Sufficient response property | after entry into `K`: `x_1(4k..4k+3) = (0, e_k, 1, 1)`, `e_k = x_2(4k)`; (Aux) = `e_k` eventually periodic (`r30-w4-0011-0001-one-bit-reductions`). Phase-zero shielding is this `(0, e_k, 1)` pattern, not free-bit settling. | `{x_1 OR x_2 = 1}` closed; response `(0,0)` before entry, `(x_1(4k), 1)` after; (Aux) = `x_1(4k)` eventually periodic after entry, seed-dependent regimes allowed (`r30-rr-0011-seed-memory-periodic-response`). | masked `x_1` eventually periodic; entry into `S20 u U_m C_m` is sufficient but stronger (`r30-si-0111-pumped-family-closed-all-m`). |
| Proved dependencies | entry into `K u {0001}` and `e_k -> 0` to width 28; settling for every seed whose cascade periods stay `<= 128`; Lemma M / C' at run positions 0, 1, 2 (all periods, by hand) and to positions 5, 4, 3 after a preceding run of length 0, 1, 2-3 (`LEMMA_M_NOTES.md` sections 2, 4, 6, 8, 9). | entry with eventually constant free bit to width 28; cap families to width 26 (`r30-si-0011-0001-settling-proved-width-26`). | every seed of width `<= 27` settles (`r30-po-period-four-settling-census-exhaustive`); `C_m` closed for all `m`; relay/fault identity (`r30-ed-relay-fault-identity`). |
| Remaining entry / reachability obligation | OPEN: universal entry into `K u D`, `D = {0001}` (a history in `K u D` that never enters `K` has zero masked response, GPT bridge section 6); entry into `K` itself is sufficient, not necessary. | None. If a seed never enters `A = {x_1 OR x_2 = 1}` both masked zero-phase samples are 0 forever, and `A` is closed, so (Aux_0011) is equivalent to eventual periodicity of `x_1(4k)` for every finite phase-zero seed in `A` (GPT bridge section 6; `walls-period-3-4/RESULTS.md` 2.2). The transient lemma "a 0-to-1 change of the free bit is permanent" is refuted by seed 94 (same section). | OPEN: universal entry into `S20 u U_m C_m` (`r30-si-0111-entry-target-open`; seed 301362 needs `C_3`). |
| Remaining unbounded-dynamics obligation | OPEN: eventual periodicity of `e_k` for every seed. The exponent route (sections 7-8 of RESULTS.md) gives one finite class per exponent and `g(P)` grows at least linearly in the strip period, so no finite census closes it; `14 -> 236 -> 3614` retriggers `e_k`, so no "no retrigger" lemma exists. | OPEN: eventual constancy/periodicity of `x_1(4k)` after entry. | OPEN: control of regenerated faults under the relay; three transient lemmas refuted (`r30-ed-refuted-transient-lemmas`). |
| Implication to exclusion | (Aux_0001) => no tail in the rotation class of `0001`, any onset. | (Aux_0011) => none in the class of `0011`. | (Aux_0111) => none in the class of `0111`. |

Status: no representative is closed; minimal period four is excluded at no onset for the actual orbit by the results
above. The matrix is the obligation list.

**What Lemma M / C' would and would not supply.** M upgrades the exponent-class theorems of RESULTS.md to "every seed
whose strip has period at most `2^E`" (one class per `E`). It does not yield all-exponent settling, eventual
periodicity of `e_k`, nor any of the three (Aux) statements; it is a checkpoint on the `0001` route, not a closing
link (`LEMMA_M_NOTES.md` section 5). The implications "M => (Aux_w)" are OPEN for all three `w`.

## 2. The exact R0 statement

Notation (`LEMMA_M_NOTES.md` sections 1, 3, 7). A run at period `P = 2h` starts at level `j` with `tau d_j = NOT d_j`,
`d_(j-1)`, `d_(j-2)` of periods dividing `h`. Track coordinates on `Z/h`: `rho = d_j`, `mu_k(t) = d_k(t + rho(t) h)`,
`nu_k(t) = d_k(t + (1 - rho(t)) h)`, `e_k = mu_k + nu_k = d_k + tau d_k`; `mu_j = 0`, `nu_j = 1`,
`mu_(j-1) = nu_(j-1) = y := d_(j-1)`, `mu_(j-2) = nu_(j-2) = z := d_(j-2)`. The gap word on `Z/h`: `T1 = {y = 1}`,
`T0 = {y = 0, z = 1}`, `. = {y = z = 0}`, `T = T1 u T0` (the toggle set of `d_j`). Freeze indicators
`f^mu_k = [mu_k = mu_(k-1) = 0]`, `f^nu_k = [nu_k = nu_(k-1) = 0]`, `Phi_k = f^mu_k + f^nu_k`. Exact recurrences:

    Delta e_(k+1) = Phi_k = e_k (1 + mu_(k-1)) + e_(k-1) (1 + nu_k)
    Delta mu_(k+1) = 1 + f^mu_k + 1_T . sigma e_(k+1)          (sigma = shift by one)

**C' at level k** (`U_k != empty`): `Phi_k != 0`, equivalently `e_(k+1)` nonconstant, equivalently `d_k OR d_(k-1)`
has exact period `P`, equivalently the freeze set `Z_k` is not `h`-periodic. Failure at `k` is the pointwise condition
"both tracks frozen or neither", i.e. by the cases of `(mu_(k-1), e_(k-1))`: `(0,0): e_k = 0`; `(0,1): mu_k = 1`;
`(1,1): nu_k = 1`; `(1,0)`: free (section 8 of the notes, stated there for `k = j+2`; the derivation is level-free).

**R0 hypotheses (length-0 predecessor).** `y` has complementary halves under `tau'` (`y(t+q) = 1 + y(t)`,
`q = h/2`), `z` is `q`-periodic, `Delta y = z OR v` with `v` `q`-periodic and `v <= Delta z`. In gap-word terms
(section 9): (1) `T1` has complementary halves under `tau'`; (2) `z` is `tau'`-invariant; (3) the toggle rule
`y(t) != y(t+1), z(t) = 0 => z(t+1) = 1`; (L1) `z <= Delta y` (every position with `z = 1` is a toggle of `y`;
omitted from section 9's literal list and necessary: GPT's `../gpt/PERIOD4_BRIDGE_AND_AUDIT.md` section 2 gives
`q = 4`, `y = 00001111`, `z = 10001000`, which satisfies (1)-(3) and the closure and has a position-1 failure);
plus the twisted closure (`|T'|` odd, `T' = supp(Delta y)` on `Z/q`). (L1) is built into the lower-word form below
(`T'1 = supp z` is a subset of `T'`) and into every script of this directory.
Equivalently the lower word `G` on `Z/q` over `{., T'0, T'1}` (`T'1 = supp z`, `T'0 = T' \ supp z`) satisfies
`T'0 -> T'1` and has an odd number of non-`.` letters; nothing else is assumed. The parity `|T'1|` odd (the doubling
at `j`) and the upper freeze parities are NOT assumed (section 9: the cells close without them).

**Conjecture R0 (abstract, parity-free; GPT's name for the same statement with (L1) explicit: R0-L).** For every even `q`, every such `G`, and every `h`-periodic solution
`(mu_i, nu_i)_(i = 1..R)` of the track recurrence above the base `(z, y, (0, 1))`, C' holds at every level
`i in [1, R]`.

Verified: `i = 1, 2` by hand (sections 2/7 and 8). In the R0 setting both constant-`mu_(j+1)` cases consume only
`T'0 -> T'1` and `|T'|` odd: `mu_(j+1) = 1` (position 1) and `mu_(j+1) = 0` (position 2) each force `T = T1`, hence
`z = 0`, hence no `T'1`, hence (by `T'0 -> T'1`) no `T'0`, so `T'` is empty against `|T'|` odd; the nonconstant case of
position 2 is parity-free already. So positions 1 and 2 are parity-free theorems in R0 (consistent with the
automaton: `r0_separator.py 2` finds no start reaching its twisted target); `i = 3, 4` for every `q` by the lifted-graph SCC search with every parity dropped
(section 9, `two_scale_minimal.py`); `i = 5` for every `q` with the parities (section 6); `i <= 8` for
`q in {2, 4, 6, 8}` and `i <= 7` for `q = 10` by exhaustive enumeration of every admissible `G` and every closed solution
(`r0_pair_language.py`, this review; zero failures). Covered real runs: every run at `P = 8` and `P = 32`, and the
runs at `P = 128` fed by the 1088 length-0 pairs at 64.

**Equivalent four-phase form (used below).** Write `t = t' + eps q`, `t' in [0, q)`, `eps in Z/4`. The run is four
interval cascades over `[0, q)` with boundaries `(z, y, b_0)`, `(z, 1+y, b_1)`, `(z, y, 1+b_0)`, `(z, 1+y, 1+b_1)`
(`b_eps = d_j` on phase `eps`), glued in a 4-cycle (the end of phase `eps` feeds the start of phase `eps+1`).
Phases `eps` and `eps+2` are twins (same `(z, y)`, opposite `b`); `e_k` restricted to lap 1 is the twin difference
of phases `(0, 2)`, on lap 2 of `(1, 3)`. Failure at level `k` is: both twin pairs have identical freeze patterns at
level `k` along their laps. The lower structure is the walk `(s, sigma)` on `Z/4 x {+-1}` (`s` = the phase of the
label `(y, d_j) = (0, 0)`, which is the unique freeze point of `Z_j` in each coset): `.`: `(s, sigma) -> (s, -sigma)`;
`T'0`: `(s + sigma, sigma)`; `T'1`: `(s + sigma, -sigma)`; closure `s(q) = s(0) - 1`, `sigma(q) = sigma(0)`.

**Spectral form.** `V_P = GF(2)[sigma]/(sigma+1)^P` has the basis `e'_m` (`m in [0, P)`) with
`Delta e'_m = e'_(m+1)` and pointwise product `e'_a . e'_b = e'_(a AND b)` (bitwise AND of indices). With
`A_k` the spectrum of `d_k`: `A_(k+1) + 1 = A_k (+) A_(k-1) (+) (A_k ^ A_(k-1))` (symmetric differences, `^` the
GF(2)-sum of all `a AND b`). `ord = min A`. C' at `k` is `A_(k+1) meets [0, h-1)`; H is `A_k meets [0, q-1)`.
The base: `A(z), A(v) subset [3q, P)`, `min A(y) = 3q - 1`, `min A(d_j) = h - 1`, and `(h-1) AND (3q-1) = q-1` is the
unique minimum of the product terms, giving `ord(d_(j+1)) = q - 2` (section 7) without computation.

## 3. The induction on run position: hypothesis schema, what the step must consume, and what is refuted

**Form of the induction.** A proof of R0 uniform in `R` is a predicate `Pi_k` on the pair of levels `(k-1, k)`
(as `h`-periodic track words together with the gap word) with

  (B) `Pi_(j+1)` holds for every admissible `G` (equivalently `Pi_j` for the base pair `(y, d_j)`);
  (S) `Pi_k` and `Delta d_(k+1) = d_k OR d_(k-1)` with `d_(k+1)` `P`-periodic imply `Pi_(k+1)`;
  (C) `Pi_k` implies C' at level `k`.

The step (S) must take an arbitrary closed continuation (two free bits per level, `e_(k+1)(0)` and `mu_(k+1)(0)`,
cut by two closure parities): the enumeration shows the continuation tree has average branching about one and is
infinite for some `G` (`q = 4`: `G = .111` and `1.11` carry 16 closed solutions at every height `>= 3`; `q = 6`:
`G = ..1.11`, `.1.11.` carry 36 at every height `>= 6`), and a solution at scale `q` lifts to scale `mq` for odd
`m`. So (S) cannot rely on runs ending, on a quantity decreasing along the run, or on `q` being a power of two.

**The mechanism available from position 2 (section 8, restated for a general level).** Suppose C' fails at level
`k+1`. Then: `e_(k+1) = 0` on `{(mu_k, nu_k) = (0,0)}`, `mu_(k+1) = 1` on `{(0,1)}`, `nu_(k+1) = 1` on `{(1,0)}`;
`e_(k+1)` is constant on `{(1,1)}`-stretches and toggles on the other positions exactly where the zero track is frozen
(`Delta e_(k+1) = e_(k-1)` on `{(0,0)}`, `= [mu_(k-1) = 0]` on `{(0,1)}`, `= [nu_(k-1) = 0]` on `{(1,0)}`), and
`Delta mu_(k+1) = 1 + f^mu_k + 1_T sigma e_(k+1)`. At `k+1 = j+2` the toggling set is `{mu_(j+1) = 0}` because
`nu_j = 1` makes `f^nu_(j+1) = 0`, and the pins and the constancy regions are inconsistent around `Z/h` (section 8).
For a general `k` the toggling set depends on level `k-1`, so (S) must carry a description of the level-`(k-1)`
zeros on each track at the positions where level `k` has a zero track. Nothing in the position-2 argument bounds the
depth of that dependence, and the following computations show it cannot be bounded.

**Refuted candidates for `Pi` (all abstract R0, parity-free; scripts in this directory).**

(a) *Order bounds.* H (`ord(d_k) <= q - 2`, i.e. `S_k = e_k + tau' e_k` nonconstant) fails at height 4 for
`q = 4, 8` (`S = 1`); the weaker H' (`S_k != 0`, i.e. `ord(d_k) <= q - 1`) fails at height 6 for `q = 6`
(`G = ..11.1`, `e_(j+6) = 110011 110011`); C' holds in every such solution (`r0_H_variants.py`). Hence no
invariant of the form "the quarter-coset sum of `d_k` is non-trivial" is inductive in the abstract system; H is a
property of realisable lower words only (section 7 (C)). (H implies C' because failure at `k` makes `e_(k+1)`
constant and hence `S_(k+1) = 0`; H' is exactly `S_(k+1) != 0`, and `S_(k+1)(0)` is the parity of the freeze count
of level `k` on lap 1.)

(b) *Bounded upper windows.* The top-two-level window of each track with the two levels below free leaks at `D = 2`
(`upper_window.py 2`: 400 starts, 4 SCCs). The free bits disconnect the window from the base, so this is the
unconstrained domain of section 3 again; no `D` helps unless `D` reaches the base.

(c) *Two-lap letter languages.* With the two-lap letter at `t' in Z/q` being `(lower letter, rho', lap-1 tuple,
lap-2 tuple)`, tuple `= (mu_k, nu_k, f^mu_k, f^nu_k)`: the realised letter set (480 letters at `q = 8`, heights
`<= 9`) is closed under the level step with free start bits up to 6 letters, all at `T'0` positions
(`r0_profile_windows.py 8 9 1`). With the tuple extended by `(f^mu_(k-1), f^nu_(k-1))`, which makes the level-`k`
transition exact, the realised set (2708 letters, `q in {6, 8}`) is far from closed (1022 generated letters unseen)
and admits twisted closed failing walks from 3244 of 18912 start states (`r0_letter_induction.py 9 6 8`). So
membership of individual two-lap letters, even with the exact level-`k` transition, is not an inductive invariant
and not sufficient for C'; width-2 windows are too sparse at `q <= 8` to test (9220 of `478^2` seen).

(d) *Whole-pair language stabilisation.* The set of top-two-level pair words is new at every height
(`r0_pair_language.py`), so no finite union of heights is closed.

(f) *Linear certificates.* No GF(2)-linear functional of the column state (`mu`, `nu` on both laps, `rho'`, flag)
separates the failure-ok-reachable states from the twisted target, already at position 2 (`r0_separator.py 2, 3`:
the difference vectors span the whole space). The certificate of the automaton proofs is nonlinear.

(e) *Support of `Phi_k`.* The positions with exactly one frozen track have no fixed relation to the gap word: they
meet both laps in most solutions but not all, lie entirely on `T` in a third of them, and can have weight 1 at the
top level (`r0_phi_support.py 8 6`). No existential invariant "`Phi_k = 1` somewhere on a named set" holds.

(g) *The closures are total unsatisfiability.* Encoding the abstract R0 cell at fixed `q` as CNF with one selector
per constraint group (lower position, twisted closure, dynamics cell `(level, time)`, failure position) and extracting
a deletion-minimal unsatisfiable subset (`r0_sat_core.py q R`, CaDiCaL): at `q = 8`, position 4, EVERY group is in
the core (89 of 89 non-axiom groups); at position 3 for `q in {6, 8, 10}` and position 2 at `q = 8`, every lower
position, the closure and every dynamics cell at every level are in the core and only two or three failure
positions can be dropped. Dropping any single lower position's constraints, any one recurrence cell at any level,
or the twisted closure makes a failing configuration satisfiable. So the mechanism at each position is global in
both time and level: no sub-window of positions and no sub-range of levels carries it, and (S) cannot be proved
from a hypothesis that forgets any level between the base and `k`, unless the hypothesis is an exact summary of
the whole column (the regular-language form of (ii) below), or the system is first transformed so that the global
constraint becomes a telescoping identity (the parity form of the position-1 proof). The core is deletion-minimal for
that encoding (`mus()` in the script tries every surviving group for removal), so "every group necessary" is a verified
statement about the fixed-`(q, R)` CNF and nothing more: it says which constraints a proof in that encoding must touch,
not that every encoding needs them.

(h) *Not a conserved parity.* In the parity-free automaton the start `s = (U1, U2, L)` and its twisted target
`(U2, U1, L^2)` lie in the same WEAKLY connected component of the failure-ok step graph for 118 of 200 starts at
position 2, 2158 of 3200 at position 3 and 34248 of 51200 at position 4 (`r0_weak_components.py`). So no quantity
conserved along failure-ok steps (of any form, linear or not) separates them: the closure is a directed reachability
fact. Its certificate is a forward-closed predicate (the failure-ok-reachable set of each start is one), and such a
predicate can separate a start from its twisted target inside one weak component with reachable cycles; whether it is
a strictly decreasing ranking, and over which well-founded object, is read off the cells in (j) for `R <= 4` and is
not uniform in `R`.

(i) *The proposed `R -> R-1` descent fails at the evolution equation.* The descent proposed after (h), that a
failure-ok walk at position `R` passes a state whose top-two-level projection (levels `j+R-1, j+R` on both laps with
the lower state) is the projection of a dead end at `R-1` (a failure-ok state with no failure-ok successor), compares
the two systems through the level shift `j+2 -> j'+1`, and the forgotten level `j+1` is what the step reads. Exact
witness at `R = 3` (`r0_descent_test.py 3`): the state `(mu, nu)_(j+1..j+3) = (100, 000)` on both laps, `rho' = 0`, has
top-two projection `(00, 00)` on both laps, the projection of the `R = 2` dead end `(mu, nu)_(j+1, j+2) = (00, 00)` on
both laps, `rho' = 0`. The dead end dies under `.` because `Delta mu'_(j'+1) = mu'_(j') OR y' = 0 OR 0 = 0` keeps its mu
track frozen while the nu track thaws; the `R = 3` state advances level `j+2` by `Delta mu_(j+2) = mu_(j+1) OR mu_j = 1`
and has three failure-ok successors. Of the 4096 `R = 3` states whose top-two projection is an `R = 2` dead-end
projection, 704 are not dead ends (23616 of 86016 at `R = 4 -> 3`). As a map on states the level shift preserves
failure-ok and the twist but commutes with the step on only 360 of 4608 transitions at `R = 3` (5184 of 80000 at
`R = 4`); the violated equation is the one displayed. The only base-preserving map, truncation to levels
`j+1..j+R-1`, is not a simulation either: on the recurrent part at `R = 4` it sends 32 of 112 states to
non-failure-ok `R = 3` states and fails on 12 of 84 recurrent transitions (first: `T1` from
`(1010, 1110) | (1110, 0110)`, `rho' = 1`). *Anchoring-preserving repair:* keeping the base makes the lower history the
truncation of the same history, so the descent statement becomes "(failure at `R`) and (C' at `R-1` for the same
history) is contradictory", which is (S) with `Pi = C'`; by (g) its derivation needs every level between the base and
`R`, so no lower history carries the induction, only a predicate on the whole column. *Source-preserving repair:* the
lap sum `e_k = mu_k + nu_k` obeys the cascade only with the source `kappa_k = e_k mu_(k-1) + e_(k-1) mu_k` (first term
`kappa_j = y`, never zero), and the upper failure reads `(e_(j+R) OR e_(j+R-1)) = kappa_(j+R)` pointwise, which is not
a C' failure of the `e`-system; the `e`-projection lands in a different problem (GPT's section 8 reaches the same
point from the lower side). No map on histories, states or lap sums descends from `R` to `R-1`.

(j) *What the certificates at `R = 2, 3, 4` consist of: the recurrent part is tiny, twist-free up to `R = 3` and not
at `R = 4`.* A closed failing history is a failure-ok cycle `s -> J(s) -> s` (`J`-equivariance continues the walk), so
every state on it is recurrent (lies on a failure-ok cycle) and its lower word has a toggle. `r0_recurrent.py R`: the
recurrent states number 12 of 400 (`R = 2`), 24 of 6400 (`R = 3`), 112 of 102400 (`R = 4`); `J` fixes no SCC at any
of the three positions. At `R = 2` and `R = 3` every recurrent SCC is a 2-cycle of gap letters with the `T1`-reading
lap pinned at the checkerboard `(mu, nu) = (1010.., 0101..)` (the fixed point of the `T1` step: `d_(j+k) = d_j + k`,
empty freeze sets) and the `.`-reading lap on a 2-cycle of the `.` step; no SCC contains a toggle transition. So for
`R <= 3` the certificate is twist-free: it holds for the UNTWISTED two-lap system (two independent `n`-periodic laps
over the gap words `y = rho'` and `y = 1 + rho'` with shared `z`, any `n`, any lower word with a toggle), and the twisted
closure is used only to supply one toggle (`|T'|` odd). The well-founded object there is the condensation order of the
failure-ok graph: every toggle letter leaves its SCC, gap letters cycle, and progress is in time along the lower word
(transient depth 4 and 8). At `R = 4` this breaks: four SCCs (two `J`-pairs, sizes 8 and 26) contain 42 toggle
transitions, the checkerboard pins only 48 of 112 recurrent states, and the transient depth is 45 (a fact about the
finite cell, not a proof device). The shortest toggle cycle has length 8 and lower word `1..111..` (four `T'1`
toggles, `z = 1` exactly there); the toggle cycles of length `<= 12` have lower words `..1..111`, `..01.1.011`,
`..11.1.011` up to rotation. `r0_fake_cycle_check.py` verifies the length-8 cycle from the raw recurrence of section 2
alone: both laps (gap words `1..01011` and `011101..`) satisfy the recurrence and freeze equality at level `j+4` at
every time, `(L1)` and `T'0 -> T'1` hold, `e^A_(j+1) + e^B_(j+1)` alternates (the first two-lap correlation is
satisfied), and lap B is lap A at no shift. So from position 4 on, the untwisted two-lap correlation (complementary
`y`, shared `z`, alternating `e_(j+1)` sum) admits failure-ok cycles with toggles, and only the twisted boundary (lap 2
is lap 1 shifted by `q`: `U_1(q) = U_2(0)`, `U_2(q) = U_1(0)` with the `rho'` wrap flip) excludes them, because `J` maps
each such SCC to its partner. The mechanism of the certificates is therefore not uniform in `R`: positions `<= 3` are
theorems about untwisted pairs of laps, position 4 is not, and a predicate `Pi` for (S) must carry the half-shift
identification of the laps, not just the complementary gap words. With a lower run of positive length the upper step
map, the failure-ok predicate and `J` are unchanged, but both laps may read any letter pair (the lower one-track no
longer sits at `y = 1`), so the checkerboard pinning and the letter structure above are specific to `R' = 0`; what
survives with GPT's source `K_i` is the cycle formulation itself (a closed failing history is a failure-ok cycle
through `s` and `J(s)`), which uses only the paired tracks and the twist and never the lap sums.

**What survives for `Pi`.** (i) The two-lap correlation must be carried explicitly (it is what separates the R0
cells from the single-scale automaton, section 9, and what (b)-(c) lose). (ii) `Pi` must be global along `Z/q`
(a cyclic-word property, not a letter or window property) and must reach the base through every intermediate
level, since each level's freeze set is the next level's stutter set (`Z_(k-1) = {t : d_k(t+1) = d_k(t)}`) and the
only exact information transmitted upward is this chain. (iii) `Pi` cannot be monotone in any of the tested
potentials. (iv) `Pi` must carry the twisted boundary itself (lap 2 is lap 1 shifted by `q`), since the untwisted
two-lap system with the same gap-word correlations has failure-ok cycles with toggles from position 4 on (j). The natural remaining candidates are a statement about the chain of stutter sets
`Z_j subset Z_(j-1)-stutter structure` as a whole (each `Z_k = N_k & N_(k-1)` with `N_k` the zero set, `N_(k+1)` the
level set of `t + |Z_k & [0, t)|`), or the regular language of the full column walk re-encoded relative to the
`(s, sigma)` walk, neither of which has been written down.

**First gap (exact).** No predicate `Pi_k` satisfying (B), (S), (C) is known. Equivalently: the proof of C' at
run position `R` after a length-0 predecessor exists for each `R <= 4` (all `q`, parity-free) and `R = 5` (with
parities) as a separate SCC computation, and for `R <= 8` at `q <= 8`, but no argument transports it from `R` to
`R+1`; the proposed descent on states or histories does not exist (i), and the certificates change character between
positions 3 and 4 (j). Everything downstream (section 4) is conditional on closing this gap or on the
general-predecessor bridge.

## 4. What R0 closes, what separates it from C'/M, what remains after M

* R0 (if proved) gives C' at every position of every run whose preceding run has length 0: all runs at `P = 8`
  and `P = 32`, and at every period the runs entered from a length-0 pair. It says nothing about runs with a
  preceding run of length `R' >= 1` (the first such are at `P = 64`, where runs at 32 have length 1 or 9).
* General C' (hence M) needs the general predecessor: the gap word at scale `h` is the top pair of a run at `h` of
  arbitrary length, with `y + tau' y = e'_(j-1)`, `z + tau' z = e'_(j-2)` and the lower run's `T'0 -> T'1` carried
  through its columns (section 7). GPT's bridge (`../gpt/PERIOD4_BRIDGE_AND_AUDIT.md`, sections 4-5) proves: R0-L at
  positions 1, 2 parity-free (independently of section 2 here); C' at every position after an ACTUAL length-0
  predecessor conditional on R0-L (the actual recurrence supplies (1)-(3), (L1) and the closure); and that the R0-L
  hypotheses are NOT supplied when `R' > 0`: for the actual seed `delta_10` (diagonal periods
  `1,2,2,4,8,8,16,32,32,64,64`), upper `j = 9`, `R' = 1`, `y = d_8` is not `tau'`-complementary and `z = d_7` is
  not `q`-periodic. The lower half-shift words obey `Delta e'_(i+1) = (e'_i OR e'_(i-1)) + kappa_i`,
  `kappa_i = e'_i a'_(i-1) + e'_(i-1) a'_i`, with a nonzero first source term for every actual lower run start, so
  the `e'`-projection is never a genuine cascade from `(0, 1)`. The first unresolved step on that side is the
  source-bearing reachable lower recurrence with `R' > 0`, `R >= 3`. The bridge's assumptions match section 2 here
  exactly once (L1) is explicit; it requires no invariant of the lower run beyond C' at this point.
* After M: the `0001` route still needs (Aux_0001) for all exponents (section 1), and `0011`, `0111` need their own
  entry and dynamics obligations; M contributes to none of them directly.

## 5. Verification record for this document's new claims

* `r0_pair_language.py q RMAX [both]`: abstract R0 enumeration; `q in {2,4,6,8}`, `RMAX = 8`: zero C' failures;
  with `both` (`|T'1|` even admitted) the same. `q = 10`, `RMAX = 7`: 1682 admissible words, 2960-3500 closed
  solutions per height, zero failures, with and without the `|T'1|` parity (`logs/r0_pair_language_10_7*.log`).
* `r0_H_variants.py q RMAX`: H and H' failures as in 3(a).
* `r0_profile_windows.py q RMAX w`, `r0_letter_induction.py RMAX q...`: 3(c).
* `r0_weak_components.py R`, `R = 2, 3, 4`: 3(h).
* `r0_sat_core.py q R` (pysat/CaDiCaL): 3(g); `(8, 2)`, `(8, 3)`, `(8, 4)`, `(6, 3)`, `(10, 3)` run.
* `upper_window.py 2`: 3(b). `r0_cosets.py 6`, `r0_phi_support.py 8 6`, `r0_structure.py 6`: 3(e) and the data
  behind section 2.
* `r0_descent_test.py R`, `R = 3, 4`: 3(i). `r0_recurrent.py R [print]`, `R = 2, 3, 4`: 3(j).
  `r0_fake_cycle_check.py`: the length-8 untwisted failure-ok cycle at position 4 from the raw recurrence.

## 6. Actual-origin and direct-return workaround certificates

`../workarounds/RESULTS.md` and its independently replayed certificates define
the restricted response obligation on complete singleton prehistories, exclude
bounded onsets 0..64, give the exact input-driven 0011 change-return transducer,
and exhibit the first failure of an SCC-prefix/escape abstraction at height 5.
The refined escape keys remove that witness. None closes Aux, R0, or the
arbitrary-onset exclusion; origin compatibility and consistent lifting remain
explicit obligations. Existing sections and proof scopes are retained.
