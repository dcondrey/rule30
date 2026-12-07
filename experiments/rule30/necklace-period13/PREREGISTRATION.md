# Preregistration: right-cone sieve at period 13

Dated 2026-10-14. Extends section 1 of `../two-sided-pin-sieve/RESULTS.md` (periods 2 to 12) to the primitive necklaces of period 13.

- **Open set.** All primitive necklaces of period 13 (canonical rotation, drive from phase 0). Remove the words excluded by `common.catalog_exclusion` and the period-13 necklaces of `../tail-capture-families/new-necklaces.json`.
- **Instrument.** `analyse` from `../two-sided-pin-sieve/cones.py`, unchanged, at Tmax = 200, matching the period-12 table. The same run under Rule 210 is the control.
- **Success.** A word is a candidate when every zero residue is forced. A candidate is excluded only after three checks:
  - Route B, by the left pair cycle, with every column having a one by time p - 1;
  - every residue certificate replayed as a DRUP trace by the independent RUP checker;
  - the three negative controls rejected.
- **Stop rule.** If no word is fully forced at Tmax = 200, record the negative and stop. A deeper push is allowed only on words whose free residues are undistinguished by random rows.
- **Scope.** A per-word exclusion is not success for the `p1` node and closes no period.
