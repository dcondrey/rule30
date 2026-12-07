# Bad events at the 0111 wall: a relay-buffer theorem and the shape any finite-seed budget needs

Dated 2026-10-02. Setting as in `../safe-invariant/RESULTS.md`: the 0111-driven right half-line,
rows as integers with bit `j - 1` = `x_j`, `G` four updates from the zero phase. A bad event is
a block `k` with `b_k(y) = x_1(4k) = 1`. Settling of every finite seed, the statement that would
exclude `0111` as an eventual centre column, is the same as finitely many bad events for every
finite seed. The safe-invariant work certifies the regimes that follow settling; this document
works on the transient, the step those certificates do not supply.

## 1. The relay-fault identity

**Prepending the relay block `P = 0100110` commutes with `G` unless the inner row has a bad
event, and then it damages the block and three inner cells in one of four ways.** With
`E(y) = 50 + 128 y`, which prepends `P`, every finite `y` satisfies `G(E(y)) = E(G(y))` if `y` is
even, and `G(E(y)) = 90 + 128 (G(y) XOR q(y))` if `y` is odd, with `q = 5` for `y = 9 mod 16`,
`7` for `y = 17 mod 32`, `4` for `y = 15 mod 16` with `y AND 48` nonzero, and `6` otherwise.
Iterated, `G(E^m(y)) = E^(m-1)(G(E(y)))` for `m >= 1`, since every `E(z)` is even. The identity
is local: `P`'s last cell runs `0,1,1,1`, so at the one phases its OR ignores the inner row and at
the zero phase it reads the inner `x_1`; when that is 0 the concatenation is exact, and when it is
1 the discrepancy starts at cell 7 and reaches only cells 4 to 10 in the remaining three updates.
So `y mod 256` decides the identity, and `relay_fault_check.py` checks every `y < 2^20`. The
identity was proposed in an external note on 2026-10-02 and is checked here independently.

## 2. Leading relay layers absorb a seed's bad events

**For every `z < 2^24` and every `m >= 0`, the seed `P^m z` has finitely many bad events, and
none once `m >= F(z)`, where `F(z) <= 13`.** Define the absorbed process `v_0 = z`,
`v_(k+1) = G(v_k)` for `v_k` even and `90 + 128 (G(v_k) XOR q(v_k))` for `v_k` odd, and let `f_k`
count the odd `v_i` with `i < k`. By the identity, `G^k(P^m z) = P^(m - f_k) v_k` while
`f_k <= m`, and `b_k = 0` while at least one layer remains: each fault of the inner row costs one
layer and never reaches the wall. If the absorbed process enters a closed zero-safe set `A`
(`lift(S20)` or some `C_j`) after `F` faults, it stays there and has no further faults, and
`P.A` is again closed and zero-safe, so `P^m z` has no bad event at all for `m >= F`. The finitely
many `m < F` are simulated to certified entry. `dev_relay_buffer.py` runs this for all `2^24`
values of `z`: every absorbed process enters by block 172, `F` reaches 13 (16 seeds), and every
`P^m z` with `m < F` enters by block 241. For 513,046 of the 940,566 values `z < 2^20` with
`F >= 1`, `P^F z` is not certified at block 0, so the theorem covers seeds that begin in a
transient. `relay_buffer_check.py` re-checks it with separate code on 3,064 seeds and every
`m <= F + 3`.

**The mechanism uses the OR, and Rule 90 has nothing like it.** Under Rule 90 with the same
drive no block relays the drive to an inner row (none up to length 14, by `dev_relay_words.py`):
the inner row's first cell feeds back at every phase, where in Rule 30 the relay's last cell is 1
at the one phases and masks it. For Rule 30 the only relays up to length 16 are `P` and `PP`. As
a control, under Rule 90 with this drive the zero seed has `x_1(4k) = floor(log2 k) mod 2`
(checked for `k < 2^15`), so it has infinitely many bad events.

## 3. What any finite-seed budget has to look like

**Bad events are sparse and locally constrained, so a budget is an entry-time bound up to a
factor of two.** Over `n` blocks, `b` depends only on cells `1..4n - 3`, so enumerating those
prefixes is exact (`local_words_check.py`): two consecutive bad blocks never occur, the six-block
word `010001` never occurs, and no six consecutive blocks hold more than three bad events. Hence
a seed with certified entry at block `e` has at most `ceil(e / 2)` bad events. A row whose first
20 cells are zero never has one, since the zero prefix is in `S20`.

**The worst bad-event count grows about linearly with width, and quiet stretches last over 70
blocks.** Exhaustively over every seed of width at most 26 (`adv_budget.py`), the largest count
`N` is 2, 8, 10, 17, 19, 30, 31, 35, 36, 37 and 43 at widths 1, 4, 7, 11, 15, 17, 20, 21, 24,
25 and 26, between 1.6 and 2 times the width; 921 seeds have `N` above their width and 159,854
above their number of ones, so no rank bounded by width or by ones works, and ranks built on them
fail at the seed 1. The mean stays near 2.8 at every width. The longest quiet gap followed by
another bad event grows from 36 blocks (width 14) to 74 (width 26), and the latest bad event is
at block 243. A rank `R` with `R(G(y)) + b_0(y) <= R(y)` must exceed `N(y)`, ignore everything
behind a zero 20-cell prefix, and stay level through those quiet stretches. Under Rule 90 the
count diverges for every seed tested, driven by the drive rather than the seed.

**Three natural lemmas are false.** Prepending a relay can raise the count: `N(4) = 2` but
`N(P.4) = 7`, with 1,397 failures below `2^13`. Most bad events happen with no relay layer to
spend: 88.5 percent of the faults at width 12 occur at layer count 0. Bad events do not stop
repeating a fixed-window wall state: the longest common wall prefix of two bad-event rows in one
orbit grows with width (2, 4, 10, 12, 13, 14, 24, 29, 30 at widths 2 to 16), so a fixed-window
non-reuse argument cannot work, as it would also have to fail for Rule 90.

## 4. What remains

**The open case is the row with no leading relay.** There the wall itself plays the relay's part
and a bad event changes nothing on the wall side, so a proof must charge the inner row. The
relay-buffer theorem reduces `P^m z` to its absorbed process, and the obligation that every
absorbed process enters a certified set is a statement of the same kind as the main one. No
explicit rank, shortening relation or non-reuse theorem is known.

## Reproduction

```
uv run --offline --no-project python relay_fault_check.py
uv run --offline --no-project python dev_relay_buffer.py 24
uv run --offline --no-project --with numpy python relay_buffer_check.py
uv run --offline --no-project --with numpy python local_words_check.py
uv run --offline --no-project --with numpy python adv_budget.py 26
uv run --offline --no-project python adv_rule90.py
uv run --offline --no-project python dev_relay_words.py
```
