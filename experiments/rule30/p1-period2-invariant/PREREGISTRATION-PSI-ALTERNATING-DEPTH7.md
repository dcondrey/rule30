# Pre-registration: (PSI) on (12)^k at depth seven

Date: 2026-09-16, written before the run, after `RESULTS-PSI-ALTERNATING-PROOF.md` refuted the
depth-six bound `k_E(3) <= 5` at `k = 144 (mod 224)` (six constant cut cells, seventh cell 2).
Script: `alternating-family/psi_alternating_proof_depth7.py`, a copy of
`psi_alternating_proof.py` with `DEPTH = 7` and the bounds below; the depth-six script and
its log are left as they are.

## Claim to prove

For every `k >= 2`: `k_E(2) <= 3` and `k_E(3) <= 6` on `W = (12)^k`. Hence `(PSI)` holds on
the alternating family for every `k >= 2` (`6 < 2k + 2`), which is the theorem the
depth-six run could not state.

## Method

The depth-six machinery unchanged (closed form `S(k)` proved by state return; lockstep
transducer on `4^DEPTH` states; one-period map a permutation at every even phase; hence the
first `DEPTH` forced cut cells are periodic in `k` with period `P_0 = 14 x order`), with
`DEPTH = 7`, so the seventh cut cell is inspected on every residue. Census over two full
periods `k = 2 .. 2 P_0 + 1`.

## Kill

Any residue with seven constant cut cells equal to `3` (then `k_E(3) >= 7` there and the
claim as stated is false), any residue with four constant cells equal to `2`, a one-period
map that is not a permutation of the expected order structure (a state-return failure),
or a census value disagreeing with the residue prediction. The kill is plausible: the
depth-six census to `k = 60` missed the depth-six failure, and nothing in the structure
bounds `k_E` by the depth.

## Expected outputs

True: exit 0, `max k_E(2) = 3`, `max k_E(3) = 6` over all residues, `P_0`, the minimal
periods, the histogram, and spot checks at three large `k` built in the kernel. Then the
theorem holds for all `k >= 2` by the same [U over C] argument as the depth-six report.

## Cost

`4^7 = 16384` states per phase, order expected 128, `P_0 = 1792`, census to `k = 3585`;
about one to two minutes.
