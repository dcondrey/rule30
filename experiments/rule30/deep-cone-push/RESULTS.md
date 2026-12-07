# Deeper cones for seven candidate necklaces: 000000010111 excluded

Dated 2026-10-13. Continues section 1 of `../two-sided-pin-sieve/RESULTS.md`. There, eleven open words had every free zero residue undistinguished by random rows to depth 400 and by every seed of width at most 14 to depth 1,500, so for these words alone a deeper right cone could close the word. `deep_cones.py` reached four of them, and each stayed two-valued to depth about 400. This run covers the other seven.

## Method

`push.py` runs `deep_cones.analyse` unchanged on the 15 free residues of the seven unreached words. Each residue is tested at the deepest time of its class not above 240, 320 and 400. SAT (a right row taking the other value) leaves the class free. UNSAT forces it, and a binary search then finds the least forced depth. Output is `push.jsonl`.

## Result

| word | free residues | verdict through depth about 400 |
|---|---|---|
| `000000010111` | 1, 2, 3, 4, 5 | all forced, least depths 337, 338, 339, 328, 329, value 1 |
| `000000001011` | 0 | free |
| `000000001111` | 0 | free |
| `000011111111` | 0 | free |
| `0011111101` | 0, 1, 8 | free |
| `00111111101` | 0, 1, 9 | free |
| `001111111101` | 10 | free |

**Theorem.** No nonzero finite Rule 30 configuration has centre column eventually periodic with the necklace `000000010111` (period 12), at any phase and any onset.

*Certificates* (residue r of the canonical rotation: least depth T and value v, meaning x_1(T + 12k) = v for every k >= 0 and every right row under the drive):
- 0: (36, 0)
- 1: (337, 1)
- 2: (338, 1)
- 3: (339, 1)
- 4: (328, 1)
- 5: (329, 1)
- 6: (30, 1)
- 8: (20, 0)

Residues 0, 6 and 8 come from `../two-sided-pin-sieve/cones.json`; residues 1 to 5 are new here.

*Proof.* This is the proof of Theorem 1 of `../two-sided-pin-sieve/RESULTS.md`, applied to this word.
- The certificates cover exactly the zero residues {0, ..., 6, 8}.
- With the shift lemma (`r30-dhs-shift-lemma-single-depth-certificate`), they pin x_1 on every zero time from depth 339 onward.
- Column 0 is then periodic with word `011111011001`.
- Iterating the left column recursion x_t(j+1) = x_(t+1)(j) XOR (x_t(j) OR x_t(j-1)) over 12-periodic columns reaches a pair cycle of length 138 from column 17. Every column has a one by time 9 <= p - 1 = 11 (`route_b.py`).
- A left row of bit length n has x_t(j) = 0 for j >= n + t. Column n + 11 would need a one at some time <= 9 <= 11 = j - n, which contradicts that.

So the left row cannot be finite. QED. Route A, through `r30-dhs-per-word-exclusion-general-period`, applies equally.

*Certification.* `certify_new.py` writes a CaDiCaL 1.5.3 DRUP trace for each of the eight residue claims under `certificates/000000010111/`. It replays every trace without a solver, using the formula builder of `../solver-closure-certificates/verify.py` (built independently of the emitter's) and the watched-literal RUP checker of `../long-zero-basin-entry/verify_entry.py`.
- All eight traces replay; the deep residues add 0.79 to 1.36 million RUP clauses each.
- The three negative controls (the Rule 90 formula, the flipped target value, and the trace with its empty clause removed) are each rejected.
- `certify.json` records the outcome.

The certificates are therefore proof-checked, not only solver-confirmed. The deepest forced residue in the sieve's own table was at depth 185 (sieve section 1).

## Scope

This excludes one necklace. Per-period exclusion is not success for the `p1` node. Every word of periods 2 to 7 remains open, as do 27 of the 30 primitive necklaces of period 8.

`../cone-constraint-ablation/` finds that for 152 of 178 free residues of the open words of periods 2 to 8, the empty right row itself shows no period on the residue class to t = 6,000. So deeper cones can close only the minority of words whose free residues all agree with the empty row. This word was one of them.

The CaDiCaL interrupt in `deep_cones.query` raises `NotImplementedError` in this pysat build. The time limit therefore never fired, and every recorded verdict is a completed solve.
