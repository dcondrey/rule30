# A rank retaining the dual's running action

Date: 2026-09-24. A single all-word synthesis target for the unresolved
`011` branch. A successful proof would exclude that period-three necklace,
not all periods in P1.

The [existing residual-language rank](../p1-period2-invariant/RESULTS-TP3-011-SFT-RANK.md)
retains four states for avoidance of `01`, `11`, and `220`, together with
the zero-branch bit. That nonnegative additive class is already UNSAT and
is not tested again here. The source implementation and the catalog were
searched for action-aware and carry-aware versions across all problems.

There is a specific missing state worth retaining. For the inverse carry
generators in `period3_011_zero_tail_dual.py`, the section after a three-bit
action is determined by the output block `q`:

```
section = 0 if q<2, 1 if 2<=q<4, and 2 if q>=4.
```

Indeed the inverse section after one bit is 2 when the output bit is one;
when it is zero the section is 1 exactly if the preceding section was 2.
After two bits it therefore remembers just the last two output bits.
The three-bit running action is already part of the exact transition
relation, but was not part of the old rank's state.

For branch `d`, scan the input from action state `q=0` for `d=0` or `q=7`
for `d=1`, alongside the four-state residual-language automaton. The
registered rank class is

```
R_d(w) = constant[d]
       + sum weight[d, language_state, action_state, symbol]
       + terminal[d, final_language_state].
```

All rank coefficients must be nonnegative rational numbers. A rational
solution can be scaled to a nonnegative integer rank. The required decrease
is at least one for every residual-language word starting with `200` or
`202` that has two consecutive zero transitions, retaining both branch
choices and both fixed-prefix cases. The exact finite product tracks the
input and output language states and both running three-bit actions.
Difference-graph potentials express the universal path inequality.

The outcomes are fixed before solving: a feasible rational assignment must
pass every inequality exactly before it counts as a termination certificate;
an infeasible result must have an exactly checked rational Farkas witness
before it counts as an obstruction. A floating-point solver status alone
settles neither outcome. If this class fails, no larger action block,
lookahead, word-length census, or longer orbit test is part of this target.
