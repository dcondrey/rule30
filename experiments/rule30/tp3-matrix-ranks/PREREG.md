# Pre-registration: automaton-computed ranks for the period-three zero-tail duals

Date: 2026-10-07. Written before any computation in this directory.

## Objects

- `D_011`: the two-branch dual of `../period3_011_zero_tail_dual.py` (blocks 0, 7; prefixes 200, 202).
- `D_F`: the forced two-branch `001` dual of `../tp3-001-forced-phase/` (blocks 4, 6; prefixes 222, 212),
  whose termination on every finite word is the open lemma (M_F).
- Controls: the Rule 210 `011` dual (blocks 2, 3; prefixes 111, 111; proved mortal with lifetime at most
  `n+4` in `../tp3-termination-signature/`), and a dual of the same shape with a non-trivial immortal
  finite word, to be constructed.

## Sufficient condition (to be proved in RESULTS before it is used)

A rank `Phi(u) = alpha * M(u_1) ... M(u_n) * beta` over a semiring (max-plus, min-plus, or nonnegative
integers) together with simulation matrices `X_p`, indexed by the states `p` of the trimmed product of
the dual's three-bit running action with an input-domain DFA (and optionally a second running action
for a one-step lookahead), satisfying

- `M(e) X_(p') <= X_p M(s)` on every product edge `p -s/e-> p'`,
- `X_p beta >= beta` at accepting product states,
- `alpha M(P_d) X_(p_0(d)) <= alpha - 1` at the start of branch `d`,
- a lower bound `Phi >= 0` from fixed entries,

implies `Phi(D(u)) <= Phi(u) - 1` on the domain, hence termination.

## Hypotheses and kill criteria

- **H1 (transducer form).** The transducer description reproduces both duals exactly on every word through
  length 12. Kill: any mismatch; then nothing downstream is used.
- **H2 (positive control).** The engine finds a rank of some registered class (dimension at most 5, entries
  bounded) for the Rule 210 `011` dual. If it does not, the registered classes are declared too weak to be
  informative and every Rule 30 negative is reported as uninformative.
- **H3 (Rule 30).** Expected outcome: no rank is found for `D_011` or `D_F` in arctic, tropical or natural
  matrix classes of dimension 2 to 5 with the stated entry bounds. Prior: dimension-one ranks indexed by the
  running action are refuted exactly (`r30-tp3-running-action-rank-infeasible`), and the residual problem
  carries unbounded information (`r30-tp3-no-finite-exact-residual-quotient`).
  A found rank counts as a proof only if (i) an independent verifier with separate code re-checks the
  symbolic conditions in exact integer arithmetic, (ii) the decrease is checked by brute force on every word
  through length 16 using the wall-map side for lifetimes, and (iii) the same certificate's conditions fail on
  the immortal control. Failing any of these kills the claim.
- **H4 (factor counts, class a).** Linear functionals of factor counts of length 4 and 5, with prefix and
  suffix windows, admit no rank; expected certificate: exact Farkas infeasibility. An LP that is infeasible
  only in floating point is reported as such.
- **H5 (signature ranks, class d).** No weighted potential on the integer signature computed by a bounded
  transducer of the wall map decreases per macro. Reported at the budget reached.

## Labels

Every negative is labelled one of: **refuted with exact certificate** (LP Farkas witness checked in rational
arithmetic, or a finite exact obstruction), **bounded solver negative** (SMT/SAT UNSAT within stated entry
bounds), **unknown at budget** (timeouts, CEGIS non-convergence).

## Budgets

Single SMT/SAT instance: 900 s. Total compute: one working day on 10 cores. Word censuses: through length
16 for verification. Large intermediates outside the tree.
