# Pre-registration: directional-entropy reduction (F8), 2026-09-19

Written before any run of `refute_knot-theory_trace_directional.py`.

## Claim the run supports (proved in the doc, not by the run)
`G(y)_j = y_j XOR (y_(j-1) OR y_(j-2))`, `R = sigma G` (mirrored two-sided Rule 30, `R(y)_j = y_(j+1) XOR (y_j OR y_(j-1))`), `(sigma y)_j = y_(j+1)`.
Subadditivity for commuting maps and `h(T^2) = 2 h(T)` give
`2 h(R) = h(sigma^2 G^2) <= h(sigma^2 G) + h(G) <= 2 + h(G)`, so `h(G) >= 2 (h(R) - 1)`,
for topological entropy and for uniform Bernoulli `mu`. So `h(Rule 30) > log 2` implies the S3 trace conjecture.
The literature status of `h(Rule 30) > log 2` is checked separately (researcher pass); the run does not decide it.

## Run F8 (exact, no sampling)
For `n = 1..13`, exact uniform-measure block entropies `H_n` of
- (a) R's width-1 column (control: `H_n = n` exactly, R is permutive in `y_(j+1)`),
- (b) R's width-2 column `(c_(-1), c_0)`,
- (c) G's width-1 column, the cell-0 trace (control: must reproduce F6's sampled `h_12 = 0.675` to within sampling error, and E1's `W(T)` as the support size),
- (d) `sigma^2 G`'s width-2 column (control: `H_n = 2n` exactly).
Reported: `h_n = H_(n+1) - H_n` for each, and `d_n = 2 (h_n(b) - 1) - h_n(c)`.
Also topological: support sizes `N_n` of (b), the width-2 column word count of Rule 30.

## Outcomes
- Controls (a), (c), (d) fail: the script is wrong; nothing else is reported.
- **Route kill:** `h_n(b) - 1 < 0.05` at `n = 12` and still falling. Then `h(R) > 1` is at best a thin margin and the reduction is a restatement, not a lever. Record as a killed route.
- **Route alive:** `h_n(b) - 1 >= 0.05` at `n = 12`. The reduction moves the target to a named, literature-searchable statement about Rule 30 itself. Still an estimate, not a bound.
- `d_n` is reported but decides nothing: both `h_n` sequences decrease to their limits at unknown rates, so no finite `d_n` confirms or refutes the inequality. A `d_n` far above 0 at every `n` with no downward trend is flagged as a possible error in the proof, to be re-checked by hand.
