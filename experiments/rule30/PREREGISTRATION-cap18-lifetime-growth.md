# Pre-registration: is the index-15 capacity-18 lifetime uniformly bounded?

Date: 2026-09-18, written before the run and before the script exists.
Script (to be written): `cap18_lifetime_census.py`. Artifact: `cap18-lifetime-census.json`.

## 1. What is already settled, and is therefore not the question

- Indices 5, 12 and 27 close with zero survivors at depths 24, 4 and 16
  (`RESULTS-capacity18-joint-mortality.md` section 3). Their exact joint
  survivor counts stay thin across depths: index 5 has 2, 4, 4, 2, 2, 0 at
  depths 4 to 24; index 27 has 2, 2, 2, 0 at depths 4 to 16.
- Index 15 (`213(13)^a1213(13)^b03`, initial tape `00`) has exact survivor
  counts 8, 62, 125 at joint depths 4, 8, 12 and 216, 351, 545 at guarded-lift
  depths 13, 14, 15. At depth 13, 94 of 125 old survivors have two surviving
  lifts, 28 have one and 3 have none (`capacity18-guarded-15.statistics.json`).
  The guarded-lift report names the mechanism: the guard removes exactly two of
  four ambient new-pair choices, and return cycles that make all four reachable
  reproduce two survivors.
- Four quotient keys for the index-15 lift are refuted (window, monodromy plus
  mask, free-group residue, small body2 nucleus). This run tests none of them.

## 2. The open question

The route `p1-cap18` targets **uniform** mortality: one finite further depth by
which every pair `(a,b)` has failed a guard, certified by a closed joint set
with zero survivors at that common depth. Nonzero survivors at every depth
would make that target false, while leaving open that every individual pair
still dies. The two are distinct, and P1 needs only the second
(`AUDIT-counting-route-scope.md`: unbounded lifetimes need not refute a
uniform repeat bound). Nobody has measured whether the index-15 lifetime is
bounded over explicit pairs; the survivor counts above are the only evidence,
and they cannot distinguish "grows, then dies at depth 25" from "never dies".

## 3. Protocol

- **Lifetime.** For an explicit full second endpoint `w`, apply the frozen
  `panel/cert33.py` update: survive iff `u == v` at the end of the scan,
  append `3-v`, repeat. `ell(w)` is the number of successful further updates.
  The route's `N` is `ell` plus the length of the initial tape, here `ell + 2`.
- **Evaluator.** One-star sweep, the construction of
  `capacity18_simple_family_independent.py`: a shared row `prefix body^K`
  evolves once per step and each member's suffix is scanned from its own end
  position, vectorized over the star parameter. For index 15 the sweep fixes
  `a` and runs `b < B`; for index 5 it fixes `b = 0` and runs `a < A`.
  Step cap 96 further updates; a member alive at the cap is reported as
  censored, never as a lifetime.
- **Census.** Index 15 over `a < 2^11`, `b < 2^16`. Report the maximum `ell`
  on every dyadic rectangle `a < 2^i`, `b < 2^j`, its lexicographically least
  attaining pair, and the full histogram of `ell` on the largest rectangle.
- **Controls, all required to pass before any index-15 number is read.**
  - Index 12: every `ell` is 0 (first failed further guard is 1).
  - Index 27 over `a < 2^11`, `b < 2^4`: maximum `ell` is exactly 15.
  - Index 5 with `b = 0`, `a < 2^20`: maximum `ell` is exactly 22. By the
    seam-intertwining identity index 5 depends on `a+b` only; a `2^6 x 2^6`
    rectangle checks that dependence on this evaluator.
  - Independent replay: every rectangle record holder and 200 seeded pairs
    (`numpy.random.default_rng(20260918)`) re-run on explicit words through
    `panel/cert33.py.direct_step` itself, with identical `ell`.

## 4. Outcomes, fixed before the run

- **(G) Growth.** On the index-15 rectangles, the maximum `ell` rises by at
  least one across each of the last three doublings of the pair range
  (`i+j` from 24 to 27), and exceeds 22. This supports unbounded index-15
  lifetimes: the common-depth certificate the route asks for would then not
  exist. It is finite evidence, not a proof; a proof needs a lineage of pairs
  whose extension is shown to repeat.
- **(S) Saturation, the kill.** The maximum `ell` is flat across the last
  three doublings while the controls reach their known maxima. This supports
  uniform mortality at about that depth and dates the certificate the route
  needs.
- **(I) Inconclusive.** Anything else, reported as measured.
- **Expected outcome.** (G). The survivor tree already branches with mean
  offspring about 1.7 through depth 15, unlike every closed family.

## 5. What this run cannot do

A finite rectangle cannot prove unbounded lifetimes, and the relevant residues
may outgrow `2^16` before depth 20. Neither outcome bears on individual
mortality of a fixed pair, on the other three open seams, on the capacity-18
rung as P1 needs it, or on P1.
