# The running-action additive rank is infeasible

Date: 2026-09-24. Status: **exact obstruction to the registered rank class;
the `011` period-three branch and P1 remain open.**

## 1. The class tested

The [scope](SCOPE.md) fixes a nonnegative rational additive rank that retains
the branch, the four-state residual-language automaton, and the running
three-bit action of the inverse carry transducer. The input language avoids
`01`, `11`, and `220`; the two fixed prefixes are `200` and `202`.
Constants and final-language-state terms are included. Every word with two
successive zero transitions must decrease the rank by at least one.

This extends the earlier language-state rank by retaining the running
action. The section after a three-bit action with output block `q` is 0
for `q<2`, 1 for `2<=q<4`, and 2 otherwise. The exact product graph keeps
the input and output language states and both running actions. Each of
the eight prefix/branch cases has 192 useful states.

## 2. Exact infeasibility certificate

The universal path constraints, expressed using free graph potentials,
give 1,658 variables and 3,738 inequalities `A x <= b`, including
nonnegativity of the rank coefficients. The saved
[certificate](certificate.json) has 258 nonzero rational multipliers and
satisfies, in exact rational arithmetic,

```
y >= 0,       A^T y = 0,       b^T y = -1.
```

A feasible assignment would therefore imply `0 <= -1`. This rules out
every rank in this specified class, at every word length; it is not merely
a failed floating-point search or a bounded word census. The model digest
is `19bf40e611dbeb78580f26e6d8e2741f9ee7e4fb3a1acc1b9ebde447a0f79fcb`.

The checker rebuilds the finite inequality system and checks the retained
witness with `Fraction`. The certificate-only invocation exits zero:

```
uv run --no-project python -B experiments/rule30/tp3-action-rank/action_rank.py \
  --verify experiments/rule30/tp3-action-rank/certificate.json
```

This invocation does not call the optimizer or repeat a trajectory test.
The graph-to-all-word rank interpretation is a written argument, not a
Lean formalization.

## 3. Remaining obligation

The certificate does not show an immortal residual word and does not
exclude the center necklace `011`. It excludes only the registered
nonnegative additive formula. A mortality proof needs an invariant or
well-founded quantity outside this class, with the actual transition and
language constraints retained. No larger action block, longer orbit
census, or further rank class is tested here.
