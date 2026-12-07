# Pre-registration: computer-checked proof of (PSI) on the alternating family (12)^k

Date: 2026-09-16, written before the run. Script: `alternating-family/psi_alternating_proof.py`.
Report: `RESULTS-PSI-ALTERNATING-PROOF.md`.

## Claim to prove

For every `k >= 2` and both tails `c in {2, 3}`, the constant-cut run `k_E(c)` of the
H-forced continuation of `W = (12)^k` (`psi_kernel.psi`, cut cell `diagonal[n]`, `n = 2k`)
is at most 5. Hence `(PSI)` holds on the family with slack at least `2k - 4`.
`RESULTS-ALTERNATING-FAMILY.md` section 2 records the closed form (anti-diagonal
`D[2k-4 : 4k-4]` of a period-28 sequence, column a period-14 pair stack over a fixed bottom)
as verified structure for `k <= 60` and outlines the proof: the append is a fixed 4-state
transducer, so the closed form is an induction on the number of periods with one finite
check per period, and the cut run then follows from at most six further passes over
periodic objects.

## Method

1. State the closed form as an explicit induction hypothesis `S(k)` on the `Endpoint`
   state (column and anti-diagonal as functions of `k`).
2. Prove `S(k) => S(k+1)` by a finite check: the column transducer over one period of the
   pair stack returns to its entering state, and the anti-diagonal transducer over one
   period of `D` returns to its entering state, for the entering states the fixed bottom
   and the column seed supply.
3. Show the six forced steps after `(12)^k` produce a cut sequence depending only on
   `k mod P` for an explicit `P`, and check all residues.
4. The script recomputes everything from `psi_kernel.Endpoint` (not from `alt_family.log`)
   and exits 0 iff every finite check passes.

## Kill

A transducer state that does not return after one period for the entering state actually
supplied (step 2), or a cut sequence that is not a function of `k mod P` for any `P <= 448`
(step 3). Then the induction in this form does not exist; the report says which check
fails and stops. A proof that needs a case not covered by the finite checks is a gap, not
a proof, and is reported as such.

## Expected outputs

True: a proof document whose every finite claim names the check in the script that
verifies it, and the script's exit 0. This proves `(PSI)` on a family of measure zero and
says nothing about `RW`, `(SEP)` or `(PT2)`.

## Cost

Seconds; the checks are over one period of a periodic object.
