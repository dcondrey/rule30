# Pre-registration: closed block alphabets with offset for G

Written 2026-09-19, before the run. Extends `refute_knot-theory_trace_coven_blocks.prereg.md` (F10), which found no two-block set at offset 0 for `k <= 12`.

Map: `f(x)_i = x_i XOR (x_(i+1) OR x_(i+2))`, the mirror of `G`, same topological entropy.

Construction. Fix a block length `k`, a set `S` of `k`-words, a time `p >= 1` and an offset `0 <= s < k`. `X_S` is the set of aligned concatenations of words of `S`. Output bits `s .. s+k-1` of `f^p` read input bits `s .. s+k+2p-1`, which lie in `W = ceil((s+k+2p)/k)` consecutive blocks. Put `Phi(C_0..C_(W-1)) = f^p(C_0..C_(W-1))[s : s+k]`. `S` is closed when `Phi` maps `S^W` into `S`. Then `sigma^s f^p` maps `X_S` into itself and is conjugate there to the cellular automaton `Phi` on `S^Z`. Since `sigma^(sk)` is the block shift `beta^s` on `X_S`, `f^(pk)` acts on `X_S` as `beta^(-s) Phi^k`, and `h_top(f) >= h(beta^(-s) Phi^k) / (pk)`.

Entropy certificate (standard, Hedlund): a cellular automaton with neighbourhood `[l, r]` that is permutive in `r > 0` has `h_top >= r log|S|`; symmetrically permutive in `l < 0` gives `h_top >= -l log|S|`. With `Phi`'s effective neighbourhood `[a, b]` inside `[0, W-1]`, `beta^(-s) Phi^k` has neighbourhood `[ka - s, kb - s]` and inherits permutivity at the extremes. A certified hit therefore proves `h_top(G) >= (kb - s) log|S| / (pk)` (right-permutive) or `(s - ka) log|S| / (pk)` (left-permutive).

Permutivity is tested literally: right-permutive means that for every fixed tuple of the first `W - 1` blocks, `C_(W-1) -> Phi` is a bijection of `S`; left-permutive the same for `C_0`. Depending on a block is not enough and does not certify. Block 0 is always read (bit `s` lies in it), so `a = 0` and the left certificate is exactly `s log|S| / (pk)`, zero at `s = 0`. At `s = 0` only right-permutivity can certify. Bitwise `f` is not permutive in its far coordinate, so a right-permutive hit would have to come from injectivity on a small `S`.

Search: `k = 2..12`, every `s` in `0..k-1`, every `p >= 1` with `W <= 3`, closed sets with `2 <= |S| <= 4`, excluding the set of all `k`-words at `k = 2` (closed trivially, `X_S` is the whole space; added after the first control run tripped on it, before any `G` result was seen). Exact, by closure: every closed `S` contains the closure of each of its elements, so each element `A` has `|cl{A}| <= 4`, which in turn needs `A`'s orbit under `d(A) = Phi(A, .., A)` to have at most 4 elements (vectorized prefilter). Closed sets are then the closures of unions of these small closures, capped at 4; the closure of a union is recomputed, since `Phi` on mixed tuples makes new words. The log records, per `(k, s, p)`, the prefilter pool, the number of distinct small singleton closures, and the number of unions closed. Every closed set found is re-verified independently by applying `f^p` bit by bit to random long concatenations and reading blocks at offset `s`.

Controls that must pass: (1) the vectorized `Phi` agrees with direct bitwise `f^p` on random windows at every `s` in `0..k-1`; (2) on Coven's map `x0 + x1 (1 + x2)` the search recovers F10's hit `{10, 11}` at `k = 2, p = 1, s = 0` and certifies it; (3) on the same map, the pairs of those blocks, a 4-word set at `k = 4`, come out closed at both `s = 0` and `s = 2`, which exercises the offset window and the `|S| = 4` path.

Strong outcome: any certified closed set. That proves `h_top(G) > 0` by a finite check.

Weak outcome: closed sets with `|S| >= 2` whose `beta^(-s) Phi^k` is not certified by permutivity. Reported with their rule tables; entropy undecided.

Kill: no closed set with `|S| >= 2` for any `k <= 12`, `s`, `p` with `W <= 3`. Then the full-language block construction fails for `G` at these sizes, including offsets and alphabets up to 4. This can fire; F10 already fired on the `|S| = 2`, `s = 0`, `W = 2` slice.

Not decided by this run: restricted (non-full) concatenation languages over `S`, `|S| > 4`, `W > 3`, `k > 12`.
