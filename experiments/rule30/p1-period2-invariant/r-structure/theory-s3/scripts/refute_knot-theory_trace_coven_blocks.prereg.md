# Pre-registration: Coven-style block subshifts for G

Written 2026-09-19, before the run.

Map: `f(x)_i = x_i XOR (x_(i+1) OR x_(i+2))` on `{0,1}^Z`, the mirror of `G`, same topological entropy.

Construction (Coven 1980, PAMS 78:590, lower bound, read as OCR through a summarizer): the aligned concatenations `X_S` of two `k`-blocks `S = {A, B}`, invariant under the map and conjugate there to a block map of positive entropy.

Search: every `k = 3..12`, every `p` with `2p <= k`, every unordered pair `A != B` of `k`-words. Put `psi(C, D) = f^p(CD)[0:k]`, which is defined because `f^p` of a length-`2k` word keeps `2k - 2p >= k` symbols. A hit needs `psi(C, D)` in `S` for all four `C, D` in `S`, and `psi` depending on `D`. Then `f^p` maps `X_S` into itself and acts there as a 2-block map on a 2-letter alphabet that is permutive in its right argument. That map has entropy `log 2`, so `h_top(f) >= (log 2) / p`. Every hit is re-verified independently by applying `f^p` to random long concatenations.

Consistency check that must hold: no hit with `psi(C, D) = D` and `p <= 6`, since such an `X_S` is a soliton set `G^p y = sigma^k y`, and F-pass E4 found those to have zero entropy for `p <= 6`.

Strong outcome: any verified hit. That proves `h_top(G) > 0`, the topological form of the S3 trace conjecture's parent statement.

Kill: no hit for any `k <= 12`. Then the aligned two-block construction fails for `G` at these sizes. This kill can fire; the `b = 11` trigger `00` overlaps itself, which is the case where Coven needs aperiodicity.

Not decided by this run: larger alphabets `|S| > 2`, non-zero alignment offsets, restricted (non-full) concatenation languages, `k > 12`.
