# Pre-registration: Nerode residuals of the pooled run language `L_m(c)` on the source side

Date: 2026-09-16, written before the run. Script: `source_residuals.py`.
Origin: panel rank 4 of the 2026-09-16 RW-alpha panel ("fixed-run regularity
of the pooled source language"), judged not to bear on `(RW-alpha)` and not
run. It is run here for a different purpose: a no-go statement, that the run
language has no finite-state description, needs this measurement first.

## Objects

`W in {1,2}^*`, `rho_c(W)` the wide-grammar run of `seam_history_inheritance.run`
at scale `n = |W|` (cut pinned at depth `|W|`, continuation hard-core across
the junction). Pooled language, all scales together:

```text
L_m(c) = { W in {1,2}^* : rho_c(W) >= m },   m = 1, 2, 3,  c = 2, 3.
```

Residual signature of a prefix `u` of length `p`: the bit vector
`v -> [uv in L_m(c)]` over all binary suffixes `v` with `1 <= |v| <= q`.
`S_m(p)` is the number of distinct signatures among the `2^p` prefixes.
Ceiling: `E(p)`, the number of distinct `Endpoint` states `(column, diagonal)`
after `p` symbols. Regular control: the same signature count for hard-core
membership (`uv` has no `11`), which must be at most 3 at every `p`.

## Statement under test

`(REG-m)`: `L_m(c)` is regular, so its Myhill-Nerode right congruence has
finitely many classes and `S_m(p)` is bounded in `p`.

## Kill of `(REG-m)`, per `(m, c)`

`S_m(p)` still increasing at the largest `p` run, with `S_m(p_max) >= 2 S_m(p_max - 3)`
(no plateau over four consecutive `p`) and `S_m(p_max) >= 0.25 E(p_max)`: the
residuals track the retained state. A fired kill is finite evidence of
non-regularity, not a proof; the proof obligation it sets is a separation
lemma (distinct reachable endpoint states are separated by some suffix), which
is the object of the no-go attempt. Non-regularity of `L_1` does not transfer
to `L_m`, so each `m` is reported on its own.

## Expected outputs

`(REG-m)` true: `S_m(p)` rises then plateaus for three consecutive `p` while
`E(p)` keeps growing (about `1.77^p`). False: `S_m(p)` grows geometrically at a
constant fraction of `E(p)`. Control `<= 3` throughout or the harness is wrong.

## Parameters and cost

Wide grammar, `p = 4..11`, `q = 9`, all words of length at most 20 through the
shared trie once, `rho` capped at 3 per word and tail. About 2 M trie nodes,
a few minutes single core.
