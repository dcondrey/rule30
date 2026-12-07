# The forced phase-zero pin and the period-three centre word 001

Date: 2026-10-07. Pre-registration: `PREREG.md` (written before any computation here).

Status: **the strengthened schedule is proved and it shrinks TP3-001 to a one-free-phase target of the same
kind as TP3-011, without closing it. A Rule 210 control theorem is proved.** No period-three exclusion for
Rule 30 is claimed.

Scripts (each has a usage line in its docstring):
- `genuine.py`: genuine diagrams. Writes `genuine.json`.
- `cascade.py`: exact SAT pin cascade. Writes `cascade.json`.
- `census_forced.py`: wall-map censuses. Writes `census-forced-24.json` and `census-forced-28.json`.
- `dual_forced.py`: restricted dual, lexicographic closure, rank LP and residual census. Writes
  `dual-forced-certificate.json`.
- `cones.py`: SAT right cones, both rules. Writes `cones.json`.
- `rightwords.py` and `joint.py`: the right half's phase-1 sample language and the semi-coupled census.
  They write `rightwords.json` and `joint-16-22.json`.
- `rule210_columns.py`: the Rule 210 column recursion. Writes `rule210-columns.json`.
- `verify.py`: an independent re-check with explicit cell lists and exhaustive cone enumeration, plus tamper
  controls. Writes `verification.json`.

Conventions follow `../tp3-termination-signature/`. Bit `j` of the wall-map integer `x` is cell `-(j+1)`.
Rule 30 acts by `H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR c(1-low(x))`. The pin is
`c(t+1) = x_(-1)(t) XOR (c(t) OR x_1(t))`. Right rows use the encoding of `../walls-period-3-4/`.

## 1. Which dual coordinate the forcing pins (proved; checked on genuine diagrams)

**Theorem 1 (strengthened 001 schedule).** Let a finite Rule 30 configuration have centre column
`c(t) = (001)((t - T0) mod 3)` for all `t >= T0`, with `T0` chosen so that `c(T0) = c(T0+1) = 0`. Then for
every `k >= 8`, with `t = T0 + 3k`:

```text
x_(-1)(t)   = 0,
x_(-1)(t+1) = 1 XOR x_2(t)   (= 1 XOR e_k, the right half's phase-1 sample),
x_(-1)(t+2) = 1.
```

In the wall map this is the pin schedule `(0, *, 1)` on `low(x)` at macro positions 0, 1, 2. In the
four-branch dual of `../tp3-001-dual/`, the phase-0 parity `d0` equals `x_(-1)(T0+3k)` and is 0. Only the
branches `00` (block 4, prefix `222`) and `01` (block 6, prefix `212`) remain.

*Proof.* Take `k >= 8`.
- The right half evolves from the centre column alone, and from `T0` its drive is `001` from phase 0. By
  the phase-zero forcing theorem (`../walls-period-3-4/RESULTS.md` section 2.2), `x_1(t) = 0` and
  `x_1(t+1) = x_2(t)`.
- At `t`, `c(t) = c(t+1) = 0`, so the pin gives `x_(-1)(t) = x_1(t) = 0`.
- At `t+1`, `c = 0` and `c(t+2) = 1`, so `x_(-1)(t+1) = 1 XOR x_1(t+1) = 1 XOR x_2(t)`.
- At `t+2`, `c = 1`, so `x_(-1)(t+2) = 1 XOR c(t+3) = 1`.

For the dual identification:
- `x` is the signature `S`. The wall map reproduces `signature_driven_step` on every `x < 2^16`
  (`../tp3-termination-signature/integer-map-certificate.json`).
- The macro inversion `S_0 = d0 + 2 g^(-1)_(2 d0)(S_1)` makes `d0 = low(S_0)`.
- The four blocks 4, 6, 3, 5 have low bits 0, 0, 1, 1, so `d0 = 0` selects branches `00` and `01`.

QED.

The delay 8 is sharp. The right row 2544 (cell `j` = bit `j-1`) has `x_1(21) = 1`. In the genuine diagram
built from it, `x_(-1)(T0+21) = 1` and `x_(-1)(T0+24) = 0`. So `d0 = 1` does occur at block 7.

**Check on genuine diagrams (`genuine.py`, `genuine.json`).** Each sample takes a random finite right row of
width at most 30, a random centre prefix of length up to 12, then 10 to 16 periods of a rotation of `001`.
Column `-1` is solved from the pin and every further left column by left permutivity, which gives a finite
initial row. That row is evolved independently by the eight-entry Rule 30 table on an explicit cell list, and
its centre must reproduce the prescribed column.

Over 3,000 diagrams, 1,000 per rotation, every check passes:
- 11,932 block checks of the three values above, and of `x_1(T0+3k) = 0`;
- 128,722 checks of `x_(t+1) = H_(c(t))(x_t)` on the left-row integer;
- 10,932 checks that `(low x_T, low x_(T+1))` is `00` or `01`, that `x_T & 7` is that branch's block, and
  that `x_T >> 3` is the prefix word's action on `x_(T+3)`, as the dual macro requires.

The realised branches split 3,587 for `00` and 7,345 for `01`.

**Lemma 2 (one starting phase suffices; no knee).** If some finite configuration had centre eventually
`(001)^infinity`, its left row at `T0 + 24` would be a finite `x` whose wall-map orbit from macro position 0
satisfies the pins `(0, *, 1)` forever. So mortality of every finite `x` under `(0, *, 1)` from position 0
excludes the centre word `001`, with every onset phase and onset time, for every finite configuration.

*Proof.* The onset `T0` is defined from the centre, so its phase is not a free parameter. The delay is
absorbed by starting at `T0 + 24`. The integer `x` is the entire finite left row, so the knee and the
normalisation of the active-core formulation do not arise.

The left-only analysis needs all three starting phases because it starts at an arbitrary time. Here the
start is chosen.

## 2. The strengthened left problem: measured shrink, no closure

**Pin cascade (exact, SAT; `cascade.json`).** The triangle `t + j < 60` is encoded with an arbitrary initial
row, and a cell is forced when the opposite value is UNSAT. This captures every consequence of the pins
inside the triangle, not only three-valued propagation.

Under `(0, *, 1)`, forced ones occur only in columns 0 to 3:
- column 1 is 1 at position 2;
- column 2 is 1 at position 0 and 0 at position 1;
- column 3 is 1 at position 0 and 0 at position 2;
- column 7 carries forced zeros;
- no other column has a forced cell.

**Pre-registered H2 is killed: the cascade does not close**, so the local-forcing proof that works for
Rule 210 does not transfer.

Exact SAT closure, conditional like any cascade cell on the pins holding through time `t + j` (here
`t + j < 60`), is stronger than the three-valued closure of `../tp3-termination-signature/pin_cascade.py`:
- unstrengthened Rule 30 `001` has forced zeros in column 3 at position 2;
- Rule 30 `011` has forced cells in columns 0, 1, 3 and 7.

Neither closes. That record's conclusion stands, but its "nothing beyond column one" is a statement about
three-valued propagation only.

**Census of the strengthened wall map (`census-forced-24.json`, `census-forced-28.json`).** Every
`x < 2^28` dies under `(0, *, 1)` at every starting phase, with no start reaching the cap of 4,000. The
maximum lifetime `L'(n)` over `x < 2^n` at position 0, the case Lemma 2 needs, is:

```text
n:                 4   8  12  16  20  24  25  26  27  28
L'(n), (0,*,1):    8  11  18  32  32  32  33  38  38  39
L(n),  (*,*,1):   14  17  29  41  56  86   -   -   -   -
L(n),  011:        5  16  17  25  31  37   -   -   -   -
```

The two baseline rows are recomputed here and agree with `../tp3-termination-signature/census-24.json`.
Across all three phases at `n = 24` the maxima are:

| schedule | phases 0, 1, 2 at `n = 24` |
|---|---|
| strengthened `001` | 32, 31, 34 |
| unstrengthened `001` | 86, 85, 87 |
| `011` | 37, 33, 35 |

`L'(n) <= 2n` holds for `1 <= n <= 28`, with equality at `n = 1, 4, 16`. The `n = 16` witness is
`48268 = 0b1011110010001100`. Over the measured range, `L'(n)/n` ends near 1.4.

The survivor counts halve exactly at each pin until the start's bit length, as the triangular bijection
requires. After that they fall by ratios between 0.31 and 0.55: 256, 131, 53, 29, 9, 4 at times 24 to 34.
That is the fair-coin null.

With two pins per three steps, a fair-coin null predicts a slope near `3/2`. The old schedule has one pin per
three steps, and the null there predicts a slope near 3. The measured slopes are about 1.4 and 3.6, and
`011` also has two pins per three steps with slope about 1.5. The forcing therefore doubles the pin rate. It
does not change the mechanism, and the outcome is pre-registered outcome (b), a shrink and not a close.

**Restricted dual (`dual-forced-certificate.json`).**
- *Lifetime agreement (H4 holds).* For every word `u` over `{0,1,2}` of length at most 12 (531,441 words),
  the restricted dual lifetime equals the number of complete accepted macros of the wall map under
  `(0, *, 1)` from `I(u) = S(J(u))`.
- *Absorption is inherited.* Every successor lies in `L ∩ {222, 212}{0,1,2}*`, where `L` avoids `01`, `11`
  and `220`. The prefixes leave the language automaton in states 3 and 2, which equal `sigma(4)` and
  `sigma(6)`.
- *Residual lifetimes on raw `L` words.* The maximum accepted transitions by length are:

  ```text
  length:             9  10  11  12  13  14  15  16  17
  restricted 001:     4   5   5   6   6   8   8   8   8
  four-branch 001:    8  11  11  16  11  15  15   -   -
  011:                4   6   6   6   6   6   7   -   -
  ```

  At length 17 there are 1,341,876 words. The witness for 8 is `21202121020021`. The four-branch and `011`
  rows reproduce `../tp3-001-dual/RESULTS.md`.
- *Realised branch words.* Over `{00, 01}`, the branch words realised from `L` words of length at most 12
  number 2, 4, 8, 15, 11 and 3 for horizons 1 to 6.
- *Lexicographic closure.* The tight-edge closure on the four branch-pair graphs selects the same eleven
  factors as before. It ends at 452 useful states per graph, consuming the sixteen `L` trigrams. The
  restriction removes no equality path, so the lexicographic argument does not close.
- *Additive rank.* No nonnegative trigram-count rank drops by at least one on every accepted transition whose
  successor is also accepted. The LP over the four graphs, with weights in `[0, 100]`, is infeasible. With
  negative weights allowed the LP is trivially feasible, because minus the word length drops by three each
  step, and that proves nothing.

## 3. Right cones and the right half's phase-1 language

**Single-cell cones (`cones.json`, SAT; `x_1(T)` constant over all right rows, finite or infinite).**

| rule | word | zero phase | result |
|---|---|---|---|
| Rule 30 | `001` | phase 0 | forced 0 from depth 24 (reproduced) |
| Rule 30 | `010` | phase 2 | forced 0 from depth 23 |
| Rule 30 | `100` | phase 1 | forced 0 from depth 25 |
| Rule 30 | `001` and its rotations | phase 1 | not forced at any depth through 88 to 90 |
| Rule 30 | `011` | phase 0 | not forced at any depth through 90 |
| Rule 30 | `110` | phase 2 | not forced at any depth through 89 |
| Rule 30 | `101` | phase 1 | not forced at any depth through 88 |
| Rule 210 | `001` | phase 0 | forced 1 from depth 6 |
| Rule 210 | `001` | phase 1 | forced 0 from depth 4 |
| Rule 210 | `011` | phase 0 | forced 1 from depth 3 |
| Rule 210 | rotations | | the same at the matching depths |

The `001` rotations are the same theorem at shifted onsets. For Rule 30 `011` this extends the
walls-period-3-4 check from depth 24 to depth 90. These are bounded-depth statements, not absence. The Rule 210
forcing is not new: `r30-dhs-shield-certificate-rule210-only` already proves column 1 forced at every offset for
Rule 210 at `001` and `011` (window `j = 10`). The rows here give the exact single-cell depths.

**The phase-1 samples are a thin language (computed, not a theorem).** Let `R(k0, m)` be the words
`(e_k0, ..., e_(k0+m-1))` with `e_k = x_2(3k)` that some right row realises (`rightwords.py`, exact SAT per
word). Its size at `m = 12` is 207, 116, 95, 81 and 81 for `k0 = 0, 4, 8, 12, 16`. At `k0 = 16` the sizes
for `m = 0..20` are:

```text
1, 2, 4, 6, 9, 14, 20, 27, 34, 43, 53, 65, 81, 100, 122, 146, 173, 203, 237, 277, 325
```

These are far below `2^m`. A cell-by-cell simulation of 4,000 random rows finds no realised word outside the
SAT set (`verify.py`). This range does not decide whether the growth is polynomial or exponential with a small
base: the ratio at `m = 20` is 1.17.

**Semi-coupled census (`joint-16-22.json`).** This adds to `(0, *, 1)` the requirement that the phase-1
parity word, complemented, lie in `R(16, ·)`. It is valid from block 16 after the onset. Every `x < 2^22`
dies:
- `L''(n)` is 25 at `n = 20` and 26 at `n = 22`, against 32 for `(0, *, 1)` alone;
- 40,260 of the 4,194,304 deaths are by the right language and the rest by a pin.

So coupling the right half's phase-1 language removes a further small fraction and does not change the
picture.

## 4. Rule 210 control: the same route closes there (proved)

**Theorem 3.** No finite Rule 210 configuration has centre column eventually `(001)^infinity` or
`(011)^infinity`. From block 2 after the onset (block 1 for `011`), the lifetime of the left row is at most
`n + 4`, where `n` is the bit length of the left row at that time.

*Proof.* Rule 210 is `x' = l XOR (NOT c AND r)`. Its pin at a centre-zero time is
`x_(-1)(t) = c(t+1) XOR x_1(t)`, and at a centre-one time it is `x_(-1)(t) = c(t+1)`.

The right cones (`cones.json`, rechecked by exhaustive enumeration in `verify.py`) give the following:
- **Under `001`:** `x_1 = 1` at phase 0 from depth 6 and `x_1 = 0` at phase 1 from depth 4. The pins then fix
  column 0 completely, as `(1, 1, 0)` from block 2.
- **Under `011`:** `x_1 = 1` at phase 0 from depth 3. Column 0 is `(0, 1, 0)` from block 1.

Left permutivity, `x_t(j+1) = x_(t+1)(j) XOR (NOT x_t(j) AND x_t(j-1))`, then determines column `j+1` at
times below `l - j - 1` from columns `j-1` and `j`, where `l` is the lifetime. Every column is therefore a
3-periodic word, and the pair of consecutive columns takes at most 64 values. `rule210_columns.py` computes
the sequence exactly. It is periodic from column 0 with period 6:
- `001`: `110, 100, 011, 010, 101, 001`;
- `011`: `010, 101, 001, 110, 100, 011`.

Every column has a one at some position at most 2.

A row `x < 2^n` has `x_t(j) = 0` for `j >= n + t`. Column `n + 2` has a forced one at some `t* <= 2`, which
would contradict this if `t* < l - n - 2`, so `l <= n + 4`. QED.

The census agrees (`census-forced-24.json`, rechecked in `verify.py`). It gives `L(n) <= n + 2` for all
`n <= 24` and all phases of both forced Rule 210 schedules. The SAT cascade closes on both with the same
column words.

For `011` this re-proves the existing left-only result (`r30-tp3-rule210-pin-cascade-control`) by a second
route.

For `001` it is a self-contained proof with an explicit bound, but the conclusion is close to existing records:
- The column-1 forcing is `r30-dhs-shield-certificate-rule210-only`.
- The column recursion is the two-adjacent-periodic-columns step (Lemma B) of the driven left half-plane theorem
  (`c4526cb8dfb7eb13`, `r30-lean-driven-lhp-theorem`), whose proof uses only left permutivity and the edge
  identities, which Rule 210 shares.
- `r30-dhs-per-word-exclusion-general-period` combines the same two ingredients, but is stated for Rule 30.

No catalog record states the Rule 210 `001` exclusion itself (the TP3 records give only the census below `2^24`).
Theorem 3 should be read as an explicit instance of that route, not as a new mechanism.

**Admissibility.** Period-three exclusion is true for Rule 210, and now proved for both necklaces. The route
"right cone pins the zero phases, then the left cascade closes" therefore proves a true statement there; it
is not refuted by the control. It also does not separate Rule 30. For Rule 30 the right cone pins only one of
the two zero phases of `001` and not the single zero phase of `011` (through depth 90), and the cascade does not
close with one free phase. Any eventual Rule 30 proof of TP3-001 is support under
`docs/rule30/REFERENCE/ATTACK-REFORMULATION.md` section 1, not a closing step for P1
(`r30-tp3-rule210-control-refuted`).

## 5. Pre-registered outcomes

- **H1 (identification): holds.** No genuine-diagram mismatch occurred, and `d0 = x_(-1)` at macro position 0
  is forced to 0 from block 8.
- **H2 (cascade closes): killed for Rule 30.** It closes for both forced Rule 210 schedules.
- **H3 (census): outcome (b).** The census is linear with slope near 1.4 through `n = 28`, has no immortal
  candidate, and gives 32 at `n = 24` against 86 for the unstrengthened `001` and 37 for `011`.
- **H4 (dual agreement): holds** through length 12.
- **H5 (cones):** the results are stated with the depth checked.

## 6. What is proved, what remains

**Proved.** The following are new:
- Theorem 1, the schedule `(0, *, 1)` with sharp delay 8 and `d0 = 0`;
- Lemma 2, that one starting phase suffices;
- Theorem 3, Rule 210 period-three exclusion for `001` and `011` by right cone plus left column recursion.

**Not proved.** TP3-001 for Rule 30. The exact remaining lemma, in either form, is:

> **(M_F)** Every finite `x` dies under `H` with the pins `low(x) = 0` at positions `0 mod 3` and
> `low(x) = 1` at positions `2 mod 3`, started at position 0. Equivalently, the two-branch dual with blocks 4
> and 6 and prefixes `222` and `212` terminates on every word of `L ∩ {222, 212}{0,1,2}*`. The equivalence
> goes through `r30-controlled-signature-finite-image-entry` and the macro theorem.

A weaker sufficient form adds the right-language constraint of section 3. An independent sufficient route
remains the right-side lemma of `../walls-period-3-4/RESULTS.md` section 5: `e_k` eventually periodic for
every finite right seed, through `r30-dhs-per-word-exclusion-general-period`.

(M_F) has one free phase, as TP3-011 does, and its measured difficulty is of the same order:
- census slope near 1.4 against 1.5 for `011`;
- residual dual lifetimes of 8 against 7 at length 15;
- the same 452-state equality graphs.

No local cascade, lexicographic factor closure or nonnegative trigram rank closes it.

**Conjectured.** Nothing new. The `L'(n) <= 2n` observation through `n = 28` is a measurement, not a
conjecture this note commits to.

## 7. Reproduction

```sh
cd experiments/rule30/tp3-001-forced-phase
export PYTHONDONTWRITEBYTECODE=1
uv run --offline --no-project python -B genuine.py 3000
uv run --offline --no-project --with python-sat python -B cascade.py 60
uv run --offline --no-project --with numpy python -B census_forced.py 24 4000
uv run --offline --no-project --with numpy python -B census_forced.py 28 4000 r30_001_forced
uv run --offline --no-project --with scipy python -B dual_forced.py 12 17        # about 10 minutes
uv run --offline --no-project --with python-sat python -B cones.py 90
uv run --offline --no-project --with python-sat python -B rightwords.py 16 12
uv run --offline --no-project --with numpy --with python-sat python -B joint.py 16 20 22
uv run --offline --no-project python -B rule210_columns.py
uv run --offline --no-project --with numpy python -B verify.py
```

`verify.py` independently re-checks the following and rejects a tampered `L(n)` and a tampered dual maximum:
- the Rule 30 and Rule 210 cones, by exhaustive enumeration (`2^25` rows for Rule 30 depth 24);
- the strengthened and unstrengthened Rule 30 censuses through `n = 13`, with a left-cell-list simulator;
- both forced Rule 210 schedules at all phases, with the bound `L(n) <= n + 5`;
- the restricted dual maxima on `L` words through length 13, from the wall map;
- the phase-1 word set, by random simulation.

Lengths 14 to 17 of the restricted residual census, the `n = 25..28` census values and the joint census are
single-source.
