# Every first return at the 0111 wall widens the row

Dated 2026-10-06. Source: an external note of 2026-10-06; the lemma is re-derived here and checked by
`check_return_width.py` (`return_width_checks.json`).

**Every complete first return to H at the 0111 wall adds at least eight cells, so the return graph is acyclic but a
rank proving settling must decrease while the row grows.** Encode the right row as an integer `y` (cell `j` in bit
`j - 1`) and put `lambda(y) = bit length of y`. One update with boundary bit `b` is
`U_b(y) = ((y << 1) | b) ^ (y | (y >> 1))`. The first term has its highest one at bit `lambda(y)` and the second has
none above bit `lambda(y) - 1`, so that bit cannot cancel and `lambda(U_b(y)) = lambda(y) + 1` for every `y > 0`.
For `G = U_1 U_1 U_1 U_0`, `lambda(G^k(y)) = lambda(y) + 4k`. With `H = {y : y mod 32 in {8, 16, 24}}` and
`G(y) mod 2 = 1_H(y)`, an H-state maps to an odd row, which is not in H, so a first return `h -> h'` takes
`tau >= 2` blocks and `lambda(h') = lambda(h) + 4 tau >= lambda(h) + 8`. Hence no complete row is visited twice and the
return relation has no cycle, but an infinite chain of ever wider rows is not excluded. A well-founded rank
`rho : H -> W` must satisfy `rho(h') < rho(h)` on every first return while the physical state widens by `4 tau` cells;
it cannot count cells, elapsed time or the size of the causal cone, and history-dependent annotations need an explicit
initialisation and update law. Checked: the width law for every `y < 2^16` and both boundary bits, the trigger
identity for every `y < 2^16`, and 665 returns from H-states below `2^12` (each `tau >= 2`, minimum 2 attained). The
structure that a completed return irreversibly consumes is not identified.

## Reproduction

```
uv run --offline --no-project python check_return_width.py
```
