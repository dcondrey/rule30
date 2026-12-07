# Safe invariants for the 0111-driven right half-line: per-seed proofs of zero-phase settling

Dated 2026-10-02. Setting: the driven right half-line with drive `c = 0111`, `x_0(t) = c(t mod 4)`,
`x_j(t+1) = x_(j-1)(t) XOR (x_j(t) OR x_(j+1)(t))`. A prefix integer `u` stores `x_j` at bit
`j - 1`, read at a time `4k`, where the drive is at its zero phase. One block is four updates.
The first `L` cells after a block depend only on cells `1..L+4`, so each `L`-prefix has sixteen
possible exteriors. The per-word exclusion of `0111` as an eventual centre column needs every
finite right seed to settle on the drive's zero set, `x_1(4k) = 0` for all large `k`. Section 1
of `../periodic-orbits/RESULTS.md` measured that settling for every seed of width at most 27;
this document turns the measurement into a proof for each seed of width at most 28.

## 1. A closed zero-safe set certifies a seed for all future time

**Entry into a closed zero-safe set proves settling for that seed, whatever its tail.** Call a set
`A` of `L`-prefixes closed and zero-safe if every member has `x_1 = 0` and every member, after one
block under each of the sixteen exteriors, lands in `A` again. If a seed's prefix lies in `A` at a
time `4k`, the actual exterior at each later block boundary is one of the sixteen checked, so by
induction the prefix lies in `A` at every `4k' >= 4k` and `x_1(4k') = 0`. This splits settling
into safety, a finite check on `A`, and entry, a finite simulation of one seed. Larger windows
only weaken the condition: a closed zero-safe set at window `L` lifts to one at any wider window
by leaving the extra cells free.

**`S20` is the greatest closed zero-safe set at window 20, with 92,271 members.** Start from
`A_0 = {x_1 = 0}` and keep the members whose sixteen images stay in the set; the iteration stops
after 31 rounds (`build_safe_set.py 20`). `verify.py` recomputes it independently, checks all
1,476,336 transitions cell by cell, and confirms that every non-member has an exterior sequence
leaving the set. At window 24 the same construction gives 1,605,534 members.

## 2. The pumped family `C_m`: one five-cell guard for every block length

**Seeds that miss `S20` lock onto a near-wall block of period eight, and an explicit family of
26-state sets certifies every length of that block.** Write words with `x_1` leftmost and put
`P = 0100110`, `Q_A = 01010110`, `Q_B = 00100101`. Let `H_A` be the five-cell guards
`(a, b, c, d, e)` with `a = 0` and `b = 0 => c = d = 0` (10 guards), and `H_B` those with
`a = 1 => b = c = e = 1` and `c = d = 1 => b = 1` (16 guards). Then
`C_m = P^m Q_A H_A  union  P^m Q_B H_B`, at window `13 + 7m`, has 26 members, and one block maps
the `A` mode onto the `B` mode and back for every exterior. The family and the window-27 member
were proposed in an external note on 2026-10-02; every statement below is checked by code written
independently of it (`guard27_check.py`, `pumped_check.py`).

**`C_m` is closed and zero-safe for every `m`.** Direct checks pass for `m = 0..12`, 416
transitions each. The all-`m` statement rests on one block lemma, checked exhaustively: `P` under
the drive `0111`, with any right neighbour that is 0 at the block's first step, returns to `P`
after four updates, and its last cell runs `0, 1, 1, 1`, which is the drive itself. So if `y` is
a trajectory with `x_1(4k) = 0`, prepending `P` gives a trajectory whose `P` part is periodic and
whose remainder is `y` unchanged, and `C_(m+1) = P.C_m` inherits closure and safety from `C_m`.

**`C_2` is the 26-state window-27 set, and window 26 cannot certify the seed 2354.** The 44-state
window-28 set that certified the 84 width-16 misses of `S20` (`combined_W16.json`) projects to
exactly `C_2`. Each of the fourteen 26-cell projections of `C_2` reaches a state with `x_1 = 1`
under some sequence of exteriors (a breadth-first search finds one within 45,670 states). The seed 2354 is in `C_2`
from time 12 on, so no closed zero-safe set at window 26 or less contains any of its states, and
27 is its least certifying window within this kind of certificate. The obstruction uses exterior
sequences the actual tail need not produce, so it limits the certificate, not the seed.

**The certified block repeats exactly, and the `C_m` are disjoint.** Inside `C_2` the first 22
cells at each of the four phases depend on neither guard nor exterior, and they repeat with least
period 8, column 1 running `0101...`. For `m >= 3` every member of `C_m` has 20-prefix 825650,
which is not in `S20`, and no member's 27-prefix lies in `C_2`. Since each set is forward
invariant, a seed that enters `C_m` with `m >= 2` never enters `S20` at any phase-zero time.

**An infinite family of finite seeds enters the family at time 12.** With `a_0 = 18` and
`a_(r+1) = 128 a_r + 50`, which prepends `P` to the row, `a_r` has width `5 + 7r`, enters
`C_(r+1)` at time 12, and has `x_1(t) = t mod 2` from time 0. Exact simulation confirms this for
`r = 0..6` (seeds 18, 2354, 301362, 38574386, ...), and the block lemma gives every `r`. For
`r >= 2` these seeds never enter `S20`, so any finite list of the `C_m` together with `S20` misses
seeds of some width. The family as a whole has a finite description, the prefix language
`P* (Q_A H_A + Q_B H_B)`.

**Every census miss needs exactly the family window, and the guard is what makes it work.**
`block_q1.py` scans every window, odd and even, on the 38 width-22 misses and on 2354 and 6450.
Each late row is the alternating orbit on columns `1..7k+1` (period 4 in time, `0100110` repeated
in space at phase zero), then a seven-column defect of period 8, then a non-periodic tail; with
`b = 7k + 8` the leading time-periodic width, the least certifying window is exactly `b + 5`,
the `C_k` window, for every seed (`k = 2` for 2354 and 6450, `k = 3` for 35 seeds, `k = 4` for
1305537, 3402689 and 4046020), and at that window the closure of the seed's late states is
`C_k` itself. One cell shorter, `C_k` projects to 14 states that are not closed, and their
closure reaches `x_1 = 1` for `k = 2, 3, 4`. A single closed set covers all 38 misses only from
window 41, where the `k = 4` seeds first certify (1,077 states). The bare orbit with free cells
beyond column `m` has no certificate at any window up to 50, so the defect and its guard, not
the orbit alone, carry the proof. `block_verify.py` replays these with plain lists.

## 3. Every seed of width at most 28 enters `S20` or the family

**Zero-phase settling is proved for every right seed of width at most 28.** `entry_family.py`
simulates every seed of width `W` with a zero tail, bit-sliced, and records the first block time
at which its prefix lies in `lift(S20)` or in some `C_m` with `m <= 6`. Seeds of smaller width
are included by zero padding. No seed fails to enter by time 3000.

| width | seeds | enter `S20` first | `C_2` | `C_3` | `C_4` | latest entry |
|---:|---:|---:|---:|---:|---:|---:|
| 12 | 4,096 | 4,095 | 1 | 0 | 0 | 408 (seed 2125) |
| 16 | 65,536 | 65,452 | 84 | 0 | 0 | 524 (seed 30442) |
| 18 | 262,144 | 261,760 | 384 | 0 | 0 | 736 (seed 159466) |
| 20 | 1,048,576 | 1,047,033 | 1,537 | 6 | 0 | 784 (seed 653900) |
| 22 | 4,194,304 | 4,187,887 | 6,379 | 35 | 3 | 912 (seed 1201155) |
| 24 | 16,777,216 | 16,751,484 | 25,547 | 175 | 10 | 964 (seed 9105893) |
| 26 | 67,108,864 | 67,006,162 | 101,984 | 683 | 35 | 976 (seed 35464913) |
| 28 | 268,435,456 | 268,024,750 | 407,911 | 2,695 | 100 | 1044 (seed 150334408) |

Each entry is a finite simulation followed by the closure argument of section 1, so each seed's
settling is proved, not observed. The census agrees with two earlier runs on the overlap: the
`S20`-only census (`entry_census.py`: misses 0, 1, 11, 84, 384 at widths 8 to 18) and the census
against `S20` and the 44-state window-28 set (`entry_census28.py`: 0 misses at widths 16 and 18,
6 at width 20, 38 at width 22). `pumped_check.py` re-simulates all 38 width-22 misses of the latter
with a plain-list simulator: every one enters `C_3` or `C_4`, between times 8 and 168, and 10 of
them have column 1 alternating from time 0. `entry_sample_check.py` re-simulates 4,000 random seeds
at each of widths 24, 26 and 28 on Python integers, with the family built from its words rather
than the bit-sliced matcher; every one enters.

## 4. What this does and does not establish

**The per-word exclusion of `0111` still needs every width.** Settling of every finite right seed
would exclude `0111` as an eventual centre column; the census proves it only for widths at most
28. The natural all-width statement, that every finite seed eventually enters
`lift(S20) union C_0 union C_1 union ...`, is open. Two weaker targets are already refuted: no
union of `S20` with finitely many `C_m` covers the seeds `a_r` of every `r`, and `S20` with the
window-28 set misses 301362 forever.

**Membership in `S20` proves less than membership in a `C_m`.** `S20` certifies only
`x_1(4k) = 0`; the `C_m` also fix the first `8 + 7m` cells to a period-eight block. Entry into
these particular sets is stronger than settling, and nothing here shows that a seed which settles
must enter one of them. The latest entry grows with width (from 408 at width 12 to 1044 at width 28), as the onset of
`../periodic-orbits/RESULTS.md` section 2 does, so the entry time is not bounded by this census.

## 5. The words `0011` and `0001`: cap families with a four-cell guard

**At `0011` and `0001` every seed of width at most 16 has a per-seed proof that its zero-set
trace is eventually periodic, from safe sets and seed-specific closures whose window grows.**
`../safe-invariant-multi/` repeats the construction for each zero-set pattern `v`: `S_v` is the
greatest closed set whose members give `x_1 = v` at the zero phases. At window 24 these have
2,027,600 members in all at `0011` and 374,471 at `0001`. Every seed of width at most 16 either
enters some `S_v` (latest entry 1,588 at `0011`, 728 at `0001`) or has its late states inside a
closed set of 15 to 27 states at window 36 or less. Held out, the closed sets built from narrower
seeds miss 4 width-18 seeds at each word; each certifies on its own by window 34 (`0011`) and 30
(`0001`), with only even windows tried.

**Three small caps and one stackable block per pattern give infinite certificate families with a
fixed four-cell guard.** A pattern certificate is a closed set whose members all give the same
zero-set pattern `v`. At `0011`, the cap `X` (15 states, window 14, pattern `01`) and the cap `Y`
(18 states, window 13, pattern `11`) are pattern certificates; at `0001` so is `Z = 0X` (15
states, window 15, pattern `001`). A block `B` stacks on pattern `v` if, with a right neighbour
equal to `v` at the zero phases, it returns to itself after four updates and its last cell
repeats the drive; then `B` prepended to any trajectory with pattern `v` is a trajectory with
`B`'s own pattern, and a certificate with `B` prepended is again a certificate with the same
guard. Exhaustively to width 16 (`../safe-invariant-multi/pump_search.py`), each pattern has
exactly one irreducible stackable block: `000` takes `01` to `00`, `0100` takes `00` to `01` and
`1111110` keeps `11` at `0011`; `0` takes `001` to `000`, `001000` takes `000` to `001` (and
`0010` takes the unrealised `111` to `001`) at `0001`; and `0100110` keeps `0` at `0111`. So the
stacks are chains, and the families are `A^m X`, `000 A^m X`, `B^m Y` at `0011` (`A = 0100000`,
`B = 1111110`) and `D^m Z`, `0 D^m Z` at `0001` (`D = 0010000`), each with the cap's guard and
window growing by 7 per block. The caps and families were proposed in an external note on
2026-10-02; `family_check.py` checks the caps, the families for `m <= 8` and every interface
with separate plain-list code.

**At `0111` the stackable block is `P^m` at every length.** Reading the rule leftward,
`x_(j-1)(t) = x_j(t+1) XOR (x_j(t) OR x_(j+1)(t))`, the column left of a terminal column `0111`
whose right neighbour is 0 at the zero phase is `1001`, and each further column is determined by
the two to its right. The resulting orbit of period-4 columns is a single cycle of length 7 in
which the drive column occurs once, so a stackable block at `0111` has length divisible by 7 and
is `P^m`. The same determination bounds the protected cores: cores of common temporal period `p`
at a fixed width are fixed by their last two columns, so there are at most `2^(2p)` of them
whatever the width. An earlier reading that mixed stacks give exponentially many cores was wrong:
different stack decompositions give the same core.

**The families alone certify every seed of width at most 26 at both words.** `family_census.py`
simulates every seed on Python integers and records the first time `4k` its prefix lies in a
family member, matching the repeated block greedily before the cap; no safe-set table is used.

| width | seeds | never entered | `0011` latest entry | `0001` latest entry |
|---:|---:|---:|---:|---:|
| 16 | 65,536 | 0 | 1628 (seed 19452) | 732 (seed 7985) |
| 18 | 262,144 | 0 | 1676 (seed 81785) | 1004 (seed 119915) |
| 20 | 1,048,576 | 0 | 1956 (seed 973366) | 1032 (seed 993448) |
| 22 | 4,194,304 | 0 | 1984 (seed 3733135) | 1032 (seed 993448) |
| 24 | 16,777,216 | 0 | 2564 (seed 15290234) | 1144 (seed 16558730) |
| 26 | 67,108,864 | 0 | 2564 (seed 15290234) | 1260 (seed 63631724) |

Each entry is a finite simulation followed by the closure of the family, so each seed's
zero-set trace is proved eventually periodic. The width-16 and width-18 maxima agree with the
external note's two implementations. The all-width statement, that every finite seed enters one
of the families, is open at both words, as at `0111`.

## Reproduction

```
uv run --offline --no-project --with numpy python build_safe_set.py 20
uv run --offline --no-project --with numpy python verify.py
uv run --offline --no-project --with numpy python guard27_check.py
uv run --offline --no-project --with numpy python pumped_check.py
uv run --offline --no-project --with numpy python entry_family.py 24 3000 3
uv run --offline --no-project --with numpy python block_verify.py
cd ../safe-invariant-multi && uv run --offline --no-project --with numpy python verify_independent.py
uv run --offline --no-project python pump_search.py 16
uv run --offline --no-project python family_check.py
uv run --offline --no-project python family_census.py 0011 26 6000 3
```
