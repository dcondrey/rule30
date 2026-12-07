# Right-cone sieve at period 13: eight necklaces excluded

Dated 2026-10-14. Extends section 1 of `../two-sided-pin-sieve/RESULTS.md` (periods 2 to 12) to period 13, under `PREREGISTRATION.md`. The conventions are the sieve's: canonical rotation, drive from phase 0, right cells 1, 2, ...

## Method

- **Open set.** Period 13 has 630 primitive necklaces. Of these, 10 are removed before the run (`sweep.py`):
  - four by `common.catalog_exclusion` (all one-runs at least 9);
  - six from `../tail-capture-families/new-necklaces.json`.

  That leaves 620 open words.
- **Cones.** `sweep.py` runs `analyse` from `../two-sided-pin-sieve/cones.py`, unchanged, at Tmax = 200, with 4 workers, writing `cones-r30.json` and `cones-r30.jsonl`.
- **Deviation from the preregistration.** `analyse` asserts that moduli 2p and 3p add nothing. That check counts the shifted copies T + p and T + 2p of each least forced depth T, so it fails whenever T > Tmax − 2p, a horizon artifact. Two words hit it, `0000010011111` and `0000111010001`. They were rerun at Tmax = 226, which passes; this is recorded in the `retried` field of the summary.
- **Certification.** For every fully forced word, `certify_words.py` does three things:
  - computes Route B: column 0, the pair cycle of the left column recursion, and the latest first-one time;
  - writes a CaDiCaL 1.5.3 DRUP trace per residue certificate under `certificates/<word>/`;
  - replays each trace without a solver, using the formula builder of `../solver-closure-certificates/verify.py` and the RUP checker of `../long-zero-basin-entry/verify_entry.py`, and applies that checker's three negative controls (Rule 90 formula, flipped value, empty clause removed) to each word's shallowest residue.

  The output is `certify.json`. As a check, `route_b` reproduces the period-12 tables exactly: `000000010111` gives start 17, length 138, latest first one at 9, and `000000000101` gives column 0 `011111110111`, start 0, length 138, latest 9.

## Result

- **Forced words.** 335 of the 620 words have some forced zero time, and 11 have every zero residue forced.
  - The number of free zero residues per word is 0 for 11 words, 1 for 15, 2 for 42, 3 for 55, 4 for 74, 5 for 127, 6 for 129, 7 for 90, 8 for 49, 9 for 22, 10 for 5 and 11 for 1.
  - The deepest least forced depth is 195 (`0000010011111`).
- **Words already excluded.** Three of the 11 are `1^a 0^b` words that the catalog already excludes but that `catalog_exclusion` lists only through period 12:
  - `1^1 0^12` and `1^2 0^11`, by `r30-dhs-residual-sieve-twentytwo-closed`;
  - `1^4 0^9`, by `r30-dhs-refutation-sieve-fiftyeight-closed`.

  They are reproductions. Their Route B and DRUP checks also pass.

**Theorem.** No nonzero finite Rule 30 configuration has a centre column that is eventually periodic with any of the following necklaces, at any phase and any onset.

| word | zero residues `r:(T, v)` | column 0 | pair cycle (start, length) | latest first one |
|---|---|---|---|---|
| `0000000000101` | 0:(26,0) 1:(40,1) 2:(41,1) 3:(42,1) 4:(43,1) 5:(31,1) 6:(32,1) 7:(20,1) 8:(21,1) 9:(22,1) 11:(24,0) | `0111111110111` | 107, 689 | 7 |
| `0000000001011` | 0:(26,0) 1:(27,1) 2:(28,1) 3:(16,1) 4:(17,1) 5:(18,1) 6:(19,1) 7:(20,1) 8:(21,1) 10:(23,0) | `0111111101101` | 3, 689 | 7 |
| `0000000001101` | 0:(26,0) 1:(53,1) 2:(54,1) 3:(29,1) 4:(30,1) 5:(31,1) 6:(19,1) 7:(20,1) 8:(21,1) 11:(24,1) | `0111111100101` | 6, 533 | 6 |
| `0000000010011` | 0:(39,1) 1:(27,1) 2:(15,1) 3:(16,1) 4:(17,1) 5:(18,1) 6:(19,1) 7:(20,1) 9:(22,0) 10:(36,0) | `1111111010101` | 20, 533 | 6 |
| `0000000011101` | 0:(65,1) 1:(66,1) 2:(67,1) 3:(42,1) 4:(43,1) 5:(44,1) 6:(19,1) 7:(20,1) 11:(24,0) | `1111111000111` | 109, 689 | 8 |
| `0000000101011` | 0:(52,1) 1:(27,1) 2:(28,1) 3:(29,1) 4:(17,1) 5:(18,1) 6:(19,1) 8:(21,0) 10:(62,0) | `1111110111101` | 41, 689 | 7 |
| `0000000101111` | 0:(26,0) 1:(27,1) 2:(15,1) 3:(16,1) 4:(17,1) 5:(18,1) 6:(19,1) 8:(21,0) | `0111110110001` | 1, 533 | 6 |
| `0000001011011` | 0:(39,1) 1:(27,1) 2:(28,1) 3:(29,1) 4:(17,1) 5:(18,1) 7:(20,0) 10:(101,0) | `1111101101101` | 10, 689 | 7 |

*Proof.* This is the proof of Theorem 1 of `../two-sided-pin-sieve/RESULTS.md`, applied word by word.
- Each certificate `r:(T, v)` states that x_1(T + 13k) = v for every k ≥ 0 and every right row, by the shift lemma `r30-dhs-shift-lemma-single-depth-certificate`.
- The certificates cover every zero residue, so column 0 is eventually 13-periodic, with the word shown in the table.
- Route A follows from `r30-dhs-per-word-exclusion-general-period`.
- Route B: the left column recursion over 13-periodic columns reaches the pair cycle shown. Every column has a one by time at most 8 ≤ p − 1 = 12. A finite left row of bit length n has no one in column n + 12 before time 12, which is a contradiction.

QED.

**Certification.**
- All 107 residue certificates of the 11 words are DRUP traces replayed by the independent RUP checker; the deep residues add 29 to 43,292 RUP clauses.
- All 33 negative controls are rejected.
- The certificates are therefore proof-checked, not only solver-confirmed.

## Control

Rule 210, the same 620 words at Tmax = 200 (`cones-r210.json`), forces every zero residue of all 620. As at periods up to 12, the procedure proves at least as much for the control as for Rule 30. The theorem is per-word support for P1 and does not separate Rule 30.

## Scope

- Eight more per-word exclusions. Every forced word has a zero-run of length at least 6. No period is closed, and 609 period-13 words remain open.
- Extending the sweep to higher periods would add words of the same kind and cannot close a period. The open lemma stays the finite-row mortality statement (section 5 of `../cone-constraint-ablation/RESULTS.md`).

## Reproduction

```
PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat --with numpy python -B sweep.py 30 200 4 cones-r30.json 13
PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat --with numpy python -B sweep.py 210 200 4 cones-r210.json 13
PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat --with numpy python -B certify_words.py 4
```
