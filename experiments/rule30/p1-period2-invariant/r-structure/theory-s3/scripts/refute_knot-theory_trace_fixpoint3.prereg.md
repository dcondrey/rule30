F7 pre-registration, 2026-09-18, before any run.
Question: does some set S of forbidden legal 3-blocks, keeping all 7 legal 2-blocks, give a restriction Y_S whose
greatest game fixed point stabilizes (X_n = X_(n+1) for some n <= 12) with h(e) > 0?
Scale: 17 legal 3-blocks; 6624 nonempty S keep all 2-blocks (15 singletons ... 36 of size 9).
Prunes (sound): h(e(Y_S)) = 0 => dead; gfp(Y_S) subset of gfp(Y_S') for S' subset S, so S' dead (empty or
stable with h(e)=0) => S dead.
Positive: a stable family with 0 < h(e) <= 0.7726 (the X_11 bound). Certifies h(trace) >= h(e) > 0, contingent on the
doc's reverse inclusion (closed family subset of X*, e(X*) words are OR words); cross-check sampled e-words with z3 is_or_word.
Kill: no stable positive family among all 6624. Then finite 3-block restriction is dead like 2-block; next move is NOT 4-blocks.
Unresolved (not stable by n=12 or state cap hit) reported as such, never counted as kill or positive.
