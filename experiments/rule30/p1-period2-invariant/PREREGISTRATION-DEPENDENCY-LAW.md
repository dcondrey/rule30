# Pre-registration: the single-flip dependency sets D_j through the column transducer

Date: 2026-09-16, written before the run. Scripts and logs: `charge-injection/dependency-law/`.
Report: `RESULTS-DEPENDENCY-LAW.md`.

## Objects

`RESULTS-PSI-ANCESTRY-LAW.md` section 4: column `u` of the triangle is the output of the
Moore machine with state `(h, F) = (H_u(d), E_u(d))`, input the quotient
`(a, b) = ([T[u-1][d] == 0], [Lo(T[u-1][d]) == 0])` of column `u-1`, step
`h' = h XOR 1 XOR a`, `F' = F XOR (h AND b)`, initial `(1 - H(e_u), 0)` at `d = -u`.
In `(H, E)` coordinates of the previous column, `a = (1 - H') E'` and `b = H' XOR E'`.
`D_j(W) = {i < n : flipping W_i changes cut_j}` with `cut_j = T[n+j][n]` and the forced
prefix `Q[:j+1]` held fixed (`RESULTS-CHARGE-INJECTION-PROBE.md` section 1).

## Claims to derive, each U-level with an exhaustive check on all binary W, n <= 10

(P1) First-column propagation: flipping `e_i` (`1 <-> 2`, which flips `H(e_i)` and keeps
`E(e_i) = 0`) flips `H_i(d)` at every depth `d >= -i` and flips `E_i(d)` iff
`beta_i(d) = #{d' in [-i, d) : Lo(T[i-1][d']) = 0}` is odd. Consequently column `i`'s
quotient letter `b` flips exactly where `beta_i` is even, and `a = (1-H)E` becomes
`H (E + beta)`.

(P2) Whatever exact statement about the propagation into columns `i+1 .. n+j` can be
proved uniformly; at minimum, that `H_{i+1}(d)` changes by the parity of the number of
`a`-changes in column `i` above depth `d`.

## Question under test

(Q) Is there a step-by-step mechanism by which forced step `j` depends on a `2`-token that
steps `0 .. j-1` did not need? Candidate laws, each tested exhaustively on all hard-core
`W`, `n <= 16`, both `c` (reuse the per-step `D_j` from the logs where they exist):

- (L-fresh) for every `j < run`, `D_j` contains a `2`-position outside `D_0 u ... u D_(j-1)`.
- (L-nested) `D_j cap {2-positions}` is not contained in `D_(j-1) cap {2-positions}`.
- (L-order) the greedy oldest-unused rule's failures at `n = 17, 18` are repaired by a
  fixed alternative order (newest-first within `D_j`, or by `|D_j|` ascending); if no fixed
  order saturates, say so.

## Kill

(L-fresh) fails on a word whose maximum matching still saturates: then the injection
exists only globally (Hall) and no step-by-step "new token" argument of this shape exists.
The report states this obstruction with the witness and stops; it does not rename the
mechanism and retry.

## Expected outputs

(P1) proved and checked; (P2) as far as it goes uniformly; the verdict on (Q) with the
witness or the law. The deliverable is a proof or an explicit obstruction, not a larger
table. `RW`, `(SEP)`, `(PT2)` untouched either way.

## Cost

Minutes; the `D_j` at `n <= 16` are recomputed once (about 4 min, as in the probe).
