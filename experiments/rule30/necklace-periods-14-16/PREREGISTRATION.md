# Preregistration: right-cone sieve at periods 14, 15 and 16

Dated 2026-10-15, written before any run. Extends `../necklace-period13/PREREGISTRATION.md` and section 1 of `../two-sided-pin-sieve/RESULTS.md`.

- **Open set.** Primitive necklaces of period P (1161, 2182, 4080 for P = 14, 15, 16), minus `common.catalog_exclusion` and the entries of `../tail-capture-families/new-necklaces.json`.
- **Instrument.** `analyse` from `../two-sided-pin-sieve/cones.py`, unchanged, Tmax = 200 (retry at 226 where the horizon assertion fires, as at period 13). Rule 210 at the same words is the control.
- **Success.** A word is a candidate when every zero residue is forced; excluded only after Route B, DRUP replay of every residue certificate by the independent RUP checker, and the three negative controls.
- **Stop rule.** A period with no fully forced word is recorded as a negative. No deeper push except on words whose free residues are undistinguished by random rows.
- **Kill / expectation.** Period 13 gave 11 of 620 fully forced words (8 new). Fewer than 1 new exclusion per period would be a decrease in yield; the control must force at least as many words as Rule 30.
- **Scope.** Per-word exclusions only; no period closes and the finite-row mortality lemma stays open.

Amendment, 2026-10-15, before any period 17 or 18 run: periods 17 and 18 (7710 and 14532 primitive necklaces) run under the same instrument, controls and stop rule (`run_queue2.sh`). Periods 14 and 15 were certified before this amendment (yield 18 and 34 fully forced words at Tmax = 200; Rule 210 forces 1129 of 1147 and 2161 of 2161). Harness change made after the first period 14 certification attempt: `certify_words.py` cuts a CaDiCaL trace at its first empty clause, because the solver appends clause deletions after it and the original end-of-trace test rejected two valid traces; no other check was altered.
