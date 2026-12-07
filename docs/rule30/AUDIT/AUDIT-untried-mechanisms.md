**Untried and unregistered mechanisms for P1 / PT2, 2026-09-15**

Status: audit of the route registers (`PATH.md` sections 4 and 7,
`EXPERIMENT-ATLAS.md`, `experiments/attack-series/frontier_attack/FINDINGS.md`)
by a completeness critic, then every claim re-verified against the cited
files by an independent reader. Register-row numbers are cited instead of
`PATH.md` / `START-HERE.md` line numbers, which were offset by fourteen
lines in today's working tree against the version the critic read. No
mechanism below is claimed to be promising; "untried" means no register row
uses it. No prize result.

**1. Untried: no register row, confirmed by repo-wide grep.**

1a. Well-quasi-order pumping on the reconstruction queue. `higman`,
`well-quasi`, `wqo`, `kruskal` occur in exactly three places
(`EXPERIMENT-ATLAS.md:371`, `RESULTS-HOLONOMY-DEFECT-CLOSURE.md:174`, and a
since-removed working note), all the same kill of an ordinal rank on
bounded defect annotations; synonyms (subword embedding, minimal bad
sequence, Dickson, Dershowitz) are absent. The queue language of
`RESULTS-CONSTANT-TAIL-QUEUE.md` is an invariant subshift of finite type in
substance (forbidden words `20`, `22`, `011`, lines 140 and 150) and grows
one symbol per step, so an immortal orbit is an infinite sequence of words
and Higman gives `i < j` with `q_i` embedding in `q_j`. The missing lemma is
compatibility of lifetime with embedding (`q` embeds in `q'` implies
`lifetime(q') <= lifetime(q) + c`); with it, pumping contradicts
immortality. Obstruction A and E do not apply (all-length words, no
ensemble); H applies only if the lemma is checked finitely rather than
proved; Rule 90 has no OR queue, so control B has no analogue. Cheapest
kill: test the lemma over the existing exhaustive queue census.

1b. Polynomial certificates for the PT2 instances. Ideal-membership work
exists only in hard-core coordinates `rho_1..rho_n`
(`RESULTS-DYNAMIC-BOOLEAN-IDEAL.md` through `n = 12`,
`RESULTS-PLATEAU-BEZOUT.md` at `n = 10`; `EXPERIMENT-ATLAS.md:153`: "No
uniform support/degree bound"). The word `nullstellensatz` occurs nowhere.
Row 31 (`Tr_0(y) != Tr_0(F^p(y))`) has exhaustive negative instances that
were never re-encoded as polynomial systems over the raw seed bits, so no
certificate degree or template in the width was ever extracted. Obstruction
I (`PATH.md` section 9.2) is "satisfiable-and-small" with the input fixed to
the lone seed; PT2 instances are unsatisfiable over all seeds, so I does not
apply. H is escaped only by a template proved for every width. Attempted
today: 88 exact Nullstellensatz certificates at widths `<= 11` with
certificate degree growing as `floor((w-1)/3)`, which refutes any
bounded-degree width-independent F2 certificate on that range (independently
reproduced; see
`experiments/rule30/p1-period2-invariant/RESULTS-PT2-PANEL-2026-09-15.md`).
The remaining question is polynomial-calculus (dynamic) degree, not
measured; if it also grows with `w`, the class is dead.

1c. Windowed survivor-count contraction over all length-`n` seeds.
`PREREGISTRATION-MEASURE-SUPPRESSION.md` is `Status: design only`.
`RESULTS-MEASURE-SUPPRESSION.md` ran V3(b) and V4 (verdict at line 11:
V3(b) holds with an index correction, mechanism M3 survives), left V5 as an
unfilled placeholder (line 179), and never ran the census V2. No register
row. `RESULTS-PLATEAU-BEZOUT.md:14` gives
`|V_0..V_9| = 144, 72, 28, 11, 11, 6, 6, 6, 6, 0` at `n = 10`, so per-level
contraction is false and any inequality must be windowed
(`N_(j+k)(n) <= lambda^k N_j(n)` with `k >= 5`), uniform in `n`. PT2's
quantifier is over all finite seeds, so E does not apply. Cheapest test:
the maximal plateau length over `n = 10..15`.

**2. Tried but unregistered.** Base-three and Cobham-type automaticity is
not untried: `RESULTS-r1-ternary-epcentre-obstruction.md` (2026-09-09,
evidence K), `RESULTS-r1-radix-automatic-period-bound.md`,
`RESULTS-r1-automatic-full-predicate.md` and `ARM9-factor-complexity.md`
exist, and `radix-automatic-period-bound.json` carries base-3 regressions.
None appears in `PATH.md`, `EXPERIMENT-ATLAS.md` or `FACT-INDEX.md`. That
is why a critic reading only the registers called the class untried. Rows
17, 46 and 74 are base-2 only; row 88 records no functional equation in
base 2. Register rows are owed for the four files.

**3. Kills that were encoding-specific, verified.**

- Row 73 (`FINDINGS.md:314`): preimage-tree descent killed as column-blind
  on `Z_N` branching; on `Z` with finite support the object is the leftward
  reconstruction queue, whose potentials were tested only on lifetimes 2 to
  11 (`RESULTS-LYAPUNOV-POTENTIAL-SEARCH.md:1-12`).
- `obstruction/BOUNDED-CERTIFICATE-OBSTRUCTIONS.md:188-233`, Prop 3:
  rational additive potentials unsatisfiable for widths 1 to 5 only; lines
  219-220: width six and arbitrary width not classified.
- `RESULTS-SUBINVARIANT-CERTIFICATE.md:14-16`: the weight (Vere-Jones, line
  29) killed for additive position-indexed anti-diagonal weights only.
- Row 82 (`FINDINGS.md:323`): trace soficness killed because width-1
  `Sigma_1` is the full shift for every left-permutive rule; `Sigma_2` open
  with at least 492 follower sets; the trace subshift restricted to
  finite-support seeds was never the object.
- Row 88 (`FINDINGS.md:329`): 2-adic Newton polygon killed for lack of a
  functional equation; the queue survival cocycle
  `L_(h+1) = L_0 cap Q_c^(-1)(L_h)` (`START-HERE.md`, section "regular
  cocycle") has rational generating functions never given a valuation
  argument.
- Rows 46 and 74 (`FINDINGS.md:315`): generic Lemma L refuted by Bridy
  Ex. 2.14 (height half) and Ex. 2.15 (order half,
  `bridy_verification.md:191, 226`); a Rule-30-specific conditional height
  bound is stated as possible and unavailable.
- Rows 57 to 59: column-blindness is a property of raw-window statistics;
  the scope correction (obstruction C) leaves Rule-30-specific identities
  linking a statistic to the centre unexcluded.

**4. Explorations closed today, so they are not reopened.** Right-cone
diagonal periodicity with power-of-two periods is row 34 (Rowland 2006
Lemma 2), re-derived once more today with the same `~2.4 log2 t` ordered
depth; see `RESULTS-r1-0001-wake-cone.md` section 1. Jen 1990 Prop. 3 is
exactly as `PATH.md` section 8.1 states it (at most one eventually periodic
column from any finite configuration for Rule 30's class), re-verified from
the preprint; no published theory of a half-line under a single periodic
boundary column exists, and Kopra's class has zero citing works as of
today.
