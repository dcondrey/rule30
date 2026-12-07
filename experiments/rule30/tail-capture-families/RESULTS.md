# One-run plus short tail: 378 further necklaces excluded by right cones

Dated 2026-10-07. Every result here is a right-cone closure: for a word `w`, every zero residue of the drive `w` has
`x_1` forced to one value on every right row, finite or infinite, so by the per-word exclusion
(`r30-dhs-per-word-exclusion-general-period`, through the driven left half-plane theorem `c4526cb8dfb7eb13`) no
nonzero finite Rule 30 configuration has `w` as its eventual centre column, at any phase or onset. The words studied
are `1^L v`, a long one-run followed by a short tail `v` that begins and ends with 0. Nothing here excludes a whole
period.

## 1. The capture rate is exactly two cells per nine ones

`capture.py` computes, by refutation over all infinite right rows, the longest prefix of cells `1..m` whose values
after `L` steps of the all-ones drive are the same for every row (`capture.txt`):

| `L` | 7, 8 | 9 to 17 | 18 to 26 | 27 to 35 | 36 to 40 |
|---|---|---|---|---|---|
| `m(L)` | 0 | 2 (`01`) | 4 (`0101`) | 6 (`010101`) | 8 (`01010101`) |

So `m(L) = 2 floor(L/9)` through `L = 40`: the bound `2 floor(L/9) >= |v|` of the capture family in
`r30-reset-mask-periodic-word-families` is exactly the condition that the whole prefix read by the tail is captured,
and it cannot be weakened by a sharper capture count. A tail is closed earlier only when the samples at its zero
times are forced while the prefix is not, which is what the cones below test directly.

## 2. Sweep and result

`tails.py` takes every tail `v` of length 1 to 6 that begins and ends with 0, and every `L` from 1 up to
`Lfam(v) - 1`, where `Lfam(v) = 9 ceil(|v|/2)` is the least `L` covered by the capture family. For every primitive
`w = 1^L v` it searches each zero residue `r` for the least depth `T = r + kp <= 4p + 10` at which `x_1(T)` is forced,
with CaDiCaL on the truth-table encoding of `cone_lib.py` (`tails.jsonl`). The shift lemma
(`r30-dhs-shift-lemma-single-depth-certificate`) makes each certificate hold at `T + kp` for every `k >= 0`.

Of 735 words tested, 434 have every zero residue forced. `summarize.py` removes the 56 whose necklace the catalog
already excludes (the predicate of `../two-sided-pin-sieve/common.py`: the period-one record, the residual-word
sieves, the all-one-runs-at-least-nine class and the long-zero-run classes) and writes `new-necklaces.json`:
**378 necklaces of periods 8 to 32 are newly excluded** (by period: 8:1, 11:1, 12:1, 13:6, 14:9, 15:15, 16:15, 17:15,
18:16, 19:20, 20:21, 21:23, 22 to 31: 22 each, 32:15).

**Theorem.** For each tail `v` in the table and every `L` with `L0(v) <= L < Lfam(v)`, the necklace of `1^L v` is not
the eventual centre column of any nonzero finite Rule 30 configuration; with the capture family this holds for every
`L >= L0(v)`. The words listed under "also" close at isolated smaller `L`.

| tail `v` | `L0(v)` | `Lfam(v)` | new necklaces | also |
|---|---|---|---|---|
| `010` | 8 | 18 | 10 | |
| `0010` | 9 | 18 | 9 | |
| `0100` | 9 | 18 | 9 | |
| `0110` | 9 | 18 | 9 | |
| `00010` | 8 | 27 | 19 | |
| `00100` | 16 | 27 | 11 | |
| `00110` | 14 | 27 | 13 | |
| `01000` | 16 | 27 | 11 | |
| `01010` | 14 | 27 | 13 | |
| `01100` | 9 | 27 | 18 | |
| `01110` | 9 | 27 | 18 | |
| `000010` | 7 | 27 | 20 | |
| `000100` | 9 | 27 | 18 | |
| `000110` | 9 | 27 | 18 | |
| `001000` | 16 | 27 | 11 | |
| `001010` | 8 | 27 | 19 | |
| `001100` | 14 | 27 | 14 | `L = 12` |
| `001110` | 9 | 27 | 18 | |
| `010000` | 16 | 27 | 12 | `L = 13` |
| `010010` | 13 | 27 | 14 | |
| `010100` | 14 | 27 | 13 | |
| `010110` | 9 | 27 | 18 | |
| `011000` | 9 | 27 | 18 | |
| `011010` | 9 | 27 | 18 | |
| `011100` | 15 | 27 | 12 | |
| `011110` | 13 | 27 | 14 | |
| `000000` | | | 1 | `L = 2` (`1^2 0^6`) |

Tails of only zeros close too (`1^7 0`, `1^8 00` and every `L >= 9`), but those words are already excluded: by
`r30-dhs-01111111-excluded-cone-certificate`, by `r30-dhs-refutation-sieve-fiftyeight-closed` and by the
all-one-runs-at-least-nine class. `1^2 0^6` is the one new word among them. The table
covers tails up to length 6 only; longer tails were not run.

The five necklaces of Theorem 1 in `../two-sided-pin-sieve/RESULTS.md` overlap this list in three words
(`1^2 0^6`, `1^8 010`, `1^9 010`); the other two, `0^7 1011` and `0^9 101`, have two one-runs and are outside the
`1^L v` form.

**Possible overlap with the reset-return language.** `r30-reset-return-composition-word-language` excludes every
cyclic concatenation of `Q = 1^l b_u` (`l >= 9N`, `|b_u| = N`, `b_u` a controller for an `N`-bit prefix `u`) with
`v'^k`, `|v'| <= N`, `G_v'([u])` contained in `[u]`. Thirty-six of the 378 words (all with `L >= 18` and a tail of
length 5 or 6) have that syntactic shape for `N = 2`; whether their tails are of the required controller and
invariant form was not checked, so they are counted as new only provisionally. The remaining 342 do not have the
shape for any `N`.

## 3. Checks

- **Second solver** (`recheck.py`, `recheck.jsonl`): every certificate of all 434 closed words re-refuted with
  Glucose 4; all hold. At each certificate's depth minus one period, both values of `x_1` are reachable, so each
  depth found is the least along its residue class.
- **Five sieve words** (`verify_five.py`, `verify_five.txt`): the 28 residue certificates of
  `../two-sided-pin-sieve` Theorem 1 re-refuted with Glucose 3 and CaDiCaL on this encoding, and the left column
  recursion recomputed from the two pinned columns: every column carries a one within the first period, with the
  latest first one at times 4, 5, 5, 9 and 5 for `00000011`, `00000001011`, `01011111111`, `000000000101` and
  `010111111111`.
- **Status.** Like `r30-dhs-refutation-sieve-fiftyeight-closed`, these certificates are solver-confirmed by two
  independent solvers, not proof-checked; no DRAT proof was replayed.

## 4. What this does not do

No period is closed: every period from 2 to 12 keeps open necklaces (`../two-sided-pin-sieve/RESULTS.md`
section 0), and the words that carry periods two to four (`01`, `011`, `001`'s phase 1, `0111`, `0011`, `0001`)
have no right-cone forcing at their free residues at any depth tested. The mechanism is the existing one-sided cone
criterion; the gain is coverage of the one-run-plus-tail words below the capture threshold.

## Reproduction

```sh
PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B capture.py 7 40 > capture.txt
PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B tails.py tails.jsonl
PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B recheck.py
PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python -B summarize.py
PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B verify_five.py > verify_five.txt
```
