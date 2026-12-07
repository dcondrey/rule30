P3 lazy recursive Duhamel evaluator: preregistration
Date: 2026-10-13. Written before any measurement in this directory.

Object
  Rule 30 local map x'(i) = x(i-1) + x(i) + x(i+1) + x(i)x(i+1) over GF(2)
  (Rule 150 plus the adjacent product; catalog db19c035cfaa93ad).
  Corrected Duhamel identity, catalog 497877870cf1b045, source
  docs/rule30/RESULTS-followup/RESULTS-followup-bilinear-rank.md line 28:
  "true Rule 150 propagator K150_n(j) and exponent n = t-1-s (instead of t-s)"
  (0 mismatches for t = 1..220 there). The refuted literal form
  5b2e2dd0cf18f00a (binomial kernel, exponent t-s) is not used.
  With restart row r < t the identity reads
    x_t(i) = sum_j K150_(t-r)(j) x_r(i+j)
           + sum_(s=r)^(t-1) sum_j K150_(t-1-s)(j) x_s(i+j) x_s(i+j+1)   (GF(2)).
  The r = 0 case is the catalogued identity; r > 0 is the same identity
  applied to the shifted initial row r (semigroup property), and is checked
  numerically below for every cell evaluated.

Evaluator family (the question's)
  To evaluate cell (t,i): pick r = r(t,i) < t, evaluate every row-r term in
  the kernel support (XOR: no skipping), and for each source pair evaluate
  one factor, then the other only if the first is 1. Memoize every cell.
  Free facts (same as r30-p3-local-evaluation-barrier-quadratic): row 0,
  |i| > t, and the edges x_t(+-t) = 1.
  N(n) = distinct nonfree cells evaluated for the query c_n = x_n(0).
  W(n) = total operations: one per kernel support element enumerated (row
  term and source terms), one per cell evaluation; trinomial-coefficient
  cost (O(log), df16f1a5ae73a8a4) recorded separately as a log factor.
  Restart policies: P0 r=0; P1 r=t-1 (local); P2a r=max(0,t-2^a), a=2,4;
  P3 r = t with its top bit cleared; P4 r = t - 2^(v2(t)) (lowest set bit).
  Factor orders: left-first, right-first, and an oracle zero-first order
  (uses true values to evaluate a zero factor when one exists; an idealized
  lower envelope for adaptive orders, not an implementable evaluator).

Hypothesis (a question, not a result)
  H: N(n) = Theta(n^2) for every policy above; i.e. NO sub-quadratic lead.
  Mechanism to be checked: the s = t-1 source has kernel K_0 = delta, so
  every evaluation forces a cell one row below; the K_1(-1) = 1 coefficient
  (or the row term when r = t-1) forces a cell one column left. Left-first
  closure then contains whole columns of the cone.

Kill condition (for H)
  H is refuted if, for some policy and order, N(n) fitted on n = 2^8..2^13+
  has exponent below 1.85 with consecutive-doubling exponents decreasing,
  or N(n)/n^2 falls monotonically by more than a factor 2 across the range.
  A sub-quadratic N together with W = o(n^2) would be reported as YES.

What changes which ladder statement
  YES: P3 node p3_power / the local-evaluation barrier's open "dyadic jumps"
  clause would get a concrete sub-quadratic algorithmic route (not o(n)).
  NO with proof: the barrier's restricted-model exclusion extends from the
  one-generation system to the Duhamel restart family (still not a P3
  lower bound; Rule 210/Rule 90 controls must show whether the bound is
  geometry-only).

Controls
  Rule 150 (no sources): with r = 0 the evaluator returns K150_n(0) with
  N = 0 and O(log n) work; any lower-bound proof must fail here (it does if
  it uses the s = t-1 source).
  Rule 90 (no sources): same, binomial kernel.
  Rule 90 analog of Rule 30: Rule 30 = Rule 90 + x(i)(1+x(i+1)); same
  evaluator with the Pascal kernel.
  Rule 210 = Rule 90 + x(i)x(i+1) (ANF computed), fits the template; on the
  singleton its sources vanish (Rule 90 orbit has no adjacent ones), so its
  centre is cheap. If the evaluator is still quadratic on Rule 210, the
  lower bound is a property of the evaluator, not of Rule 30 (the
  r30-kr-p3-restricted-model-power-control-comparison pattern).

Correctness gate
  c_n from the evaluator equals direct simulation for every n tested and
  every policy/order; any mismatch voids that row.

Amendments (2026-10-13, before any measurement)
  - The oracle zero-first order (Z) is a heuristic adaptive order, not a
    lower envelope: choosing a zero factor pair by pair can pull in a larger
    subtree than another choice. Only a proof covers all adaptive orders.
  - Rule 150 (no sources) is run under every restart policy, not only
    r = 0: a fixed window r = t-2^a needs row-term cells at i, i+-2^a and is
    quadratic with no sources at all. A policy is a candidate lead only if it
    is sub-quadratic on the Rule 150 control.
  - p4 (r = t - lowbit(t)) is r = t-1 at odd t, i.e. the one-generation
    gate there; it is not dyadic at odd t.
  - Measured n include 2^k, 2^k - 1 and non-dyadic values. Trends of N/n^2
    are reported beside n^2/log^2 n (RAM bound 4f6bbdaa2d0f0f37) and the
    Hashlife count n^1.57 (98afc5e2b6a751a5); a slope fit over 2^8..2^13
    cannot separate n^1.9 from n^2/log n.
  - Implementation: demand set computed row by row from the true values
    (memoization makes every evaluated value true), then certified by a
    bottom-up re-evaluation that may read only demanded or free cells.
