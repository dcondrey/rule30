# The two-sided pin sieve: right-forced zero phases fed into the exact left cascade

Date: 2026-10-07. Pre-registration: `PREREG.md` (written before any computation here).

Status: **five further necklaces are excluded as eventual centre columns, every one because the right cone forces
every zero residue; no word with a free zero residue is closed by the left cascade, pinned or fully coupled.** The
five closures are one-sided cone closures of the kind `r30-dhs-closure-criterion-period-multiple` describes, found
here because the sweep covers every open necklace of period at most 12 and not only the words `1^a 0^b`. The
genuinely two-sided step, partial right forcing completed by the left cascade, closes nothing; its measured effect is
a shrink of the left lifetime census consistent with a fair-coin null at the higher pin rate.

Scripts (each has a usage line in its docstring):
- `common.py`: necklaces, rule tables, the catalog exclusions with their record ids, the CNF encoder.
- `open_words.py`: step 0. Writes `open-words.json`.
- `cones.py`: right cones by refutation for every open word. Writes `cones.json`; with rule 210 or 90,
  `control-rule210-cones.json` and `control-rule90-cones.json`.
- `deep_cones.py`: the free residues of the eleven words a deeper cone could close, pushed toward depth 400.
  Writes `deep-cones.json` on completion; the stopped run is kept as `deep-cones-partial.jsonl`.
- `free_witness.py`, `seed_probe.py`: random rows to depth 400 and every seed of width at most 14 to depth 1,500
  on the free residues, to find which free residues no row separates. Write `free-witness.json`, `seed-probe.json`.
- `cascade.py`: the exact pins-only left cascade and the three-valued column recursion. Writes `cascade.json`
  (and the two control files `control-rule210-cascade.json`, `control-rule90-cascade.json`).
- `coupled_cascade.py`: the left triangle tied to an exact right triangle. Writes `coupled-cascade.json`.
- `census.py`: the wall-map lifetime census under the strengthened pins. Writes `census.json`.
- `verify.py`: independent re-derivation of every exclusion with separate code, a brute-force check of the cascade,
  and corrupted-input controls. Writes `verification.json`.

Conventions. The drive is the canonical (least) rotation `w` of the necklace, read from phase 0: `c(t) = w(t mod
p)`. Right cells `1, 2, ...`; Rule 30 `x' = l XOR (m OR r)`. Left coordinates as in `../tp3-001-forced-phase/`:
column `-1` is the centre, column `j >= 0` is cell `-(j+1)`, and left permutivity reads
`x_t(j+1) = x_(t+1)(j) XOR (x_t(j) OR x_t(j-1))`. Column 0 is `x_(-1)`, fixed by the pin
`x_(-1)(t) = c(t+1) XOR (c(t) OR x_1(t))`: at a centre-one time it is `1 XOR c(t+1)`; at a centre-zero time it is
`c(t+1) XOR x_1(t)`.

## 0. Which necklaces are open

There are 745 primitive binary necklaces of period 2 to 12. A necklace counts as excluded only when a catalog record
excludes it for every nonzero finite configuration, at every phase and onset. Fifteen are:

| necklace (as `1^a 0^b`) | period | source |
|---|---:|---|
| `1^7 0^1` | 8 | `r30-dhs-01111111-excluded-cone-certificate` |
| `1^1 0^7` | 8 | `r30-dhs-refutation-sieve-fiftyeight-closed` (solver-confirmed, not proof-checked) |
| `1^8 0^2` | 10 | same |
| `1^4 0^7` | 11 | same |
| `1^2 0^8`, `1^2 0^9`, `1^2 0^10` | 10, 11, 12 | `r30-dhs-residual-sieve-twentytwo-closed` |
| `1^1 0^10`, `1^1 0^11` | 11, 12 | same (`1^1 0^11` and `1^2 0^10` also `r30-shorter-wall-necklace-thresholds`) |
| `1^9 0^1`, `1^9 0^2`, `1^9 0^3`, `1^10 0^1`, `1^10 0^2`, `1^11 0^1` | 10 to 12 | `r30-reset-mask-periodic-word-families` (every one-run at least 9) |

Nothing else in the catalog excludes a necklace of period at most 12:
- the zero-run-21 family (`r30-uniform-21-wall-entry`) starts at period 22;
- the `1^L v` family needs `L >= 9` and `|v| <= 2`, which inside period 12 gives only the six words in the last row;
- the language `(Q v^k)^infinity` (`r30-reset-return-composition-word-language`) starts at period 1040;
- the 4,716 excluded "necklaces through h = 15" of `6dd6310f3671a747` are neighbour (`rho`) necklaces of an
  eventually alternating centre, not centre words;
- period two, `01`, has reductions only (SEP, RW, mortality; `RULE30-STATE-OF-KNOWLEDGE.md`, P1 page);
- period three and four (`001`, `011`, `0001`, `0011`, `0111`) are open;
- the adjacent-column records (`r30-dhs-nine-necklaces-excluded-adjacent-columns`,
  `r30-dhs-period-four-adjacent-column-periodicity`) are conditional on a census over widths at most 12.

So **730 necklaces are open**: 1, 2, 3, 6, 9, 18, 28, 56, 96, 181 and 330 at periods 2 to 12 (`open-words.json`).

**Prior work on partial forcing.** The catalog has the combination "partial right forcing, then left cascade" once:
`../tp3-001-forced-phase/` at the single word `001` (`r30-tp3-001-forced-census-no-closure`). The left-only cascade
over every word of period at most 10 is three-valued (`r30-tp3-rule210-pin-cascade-control`). The cone sieve
(`r30-dhs-refutation-sieve-fiftyeight-closed`) ran only the residual words `1^a 0^b` and left out `1^2 0^6`, which the
record names as "not in the sweep and not closed". The pin-cascade sweeps of `../p1_constrained_attack/`
(`r30-p1a2-pin-verdicts-unchanged`) use the centre-one pin only, inside a bounded strip automaton. No record runs right
cones over general necklaces or feeds partial right forcing into a cascade beyond `001`.

## 1. Right cones (`cones.json`, `deep_cones.py`)

For each open word and each zero time `T <= 200` of the drive, `cones.py` decides whether `x_1(T)` is one value over
every right row (finite or infinite). Three steps do this:
1. The empty row is a row, so its value `v` is the only candidate.
2. 8,192 random rows of densities `1/2`, `1/8` and `7/8` discard the times at which both values occur.
3. CaDiCaL refutes `x_1(T) = 1 - v` on one formula of depth 200, built from the eight rows of the rule table.

By the shift lemma a forced `T` forces `T + p`, so the forced set is a union of residue classes modulo `p` from
some depth on. This closure under `T -> T + p` is asserted for every word, and holds.

**The modulus `kp` adds nothing for a single cell.** If `x_1(T)` is one value over all rows, then so is `x_1(T + p)`,
because the row at time `p` is again a right row under the same drive phase. So a residue modulo `kp` is forced
exactly when its residue modulo `p` is. The script computes `P = 2p` and `3p` and asserts this for every word. The
period-multiple criterion of `r30-dhs-closure-criterion-period-multiple` matters for seed-wise settling (the empty
seed of `01111` is residue-constant only at `2p`). It does not matter for a single-depth all-row certificate.

**Forcing table (summary; per word and residue in `cones.json`):**

| period | open | with a forced zero residue | every zero residue forced | forced / all zero residues |
|---:|---:|---:|---:|---:|
| 2 | 1 | 0 | 0 | 0 / 1 |
| 3 | 2 | 1 | 0 | 1 / 3 |
| 4 | 3 | 0 | 0 | 0 / 6 |
| 5 | 6 | 1 | 0 | 2 / 15 |
| 6 | 9 | 3 | 0 | 5 / 27 |
| 7 | 18 | 7 | 0 | 14 / 63 |
| 8 | 28 | 12 | 1 | 27 / 112 |
| 9 | 56 | 26 | 0 | 51 / 252 |
| 10 | 96 | 47 | 0 | 105 / 484 |
| 11 | 181 | 90 | 2 | 185 / 994 |
| 12 | 330 | 176 | 2 | 399 / 1983 |
| all | 730 | 363 | 5 | 789 / 3940 |

- **Values and depths.** Forced values are 1 on 452 residues and 0 on 337. Least depths are below 40 for 675 of the
  789 forced residues, and at least 100 for 17. The deepest is 185 (`000010111`, residue 5), close to the horizon
  of 200, so a deeper horizon can force more.
- **Reproductions.** The table reproduces `001` phase 0 forced to 0 from depth 24, and `010` phase 2 from depth 23
  (`r30-w3-001-phase-zero-forcing`, `../tp3-001-forced-phase/cones.json`). It reproduces `011`, `0011` and `0111` with
  no forced zero residue, and `0001` with none: its invariant `K u {0001}` fixes two samples only after entry, not for
  every row. On the excluded words it reproduces `1^1 0^7` (deepest residue 113 on this rotation against 114 on the
  record's) and `1^2 0^8` (closed at depth 30 on this rotation).
- **Free residues among the 363.** The number of free zero residues is 0 for 5 words, 1 for 41, 2 for 67, 3 for 63,
  4 for 67, 5 for 56, 6 for 44, 7 for 15 and 8 for 5.

**Deeper push (`deep-cones-partial.jsonl`).** Eleven words have every free residue undistinguished by random rows to depth 400 and by every seed of width at most 14 to depth 1,500 (`seed-probe.json`), so only for them could a deeper cone close the word. `deep_cones.py` tested their free residues at the deepest time not above 240, 320 and 400 with a 1,500 s limit per query. The run was stopped after six residues: `0000000001` residue 1, `00000011101` residues 0, 1 and 5, `00111111` residue 0 and `00001111111` residue 0. Each is two-valued (a satisfying row for the other value) at every tested depth, up to 390 to 400, so none of these four words closes by a cone of depth at most about 400. The other seven words were not reached.

## 2. Five necklaces excluded (proved)

**Theorem 1.** No nonzero finite Rule 30 configuration has centre column eventually periodic with any of the
necklaces

```text
00000011  (= 1^2 0^6, period 8)
00000001011  (period 11)
01011111111  (period 11)
000000000101  (period 12)
010111111111  (period 12)
```

at any phase and any onset.

The certificates are below (residue `r` of the canonical rotation from phase 0: least depth `T`, value `v`, meaning
`x_1(T + kp) = v` for every `k >= 0` and every right row):

| word | zero residues: `r:(T, v)` | column 0 (`x_(-1)` over one period) | left pair cycle (start column, length) |
|---|---|---|---|
| `00000011` | `0:(40,1) 1:(17,1) 2:(18,1) 3:(19,1) 4:(12,1) 5:(13,1)` | `11111001` | 7, 7 |
| `00000001011` | `0:(33,0) 1:(56,1) 2:(57,1) 3:(14,1) 4:(15,1) 5:(16,1) 6:(17,1) 8:(19,0)` | `01111101101` | 3, 143 |
| `01011111111` | `0:(22,0) 2:(13,0)` | `11100000001` | 6, 143 |
| `000000000101` | `0:(36,0) 1:(37,1) 2:(38,1) 3:(39,1) 4:(40,1) 5:(41,1) 6:(30,1) 7:(19,1) 8:(20,1) 10:(22,0)` | `011111110111` | 0, 138 |
| `010111111111` | `0:(12,0) 2:(14,0)` | `111000000001` | 52, 60 |

*Proof.* Fix one word `w` of period `p` and suppose a nonzero finite configuration has centre column eventually
`w^infinity`.
1. **Choose the onset.** Since the centre is eventually periodic, there is a time `T0` with `c(T0 + s) = w(s mod p)` for
   all `s >= 0`, `w` the canonical rotation. The right half-line evolves from the centre column alone, and its row at
   `T0` is some right row.
2. **Right forcing.** By the table and the shift lemma
   (`r30-dhs-shift-lemma-single-depth-certificate`), `x_1(T0 + s)` is a fixed value `v_r` for every zero time `s` with
   `s mod p = r` and `s >= T_r`. Let `D` be a multiple of `p` with `D >= max T_r`.
3. **Column 0 is periodic.** The pin identity then gives `x_(-1)(T0 + D + s) = col0(s mod p)` for every `s >= 0`. Here
   `col0` is the column-0 word of the table: `1 XOR c(t+1)` at centre-one times and `c(t+1) XOR v_r` at zero times.
4. **Route A, the existing per-word exclusion.** Step 2 makes the trace of every finite right seed on the zero set
   eventually `p`-periodic. `r30-dhs-per-word-exclusion-general-period` (via the driven-left-half-plane theorem
   `c4526cb8dfb7eb13`) then excludes `w`.
5. **Route B, explicit.** Measure time from `T0 + D` and let `n` be the bit length of the left row then. Columns `-1`
   and `0` are `p`-periodic for all `t >= 0`, and left permutivity determines column `j+1` at time `t` from columns
   `j-1` and `j` at times `t` and `t+1`. So every column is a `p`-periodic word, and the pair (column `j-1`, column
   `j`) ranges over `4^p` values.
   - The sequence of pairs is computed exactly. It is periodic from the start column in the table, with the period
     shown.
   - Every column `j >= 1` of it, before and inside the cycle, has a one at some time `t*(j) <= p - 1`. The latest
     first-one times are 4, 5, 5, 9 and 5 for the five words, in the order of the theorem
     (recomputed independently in `../tail-capture-families/verify_five.txt`).
   - A left row of bit length `n` has `x_t(j) = 0` whenever `j >= n + t`. Column `j = n + p - 1` has a one at
     `t*(j) <= p - 1 <= j - n`, a contradiction.

So the left row cannot be finite, which contradicts the hypothesis. QED.

Route B needs no lifetime bound, because the pins hold for all later times: the contradiction is immediate. The
census agrees with it. Under the full pins every `x < 2^20` dies, with `L(20) = 20` or `22` for these five words
(`census.json`).

**Status of the certificates.** Every residue certificate is a CaDiCaL refutation (`cones.py`). It is re-refuted in
`verify.py` by Glucose 4 and by Minisat 2.2 on a separately written Tseitin encoding (explicit XOR and OR gates), and
none returned satisfiable. Each certificate is also checked in three further ways:
- **Exhaustive enumeration** of all `2^(T+1)` rows wherever `T + 1 <= 23`. This covers 17 of the 28 residue
  certificates, every one of `01011111111` and `010111111111`, and agrees each time.
- **Least depth.** At `T - p` a satisfying row exists and its direct simulation shows the other value.
- **Forward simulation.** 3,000 random and structured right rows per word, simulated on cell lists for `T + 8p`
  steps, show no mismatch.

The column recursion is recomputed in `verify.py` by separate code. It also builds a 300-column left half-plane from
the two pinned columns, evolves its time-0 row forward with the cell-list rule, and reproduces column 0 with no
mismatch. Like the 58 words of `r30-dhs-refutation-sieve-fiftyeight-closed`, the deep certificates (depth 22 and
above, with `T + 1 > 23`) are solver-confirmed and not proof-checked (`r30-dhs-drup-proof-not-replayable`). Two of the
five words, `01011111111` and `010111111111`, rest entirely on exhaustive enumeration as well.

**Relation to the catalog.**
- `00000011 = 1^2 0^6` is the 87th open residual word of `r30-reset-mask-periodic-word-families`. Section 14 of
  `../driven-halfline-settling/RESULTS.md` found five of its six zero phases certified from depth 17. At the sixth
  phase both values are reachable at `t = 16` and `24` and no certificate exists within horizon 26; the refutation
  sweep left the word out. The sixth residue (phase 0 of `00000011`, the phase after the one-run) is forced to 1 at
  depth 40. Depth 32 is still two-valued: `verify.py` gives a witness row.
- The other four words are not of the form `1^a 0^b` and lie in none of the reset-mask families:
  - `01011111111` has one-runs 8 and 1;
  - `010111111111` has one-runs 9 and 1, outside `1^L v` because `|v| = 3 > 2 floor(9/9)`;
  - `00000001011` and `000000000101` have zero-runs 7 and 1, and 9 and 1.

  No catalog record names any of them, in any rotation.
- With the 81 residual words this gives 82 of the 168. No period is excluded: every period from 2 to 12 keeps open
  words.

## 3. The two-sided cascade on the partially forced words (no closure)

**Pins-only exact cascade (`cascade.json`, `J = 80`).** Each of the 358 words with at least one forced and at least
one free zero residue is treated the same way:
- Column 0 is pinned at centre-one times and forced zero residues, and free elsewhere.
- Every left cell is a function of the free column-0 entries in `[t, t+j]`. These entries are unconstrained: the left
  row is in bijection with column 0, given the centre.
- So the forced value of `(t, j)` depends only on `t mod p`, and is decided exactly for `t < p` and `j <= 80`. Random
  assignments discard most cells, and CaDiCaL refutes the opposite value on the triangle `t + j < 80 + p + 1` for the
  rest.

The run reproduces `../tp3-001-forced-phase/cascade.json` cell for cell on `001`, both schedules, and on `011`, and
the Rule 210 column words of `rule210_columns.py`.

**Outcome.** Exactly the five fully forced words close. No partially forced word has a forced one in every column:
- The farthest column with any forced cell is 48, at `010101111111` and `000011111111`, both with one free residue.
- At each of the 358 words some column at or before 49 has no forced cell at all, and from there on nothing is
  forced through column 80.
- By the farthest column with a forced one, the 358 words split into 51 at column 3, 45 at 6, 40 at 7, and 42 at 20
  or more.

The three-valued recursion on `p`-periodic columns over `{0, 1, *}` is finite-state and sound for all `j`. It closes
on the same five words and on no other.

A free column-0 entry enters every later column through the XOR. A forced one far out requires absorption by
`OR 1` at every step of its dependence cone, and with a free residue in every period the cone of a cell in column
`j >= p` always contains one. The data show the absorption failing within four periods at every word.

**Fully coupled two-sided cascade (`coupled-cascade.json`, 48 words with one free residue or a single zero
residue, `D = 48`, `N = 60`).** The right half is kept whole:
- a free right row at global time 0, the drive from phase 0;
- from time `D` (rounded up to a multiple of `p`), a left triangle whose column 0 at a zero time is
  `c(t+1) XOR x_1(t)`, with `x_1(t)` the right triangle's own cell.

This holds every joint consequence of the right half: correlations between free-residue samples, and the right
half's sample language. Coupling forces more cells than the pins alone. At `000010111111`, 44 columns of the 59 carry
a forced one, against 30 under the pins alone, and the farthest forced one moves from column 39 to column 55. Even at
the single-zero-residue word `011111`, which has no forced residue, coupling forces ones in 17 columns against 11.

Every word still has columns with no forced one well inside the triangle: column 23 at `000000001111`, every column from 4
on at `001`. **No word closes in the coupled triangle.**

## 4. Shrink of the left census (`census.json`, every `x < 2^20`, position 0)

The wall map is `H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR c(1-low(x))`. Pins are the full column-0 schedule (new) or
the centre-one pins alone (old), started at position 0 of the canonical rotation. One start suffices for the
exclusion argument (`r30-tp3-001-one-start-phase`, whose proof uses only that the onset is chosen in the periodic
regime after the cone delay).
- Every start dies under both schedules for every one of the 363 words; none reaches the cap.
- The census reproduces the `001` series of `../tp3-001-forced-phase/` exactly: `L'(n)` is 8, 11, 18, 32, 32 at
  `n = 4, 8, 12, 16, 20`, against 14, 17, 29, 41, 56.

| quantity, over the 358 partially forced words | value |
|---|---|
| `L_new(20) / L_old(20)`, quartiles | 0.61, 0.75, 0.87 |
| strongest shrink | `0000000001`: 149 to 25 (ratio 0.17, 9 pins per period against 1) |
| next | `0000001`: 118 to 26; `000000001001`: 116 to 28; `000000010001`: 95 to 24 |
| `L_new(20)` with 1 free residue | 20 to 32 (median 23), 41 words |
| with 2 / 3 / 4 free residues | median 24 / 27 / 30 |
| with 7 / 8 free residues | median 46 / 53, maximum 99 |

At `n = 22`, over the 41 one-free-residue words, `L_new(22) - 22` lies between 0 and 10; the 10 is `001`. That is the
fair-coin null. Through bit length `n` the survivor count halves at each pin by the triangular bijection, leaving
about `2^(n f)` survivors, where `f` is the free fraction of times. Each later pin halves it again, so `L(n)` is about
`n (1 + f / (1 - f))`. For one free residue in period 12 that is `1.09 n`, and 24 at `n = 22`. Measured: 22 to 25 for
the period-12 words. No word shows lifetimes that stop growing with `n`.

## 5. Controls

- **Rule 90** (`control-rule90-cones.json`, `control-rule90-cascade.json`, every necklace of period at most 8). Its pin
  `x_(-1) = c(t+1) XOR x_1` reads `x_1` at every time, and `x_1(T)` contains cell `T+1` linearly. No time is forced at
  any word, column 0 stays entirely free, and the cascade forces nothing and closes nothing. Rule 90 realises every
  periodic centre word with an infinite configuration, so a closure there would have been an error. `verify.py`
  re-checks with its own encoding that no Rule 90 cone is single-valued through depth 39.
- **Rule 210** (`control-rule210-cones.json`, `control-rule210-cascade.json`, all 745 necklaces). Every zero residue is
  forced, by depth 30 at most, at 723 words. Both the exact and the three-valued cascade close at exactly those 723,
  which include `001` and `011` (Theorem 3 of `../tp3-001-forced-phase/`, reproduced). The 22 that stay open are `01`
  and 21 words without two adjacent ones whose zero residues are only partly forced, such as `0001`, `000101` and
  `0000000001`. Rule 210's period-at-least-two exclusion is recorded as true as far as measured
  (`r30-family-period-census-w13`), so its closures are admissible. As for `001` before, the procedure proves at least
  as much for the control as for Rule 30, so Theorem 1 is per-word support for P1 and not a step separating Rule 30.

## 6. Verification (`verification.json`)

`verify.py` shares no code with the computing scripts. Results:
- **The five exclusions.** Every residue is re-refuted by two further solvers; 17 residues are also checked by
  exhaustive enumeration; every least depth has a witness; forward simulation of 15,000 rows gives 0 mismatches; and
  the column recursion and the half-plane rebuild agree.
- **The pins-only cascade.** For the 168 partially forced words whose free entries in a 13-step window number at most
  12, every assignment is enumerated for `t < p` and `j <= 12`, with no solver. The forced pattern agrees with
  `cascade.json` everywhere.
- **Controls, all rejected as they must be:**
  - a flipped certificate value (SAT);
  - a certificate one period too shallow (SAT);
  - a pin set with one zero residue dropped (the recursion leaves a free cell);
  - a flipped value in forward simulation (mismatches found);
  - an altered column-0 pin in the brute-force cascade (pattern changes);
  - Rule 90 (never single-valued).

## 7. Pre-registered outcomes

- **H0 holds.** 15 of 745 are excluded in the catalog and 730 are open.
- **H1 holds.** 363 of 730 words have a forced zero residue, 5 have all of them, and no forced value disagreed with
  simulation. The five are reported as cone exclusions, as pre-registered.
- **H2 holds as predicted.** No word with a free zero residue closes, pinned or coupled. Its closure clause applied
  only to the five fully forced words, and there all three acceptance conditions are met: the all-`j` recursion, the
  independent verifier, and the Rule 90 and Rule 210 controls.
- **H3 holds.** The shrink tracks the pin density, and no lifetime series flattens.

## 8. What is proved, what remains

**Proved (new).** Theorem 1 excludes five necklaces as eventual centre columns of nonzero finite configurations:
`00000011`, `00000001011`, `01011111111`, `000000000101` and `010111111111`. The deep certificates are
solver-confirmed (three solvers, two encodings), not proof-checked. Also new: the forcing table of every open
necklace of period at most 12, and the observation that the modulus `kp` adds nothing to single-cell cones.

**Measured.**
- No partially forced word closes, in the pins-only cascade through column 80 or in the coupled triangle through
  `N = 60`.
- The census shrinks by a median factor of 0.75 at `n = 20`, and by up to 0.17.

**Open.** 725 necklaces of period 2 to 12, among them every word of periods 2 to 7 and all 27 open ones of period
eight other than `00000011`. For the 41 words with exactly one free zero residue, the remaining lemma has the shape of
(M_F) of `../tp3-001-forced-phase/`: mortality of the wall map under the strengthened pins from position 0. Their
measured lifetimes sit at the fair-coin null, `L(22) <= 32`. Of the eleven words a deeper cone could close, four stay open
through depth about 400 and seven were not pushed past 200 (section 1). For the rest, a free residue whose least
depth exceeds 200 is not excluded by anything here.

## Reproduction

```sh
cd experiments/rule30/two-sided-pin-sieve
export PYTHONDONTWRITEBYTECODE=1
uv run --offline --no-project python -B open_words.py
uv run --offline --no-project --with python-sat --with numpy python -B cones.py 200 30 open-words.json cones.json   # ~9 min, 9 workers
uv run --offline --no-project --with numpy python -B free_witness.py 400 cones.json free-witness.json
uv run --offline --no-project --with numpy --with python-sat python -B seed_probe.py 14 1500 free-witness.json seed-probe.json
uv run --offline --no-project --with python-sat --with numpy python -B deep_cones.py 240,320,400 1500 deep-cones.json   # stopped early; deep-cones-partial.jsonl
uv run --offline --no-project --with python-sat --with numpy python -B cascade.py 80 cones.json cascade.json forced
uv run --offline --no-project --with python-sat --with numpy python -B coupled_cascade.py 48 60 cones.json coupled-cascade.json WORDS
uv run --offline --no-project --with numpy python -B census.py 20 cones.json census.json all
# controls (ALL.json / P8.json: {"open": [...]} lists of every necklace of period <= 12 / <= 8, from common.necklaces)
uv run --offline --no-project --with python-sat --with numpy python -B cones.py 80 210 ALL.json control-rule210-cones.json
uv run --offline --no-project --with python-sat --with numpy python -B cascade.py 60 control-rule210-cones.json control-rule210-cascade.json forced
uv run --offline --no-project --with python-sat --with numpy python -B cones.py 60 90 P8.json control-rule90-cones.json
uv run --offline --no-project --with python-sat --with numpy python -B cascade.py 40 control-rule90-cones.json control-rule90-cascade.json old
uv run --offline --no-project --with python-sat --with numpy python -B verify.py
```

`WORDS` is the comma-separated list of the words of `cones.json` with exactly one free zero residue.
