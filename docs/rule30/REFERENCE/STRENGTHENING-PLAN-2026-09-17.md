# Strengthening plan for the two new papers (2026-09-17)

Papers: `docs/rule30/paper-pt2/main.tex` (period two, drafted) and the planned trace-language
paper (cs.FL, sources `RESULTS-R-STRUCTURE.md`, `RESULTS-RIGHT-SEED-MARGIN.md` section 7).
Statement by statement: what would strengthen it, the cost, and the expected value. Items
marked RUNNING are in `forward-boundary/strengthen/` (run started 2026-09-17); the
literature sweep is in `docs/rule30/literature-2026-09-17/`.

## Period-two paper

| statement | current strength | strengthening | cost | value |
|---|---|---|---|---|
| Prefix lemma | U, refereed, any left-finite `W`, any `y` | Add the corollary bound: against a seed with trace of period `p` from `k_0`, every finite `W` loses the pin by `max(w_L, 2k_0) + P(xhat)` where `P(xhat)` is the reconstructed row's period (7 for `p = 2`) | one paragraph | small, makes section 5 quantitative |
| Zero-wall lemma and near-wall identities | U to column `-8` under hard-core | State the general transducer form: column `-m` at time `t` is a fixed function of the demand window `rho_(ceil(t/2))..rho_(floor((t+m-1)/2))` with unit coefficient in the last symbol when `t + m` is odd (halving lemma transposed); list the explicit functions to `-8` in a table | half a page | medium, this is the object a prover needs |
| Eventually periodic traces are safe | U, sharp (needs exact periodicity from a common time) | None available: the proof cannot tolerate a zero-density set of exceptions. Record why in one sentence | none | closes a false hope |
| Shields and traps | C: 377 certified, 1,895 decided, eleven traps | (a) RUNNING: certify the 272 inconclusive seeds and the strict settlers at `J <= 32`, sweep to `T = 16384`. (b) DONE (`forward-boundary/shield_classify.py`): for `j* <= 17`, `L in {2,4,8}`, buffer 16, exactly 30 robust shields, all with period-2 traces, two minimal (widths 3 and 6, period 4); periods 10 and 14 RUNNING. (c) Sweep widths 18 and 20 through the traps | (a) hours, (c) after item 1 | (b) is the classification theorem; paper 2 should carry it |
| Margin census | C: width 16, `M = 4096`, max 26, fair-coin law by eye | DONE (strengthen_1, strengthen_2): width 18 max 28 vs expected 28.3; width 20 (`M = 2048`) max 26 vs expected 29.3, `P(max <= 26) = 0.022`; width 16 at `M = 8192` max 26; per-bin residuals within 1.3 sigma of the exact fair-coin law. Widths 22 to 30 RUNNING (`census_drive.sh`) | done | the paper now states a scaling law with a tail probability, and the width-20 deficit is the one number worth a sentence |
| Period-5 regime | C: 96.9 percent | Characterize the period-5 near-wall block during the regime and name the column and phase at which the exterior enters (why the block is not a shield); measure the inter-defect gap distribution and compare with geometric | one script | medium, explains the regime instead of reporting it |
| Settling early or never | C to `k = 8200` on samples | RUNNING: trap entry to `T = 16384` for all seeds | included above | medium |
| Exact lemmas from the proof search | U, refuter-checked | Add the merge automaton's exact count formula and the 10-state graph as a figure; state the finite-preimage criterion as a proposition with its two-line proof | one page | small, but these are the paper's most quotable exact facts |
| What a proof would need | prose | Keep as is; add the literature sweep's leads that are "direct" (see the sweep files) with one sentence each | after the sweep | depends on the sweep |

## Trace-language paper

| statement | current strength | strengthening | cost | value |
|---|---|---|---|---|
| `h(R) <= 0.124` | C, SFT of the factors through 60 | Extend the minimal forbidden factors to length 70 by the archive's SAT enumerator (the growth run was told not to extend; this is a different purpose, the bound) and recompute the SFT spectral radius; report the sequence to `L = 70` | hours of SAT on six workers | medium: a tighter bound, and the trend toward zero or a floor |
| Periodic words of `R_60` | C, periods 2, 3, 5, 7 seen | RUNNING: exact check of every period to 30 | minutes | small, makes "only" honest |
| `(1000010)^22 in R` | open | RUNNING: one SAT query | minutes | small |
| Follower sets vs a count-matched random language | C, one null seed | Repeat the null with ten seeds and report the spread; add a third null seeded with `R_20` | 10 min | medium: error bars on the withdrawal of S1 |
| Pumping 13.3 percent vs 0 to 1 percent | C | Same ten-seed null; also test the pumping with `vvvv` and with deletion `vv -> v` to show it is a structural property of the period blocks, not of one operation | 10 min | medium |
| Soficity and zero entropy | open | No finite computation decides either; state precisely what would (a synchronizing word for positive entropy; a finite follower-set closure for soficity) and report that neither was found to 60 | half a page | small but necessary |
| Shields as automata-theoretic certificates | C | The classification of (b) above is the theorem this paper should carry | shared | high |

## Literature sweep 2026-09-17: what changes (five files in `docs/rule30/literature-2026-09-17/`)

- Naming and framing for both papers: the shield is a blocking word (Blanchard and Tisseur
  2000 section 2.2; Kůrka's classification); two-sided Rule 30 has none, the driven half-line
  has them, so shielded seeds are equicontinuity points of the driven dynamics. State the
  classification theorem in that language.
- The reduction has a cryptanalytic precedent: Meier and Staffelbach, EUROCRYPT 1991, guess
  the right half and back-substitute the left through the centre column; their 18.1 bits over
  150 cells (0.121 bit per cell) sits next to the 0.124-bit bound. DONE
  (`forward-boundary/fibre_entropy.py`, log alongside): with the width-16 seed uniform,
  `H(seed | rho_0..rho_(k-1)) / 16` is 0.54 at `k = 16`, 0.25 at 64, 0.128 at 128, 0.099 at
  256; the residual entropy per seed cell depends on the trace length over the width, and
  their geometry (150 guessed cells, 150 centre bits) is not ours, so the 0.121 is not
  confirmed as the same number. Report the curve, not a coincidence.
- Kornyak 2010 (arXiv:1006.1754 section 3.2.2): Gröbner basis of the rule
  `{qr+s+r+q+p, q(s+p+1), r(s+p+1)}`; the two annihilator-type elements say the step is
  affine whenever a neighbour is 1. Cite it beside the hard-core affine window.
- Non-soficity of `R` by Kopra 2020 (arXiv:2005.05112, Thm 3.18) is blocked: the proof
  needs a closed class of configurations with no eventually periodic trace, and the
  shielded finite seeds have eventually periodic traces. Record this as a reason the
  question is hard, not as a route.
- Soficity from finite data is undecidable in principle (Cervelle, Formenti, Guillon 2010
  Thm 5.6; Kopra 2020 Thm 4.3: a sofic shift with the same complexity function at every
  length). Retire the follower-set line; S1's withdrawal becomes a citation.
- Lower bound on `h(R)` by synchronizing words (Pavlov 2020 Thm 1.3; Blanchard and Hansel
  1986): possible only if `R` is synchronized; Kopra 2020 Thm 3.21 shows the sibling
  multiplication-automaton trace is not, and shields are absorbing, the opposite of
  synchronization. Test at most once: a candidate `m` with `um, mv in L` implying `umv in L`
  on SAT samples; expect none.
- Automaticity floor (Rowland and Yassawi 2015 Thm 1.1 with Christol): a 2-kernel count on
  the width-16 traces and on demand sequences certifies "no algebraic recurrence below
  `2^k` states"; cheap, weak, optional.
- Quantum and statistical-mechanics analogues: directional Lyapunov exponents (Courbage and
  Kaminski 2006) are direct but negative for a proof; the rest is analogy. Circuit
  complexity: Neary and Woods for Rule 110 is the only elementary-CA prediction-complexity
  theorem; nothing bounds a certificate for a Rule 30 column.

## Not worth doing

- (Overridden by David 2026-09-17: push the census as far as possible.) The streaming
  instrument `forward-boundary/census_scale.py` (per-chunk statistics, hashed distinctness,
  top 200 kept, validated at width 16: max 26, 31,779 distinct, tail 17) runs through
  `forward-boundary/census_drive.sh 6` (six parts per width on the 10-core machine, merged;
  `census_drive.log` is the progress ledger): widths 22, 24, 26, 28 at `M = 4096` and width
  30 at `M = 1024` (cost grows as `N M^2`, trials as `N M`, so the last buys eight times the
  trials per CPU hour and still catches any counterexample of left width under 1,024).
  Results `census_scale_w{W}_M{M}.log` and `.json`. Fair-coin line `log2(N_distinct M)`
  about 34, 36, 38, 40 and 40; each report prints the count of seeds at or above line + 3,
  the signal to look at, and the deepest twelve seeds with their tail runs.
- Another proof-search round with the same tools on S3: two rounds, eight refuters, no
  proof; the obstruction is structural (`RESULTS-RIGHT-SEED-MARGIN.md` section 12).
- Any statement about the single-cell seed: the vacuum's trace is chaotic to `2^16` and
  nothing here reaches it.
