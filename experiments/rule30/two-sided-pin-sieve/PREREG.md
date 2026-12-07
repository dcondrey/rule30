# Pre-registration: the two-sided pin sieve

Date: 2026-10-07. Written before any computation in this directory.

## Question

For a primitive necklace `w` of period `p` in 2..12 that the catalog has not excluded, suppose a nonzero finite
Rule 30 configuration has centre column eventually `w^infinity`. The right half-line evolves from the centre alone.
If a right cone certifies `x_1(T)` constant over every right row at some zero time `T` of the drive, the shift lemma
makes `x_1` constant on the whole residue class of `T` modulo `P = kp`, and the pin identity
`x_(-1)(t) = c(t+1) XOR (c(t) OR x_1(t))` then fixes column `-1` at those times as well as at every centre-one time.
The question is whether the exact consequences of these pins on the left half-plane (an exact SAT cascade) force a
one in every far column at a bounded time, which with a finite left row is a contradiction.

## Method fixed in advance

1. **Open list.** Primitive necklaces of period 2..12, minus those the catalog excludes for every nonzero finite
   configuration. Each exclusion is recorded with its catalog id. A word whose status the catalog does not settle is
   open.
2. **Right cones.** For each open word, drive from the canonical rotation (least rotation) at phase 0, all right
   rows free. For each zero time `T <= Tmax` (target `Tmax >= 120`), decide whether `x_1(T)` is single-valued: the
   empty row gives the only possible value `v`, random rows filter, and a CaDiCaL refutation of `x_1(T) = 1 - v`
   certifies. A residue `r` modulo `P` (`P = p, 2p, 3p`) is forced from the least certified `T = r mod P`.
3. **Left cascade.** Column `-1` (left coordinate 0) is fixed at centre-one times and forced zero residues, free
   elsewhere. Every left cell in the triangle `t + j < N` is a function of the free entries; a cell is forced when
   the opposite value is UNSAT. Because the constraints are `P`-periodic in time and the free entries are otherwise
   unconstrained, forcing depends on `t mod P` only, which is checked.
4. **Closure.** A word closes if every column `j` from some `j0` on has a forced one at a time `< P`, proved for all
   `j` by a finite-state argument (a three-valued or exact column recursion whose state sequence is shown periodic).
   Then a finite left row of bit length `n` gives a contradiction at column `n + P`.
5. **Census.** Otherwise, the wall map `H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR c(1-low(x))` under the strengthened
   pins from position 0, over all `x < 2^n`, gives the maximum lifetime `L'(n)`, against the centre-one pins alone.

## Hypotheses and kill criteria

- **H0.** At most a few dozen of the 745 primitive necklaces of period 2..12 are excluded in the catalog; the rest
  are open.
- **H1 (right forcing).** Forced zero times occur for a minority of words. Every forced value must agree with the
  empty seed and with forward simulation of random and structured rows; **any disagreement kills the run** until the
  encoder is fixed. Words with every zero residue forced at some `P <= 3p` would be exclusions by the existing cone
  criterion (`r30-dhs-closure-criterion-period-multiple`); such a word is reported as a cone exclusion, not as a
  two-sided one.
- **H2 (two-sided closure).** Prior: the exact cascade does not close for `001` with one free phase
  (`../tp3-001-forced-phase/`), and free entries propagate through the XOR. Predicted outcome: no word with a free
  zero residue closes. A closure is accepted only with (a) an all-`j` finite-state proof, (b) an independent verifier
  that re-derives the cones and the column recursion with separate code, and (c) controls: Rule 90 never closes
  (its `x_1` is linear in an unconstrained cell, so no pin is forced and every periodic word is realised by some
  infinite configuration), and Rule 210 closes where the existing Rule 210 theorem says it does.
- **H3 (shrink).** Where it does not close, the census lifetime falls in rough proportion to the pin density, as a
  fair-coin null predicts (`L(n)` slope near `1 / (pin rate)`). A word whose lifetimes stop growing with `n` would be
  a closure candidate and is examined by hand.
- **Not claimed in advance.** No period is expected to be excluded: every period 2..12 has words whose empty seed does
  not settle on its zero set, and those keep free residues.
