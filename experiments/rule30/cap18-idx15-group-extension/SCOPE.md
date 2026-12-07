# Scope: is the index-15 guarded lift a group extension whose Haar measure fixes the kept fraction?

Date: 2026-09-29. Node `cap18_idx15`, route `p1-cap18`. Family `213(13)^a1213(13)^b03`,
initial tape `00`.

## Question

The seam needs either a positive lower bound on the kept fraction
`k_(n+1) = mu_(n+1)/mu_n` at every guard-line and point layer, or a layer where
`k = 0`. Measured values at layers 19-23 lie in [0.4970, 0.5054].

Hypothesis H: the layer-to-layer transition is a skew product over a finite
base whose fibre maps are permutations (a group extension). If so, the kept
fraction would be fixed by the Haar (uniform) measure on the fibre, would be
exactly 1/2 or a computable rational, and would give a proved positive lower
bound.

## Prior state (catalog and doc search, before any computation)

- Fibre maps are permutations, proved for every depth: `r30-gtb-triangular-extension-lemma`
  (the 8-element dihedral group acting affinely on F_2^2). The skew-product part of H is
  settled. Checking it on the saved routes is validation, not discovery.
- The kept fraction per old phase and per monodromy class is tabulated by
  `r30-gtb-survivor-mass-lemma`. The value is exactly 1/2 on z and rotation cycles and at
  z-pair and fibre layers; elsewhere it can be 0, 1/4, 3/4 or 1.
- Finite quotients of the base are refuted: `r30-cap18-index15-window-quotient-refuted`,
  `-monodromy-mask-nonfactorization`, `-free-group-invariant-nonfactorization`.
- Known-answer controls with the same fibre algebra and a proved empty layer: index 5
  (`21213(13)^a031(31)^b303`, empty at 23) and index 27 (`3031(31)^a3031(31)^b303`, empty
  at 16). Guarded lifts `capacity18-guarded-i05b4.json` and `capacity18-guarded-i27.json`.

## What is computed

1. Validation: every saved route permutation and local map, on idx15 layers 5-19 and on
   both controls, is one of the 8 group elements (so it is bijective on the fibre).
2. Character decomposition. For each column q, write nu_q for the mass on its four lifts
   and beta_q for its pairing with the two characters `(-1)^a` and `(-1)^(a+b)`. Check
   exactly, as rationals:
   - `kept_q = (|nu_q| + <beta_q, s_q>)/2`, where s_q is the guard's signed unit vector;
   - beta is carried along cycle edges by the 2-dimensional signed-permutation
     representation rho;
   - beta_q lies in the rho(M_q)-fixed subspace of the column's monodromy M_q.
3. Per layer: the Haar prediction 1/2; the exact measured k; the bias budget
   `b_n = sum_q |beta_q|_inf / mu_n`, which bounds how far k can be from 1/2
   (`|k - 1/2| <= b_n/2`); and the realized alignment
   `A_n = sum <beta,s> / sum |beta|_inf`.

## Pre-registered criteria

- H in its strong form ("k is determined by Haar measure, hence exactly 1/2 at every
  layer"). Kill: any exact k != 1/2. The kill already fires on committed rationals
  (10137/20104 at layer 19). The check is recorded, not claimed as new.
- H as a proof route to a positive lower bound. Kill: a control family shares every
  structural input the argument uses (the dihedral fibre, the entry types, the monodromy
  classes) and still has `k = 0` at some layer. Success would need an input that
  separates idx15 from index 5 and 27.
- Decomposition (item 2). Success: every identity holds exactly on every column of
  every layer. Kill: any single violation.
- Bias-budget necessary condition. `k_(n+1) = 0` needs `b_n = 1` and `A_n = -1`. This is
  stronger than `s_n = 0`. Recorded on both controls at their empty layer, and at every
  layer of idx15. A value `b_n < 1` at a layer proves that layer does not empty. It
  proves nothing about later layers.

## What an outcome would and would not imply

- Positive k at every layer is equivalent to G_n being nonempty for all n. That means
  the family is not uniformly mortal: its lifetimes are unbounded. A uniform positive
  lower bound is sufficient for this but not necessary.
- Nonempty G_n for all n does not give an integer pair (a,b) with infinite lifetime.
  Compactness gives a surviving 2-adic parameter only. The integer pairs are
  countable and so Haar-null, so individual mortality of every member stays
  possible in either case.
- Nothing here bears on P1 directly. A uniform-mortality proof for this seam is one
  obligation of route p1-cap18. A proof of unbounded lifetimes would refute that
  obligation, not P1.
