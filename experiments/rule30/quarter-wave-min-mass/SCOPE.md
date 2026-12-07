# Scope: minimum mass for full quarter-wave coherence beyond n=53

Dated 2026-09-29. Pre-registered before any computation in this directory.

## Question

For n = 1 mod 4, M(n) is the minimum Hamming weight of a finite initial row
supported on [1-n, 0] with a one at 0 whose time-n positive half-row is fully
coherent: x_i^(n) = 1 for odd i = 1 mod 4 and 0 for odd i = 3 mod 4,
1 <= i <= n, i.e. P_n = (n+3)/4. Definitions and the exhaustive values
through n=53 are in docs/rule30/RESULTS-other/RESULTS-quarter-wave-sparse-coherence.md.

(a) Compute M(n) exactly for n > 53 by two independent exact methods:
    (i) CNF of the n-step right-front circuit with an incremental cardinality
        bound (pysat), (ii) depth-ordered exact branch-and-bound over the
        triangular inverse (odd output bits branch, even initial bits forced,
        prune on partial mass). A value is reported as exact only when a
        witness of mass M is forward-verified and mass M-1 is shown
        infeasible by an exhaustive method. Validation gate: both methods must
        reproduce M(n) and (where enumerated) minimizer counts for n<=53.
(b) Classify all-time full coherence for initial mass 3 by the closed-prefix
    method of record a45cad612e9e685f: does M(n) >= 4 hold for all large n?
(c) Only if cheap: minimum mass for P_n >= alpha n at small n.

## Pre-registered reading of outcomes

Global bound G: P(F^t a)^2 <= C t mass(a). At a fully coherent time n this
forces M(n) >= ((n+3)/4)^2 / (C n) >= n/(16C). For each exact value report
C_req(n) = P_n^2/(n M(n)), the smallest C consistent with that instance.

- Refutation of conjecture baf4e18abf089ade (n <= 8M(n)-7): any single
  forward-verified seed with mass < (n+7)/8 at a coherent time n. This is a
  finite, decisive test.
- Counts against G (evidence only, not a refutation): C_req(n) increasing
  without apparent bound over the computed range, e.g. M(n) flat while n
  doubles from 53 to >=100. Refuting G needs a proof that M(n) is bounded
  (or o(n)) along an infinite sequence; finite data cannot do that.
- Counts as support for G (evidence only): M(n)/n bounded below across the
  computed range with C_req(n) bounded, e.g. n <= 8M(n)-7 continuing to hold.
  Finite data cannot prove G, and linear growth of M concerns only perfectly
  coherent outputs, not the general bound.
- A proved mass-3 (or mass-m) classification gives M(n) >= 4 (>= m+1)
  eventually: a step toward M(n) -> infinity, never linear growth.
- Kill: if the branch-and-bound or SAT fails to reproduce the n<=53 table,
  no value beyond 53 is reported.

## What this would not imply

Nothing about P1/P2/P3 directly; nothing about imperfectly coherent rows;
nothing about the singleton seed, which is never fully coherent for n>=5
(two-one classification). Exact M(n) at finite n neither proves nor
refutes G.
