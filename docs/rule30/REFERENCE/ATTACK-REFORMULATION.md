# Reformulating the attacks on P1, P2 and P3 around the one fact that survives the control filter

Date 2026-09-29. Companion to `experiments/rule30/rule90-filter/RESULTS.md`
(records `r30-control-rule-family` and `r30-filter-*`). This document sets the admissibility
test every future lemma must pass, restates each prize problem as an obligation whose separating
step is explicit, and names the first concrete attack on each. It changes no status.

## 1. The admissibility test

Rule 30 is `x' = p XOR (q OR r)`. Its three quiescent, speed-one, left-permutive siblings are
Rule 90 (`p XOR r`), Rule 150 (`p XOR q XOR r`) and Rule 210 (`p XOR (NOT q AND r)`), and for
all three every prize statement is false: their singleton centres are eventually constant. The
exact decompositions, verified on 2,000 random rows,

```text
F_30 = F_210 XOR id            (Rule 30 is Rule 210 plus the current row)
F_30 = F_90  XOR q(1 - r)      (Rule 30 is Rule 90 plus the source q AND NOT r)
F_30 = F_150 XOR q r           (Rule 30 is Rule 150 plus the source q AND r)
```

locate the nonlinearity. Relative to Rule 210 the whole difference is the identity term; relative
to the linear rules it is a source supported on adjacent-pair events. On the singleton orbit the
Rule 210 and Rule 90 diagrams coincide cell for cell (no `11` ever occurs in either), while Rule
30 has 16, 49, 113 and 124 adjacent `11` pairs at times 50, 100, 200 and 300. The nonlinearity of
Rule 30 on its own orbit is therefore entirely the dynamics of `11` blocks, which Rule 30 creates
from the first step (`010 -> 111`) and which no control ever creates.

**Admissibility test.** A lemma is admissible as a *closing* step for a prize statement only if
its proof fails for Rule 210. A lemma that fails for Rules 90 and 150 but holds for Rule 210 uses
the latch (`c_t = 1` makes the update ignore `r_t`), the non-injective inverse pair map, or the
gated mask, all of which Rule 210 shares; such a lemma is admissible support but not the closing
step. The catalog contains no admissible closing step for any prize statement, and the seven
open routes each have their OR entry point recorded (`r30-filter-*`).

The properties that fail for Rule 210 are few and are the only raw material a closing step can
use:

- (A) the absorbed value: `c_t = 1` gives `c_(t+1) = x(t,-1) XOR 1`, against `XOR 0` for Rule 210;
- (B) `F(1^Z) = 0^Z` and, locally, the interior of a `1`-block dies in one step while its edges
  survive: `1^L` in a zero background becomes `1 0^(L-2) 1` flanked by new ones;
- (C) `11` creation: `010 -> 111`, and every `01` boundary with a zero to its left creates a `11`;
- (D) the right-trace exclusions under a periodic centre that (A) to (C) imply, so far only for
  the alternating centre: no `11` and no `00000` in `rho` (`c227f1a19f95bfdf`), five zero-phase
  zeros excluded (`42631811e7474f41`), the eventual-zero-centre prune.

Everything else in the catalog (left permutivity, the advancing edge, finite support, fibre
counts, the guarded-lift group, the potential/current identity, the Mealy machine, entropy and
Gibbs rigidity, the Lean bridges) is column-blind or Rule 210-shared, and remains valid support.

## 2. P1 reformulated

**Old form.** The centre column `c` of the singleton is not eventually periodic. The live routes
(R1, SEP/RW, capacity, repeats, wedge) all reduce to an obligation proved equivalent to P1 or
stated in coordinates already specialised to Rule 30 before the obligation begins.

**Reformulated obligation.** Write the singleton row as `x_t = y_t XOR d_t`, where `y_t` is the
Rule 90 (equivalently Rule 210) singleton row and `d_t` is the accumulated correction,
`d_(t+1) = F_90(d_t) XOR s_t` with source `s_t(i) = x_t(i)(1 - x_t(i+1))`. The centre is
`c_t = y_t(0) XOR d_t(0) = [t = 0] XOR d_t(0)`, so **P1 is the statement that the correction
column `d_t(0)` is not eventually periodic**, and `d` is driven by a source supported exactly on
the `10` boundaries of `x`, which Rule 30 creates through (C) and destroys through (B).

Two facts make this a different obligation from the old one. First, the source is a local
function of `x`, but its *support* is the set of `10` boundaries, whose density and spacing are
the objects that (A) to (D) constrain; the old routes constrained `rho` (column 1) and the endpoint
words, never the source support. Second, under a periodic centre the pin (A) fixes column `-1`
on the ones of `c` and left permutivity fixes it entirely from `(c, rho)`, so the source column
`s_t(-1) = x_t(-1)(1 - c_t)` is a function of `(c, rho)`, and the reformulated R1 obligation
becomes: **a periodic centre forces the source column at `-1` to be eventually periodic on the
zero set of `c`**. That is the same logical content as R1 but stated on the object the OR acts
through, and it admits a test the old form did not: the analogous statement for Rule 210 must be
*false* (its source is identically zero on its orbit and its centre is periodic), so any proof
attempt must use (B) or (C), never the pin alone.

**First attacks.**
1. General-period right-trace exclusions. (D) is known only for the alternating centre. Derive,
   for every period `p` and every phase, the finite set of `rho`-words excluded by (A) to (C)
   (exhaustive over windows of length `2p+4`), and record the exclusion language `E_p`. If `E_p`
   is nonempty for every `p`, the periodic-source RW families acquire an all-period filter; if
   `E_p` is empty for some `p`, that period has no local obstruction and the routes must say so.
2. Source-boundary dynamics. Measure on the actual orbit the `10`-boundary density and the
   distribution of `11`-block lifetimes near the centre, against Rule 30 on random rows (not
   against the controls, where both vanish). A `11` block is born by (C) and dies by (B); its
   lifetime is the only Rule 30-specific timescale, and no catalog record measures it.
3. The period-three theorem (`experiments/rule30/tp3-termination/`), the only prize-adjacent
   statement within reach: termination of the zero-tail dual on the residual language shared by
   `001` and `011`.

## 3. P2 reformulated

**Old form.** The density of ones in `c` is 1/2, attacked through the energy decay equivalents,
limiting-measure rigidity, and the quarter-wave potential/current identity.

**Reformulated obligation.** The identity `x_0 = P(Fx) - P(x) + K(x)` holds for every rule in
the family, `P_t = o(t)` holds for every control for free, and `sum_(t<T) (K_t - 1/2) = o(T)` is
false for every control. **P2 is the statement that the time average of the current `K_t` is
1/2**, where `K_t` is a fixed local sum whose Rule 30 part is built from the terms
`x_j (x_(j+1) OR x_(j+2))`: the current counts OR-firing events near the centre. The
rigidity theorems hold on the controls and fail to give P2 there only because the control limits
lack full support; the singleton premise every measure route needs is therefore exactly **a
positive lower density of `11` events in every empirical limit**, since a limit with no `11`
events is a Rule 90 limit.

**First attacks.**
1. Express `K_t` exactly as a signed count of `10`/`11` boundary events in a window of radius
   two around the centre, and prove or refute that `sum (K_t - 1/2) = o(T)` is equivalent to the
   `11`-event density near the centre equalling a specific constant; the equivalence is what
   would turn the density question into an event-counting question.
2. Test the reformulated premise on the one control that shares the latch: for Rule 150 the
   current average is `1`, for Rules 90 and 210 it is `0`; the attack succeeds only if the `11`
   density near the centre, not the OR-count, is the quantity the identity ties to 1/2.

## 4. P3 reformulated

**Old form.** Computing `c_n` from binary `n` needs `Omega(n)` work; attacked through exact
constructions (Mealy machine, digit query, affine scans) and non-automaticity.

**Reformulated obligation.** The entire constructive chain is column-blind and runs on rules whose
centres cost `O(log n)`. For Rules 90 and 150 the map `B` is `F_2`-affine and the query closes by
Lucas; for Rules 30 and 210 it is not, but Rule 210's singleton orbit never leaves the affine
state. **P3 is the statement that the singleton orbit exercises the non-affine state of the
Mealy machine with a density and a composition structure that no bounded renormalisation
captures**; the non-affine state is entered exactly at `(q, r) = (1, 1)` reads, which are the
`11` events again (Rule 30 reads them 10,177 times in 200 rows, Rule 210 never). Since any
`omega(log n)` lower bound implies P1, a P3 argument is never easier than P1; the reformulation
says only where a P3-specific mechanism would have to live.

**First attack.** Measure the density and clustering of non-affine reads along the singleton
query path, and whether the composition of `C`-steps between consecutive affine stretches has a
bounded description (a finite-state or bounded-width transducer): a bounded description would
make the query cheap and refute the repository's P3 target, an unbounded one is the first
Rule 30-specific obstruction on this route.

## 5. Discipline

Every new obligation entered into the catalog must state (i) which of (A) to (D) its closing step
uses, (ii) the Rule 210 outcome of the same statement, and (iii) a finite instance it settles
that the prize statement does not. An obligation failing (iii) is a reformulation, recorded as
such and attached to `formal_reductions`, not a rung. An argument whose every step passes the
Rule 210 test is filed as support.
