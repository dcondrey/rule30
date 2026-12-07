# The one-time trace of the driven left half-plane: a word-independent target and what it is not

Dated 2026-10-03. Setting: the Rule 30 left half-plane LHP(L, w), positions `j <= -1`, boundary
`x_0(t) = w(t)` with `w` periodic of period `p` and not all zero, finite left row `L`. At a one-time
(`w(t) = 1`) the OR masks the right neighbour, so the centre-cell rule forces column -1 from the
left half alone: `l(t) = 1 XOR w(t+1)`. If that one-time pin fails for every finite `L` and every
such `w`, no nonzero finite row has an eventually periodic centre column (strong P1). This is
left-only and word-independent; the catalog holds it only per word, as (L1) at period two and as
the fair-coin measurement at period four. Nothing below proves it.

## 1. The pin's value is not what matters

**For Rule 30 no per-phase-constant one-time target is realizable, while Rule 210 realizes some
forever.** For the drives 01, 10, 011, 0111, 0011, 0001, 01011 and 00111 and every assignment of a
constant to each one-time phase, the rows of width at most 14 matching the target at the first `n`
one-times were counted (`target_survey.py`). Under Rule 30 every target, the pin's included, has an
empty fibre by `n = 28`. Under Rule 210 the targets 0 at 01 and 10 (128 rows), 0 at 0001 (2,048 rows)
and the pin 01 at 0011 (192 rows) keep their fibres unchanged through `n = 84`: the survivors are the
checkerboard rows, on which Rule 210 acts as Rule 90 and the constrained cells vanish identically.
So the right word-independent statement is stronger than the pin: the one-time trace of column -1
of a finite Rule 30 left half-plane is never eventually `p`-periodic, and the mechanism that defeats
it in Rule 210, an invariant family on which the rule is additive and the constraint is identically
satisfied, must be shown impossible for Rule 30.

## 2. The trace does not separate rows, and the pin dies at the counting bound

**Left rows do not separate under the one-time trace; most sit in permanent clusters.** At width 14
the 16,384 rows fall, by `n = 28` and unchanged through `n = 112`, into 7,410 distinct traces at 01
(largest cluster 14 rows), 8,556 at 011, 8,948 at 0111 and 3,397 at 0001 (largest cluster 33), with
88 to 98 percent of rows in clusters of size two or more (`trace_clusters.py`). So injectivity of
the one-time trace is false, and a proof cannot proceed by recovering the row from its trace.

**Across every primitive necklace of period 2 to 5, all phases, widths 6 to 18, the pin kills every
row within a bounded distance of the counting bound, but not by exact halving and not by a bounded
kill ratio.** With free bits `W - 1` and `n` constraints imposed, `log2(survivors) - (W - 1 - n)`
stays between -5 and 6.4 at every width, with no trend (`pin_halving.py`, `pin_ratio.py`). Every
word has constraints that kill no surviving row while rows remain, and exact halving stops one to
ten constraints before the bound. The counting law is a conjecture with a universal constant: at
most `2^(W - n + C)` rows of width `W` survive `n` one-time constraints, `C` about 6, for every `w`.

## 3. The left diagonal family, for the record

Diagonals from the left edge, `E_k(t) = x_(k-t)(t)`, obey `E_k(t+1) = E_(k-2) XOR (E_(k-1) OR E_k)`
and hence the reset law `E_k(t) = 1 XOR parity(E_(k-2) on [t', t-1])` with `t'` the last time
`E_(k-1) = 1` (checked on 20,000 cells). Their eventual periods are powers of two that double only
across an eventually zero `E_(k-1)`, at `k = 3, 8, 29, 400` for the lone seed, with period 16 through
`k = 4000`; the periodicity front moves left at speed 0.245 (`left_family.py`). This is Jen 1986
Corollary 4 and Rowland 2006 section 5, already cited in the diagonal-periodicity document, and it
constrains nothing about the centre or the pin: fixed diagonals are eventually periodic under an
arbitrary drive, and the pin reads a new diagonal at every step (`reset_audit_check.py`).

## 4. Under the drive 01 the pinned rows form a Cantor set, and no decimation of column -1 is periodic

**Pin forever under 01 is a condition on the two wall cells at even times, and it determines every
even-position cell from the odd ones.** With `w(t) = t mod 2`, the pin `l(2k+1) = 1` reads
`x_(-2)(2k) XOR x_(-1)(2k) = 1`. The condition at block `m` is permutive in cell `-(2m+2)` of the
time-0 row, so the even cells `e_i = x_(-2i)` are forced by the odd cells `o_i = x_(-(2i-1))`: for all
1,024 odd prefixes of length 10 (zero beyond) the forced even cells to depth 60 are unique at every
step (`forced_even.py`, `forced_even_fast.py`). The pinned left rows are therefore a closed set
parametrized by `{0,1}^N` through the odd cells, invariant under two time steps, and a finite pinned
row would be a point of it whose odd and even sequences are both eventually zero. The alternating row
`...10101`, odd cells zero and even cells one, is a fixed point of the two-step map and lies in the set;
it is the only eventually periodic forced tail among the 1,024 (four prefixes reach it). No forced tail
is eventually zero. The forced tails are not locally determined: a flip of the first odd cell leaves
230 of 1,024 tails unmerged to depth 60, and the 1,024 prefixes produce 245 distinct tails from depth
30 on, so about eight bits of the prefix persist indefinitely.

**No periodic target on any time phase of column -1 is realizable under 01, for Rule 30.** Over the
rows of width at most 14, every pattern of period at most 3 on the odd times, every such pattern on the
even times, and every pattern of period at most 4 on all times has an empty fibre by the 28th sample
(`decimation_survey.py`). Under Rule 210 exactly one survives, the constant 0 on odd times, carried by
the 128 checkerboard rows. The conjecture this supports, word-independent and stronger than the pin:
for a finite left row under a periodic drive with a 1, column -1 restricted to any arithmetic
progression of times is not eventually periodic. The left half-plane theorem is its all-times case,
and its proof, periodicity inherited leftward by the inverse rule, needs two full adjacent periodic
columns and does not apply to a decimation.

**Finite odd support does not make the even-time trace periodic, so the left half-plane theorem cannot
finish the drive 01 by itself.** A finite pinned row would be a point of the pinned set with eventually
zero odd cells; if every such point had an eventually periodic even-time trace `b_k = x_(-1)(2k)`, the pin
would make column -1 eventually periodic and the theorem would exclude it. For the 256 odd prefixes of
length at most 8 (zero beyond), the trace to `k = 88` is eventually periodic only for the four whose forced
tail is the alternating row, where it is eventually 0; the other 252 show no period up to 12 over their
last 30 values (`even_trace.py`). So the localization gap is real: the theorem's irregularity can sit
entirely on the drive's zero phase while the one phase stays pinned, as it does on these infinite rows.

**Two failed shortcuts, for the record.** The two-step map on the pinned set is not the elementary
automaton `o_i -> o_(i+1) XOR (NOT o_i AND o_(i-1))` on odd cells (1,996 of 6,300 cells disagree,
`odd_cell_map.py`). A potential fitted by Z3 in `../p1-period2-invariant/z3_active_core_invariant.py` to
137 sampled active-core transitions decreases by exactly 1 on every forced transition through `n = 26`
(5.3 million states), but each such transition appends exactly one symbol, so the potential plus the
word length is conserved, the trivial rank minus-length passes the same checks, and its minimum
`100 - 2n` on the alternating word `(21)^n` is negative from `n = 51`: finite decrease verified, ranking
certificate invalid, mortality and period two unchanged (`z3_rank_audit.py`).

## Reproduction

```
uv run --offline --no-project --with numpy python pin_halving.py 12
uv run --offline --no-project --with numpy python pin_ratio.py 18
uv run --offline --no-project --with numpy python trace_fibres.py 14
uv run --offline --no-project --with numpy python trace_clusters.py
uv run --offline --no-project --with numpy python target_survey.py
uv run --offline --no-project python forced_even_fast.py 10 60
uv run --offline --no-project --with numpy python decimation_survey.py 14
uv run --offline --no-project python even_trace.py 90
uv run --offline --no-project python odd_cell_map.py
uv run --offline --no-project python z3_rank_audit.py 26
```
