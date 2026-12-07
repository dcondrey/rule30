# Lemma M (period monotonicity along the right-edge cascade): reduction, the first equal level, and the open general level

Dated 2026-10-09. Context: `experiments/rule30/strip-driven-cone/RESULTS.md`, section 8, Lemma M. The cascade is
`d_(-1) = 0`, `d_0 = 1`, `d_k(t+1) = d_k(t) XOR (d_(k-1)(t) OR d_(k-2)(t))`, with `d_k(0) = x_(w-k)(0)` a free seed bit.
Every choice of the free bits is realised by a seed, so the reachable pairs `(d_(k-1), d_k)` are exactly the
cascades with arbitrary initial bits. All periods are powers of two; `p_k` is the minimal period of `d_k`.
Scripts in this directory: `cascade_pairs.py` (exact reachable-pair BFS with periods capped at `2^E`),
`analyze_equal.py`, `freeze_stats.py`, `run_structure.py`, `track_trace.py`, `order_probe.py`, `check_first_level.py`,
`gap_automaton.py` and its probes (section 4), `two_scale_general.py` / `two_scale.c` and their checks (section 6).

## 1. What Lemma M needs, exactly

Write `P = p_k = 2h` and `tau` for the shift by `h`. Put `Z_k = {t : d_k(t) = d_(k-1)(t) = 0}` (the freeze set:
`d_(k+1)` stutters exactly on `Z_k`) and `U_k = Z_k \ (Z_k + h)` (freeze points whose half-shift is not a freeze
point). Then, for `P >= 4`:

* `p_(k+1) = 2P` iff `|Z_k|` is odd (doubling);
* `p_(k+1) = P` with `d_(k+1)` neither `tau`-invariant nor `tau`-anti-invariant iff `|U_k|` is even and nonzero;
* `U_k = empty` iff `d_(k+1) XOR tau d_(k+1)` is constant: constant 0 is a period drop (`p_(k+1) <= h`, what M forbids),
  constant 1 is a complementary-halves `d_(k+1)` at period `P`.

Proof: `Delta(d_(k+1) XOR tau d_(k+1)) = 1_(Z_k) XOR 1_(Z_k + h)`, so the half-shift difference toggles exactly on
`U_k` (mod `h`), and `|Z_k| = |Z_k & (Z_k+h)| + |U_k|` with the first term even.

So Lemma M follows from

**Conjecture C'.** Along every reachable cascade, at every level `k` with `p_k = P >= 4`: `U_k != empty`.

C' is slightly stronger than M (it also excludes a complementary-halves `d_(k+1)` inside a run). It holds on all
171,779 reachable pairs with periods at most 64 (`cascade_pairs.py 6`: zero period drops, zero complementary-halves
pairs in the equal case, zero C' failures). The reachable period-pair ladder to 64 is rigid:
`(1,1) (1,2) (2,2) (2,4) (4,8) (8,8) (8,16) (16,32) (32,32) (32,64) (64,64)`; `(2,4)` and `(8,16)` always double at
once (so `(4,4)` and `(16,16)` never occur), and the within-period graph is acyclic with longest runs 1, 9, 91 at
periods 8, 32, 64 (`run_structure.py`). No simple potential (`|Z|`, `|U|`, weights, agreement counts, number of
anti-aligned positions, `(1+x)`-adic order) is monotone along a run (`monotone_probe.py`, `order_probe.py`).

## 2. Theorem (C' at the first equal level of every run)

Let `d_(k-1)` be the first diagonal of period `P = 2h >= 4` in a cascade (so `tau d_(k-1) = NOT d_(k-1)`, and
`d_(k-2)`, `d_(k-3)` have periods dividing `h`), and let `p_k = P`. Then `Z_k != empty`, hence `U_k = Z_k != empty`
and `p_(k+1) in {P, 2P}`.

Proof. Write `y = d_(k-1)`, `x = d_k`, `z = d_(k-2)`, `v = d_(k-3)`. Since `tau y = NOT y`, a freeze point `t` of
`(y, x)` has `y(t+h) = 1`, so `Z_k` meets `Z_k + h` nowhere and `U_k = Z_k`; suppose `Z_k = empty`, i.e. `x = 1` on
every zero of `y`.

(a) Let `[a, b]` be a maximal zero-block of `y`. On it `Delta x = z`, and `x = 1` there forces `z = 0` on
`[a, b-1]` and `z(b) = 1 XOR x(b+1)`. At `a-1`, `y = 1` gives `Delta x = 1`, so `x(a-1) = 0`.

(b) Let `[c, d]` be a maximal one-block of `y`, of length `l`. `x` alternates on `[c, d+1]`, and `x(d+1) = 1`
(`d+1` lies in a zero-block), so `x(c) = (l-1) mod 2`; with `x(c) = 1 XOR z(c-1)` from (a), `z(c-1) = l mod 2`:
at the last point of every zero-block, `z` is the parity of the length of the following one-block.

(c) `tau` maps zero-blocks of `y` onto one-blocks and `tau z = z`, so for EVERY block `B_i = [a_i, b_i]` of `y`:
`z = 0` on `[a_i, b_i - 1]` and `z(b_i) = |B_(i+1)| mod 2`.

(d) `Delta y = z OR v`, and `y` is constant on each block: `v = 0` on `[a_i, b_i - 1]` and `z(b_i) OR v(b_i) = 1`.

(e) `v <= Delta z` (because `Delta z = v OR d_(k-4)`). If some `|B_(i+1)|` were even, then `z(b_i) = 0`,
`v(b_i) = 1`, so `z(b_i + 1) != z(b_i)`, i.e. `z(a_(i+1)) = 1`; but `z` vanishes on `[a_(i+1), b_(i+1) - 1]`, so
`a_(i+1) = b_(i+1)` and `|B_(i+1)| = 1`, odd. Hence every block of `y` has odd length and `z(b_i) = 1` for all `i`.

(f) `x` has period `P`, so its stutter set `Z_(k-1) = {y = z = 0}` has even size. `y` has exactly `h` zeros per
period (complementary halves), of which exactly the `r` zero-block ends carry `z = 1`: `|Z_(k-1)| = h - r`.

(g) `r` is odd: the `2r` blocks alternate in type around the circle, `tau` permutes them by a cyclic shift of `s`
places with `2s = 0 mod 2r`, and `tau` flips type, so `s = r` is odd.

(f) and (g) contradict (`h` is even). QED.

Corollary. If `p_(j-1) = h`, `p_j = P` and `p_(j+1) = P`, then `p_(j+2) in {P, 2P}`: Lemma M (and C') at run
positions 0 and 1 of every run, at every period. Independent check: `check_first_level.py` enumerates, in the
unconstrained domain (no reachability, only the relations used above), every `y` with `tau y = NOT y`, every
`tau`-invariant `z <= Delta y` admitting a `v` with `Delta y = z OR v`, `v <= Delta z`, and every `P`-periodic `x`
with `Delta x = y OR z`: zero cases with `x OR y = 1` at `P = 8` (16 periodic `x`) and `P = 16` (576).

## 3. The general level (open), in the coordinates where the proof lives

Track coordinates. In a run starting at level `j` (`tau d_j = NOT d_j`), put `rho(t) = d_j(t)` for `t in Z/h` and
`mu_i(t) = d_i(t + rho(t) h)`, `nu_i(t) = d_i(t + (1 - rho(t)) h)`: the track on which `d_j` is 0 and the track on
which it is 1. Then `mu_j = 0`, `nu_j = 1`, `mu_(j-1) = nu_(j-1) = d_(j-1)`, and the recurrence runs on each track
separately except at the toggle set `T = {t : d_j(t+1) != d_j(t)}` of `d_j`, where the two tracks are swapped;
`|T|` is odd (it is `h - |Z_(j-1) & [0,h)|`, and the doubling at `j` made the subtracted count odd). This removes the
half-period twist: all tracks are honest `h`-periodic words. C' at level `i+1` reads: the two tracks never have the
same freeze set `{mu_i = mu_(i-1) = 0}` = `{nu_i = nu_(i-1) = 0}`. The first-level proof in these coordinates:
`mu_(j+1) == 1` forces `d_(j-1) = 0` off `T` and `d_(j-1)(t) = (gap after t) mod 2` on `T`, `d_(j-2) <= Delta d_(j-1)`
then forces `d_(j-1) = 1` on all of `T`, so `|{d_(j-1) = 0}| = h - |T|` is odd and `d_(j+1)` would have doubled.

Sierpinski coordinates. In `GF(2)[x]/(1+x)^P`, `Delta` is multiplication by `(1+x)` up to the unit `x`, `tau = 1 +
(1+x)^h`, the all-ones word is `(1+x)^(P-1)`, and in the basis `(1+x)^m` the pointwise product is bitwise AND of
exponents. `d` has period exactly `P` iff `ord(d) < h`, complementary halves iff `ord(d) = h-1`, and `d XOR tau d` is
nonconstant iff `ord(d) <= h-2`; `ord(d_(k+1)) = ord(d_k OR d_(k-1)) - 1`, and a doubling is exactly `d_k OR d_(k-1)`
being a unit. C' says `ord` never climbs back to `h-1` inside a run. Observed in-run orders are small (at most 6 at
`P = 32`, at most 10 at `P = 64`), but not monotone.

What a general-level proof must survive: from run position 2 on, aligned freeze points (`Z_k` meeting `Z_k + h`)
occur in most reachable pairs (`runpos_stats.py`), so the argument cannot reduce to `Z_k = empty`; and in the
unconstrained domain (pairs satisfying only the local relations `y <= Delta x`, `z <= Delta y`, ...) C'-violating
pairs with arbitrarily deep locally consistent backward chains exist at `P = 8` and `P = 16` (`backward_depth.py`),
so no bounded-depth local invariant on consecutive diagonals can prove it: the obstruction is global (the parity of
`|T|` inherited from the doubling), exactly as in the first-level proof.

## 4. Run position 2 at every period (computer proof), and the exact obstruction from position 3 on

Inside a gap (a maximal interval of `Z/h` off `T`), `d_(j-1) = d_(j-2) = 0`, so both tracks are interval cascades
from the zero background with `mu_j = 0`, `nu_j = 1`, and the background enters only through `beta(t) = d_(j-1)(t)`
at the swap points, at level `j+1`. Hence a run at period `P`, up to run position `R`, is a closed walk of length
`h` on the state space of the two columns `(mu_(j+1..j+R), nu_(j+1..j+R))`, each step being a non-swap position or
a swap position with its bit `beta`. Constraints, each verified on every reachable run at `P = 32` and `P = 64`
(`gap_debug2.py`): `|T|` odd; `|{beta = 1}|` even (no doubling at `j+1`); a swap with `beta = 0` is followed by a
swap with `beta = 1` (`d_(j-2) <= Delta d_(j-1)`); `|Z_(j+i)|` even for `i = 1..R-1` (no doubling at `j+2..j+R`).
`gap_soundness.py` checks that every reachable run at `P = 32, 64` is an accepted walk with the target parities
(0 mismatches at `R = 2, 3`), so the automaton over-approximates the reachable runs.

**Theorem (run position 2, every period).** `gap_automaton.py 2` finds no closed walk, of any even length `h`, all
of whose positions satisfy the C'-failure condition (both tracks frozen or neither at levels `(j+1, j+2)`), with
the parities above. So C' holds at run position 2 of every run at every period: if `p_(j-1) = h` and
`p_j = p_(j+1) = p_(j+2) = P >= 4` then `p_(j+3) in {P, 2P}` and `d_(j+3)` is not of complementary-halves type.
(`gap_automaton.py 1` reproves section 2 the same way.)

**Position 3 and beyond are not decided by these constraints.** `gap_automaton.py R` returns failing closed walks for
`R = 3, 4, 5`; the shortest at `R = 3` has `h = 10`, and `gap_exact_h.py` finds failing walks of length exactly
`h = 16, 32, 64, 128` at `R = 3` (and from `h = 8` at `R = 4, 5`), where the reachable cascade has none. Their gap
words contain seven consecutive non-swap positions (`gap_witness_h.py 3 16`), while the admissible gap words are
rigid: exactly two up to rotation at `h = 8` and at `h = 16`, 33 at `h = 32` (`gap_words.py`), with `T` covering
all but a small odd number of positions and `T0` always followed by `T1`. The missing regularity is inherited from
the light cone: a stretch of `l` consecutive positions with `d_(j-1) = d_(j-2) = 0` forces `d_(j-1-2m) = d_(j-2-2m) = 0`
on a stretch of length `l - m`, and `d_0 = 1`, so `l <= ceil((j-1)/2)`; the rigid ladder puts the doubling to 32 at
level `j = 7`, giving stretches of at most 3 at `h = 16`, as observed. That bound grows with the run lengths below
(91 already at period 64), so it is not uniform in `h`, and the admissible gap words at scale `h` are themselves
built from the gap words of the run at scale `h/2`. A proof of C' at all run positions is therefore an induction on
the exponent through this self-similar gap structure (a property of admissible gap words preserved by the map
"run at period `h`" -> "gap word at scale `h`" and implying C' for all positions and initial bits at period `2h`),
not a bounded-depth invariant on consecutive diagonals.

## 5. What Lemma M would and would not supply

With M, the exponent-`E` theorems of sections 7 and 8 read "every seed whose strip has period at most `2^E`";
without it they read "every seed whose cascade periods all stay at most `2^E`", a class defined through the
cascade rather than the strip. Either way the statement is one finite exponent class at a time: the all-seed
settling (or eventual periodicity of `e_k`) at `0001` is an all-exponent statement, and `g(P)` grows at least
linearly in the strip period (section 5 of RESULTS.md), so no finite census and no form of M closes it. M is a
checkpoint on this route, not a link in a closing chain.

Addendum. The stretch bound alone is not the missing regularity either: `gap_automaton_stretch.py R D` (at most `D`
consecutive non-swap positions, cyclically) still returns failing closed walks for `R = 3, 4, 5` with every `D` from
1 to 6, at some even length. So from run position 3 on, no combination of the local relations, the parities and a
stretch bound decides C'; the admissible gap words carry the self-similar structure of the lower run and a proof has
to use it.

## 6. Two scales: the gap word as the final freeze structure of the preceding run (computer proofs for positions 3 to 5)

The admissible gap word at scale `h` is the letter word of the final pair `(d_(j-2), d_(j-1))` of the run at period
`h`, and that run has its own track coordinates. Let the preceding run start at level `j'` (`tau' d_(j') = NOT d_(j')`
at period `h`, `tau'` the shift by `q = h/2`), have length `R'` (levels `j'+1, ..., j'+R' = j-1`), and put
`rho'(t') = d_(j')(t')` for `t' in Z/q`, `a'_i(t') = d_i(t' + rho'(t') q)` (the track on which `d_(j')` is 0),
`b'_i` the other track. Then for `t = t' + eps q` in `Z/h`, the position `t` lies on track `a'` iff `eps = rho'(t')`,
and the gap letter at `t` is `T1`, `T0` or `.` according to `(d_(j-2), d_(j-1))` on that track: the top two levels
of the lower column at `t'` (for `R' = 0`, `d_(j-1) = d_(j')` itself, 0 on `a'` and 1 on `b'`, and `d_(j-2)` is the
`T'1` indicator of the lowest gap word). The lower tracks are driven by the lowest gap word `G_(h/2)` (letters `.`,
`T'0`, `T'1` of `(d_(j'-2), d_(j'-1))`), which is left free subject to the lower constraints: `|T'|` odd (doubling at
`j'`), `T'0` followed by `T'1`, `|T'1|` even when `R' >= 1` (no doubling at `j'+1`) and odd when `R' = 0`, lower freeze
parities even at levels `j'+1, ..., j'+R'-1` and odd at `j-1` (doubling at `j`). The upper constraints are the freeze
parities even at `j+1, ..., j+R-1` and `|T1|` even; `|T|` odd is then automatic.

A run at `2h` is two laps over `Z/q` with the same lower walk, lap 2 reading the other lower track. The product
automaton (`two_scale_general.py`, C port `two_scale.c`) has state `(U1, U2, a'-column, b'-column, rho', flag')`
with `U1, U2` the upper column pairs on the two laps, lifted by the parity vector; a C'-failing run at upper position
`R` is a walk of lower length `q` from `(U1, U2, L, 0)` to `(U2, U1, L~, target)` through pointwise-failing upper
states, where `L~` is `L` with `rho'` flipped: `rho' = d_(j')` on `[0, q)` and `d_(j')` has complementary halves at
period `h`, so one lap flips `rho'` once more than the `|T'|` toggles do (without this flip the lifted graph has no twisted closed walk at all and every cell
reports a vacuous success; the strict soundness check below detects it). Repeating the lower word from `(U2, U1, L~)` returns to `(U1, U2, L)`,
so the walk exists iff the two lifted nodes share a strongly connected component; `two_scale.c` computes the SCCs of
the whole lifted graph (210 M nodes at `R = 5`, `R' = 0`).

Soundness (`two_scale_soundness.py R R' P`): every reachable run at `P = 32` (all have a length-0 predecessor; 128 to
256 runs at `R = 1..4`) and every reachable run at `P = 64` with a length-1 predecessor (256 to 512 runs at `R = 1..3`;
runs at 32 have length 1 or 9, so `R' = 2, 3` have no instance at 64) is a walk of the product automaton at EVERY
lower position: lower letter allowed by the flag, lower columns and `rho'` stepping as the automaton steps them,
derived upper letters equal to the actual letters on both laps, upper columns stepping by the raw advance, parity
equal to `target`, closure. Zero mismatches. Positive control (`positive_control.py`): with every upper column pair
admitted, each actual run, in every rotation, starts at a node sharing its SCC with its twisted target (P = 32,
`R <= 3`; P = 64, `R' = 1`, `R <= 3`), and the C port reproduces the Python SCC counts on every cell.

Results, `R'` = length of the preceding run, `R` = upper run position (every period at once):

| `R'` \ `R` | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 0 | holds | holds | holds | holds | holds |
| 1 | holds | holds | leaks, lengths `q = 8 mod 16` only | leaks, lengths `q = 4 mod 8` only | not computed |
| 2 | holds | holds | holds | not computed (419 M nodes) | |
| 3 | holds | holds | holds | | |

"Holds" is an SCC search with no failing walk of any lower length. The two leaking cells were analysed by exact-length
BFS from the complete list of leaking start states (`two_scale_lengths.py`: every failing lower length to 1100 is
`8 mod 16` at `(3, 1)` and `4 mod 8` at `(4, 1)`) and then settled rigorously by a BFS over (state, length mod `2^m`)
(`two_scale_lengths_mod.py`): no failing walk has lower length divisible by 16 at `(3, 1)` nor by 8 at `(4, 1)`. The
only powers of two in the leaking classes are `q = 8` (`P = 32`, a run at 16 of length 1, which never occurs: every run
at period 16 has length 0, `cascade_pairs.py 6`) and `q = 4` (`P = 16`, same). Hence:

**Theorem (two-scale).** C' holds at every period at run positions 1 to 5 of every run whose preceding run has
length 0 (every run at `P = 8` and `P = 32`, and the 1088 entry pairs at `P = 64` with no in-run successor feed such
runs at 128), at positions 1 to 4 of every run whose preceding run has length 1, and at positions 1 to 3 of every run
whose preceding run has length 2 or 3. Position 0 is section 2 and positions 1, 2 of every run are sections 2 and 4.

The single-scale automaton of section 4 leaks at position 3 at every power-of-two length. With one lower scale the
leaks move to a single residue class modulo 8 or 16 that avoids the powers of two beyond an unrealisable case, and
with the lower run's columns present (`R' = 0, 2, 3`) they vanish up to the computed positions. So the regularity the
induction needs is carried by two things the automaton can hold: the lower run's columns, and the position modulo a
fixed power of two (finite-state because `h` is a power of two; this is the low-coefficient part of the
`(1+x)`-adic structure, `moebius_probe.py`: `ord(1_(Z_k))` stays at most 11 at `P = 64`, with no fixed pattern of low
coefficients by run position). What the method cannot supply is a statement uniform in `R` and `R'`: the product has
`4^(R+R')` column states times the parity space, the preceding run's length is unbounded (91 at `P = 64`), and each
cell is one SCC computation. The exponent induction therefore reduces to a single open question: an invariant of the
lower run that is uniform in its length and that the upper automaton can carry in place of the lower columns. The
leak analysis says where to look (position modulo powers of two, i.e. the Moebius coefficients of the lower freeze
sets at low indices), and says stretch bounds and the parities of section 4 are not it.

The obvious candidate for that invariant fails. `two_scale_window.c` replaces the lower run's columns by a window of
its top `D` levels on each track, with the two levels below the window free at every step (per track: the level
below, and its OR with the next one), a free odd swap set, and the position counter modulo `2^m`; it
over-approximates every run whose preceding run has length at least `D-1`, uniformly in that length. It leaks at
position 3 for `D = 2` with every modulus `2, 4, 8, 16` (512 start states, 52 M nodes at `m = 4`) and for `D = 3`
with modulus 8 (1152 starts, 210 M nodes). With free bits below the window the top two lower levels obey only the
local relation `d_(j-2) <= Delta d_(j-1)`, which is the single-scale automaton again plus the interleave and the
counter; what closes the exact cells is the anchoring of the lower columns at the run's bottom (`a'_(j') = 0`,
`b'_(j') = 1`, background 0 off `T'`), the same global information whose absence lets the unconstrained backward
chains of section 3 run to any depth. So the inductive hypothesis has to describe the lower run's final pair as a
whole, as the image of its own lowest gap word, not through any bounded window of its top levels.

```sh
cc -O2 -o two_scale_window two_scale_window.c && ./two_scale_window 3 2 4 && ./two_scale_window 3 3 3
```

Reproduction of section 6 (all in this directory; the lifted-graph sizes are printed):

```sh
cc -O2 -o two_scale two_scale.c
./two_scale 5 0; ./two_scale 3 2; ./two_scale 3 3; ./two_scale 3 1; ./two_scale 4 1     # writes hits_R_Rp.txt
uv run --no-project python two_scale_lengths.py 3 1 1100; uv run --no-project python two_scale_lengths.py 4 1 1100
uv run --no-project python two_scale_lengths_mod.py 3 1 4; uv run --no-project python two_scale_lengths_mod.py 4 1 3
uv run --no-project python two_scale_soundness.py 4 0 32; uv run --no-project python two_scale_soundness.py 3 1 64
uv run --no-project python positive_control.py 2 1 64; ./two_scale 2 1 all
```

## 7. The bottom-to-top compatibility relation: localisation, four refuted closed forms, and the open obligation

Dated 2026-10-09 (later session). Notation as in section 6; `y = d_(j-1)`, `z = d_(j-2)` (the upper gap word is the
letter word of `(z, y)` on `Z/h`), `q = h/2`, `A_P = GF(2)[x]/(1+x)^P`, `ord` the `(1+x)`-adic order, `tau'` the shift by
`q`. Scripts: `window_ih.py`, `two_scale_ih.py`, `two_scale_witness_full.py`, `run_structure_probe.py`,
`run_structure_probe_lib.py`, `ord_check.py`, `two_scale_H.c` / `two_scale_H.py`, `parity_laws.py`, `random_runs.py`,
`gap_laws.c`, `two_scale_ablate.py`; logs in `logs/`.

**Controls.** The `(3, 1)` positive control at `P = 64` (`positive_control.py 3 1 64`, left unfinished by the previous
session) completed: 256 actual runs, 4096 start states over all rotations, every one shares its SCC with its twisted
target. The depth-three window output of the previous session was not preserved on disk and was not rerun.

**Exact coordinates for the proof (verified against the cell equations on every run at `P = 32, 64`).** With
`e_k = d_k + tau d_k` (an `h`-periodic word; `e_j = 1`, `e_(j-1) = 0`) and `mu_k = d_k + d_j AND e_k`, `nu_k = mu_k + e_k`:

* `Delta e_(k+1) = phi_k = e_k AND NOT mu_(k-1) + e_(k-1) AND NOT nu_k` (`= frozen_mu + frozen_nu` at level `k`);
  C' at level `k` is `phi_k != 0`, i.e. `e_(k+1)` nonconstant.
* `mu_k(t+1) = mu_k(t) + (mu_(k-1) OR mu_(k-2))(t) + 1_T(t) e_k(t+1)`, the same for `nu`: each track is a cascade on
  `Z/h` with an impulse `e_k(t+1)` at every swap point.
* At the first in-run level: `Delta e_(j+1) = 1 + y` and `Delta mu_(j+1) = 1_T (1 + e_(j+1))`.

Five-line reproof of section 2 (C' at position 1): `mu_(j+1) = 1` forces `e_(j+1) = 1` on `T`; off `T` the word `e_(j+1)`
increments every step, so at a `T`-point `t` followed by a gap of length `g` one has `y(t) = 1` if `g = 0` and
`y(t) = g mod 2` if `g >= 1`; a `T0` at `t` forces `t+1 in T` (`g = 0`), hence `y(t) = 1`, a contradiction; so `T = T1`
and `|T1| = |T|` is odd, against `|T1|` even. Everything used is the gap word's `T0 -> T1`, `|T|` odd and `|T1|` even.

**Orders.** `ord_(A_P)(d_(k+1)) = ord(1_(Z_k)) - 1` (the freeze set's Moebius order), and
`ord_(A_P)(d_(j+1)) = ord_(A_h)(d_(j-1)) - 1` (from `Delta e_(j+1) = 1 + y`; checked numerically, `ord_check.py`). So
`ord(d_(j+1)) = q - 2` exactly after a length-0 predecessor and `<= q - 3` otherwise (lower C').

*Hypothesis H.* Every in-run level `k >= j+1` has `ord_(A_P)(d_k) <= P/4 - 2`, i.e. the sum of `d_k` over each
quarter-period coset `{t', t'+q, t'+2q, t'+3q}` is a nonconstant function of `t'`. H implies C' at every level of the
run. It holds on all 86,992 runs with `P <= 64` (exhaustive, `run_structure_probe.py 6`; tight at `P = 32`, where the
first in-run order is `6 = q - 2`) and on 3,000 random cascades per period up to `P = 512` (`random_runs.py 3000 512 7`:
zero violations, zero period drops). In-run orders are small: `(15, 6, 2, 0, 0, ...)` at 32, at most 10 at 64.

**Four closed forms of the compatibility relation, each refuted by an exact witness.**

(A) *Local relations to any finite depth.* The shortest depth-two window witness (`window_ih.py 3 2 1 0`) has lower
length 6 with a single swap; its first step takes `(w1, o) = (0, 1)` at level `j-3` and then `w1 = 0`, violating the
relation `d_(j-3) <= Delta d_(j-2)` one level below the window. Each depth loses the same relation one level lower, and
section 3's backward chains show no finite depth closes; the lost constraint is not local at any depth.

(B) *The lower run's own C' (the induction hypothesis in flag form).* Requiring `e'_i = a'_i + b'_i` nonconstant over
the lap for every lower level (two monotone flags per level) kills nothing: all 16 `(3, 1)` starts, all 8 `(4, 1)`
starts (`two_scale_ih.py`) and all 512 depth-two window starts (`window_ih.py 3 2 1 2`) still admit failing walks.

(C) *H as an automaton target.* `two_scale_H.c` (joint condition: an even number of the four tracks frozen at level
`j+R` at every lower position) proves H at positions 1 and 2 after a length-0 predecessor but finds H-failure walks at
`(3, 0)` from 500 starts in every length class mod 32, shortest power of two `q = 4` (`P = 16`, where no run has
position 3). H is true on the data and unprovable by this automaton: it needs more lower structure than C' does.

(D) *Affine parity laws of the upper tracks.* On all runs at `P = 32, 64` the parity vector over the 48 patterns
`(mu_(j+1), mu_(j+2), nu_(j+1), nu_(j+2), letter)` takes 36 values; the law space modulo the known laws (`|T|` odd,
`|T1|` even, freeze parity at `j+1`) has 14 independent elements (`laws_32_64_2.json`), all surviving 5,733 checks on
random cascades to `P = 512`. Added to the single-scale automaton (`gap_laws.c 3 laws_32_64_2.txt 14`) they leave the
position-3 leak from start `(2, 5)` intact.

**Where the relation lives.** The exact `(3, 1)` witness of lower length 8 (`two_scale_witness_full.py 3 1 8`) has
lowest gap word `T0 T1 . . T1 . T1 T1` with `|T'1| = 4`; the two actual gap words at scale 8 both have `|T'1|` odd, which
is why every run at period 16 has length 0. So the constraint lost by the exact cells is the realisability of the free
lowest gap word one scale down, and by (A)-(D) it is not a local, parity or order property of the upper gap word.
Ablation at `(3, 0)` (`two_scale_ablate.py`): dropping the lower `T'0 -> T'1` relation reopens the cell (48 starts), while
dropping `|T'1|` odd leaves it closed. The relation the closure uses is therefore the quarter-period (two-lap)
correlation of the gap word together with the local relation one level below it: `y + tau' y = e'_(j-1)` and
`z + tau' z = e'_(j-2)`, where `(e'_i)` is the lower run's half-shift sequence, a perturbed right-edge cascade on `Z/q`
from `(e'_(j'-1), e'_(j')) = (0, 1)` with `Delta e'_(i+1) = (e'_i OR e'_(i-1)) + (e'_i a'_(i-1) + e'_(i-1) a'_i)`, and
`toggles(y) = T' = supp(z) u supp(d_(j-3))` with `T' \ supp(z) + 1 <= supp(z)` when `R' = 0`. After a length-0
predecessor these are rigid (`y` complementary halves, `z` `q`-periodic, `e_(j+1) + tau' e_(j+1)` alternating,
`ord(d_(j+1)) = q - 2`), and the cells close to position 5.

**Open obligation (unchanged in substance, sharpened in form).** Prove, uniformly in `R` and `R'`, that no run driven by
a gap word whose two-lap correlation is produced by such a perturbed cascade reaches a `C'` failure; the descent of the
brief (a reachable failing object at a smaller exponent from a least-exponent failing run) has no candidate map: the
`e`-words of a failing run form a perturbed, not a genuine, cascade at period `h`, and no track projection of the
four-track system over `Z/q` is closed under the dynamics. The first uniform-in-`R` target is the length-0 predecessor
case, where the whole system is explicit: four tracks over `Z/q` labelled by `(d_(j'), d_j)`, the `d_(j') = 1` pair
swapping with background 1 at every step, the `d_(j') = 0` pair swapping with background 0 exactly on `T'1`, the two
pairs exchanged on `T'`, with `|T'|` odd, `|T'1|` odd and `T'0 -> T'1`.

## 8. Theorem: C' at run position 2 of every run at every period, by hand

Dated 2026-10-09. This replaces the computer proof of section 4 (`gap_automaton.py 2`) by an argument that shows which
constraints each case consumes; each case is checked mechanically in `position2_cases.py` and `position2_check.py`.

Setting, on `Z/h`: the gap word (`T1` where `y = 1`, `T0` where `y = 0, z = 1`, `.` where `y = z = 0`; `T = T1 u T0`)
with `|T|` odd, `|T1|` even and `T0 -> T1`; the level-`(j+1)` words `e = e_(j+1)`, `mu = mu_(j+1)`, `nu = mu + e`, and the
level-`(j+2)` words `e2 = e_(j+2)`, `mu2 = mu_(j+2)`, `nu2 = mu2 + e2`. From section 7:

    e(t+1)   = e(t) + [t not in T1]              mu(t+1)  = mu(t) + [t in T][e(t) = 0]
    e2(t+1)  = e2(t) + 1 + mu(t)                 mu2(t+1) = mu2(t) + mu(t) + [t in T] e2(t+1)
    nu2(t+1) = nu2(t) + 1 + [t in T] e2(t+1)

C' fails at level `j+2` iff `frozen_mu = frozen_nu` at every `t`, i.e. (by the four cases of `(mu, e)`):

    (mu, e) = (0, 0): e2 = 0;   (0, 1): mu2 = 1;   (1, 1): nu2 = 1;   (1, 0): no constraint.

Suppose it fails.

*Case `mu = 1` everywhere.* Excluded by section 2 (this is the position-1 failure).

*Case `mu = 0` everywhere.* Then no `T`-point has `e = 0`. A `T0`-point `t` has `e(t) = 1`, `t+1 in T1` and
`e(t+1) = 0`, impossible; so `T = T1`. `e` is 1 on `T` and toggles exactly on gap positions, so every gap has even
length, and `|T| = |T1|` is odd and even at once.

*Case `mu` non-constant* (no parity is used). `mu` toggles exactly at the `T`-points with `e = 0`. Let `S = (t, t']` be a
maximal `mu = 0` segment: `t in T` with `(mu, e)(t) = (1, 0)`, `t' in T` the next `T`-point with `e = 0`, and every
`T`-point strictly inside `S` has `e = 1`. On `S`, `e2` alternates at every step (`Delta e2 = 1 + mu = 1`) and `mu2`
changes only at `T`-points, by `e2(t+1)`.

  (i) A `T1`-point `s` inside `S` keeps `e`, so `s` and `s+1` are both `(0, 1)` positions (`s+1 = t'` is impossible
      since `e(t') = 0`), both need `mu2 = 1`, hence `e2(s+1) = 0` and `e2(s) = 1`.
  (ii) A `T0`-point `s` inside `S` toggles `e` to 0 at `s+1 in T1`, so `s+1 = t'`.
  (iii) A gap position `g` inside `S` with `e(g) = 1` toggles `e` to 0 at `g+1`, which is then `t'` or a gap position with
      `e = 0`; a gap stretch of length `>= 2` would need `e2 = e` on it, but after a `T1`-point `e2` enters at 0 while
      `e` enters at 1, so a gap stretch following a `T1`-point has length 1 and is followed by `t'`.
  (iv) If `t in T1`, `e(t+1) = 0`: either `S = {t'}` or `S` starts with a gap stretch on which `e2 = e` from
      `e2(t+1) = 0`, and the stretch must end at `t'` with odd length `g`, giving `e2(t') = g mod 2 = 1`, against
      `e2(t') = 0` from `(0, 0)` at `t'`. So `S = {t'}`.
  (v) If `t in T0`, `t+1 in T1` lies inside `S`; by (i) and the alternation of `e2`, at most one `T1`-point can start
      `S`, and whatever follows it (`T0` or a gap position at `t'-1`, by (ii) and (iii)) puts `t' = t+3` with
      `e2(t') = e2(t+1) = 1`, again against `e2(t') = 0`. So `t in T0` is impossible.

  Hence every `mu = 0` segment is a singleton `t'` preceded by `t = t'-1 in T1` with `(mu, e)(t) = (1, 0)`, and
  `e2(t) = e2(t') = 0` (the `(0, 0)` constraint at `t'`, and `Delta e2(t) = 1 + mu(t) = 0`). But `e2` is constant along
  every `mu = 1` stretch and `e2(t'+1) = e2(t') + 1 = 1`, so at the predecessor of the next singleton (or, with a single
  singleton, at `t` itself after a full lap) `e2 = 1`, against `e2 = 0`.

Mechanically: with every parity dropped and `T0 -> T1` kept, no closed failing walk at `R = 2` visits both `mu = 0` and
`mu = 1` (`position2_cases.py`, case N); with `mu = 0` throughout, `|T|` odd and `|T1|` even, none exists (case Z); with
only `T0 -> T1` and no parity, the surviving closed walks are exactly the `mu` constant ones (`position2_check.py`).

What the mechanism is: the failure pins `e_(j+2)` at the toggle points of `mu_(j+1)`, while `Delta e_(j+2) = 1 + mu_(j+1)`
makes `e_(j+2)` constant on `mu_(j+1) = 1` stretches and alternating on `mu_(j+1) = 0` stretches; the two are
incompatible around the circle. At position 3 the same words obey `Delta e_(j+3) = e_(j+2) NOT mu_(j+1) + e_(j+1) NOT
nu_(j+2)`, whose constancy regions are no longer determined by one level, and the single-scale automaton leaks: the
missing input is the two-lap correlation of section 7 (`e_(j+1) + tau' e_(j+1)` alternating after a length-0
predecessor, `= integral of e'_(j-1)` in general), which pins `e_(j+1)` across the half-lap and is what a hand proof of
position 3 must consume.

## 9. The length-0 predecessor case is parity-free: the sharpened uniform target

Dated 2026-10-09. Ablations of the `(R, 0)` cells (`two_scale_ablate.py`, `two_scale_minimal.py`): with EVERY parity
dropped (upper freeze parities at `j+1..j+R-1`, `|T1|` even, `|T'1|` odd), keeping only the two-lap structure of a
length-0 predecessor, the cells `R = 3` and `R = 4` still close (`R = 1, 2` are reported by the same script); dropping
the lower `T'0 -> T'1` instead reopens `R = 3` (48 starts). In gap-word terms the two-lap structure is:

  (1) `y(t+q) = 1 + y(t)` (the `T1` set has complementary halves under the quarter shift `tau'`);
  (2) `z(t+q) = z(t)`;
  (3) the toggle rule: if `y(t) != y(t+1)` and `z(t) = 0` then `z(t+1) = 1`. Equivalently, on the two laps over `Z/q`
      (lap 1 reads `t`, lap 2 reads `t+q`; at each `t` exactly one lap reads `T1`, the other reads `T0` or `.` by `z(t)`):
      `. T1` at `(t, t+1)` on a lap forces `T0` at `t+1` on the other lap, and `T1 .` at `(t, t+1)` forces `T0` at `t` on
      the other lap;

plus the twisted closure (lap 1 continues as lap 2 and back; an odd number of toggles of `y` over `Z/q`). Consequences
already in hand: `e_(j+1) + tau' e_(j+1)` is the alternating word and `ord(d_(j+1)) = q - 2`.

**Conjecture R0 (uniform in `R`).** For every such `(z, y)` and every initial column, the two-track cascade driven by the
gap word of `(z, y)` satisfies C' at every level. Verified by the automaton for positions 1 to 4 with no parity (this
section) and position 5 with the parities (section 6). Together with the exhaustive ladder this covers every run at
`P = 8`, `P = 32` and the runs at `P = 128` fed by the 1088 length-0 pairs at 64.

Why this is the right next proof: the position-2 proof of section 8 is parity-free in its non-constant case and shows
the mechanism (the failure pins `e_(k+1)` at the toggle points of the level below while `Delta e_(k+1)` fixes its
constancy regions); at position 3 the single-scale automaton leaks and the only extra input the closure uses is (1)-(3),
so a hand proof of R0 at position 3 is the first proof that consumes the compatibility relation, and its structure
(which of (1)-(3) pins what) is the candidate induction step for arbitrary `R`. The general predecessor replaces (1)-(3)
by `y + tau' y = e'_(j-1)`, `z + tau' z = e'_(j-2)` and the lower run's `T'0 -> T'1` through its columns (section 7).

## 10. The R0 induction step: canonical draft, abstract verification to position 8, and five refuted invariant families

Dated 2026-10-09 (later session). The canonical proof draft is `PERIOD4_PROOF.md` in this directory (dependency skeleton
for the three representatives, the exact abstract R0 statement in track, four-phase and spectral form, the induction
schema (B)/(S)/(C), and the first gap). Results added there, scripts in this directory:

* Abstract R0 (free lower word with `T'0 -> T'1` and `|T'|` odd, no other parity) has no C' failure at any position
  `<= 8` for `q in {2, 4, 6, 8}` and `<= 7` for `q = 10`, with or without `|T'1|` odd (`r0_pair_language.py`,
  `logs/r0_pair_language_10_7*.log`). The abstract continuation tree is infinite for some lower words (`q = 4`:
  `.111`, `1.11`), so a uniform proof cannot use that runs end.
* H fails abstractly at position 4 (`S = 1`), its weakening H' (`ord(d_k) <= q-1`, `S != 0`) at position 6 (`q = 6`),
  while C' holds (`r0_H_variants.py`): no coset-sum order bound is inductive in the abstract system.
* The upper-column window with free bits below leaks at depth 2 (`upper_window.py 2`, 400 starts).
* Two-lap letter languages (width-1 windows over `Z/q`, tuples `(mu, nu, f^mu, f^nu[, f^mu_(k-1), f^nu_(k-1)])`) are
  not closed under the level step and, with the exact level-`k` transition, admit failing walks
  (`r0_profile_windows.py`, `r0_letter_induction.py`).
* No linear functional of the column state separates failure-ok-reachable states from the twisted target, already at
  position 2 (`r0_separator.py`).
* Deletion-minimal unsat cores of the fixed-`q` CNF (`r0_sat_core.py`): at `(q, R) = (8, 4)` every constraint group
  (all lower positions, the twisted closure, every recurrence cell at every level, every failure position) is
  necessary; at position 3 for `q = 6, 8, 10` only two or three failure positions are droppable. The closure is global
  in time and in level.
* The closure is not a conserved quantity: start and twisted target share a weak component of the failure-ok graph
  for most starts at positions 2-4 (`r0_weak_components.py`); the certificate is a forward-closed predicate, and the
  cells say over which object it descends (next two items).
* The proposed `R -> R-1` descent (top-two-level projection onto a dead end at `R-1`, equivalently the level shift
  `j+2 -> j'+1`) fails at the evolution equation `Delta mu_(j+2) = mu_(j+1)` versus `Delta mu'_(j'+1) = y'`; exact
  witness `(mu, nu)_(j+1..j+3) = (100, 000)` on both laps at `R = 3` (`r0_descent_test.py`). Truncation, the only
  base-preserving map, is not a simulation on the recurrent part at `R = 4`; the lap-sum projection carries the source
  `kappa_k` and a different terminal condition. No map on histories, states or lap sums descends (`PERIOD4_PROOF.md`
  3(i)).
* The recurrent part of the failure-ok graph (states on failure-ok cycles, where every closed failing history lives)
  has 12, 24, 112 states at `R = 2, 3, 4`. Up to `R = 3` every recurrent SCC is a gap-letter 2-cycle with the
  `T1`-reading lap at the checkerboard and no toggle inside, so the certificate holds for UNTWISTED pairs of laps and
  uses the twist only for one toggle. At `R = 4` four SCCs contain toggles: the lower word `1..111..` (period 8) carries
  two 8-periodic laps with freeze equality at level `j+4` everywhere, verified from the raw recurrence
  (`r0_fake_cycle_check.py`), and only the twisted boundary (`J` maps each such SCC to its partner) excludes them
  (`r0_recurrent.py`, `PERIOD4_PROOF.md` 3(j)).
* In R0 the constant-`mu_(j+1)` cases of positions 1 and 2 need only `T'0 -> T'1` and `|T'|` odd (`T = T1` forces
  `z = 0`, hence `T'` empty), so positions 1 and 2 are parity-free theorems.

Open: a predicate on the pair of levels `(k-1, k)` that is global along `Z/q`, carries the two-lap correlation AND the
twisted boundary (from position 4 the complementary gap words alone admit failure-ok cycles with toggles), reaches the
base through the stutter chain `Z_(k-1) = {d_k(t+1) = d_k(t)}`, and is preserved by every closed continuation.
