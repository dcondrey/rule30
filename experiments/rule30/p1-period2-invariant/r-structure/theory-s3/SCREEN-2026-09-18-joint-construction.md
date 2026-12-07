# Follow-up to the joint screen: no construction reached, and one prior claim is closed off harder

Date: 2026-09-18 (same day, later session). Follow-up to `SCREEN-2026-09-18-new-angle.md`'s
"one structural observation not yet stated in the catalog": any surviving S3 mechanism needs
state growing in both `w` and `t`. Purpose: try to turn that observation into an actual
construction, not just a narrowing statement. Outcome: **no construction reached**, same
disposition as the parent screen. Recorded so a later pass does not re-walk these three
routes.

## The two routes the joint screen leaves open, checked directly

1. **Ergodic/measure argument over `X_inf`.** `attempt-backward-tree.md` step 4 proves
   `(X_inf, F^2)` conjugate to the *full* one-sided 2-shift. The full shift has no nontrivial
   invariant rigidity to exploit: a measure argument on it can only show
   `P = {rho : xhat(rho) in Fin}` is small (measure-zero, meager), never that a specific point
   is absent. S3 needs exact non-existence, not genericity. **This route is dead for S3**, not
   merely unpromising: the conjugacy result itself is what kills it.

2. **Inductive invariant restated at every scale.** Checked `experiments/rule30/ladder/`
   (`ladder.py`, `rung1.py`) for reusable scale-indexed machinery, since "restated at every
   scale" is literally what that code does (a Büchi-emptiness decision at each window depth `R`,
   with a diagnostic in `rung1.py: tail_language()` for whether the accepting tail's bisimulation
   class count stabilizes or grows with `R`). It is built for the R7 two-sided lone-seed
   periodicity target: its wedge facts (`col_x(t) = 0` for `t < |x|`, `col_x(|x|) = 1`) encode a
   single seed cell at the origin, not the zero-wall half-line's `(L1)` boundary. Porting it
   requires replacing those wedge facts with `(L1)`, and the state such a port would need to
   track is exactly the cone-dependency window already proved in `attempt-density-rigidity.md`
   item 2 (U): `rho_j` is forced by its last `~j/2 + w/4` symbols. That is already the
   unbounded-in-both-axes object the joint screen calls for, and it is already tried:
   density-rigidity's own diagnosis (step 7 to 8) is that this growing dependency never collapses
   to a periodicity contradiction, because no column is eventually constant past depth 25 (item
   9, computed exactly). **Porting the ladder collapses into the density-rigidity dead end**;
   it does not evade it.

## A third candidate this pass generated, and found already refuted in this directory

The natural next idea, given (2)'s collapse: the "cluster lemma" of
`attempt-counterexample-hunt.md` step 5 counts `D_j`, the number of distinct forced `rho`-tails
of length `j` among the census survivors at width `w` (`D_j = 271, 141, 74, 27, 14, 3, 1` at
`w = 53`, halving roughly like coins). If `D_j` could be bounded by a fixed automaton's growth
rate (for instance the merge automaton of `attempt-backward-tree.md` Lemma 2, spectral radius
`1.695621`), that bound would be a genuine width-independent-shaped statement about how many
distinct near-wall states can matter at depth `j`, closing exactly the gap
`attempt-counterexample-hunt.md`'s own "Where it fails" names: "no argument bounds `D_j` or
forces a cluster to die."

This is already checked and refuted in this directory: `refute-counterexample-hunt.md`, fatal
step 5, second half. Seeds sharing a forced tail of length `j` do **not** keep or lose the next
`(L1)` condition together (`refute_counterexample-hunt_cluster.py`: at `w = 40`, `j = 7`, 72 of
197 tail-clusters contain both a keeper and a loser). `D_j` is not a governing invariant of
survival at all, so there is nothing here to bound in a way that would say anything about `K(W)`.
Re-deriving or re-attempting a `D_j` bound would just re-arrive at a statement already shown
false in this repo. **Do not re-attempt this without a stated reason `refute-counterexample-hunt.md`
step 5 does not apply**, per `docs/rule30/REFERENCE/START-HERE.md` "Resumption discipline" item 3.

## Disposition

Same as the parent screen: no candidate reached testability. Two of the three routes checked
here are structurally dead (ergodic: the conjugacy result itself forbids exact non-existence
conclusions; cluster-bound: already refuted with a computed counterexample-cluster in this
directory). The third (ladder-port) is not dead but has no content beyond
`attempt-density-rigidity.md`, which is already the deepest attempt on that axis. No new script
was written; no new computation gates were run, because none of the three routes reached a point
where a computation would test anything not already tested.
