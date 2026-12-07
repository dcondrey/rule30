# Closure matrix for minimal temporal period four in the lone-seed Rule 30 centre column

Dated 2026-10-09. Filled from catalog records (`data/research-metadata/rule30_research_db.jsonl`) and the sources they
cite; no new census. Representatives `0001`, `0011`, `0111` cover the three primitive period-four necklaces; period
two (which also has period four) is a separate P1 subcase and is not claimed here.

## The bridge every representative uses

Suppose the centre column `c` is eventually periodic with tail `w^inf` from an onset `T`. At time `T` the support of the
orbit lies in `[-T, T]`, so the right half-line `x_1, x_2, ...` is a finite seed `y`, and for `t >= T` it evolves as
the half-line driven by `x_0 = c` (the word `w`, in the rotation fixed by `T`). With `h(t) = (1 XOR c(t)) x_1(t)`,
`x_(-1)(t) = c(t+1) XOR c(t) XOR h(t)`. If `h` is eventually periodic then column `-1` is eventually periodic, say with
period `Q` from `t_0`; by left permutivity (`x_(i-1)(t) = x_i(t+1) XOR (x_i(t) OR x_(i+1)(t))`) every column `i <= -1`
is `Q`-periodic from `t_0`; but the left edge of the finite configuration advances one cell per step, so column `-m`
(large `m`) is 0 at time `m - w_L - Q` and 1 at time `m - w_L`, a contradiction (the argument of
`r30-rsm-eventually-periodic-traces-safe`, which needs only finite support). Rotations of `w` are time shifts of the
onset and need no separate treatment. So each representative is closed by:

  (Aux_w) for every finite right seed `y`, the masked response `h^w_y` is eventually periodic.

This is stronger than the singleton target (it quantifies over all finite seeds) and weaker than settling (eventual
zero) or entry into a named certificate family.

## Matrix

| | `0001` | `0011` | `0111` |
|---|---|---|---|
| Sufficient response theorem | After entry into `K` (`r30-w4-0011-0001-one-bit-reductions`): `x_1(4k) = 0`, `x_1(4k+2) = x_1(4k+3) = 1`, `x_1(4k+1) = e_k = x_2(4k)`, so `h` on the zero phases is `(0, e_k, 1)` and (Aux) is: `e_k` eventually periodic. `e_(k+1) = (1 - e_k) x_4(4k) (x_5(4k) OR x_6(4k))` on `L`. | The set `{x_1 OR x_2 = 1}` is closed; response `(0,0)` before entry, `(x_1(4k), 1)` after (same record). (Aux) is: `x_1(4k)` eventually periodic after entry, plus entry. Seeds 0 and 1 have different certified periodic responses (`r30-rr-0011-seed-memory-periodic-response`), so no common attractor exists and (Aux) must allow seed-dependent periodic regimes. | Capture families: `S20` (92,271 prefixes), `T27`, and the pumped `C_m` (relay `0100110`, window `13 + 7m`), closed and zero-safe for every `m` (`r30-si-0111-pumped-family-closed-all-m`). Inside them the response is fixed. (Aux) is: eventual periodicity of the masked `x_1`; entry into `S20 u U_m C_m` is a sufficient but stronger target. |
| Proved hypotheses | Entry into `K u {0001}` by block 120 and `e_k` eventually 0 for every seed of width <= 28 (same record); settling for every seed whose cascade periods stay <= 128, last event <= 391 (`RESULTS.md` sec. 8, all-width within the class); Lemma M at run positions 0, 1, 2 of every run at every period (position 2 by hand, `LEMMA_M_NOTES.md` section 8), and at positions up to 5, 4, 3 after a preceding run of length 0, 1, 2 or 3 (sections 2, 4, 6; the `(3,1)` positive control at `P = 64` passed, section 7); phase-zero safety after `L` entry (`D_0001(1) = {00000}`). | Every seed of width <= 28 enters the closed set with an eventually constant free bit, three response classes `(0,1)`, `(1,1)`, `(0,0)` (same record); cap families with per-seed certificates to width 26 (`r30-si-0011-0001-settling-proved-width-26`). | Every seed of width <= 27 settles (`r30-po-period-four-settling-census-exhaustive`); `C_m` closed for all `m`; the pumped seeds `a_(r+1) = 128 a_r + 50` enter `C_(r+1)` at time 12 and never enter `S20` for `r >= 2` (`r30-si-0111-pumped-seed-family`); the relay/fault identity `G(E(y)) = E(G(y))` for even `y`, `90 + 128 (G(y) XOR q(y))` for odd `y` (`r30-ed-relay-fault-identity`). |
| Remaining entry / reachability obligation | Universal entry into `K` for every finite seed (proved only to width 28 and inside the exponent classes). | Universal entry into `{x_1 OR x_2 = 1}` for every finite seed (width <= 28 only). | Universal entry into `S20 u U_m C_m`, open (`r30-si-0111-entry-target-open`); seed 301362 shows `S20 u T27` is not enough and `C_3` is needed. |
| Remaining dynamics obligation | Eventual periodicity of `e_k` for every seed (all strip exponents); the exponent route gives one finite class per `E` and `g(P)` grows at least linearly in the strip period, so it cannot close this by itself. The genuine finite seed `14 -> 236 -> 3614` retriggers `e_k` after `0111` entry, so no "no retrigger" lemma is available. | Eventual constancy or periodicity of `x_1(4k)` after entry for every seed; the regimes are seed-dependent. | Control of regenerated faults under the relay: the fault term `q(y)` is not smaller than `y` in general, `G(E(1)) = 2906 != E(G(1)) = 2098`, and three transient lemmas (relay lowers bad-event count; faults find a relay layer; wall states stop recurring) are refuted (`r30-ed-refuted-transient-lemmas`). |
| Period-exclusion implication | (Aux_0001) => no eventual tail in the rotation class of `0001`, at any onset. | (Aux_0011) => none in the class of `0011`. | (Aux_0111) => none in the class of `0111`. |

Status 2026-10-09: no representative is closed. The only all-width theorems are per exponent class (`0001`, cascade
periods <= 128) and per capture family (`0111`, `C_m` for all `m`); every universal-entry obligation is open at all
three words. Minimal period four is excluded at no onset for the actual orbit by the results above; the closure
matrix is the obligation list, not a result.

## Period two (added 2026-10-09)

Decided in `PERIOD2_DECISION.md` with artifacts in `period2/`: (Aux_11) and (Aux_00) hold (constant tails excluded;
`h == 0`, resp. `x_1` monotone), `10` is `01` shifted by one onset, and (Aux_01) fails to every depth tested: the empty
seed has no eventual period `<= 100,000` at 4,000,000 steps, about 96 % of seeds of width up to 16 are never captured,
and the bridge is silent at 118 of the first 120 onsets of the actual orbit. Period two cannot be closed through the
bridge; the alternating tail stays open. Addendum 2 of the same document measures the all-width overhang bound
that would have excluded the tail from every finite configuration: the exact sustain overhang `K(W)` of the
alternating column is 16 at `W = 19`, 8 to 15 at `W = 30 .. 120` and at least 17 at `W = 130` (SAT, exact to 120, solver budget at 130, cross-checked by
enumeration to `W = 30`), and
certified lower bounds reach 25 at `W = 615` and 22 at `W = 564,972` from the empty seed alone, so no uniform bound
below 25 exists and every scale examined raised it; the arbitrary-start window graph is nonempty at every `W` by
left completion. Narrower targets (actual onsets only, the left half-line alone, a transfer lemma between onsets)
were each tested and killed. The hypothesis is equivalent to two conditions on the independently driven half-lines
(left pin `x_(-1)(2s) != x_(-2)(2s)`, coupling `x_1(2s) = x_(-2)(2s)`); the right half-line is a tower of running
parities with periods doubling about every 2.5 diagonals (a mixer), the left half-line a tower of absorbing automata
whose diagonals have periods at most 8 to `j = 90` but whose frontier carries about `0.29 t` unresolved transient
bits at time `t`, growing without bound. No bound on the shared prefix length of the two families is derived. Addendum 3 locates the complexity: the
right half-line's response under the alternating drive has entropy about 0.085 bits per even step and a universal
density 0.2142, while its left completion, Rule 30 run sideways, sits at the fair-coin ceiling and depends on every
response bit; in the left-permutive family a bounded period-two overhang (rules 90, 150, 180, 210, 240) coincides
with a response-independent forced 1 at bounded spacing in the completion, which Rule 30 has at its first two
positions only. Addendum 4 (2026-10-11) measures the entropy-mismatch shape: the response language is exact to
length 48 (32,656 prefixes at phase 0, by SAT extension agreeing with exhaustive enumeration to length 20), grows
like `n^4.4` with certified entropy at most 0.1309 and no finite-state description (forbidden words and follower
sets both grow); over it every finite-row check removes one bit, so the overhang is the base-two logarithm of the
number of realisable prefixes of length `(W+K)/2` less about three, now exact at every width from 12 to 81 (phase
0) and 84 (phase 1), agreeing with the SAT sweep and the enumeration wherever they exist (records 16 at `W = 19`,
14 at `W = 20` and 66, at least 14 at `W = 82`); determined continuations leave the language within at most 8
bits for prefixes to length 34, a maximum that is the overhang itself; Rule 120 drifts (records to 10 by
`W = 58` and 87, forced ones at positions 1 and 3 only). The shape fails at (II): the exclusion is the extinction
of the surviving-prefix set at every width, which happens at every width computed and at no bounded `j`.
