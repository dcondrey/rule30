# Non-affine reads along the singleton query path: scope and pre-registration

Date 2026-09-29. Target: section 4 of `docs/rule30/REFERENCE/ATTACK-REFORMULATION.md`
("P3 is the statement that the singleton orbit exercises the non-affine state of the Mealy
machine with a density and a composition structure that no bounded renormalisation captures").
Sources: `experiments/rule30/rule90-filter/ROUTE-p3-scope.md`, `p3_control_mealy.py`,
`docs/rule30/RESULTS-p3/RESULTS-p3-itinerary-conjugacy.md`, `RESULTS-p3-actual-b-query.md`,
`RESULTS-p3-two-channel-window-decoder-refuted.md`, and the left-frame period table
`docs/rule30/RESULTS-other/RESULTS-ordered-wedge-glide.md` (records `df6106beed811854`,
`0cd427e4095fa230`).

## 1. Definitions fixed before computing

The query for `c_n`, `n = 2h + e`, is `c_n = bit_e(digit_(h-1)(B^(h+1+e)(0)))`
(`r30-p3-actual-b-query-center`). Its naive evaluation runs the output-driven Mealy machine
`K_B` (states `A`, `B`, `C`; `psi(0)=A`, `psi(1)=B`, `psi(2)=psi(3)=C`, next state selected by
the emitted digit) once per pass `l = 1..L`, `L = h+1+e`, over digit positions `j = 0..h-1`.
The **query path** is the rectangle `{(l, j) : 1 <= l <= L, 0 <= j <= h-1}`; the **machine
state** at `(l, j)` is `sigma(l, 0) = B` and `sigma(l, j) = psi(digit_(j-1)(B^l(0)))` for
`j >= 1`. A **C read** is a position with `sigma(l, j) = C`; `C` is the state whose 2-adic map
is not a translate of `G` (the bit-1 correction depends on `y_0`, `p3_control_mealy.py`
`state_signature`), and it is entered exactly when the emitted digit has high bit 1.

Because `B^l(0) = sigma^2 G^l(1)` (single-generator form, holds for Rules 30, 90, 210) and
`H(x) = G(x) >> 2` commutes with the shift, `digit_j(B^l(0))` is the pair of cells
`(s(l+j, l-j-2), s(l+j, l-j-3))` of the singleton diagram, so in the left light-cone frame
`a(t, u) = s(t, u - t)` the state at `(l, j)`, `j >= 1`, is read off the two cells
`a(t, u+1)` (digit low bit) and `a(t, u)` (digit high bit) with `u = 2l - 3`, `t = l + j - 1`:
`C` iff `a(t, u) = 1`; else `B` iff `a(t, u+1) = 1`; else `A`. The verifier checks this
identification against the literal Mealy machine (`run_mealy`) for `n <= 64`.

## 2. The four steps and what each may use

1. **Density and clustering of C reads.** For `n = 2^16` (`h = 2^15`, `e = 0`, `L = h+1`),
   record over the whole path: state counts, C density, the C-density profile in `l` and `j`,
   the run-length distributions of C runs and non-C runs along passes, the lag-1..8
   autocorrelation of the C indicator along passes, and the index of dispersion of C counts
   in blocks of 32 and 256. Split every statistic between the *ordered* part of the path
   (positions at which the left-frame column `u = 2l-3` has already entered its eventual
   period, detected with periods `1..64`) and the *disordered* remainder. Uses (C): odd
   left-frame columns of Rules 90 and 210 are identically zero (parity conservation of the
   linear orbit), so every C read on the Rule 30 path is a one created by `010 -> 111` or a
   `01` boundary.
2. **Composition structure.** Two precise instantiations of "bounded description".
   (a) `m(l)`: the minimal state count of the `l`-fold composite `K_B^l` as a deterministic
   sequential transducer on base-four digit strings (product machine, reachable part, Moore
   minimisation), for `l = 1, 2, ...` as far as `m(l) <= 10^6` allows, for all four rules.
   (b) `v(l)`: the number of distinct composite states the actual query visits, i.e. the
   transient plus period of the zero-input path of `K_B^l` (exact product state), for
   `l <= 2^13` from the per-column preperiods and periods. Uses nothing from (A)-(D): both
   quantities are defined for every rule of the family and the controls fix their meaning.
3. **Controls.** Rules 90, 150, 210 from the singleton with the same window, and Rule 30 from
   a fixed random seed of width 20 (`random.Random(20260929)`) with the same window.
4. **Implication statement.** Written after the numbers, restricted to what (1)-(3) support.

## 3. Pre-registered outcomes

- Rule 210 control (admissibility): C density on its path must be exactly 0 and its
  ordered/disordered split must be degenerate (every odd column identically zero). Rule 90
  likewise. If either shows a C read the cell identification is wrong and nothing is reported.
- Step 1 success: the Rule 30 disordered-region C density lies within `3 sigma` of `1/2`
  under a Bernoulli null with the same cell count, run lengths follow `2^-k` within the same
  tolerance, and the normalised index of dispersion `var / (b p (1-p))` is `1 +- 3 sd` of its null: then the C reads are unstructured at the level of
  these statistics, and the record states so. Any statistic outside tolerance is reported
  as structure with the statistic named; it is not promoted to a mechanism.
- Step 2a kill: if `m_30(l)` grows at the same rate as `m_90(l)` or `m_210(l)` (ratio of
  successive counts within 10% at the largest common `l`), the composite state count is
  column-blind and is filed as a REFUTED lever for the reformulation's "bounded
  description" test. If `m_30(l)` is bounded (constant from some `l`), the query is cheap by
  the argument in RESULTS section 4 and the repository's P3 target is refuted; this outcome is
  not expected and would be re-checked by the verifier before being written.
- Step 2b: `v(l)` is expected linear in `l` for every rule, following the known left-frame
  preperiods (`d(j) ~ j/3`); an exponential `v_30(l)` would contradict `0cd427e4095fa230`
  and would be reported as a discrepancy, not a finding.
- Wall clock: all computation under three hours, two processes at most, each step under a
  timeout; a step that does not finish is reported with its last completed `l` or `n`.
