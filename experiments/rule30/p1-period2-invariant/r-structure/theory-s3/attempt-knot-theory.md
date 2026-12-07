# Attempt (Angle E): knot theory against S3

Date: 2026-09-18. Labels: U proved here or cited, C finite computation, CONJ conjecture.
Script `scripts/knot_bridges.py` (logs `scripts/knot_bridges.log`, `scripts/knot_bridges_exact.log`),
run with `uv run --no-project --with numpy python knot_bridges.py 11 10` and `... --exact 10`, exit 0.
Kill conditions were fixed in the script docstring before the first run.

## Target

S3 on the zero-wall half-line (no finite seed keeps `s(2k+1,-1) = 1` for all `k`), by any
knot-, braid- or template-theoretic invariant. Outcome: **not proved; all three bridges killed
at their entry condition.** One new measured number (the section complexity of the wall-trace
tree automorphism) comes out of it.

## Why three bridges, and what gates each

Knot theory reaches symbolic dynamics through three standard doors. Each needs one structural
property before any invariant can be defined; each was tested for that property only.

1. **Braids / mapping classes** (dilatation, trace field). Needs a surface homeomorphism, whose
   pseudo-Anosov stretch factor is an algebraic unit (Thurston; stated in Strenner, GAFA 2017,
   arXiv:1506.06412 — per literature search, not re-read here).
2. **Knot colourings** (quandles, biquandles, set-theoretic Yang–Baxter maps). Colouring
   invariants need Reidemeister II, i.e. an invertible braiding `R : X^2 -> X^2`.
3. **Templates / kneading / iterated monodromy groups.** Linking data of orbits on the horseshoe
   template, kneading orders, and automaton-group machinery all need the coding map to be a
   finite-state tree automorphism: a twisted-lexicographic order whose twist is computed by a
   finite automaton is exactly a finite-state automorphism.

## Argument

1. (U) Bridge 1 is closed twice. The only growth rate the corpus offers that could be a
   dilatation is the merge automaton's `lambda = 1.695621` (`attempt-backward-tree.md` Lemma 2),
   the largest root of `x^3 - x^2 - 2` (`refute-backward-tree.md` factorisation). That cubic has
   no rational root (`+-1, +-2` fail), so it is irreducible, and the norm of `lambda` is `2`: not a
   unit, not a stretch factor. Independently, `attempt-backward-tree.md` step 7 already shows
   merging never changes the fate of an orbit, and `F` is two-to-one on `{0,1}^N` (step 1), not a
   homeomorphism. [C] check: `knot_bridges.log` T1.

2. (U) Bridge 2 is closed. The column recursion is `col_(-m) = T(col_(-(m-1)), col_(-(m-2)))`,
   `T(a,b)[t] = a[t+1] XOR (a[t] OR b[t])`. Both braidings built from it, `R1(b,a) = (a, T(a,b))`
   and `R2(a,b) = (T(a,b), a)`, lose `b[t]` wherever `a[t] = 1`, so neither is injective. On cyclic
   columns of length `n` the image of either is exactly `sum_a 2^(#zeros of a) = 3^n` of the
   `4^n` pairs [C: `3^n` asserted for `n = 1..6`]. No biquandle, so no colouring invariant. The
   Yang–Baxter equation also fails at `n = 2, 3, 4`, the sizes checked (`24/64`, `384/512`,
   `3552/4096` violating triples), so at those sizes there is not even a positive-braid-monoid
   action.
   This is the S3-side complement of `docs/rule30/RESULTS-p3/RESULTS-p3-braid-interchange-audit.md`,
   which excludes a different lift (the P3 two-cell block operation on `D = Z/4`).

3. (U) Bridge 3's object exists. The wall trace `c(x) = (F^t(x)_1)_(t>=0)` satisfies
   `c_t = x_(t+1) XOR K_t(x_1..x_t)` (left-permutivity), so `c` is an automorphism of the binary
   rooted tree [C: checked on all words of length `<= 12`]. Its section at a prefix `u` of length
   `n` is `g|_u : y -> (c_(n+t)(uy))_t`. Because `c` is a bijection of `{0,1}^N`,
   `g|_u = g|_(u')` iff `F^n(uy) = F^n(u'y)` for every `y`, and since cell `m` of `F^n` reads
   `x_(m-n)..x_(m+n)`, only cells `1..2n` depend on `u`, through `y_1..y_2n`. So the section count
   at depth `n` is a finite computation, exactly.

4. (C) Bridge 3 is closed on the tested range; unboundedness is CONJ (below). Distinct sections
   of `c` at depth `n`:

   | n | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|
   | Rule 30 | 1 | 2 | 4 | 7 | 12 | 21 | 35 | 60 | 100 | 168 | 279 | >=465 |
   | `2^n` | 1 | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 | 512 | 1024 | 2048 |

   `n <= 10` exact (step 3's criterion, `knot_bridges_exact.log`); `n = 11` a lower bound from the
   depth-10 truncation (truncating a section can only merge classes), which equalled the exact
   count at every `n <= 10`. Control: the
   binary odometer reads `2` at every `n >= 1` (its known sections `{a, id}`), PASS. The count at
   `n = 10` proves any automaton computing `c` has at least 279 states; that the count is unbounded,
   which is what finite-stateness actually excludes, is measured growth, not proof. The script's
   kill test is a ratio screen over the tested window (`count(n_max) > 4 count(n_max/2)`), not a
   proof of unboundedness. Cross-check: for `n <= 6` the exact counter agrees with an independent
   trace-based count truncated at depth `2n` (asserted in the script). So the Delacourt–Ollinger
   correspondence (permutive one-way CA and automaton groups, CiE 2017, per the literature search;
   it covers neighbourhood `{0,1}` only, not Rule 30) does not extend to Rule 30 by this route,
   and kneading orders and template linking numbers have no finite twist rule to work with.

## Where it fails

At the door, three times. Every knot-theoretic invariant needs invertibility or finite-stateness
that Rule 30 on the zero-wall half-line does not have: `F` is two-to-one, the column braidings
lose information wherever the OR saturates (the same asymmetry `ladder/rung1.py: pin_ok`
documents, rule 30's non-right-permutivity), and the wall-trace automorphism needs unboundedly
many states. The last is consistent with the joint screen of `SCREEN-2026-09-18-new-angle.md`,
but is not implied by it: `attempt-backward-tree.md` Lemma 3 forbids a finite-valued wall state
that certifies death within a width-independent `B`, not a finite-state trace map, and a
finite-state `c` would have been compatible with Lemma 3 (it would instead have made S3 an
omega-automaton emptiness question). The section count is an independent measurement.

Literature search (2026-09-18, external note, citations not re-read here): no paper
connects Rule 30 to knots, braids, quandles, Yang–Baxter maps, templates or kneading.
Hasslacher–Meyer (Physica D 45, 1990) cover reversible CA only; the Yang–Baxter-integrable
elementary rules found are 54, 150, 105, 201.

## New lemmas actually proved

**Lemma (no biquandle on column pairs).** For every `n >= 1`, the braidings `R1, R2` on cyclic
columns of length `n` have image of size exactly `3^n`. *Proof.* Fix `a`. At each `t` with
`a[t] = 1`, `T(a,b)[t] = a[t+1] XOR 1` whatever `b[t]` is; at each `t` with `a[t] = 0`,
`T(a,b)[t] = a[t+1] XOR b[t]` takes both values. So `b -> T(a,b)` has image `2^(#zeros of a)`,
and summing over `a` gives `3^n`.

**Lemma (exact section criterion).** For the zero-wall trace automorphism `c`,
`g|_u = g|_(u')` for `|u| = |u'| = n` iff `F^n(uy)_(1..2n) = F^n(u'y)_(1..2n)` for all
`y in {0,1}^(2n)`. *Proof.* Step 3.

## Open and CONJ

- (C) The section counts grow by a ratio between `1.66` and `1.75` on `n = 5..10`. They fit no integer linear
  recurrence of order `<= 4` with coefficients in `[-2, 2]`. Whether the rate is `lambda = 1.6956`
  from the merge automaton, or some other constant, is open (CONJ): the two are plausibly linked,
  because equal sections are prefixes whose images merge for every continuation, but that link
  is not proved.
- (CONJ) The count is unbounded. Proving it needs an explicit family of pairwise distinct
  sections, which this attempt does not supply.
- Nothing here narrows (PT2).
