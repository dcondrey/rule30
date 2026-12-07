# Pre-registration: exact dictionary between the forward form and the endpoint form

Date: 2026-09-16, written before the run. Script: `forward-boundary/dictionary/dictionary.py`.
Report: `RESULTS-FORWARD-ENDPOINT-DICTIONARY.md`.

## Hypothesis (D)

The endpoint triangle `T[u][d]` of `RESULTS-PSI-ANCESTRY-LAW.md` section 1 (`T[u][-u-1] = e_u`,
`T[u][-u] = e_u XOR 3`, `T[u][d] = CONE[T[u-1][d-1]][T[u][d-1]]`) is the pinned left
half-plane reconstructed from `rho` by left-permutivity, read in a fixed affine coordinate
change: there are integers `(alpha, beta, gamma, alpha', beta', gamma')` and a fixed pair
reading (two adjacent cells, horizontal or vertical, in a fixed order) such that for every
binary endpoint `e` of length `<= 10`, every `u` and every `d`, `T[u][d]` is that pair of
cells of the half-plane with column `-1` equal to `l_t = 1 - rho_(t/2)` at even `t` and `1`
at odd `t`, at `(t, i) = (alpha u + beta d + gamma, alpha' u + beta' d + gamma')`.
The dependency cone `T[u][d] <- e_((u-d-1)/2 .. u)` predicts `t = u - d - 1`,
`i = -(u + d + 2)` up to constants; the carry alphabet of `RESULTS-CARRY.md`
(`c' = c XOR (a OR b)`, `d' = d XOR (c OR a)`, boundary symbol `3 = (1,1)` the odd-time
pair `(l_t, c_t) = (1, 1)`) fixes the pair reading.

Under (D), the consequences to state and verify:

1. The H-forcing at depth `n` (`Q_n(W)_j` chosen so `H(T[n+j][n]) = 1`) is one cell on a
   fixed line parallel to the support edge being a fixed value; say which cell and value.
2. `cut_j = c` is an explicit two-cell condition on that line; say which.
3. `run_c(W)` (`seam_history_inheritance.run`, wide grammar) equals an explicit forward
   statistic of the configuration determined by `W`; state it and verify on all hard-core
   `W` of length `<= 10`, both `c`.
4. Reconciliation: the forward census's `free(w)` and the archive's `D_n(c)` in one
   coordinate system: the same statistic, or two different ones, and if different what
   each measures. This is required before any claim transfers between the two forms.

## Kill

No `(alpha, ..., gamma')` with `|alpha|, |beta|, |alpha'|, |beta'| <= 2`, `|gamma|, |gamma'| <= 4`
and no pair reading reproduces `T` on all binary endpoints of length `<= 8`. Then the
triangle is not a plain relabeling of the half-plane and the report says what it is
instead (for instance a pair of a cell and a carry), with the first mismatch.

## Expected outputs

The coordinate change, the pair reading, the four consequences with their exhaustive
checks, and the reconciliation. This is a dictionary, not a step on `(PT2)`.

## Cost

Seconds to a minute; exhaustive over `2^8` to `2^10` endpoints and `2^13` seeds.
