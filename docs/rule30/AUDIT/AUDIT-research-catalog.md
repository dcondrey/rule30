# Research catalog review and the next proof obligations

Reviewed 2026-09-13. P1, P2 and P3 remain open.

The extended review produced a new mathematical result: **every legal
auxiliary original with two-step ancestor capacity Q_2<=17 dies within
24 successful updates and has at most 14 repeats, uniformly over original
length; both bounds are sharp.** The
[proof and reproducible certificates](../RESULTS-other/RESULTS-capacity17-mortality.md)
close the previously capped six-ancestor family and classify all thirteen
endpoint patterns in this capacity range. The next capacity level, 18,
introduces two independently repeated blocks.

The database and artifact now distinguish **what a record says, its exact
evidence and scope, and which missing argument would advance a prize
problem**. Status counts and embedding proximity do not supply such an
argument. This remains an incomplete proof audit of the wider archive.

Open the [replacement research atlas](../../rule30_research_atlas.html).
Its editable sources are [the template](../../../data/research-metadata/research_atlas_template.html)
[the interface extensions](../../research_atlas_extensions.js),
[the route cards](../../../data/research-metadata/research_routes.json),
[the typed proof map](../../../data/research-metadata/research_synthesis.json), and
[the operator registry](../../../data/research-metadata/research_operators.json). The original
hosted artifact (link omitted)
loaded a shell, but its content request encountered a browser access check.
This review examined the local database, embedding generator and projection;
it cannot assess the original artifact's rendered interface. The hosted
artifact was not updated. The replacement is a standalone local HTML
file with its data embedded, requiring neither a server nor network access.

## What the audit found

The pre-review database had 1,292 records, while its documentation still
reported 1,253. It contained 394 numbered section-heading titles, some
truncated before their formula. None of its 88 matrix records had structured
entries, dimensions or state space. A number were introductions to data
tables rather than matrices. One purported proved lemma was a reproduction
command. These defects make the old full-coverage claim untenable.

The first pass repaired fourteen records and added two explicit wedge
claims. The extended pass repaired another nineteen pivotal records and
added twelve, including the new theorem, witness, precise open separators,
operator definition and degree-scope correction. The database has
**1,306 records**, with prior extractions preserved in `revision_history`.
Seventeen operators have reviewed domain, codomain, arithmetic, update-axis
and boundary contracts. Thirty-three likely non-claims remain preserved
and excluded from ordinary claim results.

A second retrieval layer covers **514 source documents**, including the
referenced TeX proof. Complete sections and overlapping vector passages
include material missed by the old extractor. Eighty headings explicitly
signal corrections, retractions or supersessions. These passages carry no
automatically inferred theorem status. The source manifest gives exact
current section/passages counts and content hashes.

Automatic review still finds 380 heading-style titles, 232 short-statement
signals, 67 unstructured matrix/table records, 314 missing scopes, 62
proved-plus-numerical labels and 33 proved records without an evidence
method. Signals overlap and are not verdicts. The remaining archive has
not received a complete claim-by-claim proof audit.

The [generated audit](../../../data/research-metadata/rule30_research_db_audit.json) lists each record's
signals, current source excerpt and hash, unresolved references, and markdown
files with no records. File coverage does not imply claim coverage. Negative
results and refuted conjectures are valuable research objects and should not
be excluded merely because they are not positive theorems.

## Corrections that change the interpretation of a route

### Binary wedge: retain the lower threshold and distinguish the two bounds

The [source](../../../experiments/rule30/p1-period2-invariant/RESULTS-BINARY-WEDGE-HORIZON.md)
defines the repaired target as

```text
M_c(n) <= n+1 for every n>=7 and c in {2,3}.
```

The restriction is essential: exact replay gives `M_3(5)=8` and `M_2(6)=9`.
The compact index omitted this restriction and is corrected. Small DLP
cases need their own guards and exclusions; they cannot be supplied by
pretending the binary-wedge bound holds at every positive length.

At `n=15,c=3`, `W=111122211212112` survives 16 binary continuation symbols
and then forces `0`. This refutes the sharper `M_c(n)<=n`, while saturating
the repaired `n+1` bound. They now have separate stable records,
`r30-bwh-sharp-refuted` and `r30-bwh-plus`. The implication record is complete,
the census and random sample are bounds rather than matrices, and the actual
high/defect-coordinate Peel operator has explicit state space and entries.

The repaired bound remains unproved beyond its finite evidence. It would
close the period-two rung through the existing reductions, not all of P1.

**Correction, 2026-09-17: the "new algebraic move" condition below is too
strong.** The exhaustive census now runs to `n=29`, over all `2^29` sources at
the top length, and it measures the bound's slack rather than only its
survival. `g(n) = max_c M_c(n)` fits `0.871 n + 0.24` over `7 <= n <= 29`, so
`g(n) - n` falls at `-0.129` per unit `n`. `(BWH+)` is
therefore **not asymptotically tight**, and the `n=15` saturation is a small-`n`
artifact rather than a near miss of a sharp threshold.

The consequence for priority is direct. A proof does not need to hit `n+1`
exactly. Any counting, entropy or compression argument giving `g(n) <= 0.95 n`
for all `n >= N_0` closes the rung when combined with the census below `N_0`,
and the census supplies `N_0 <= 30` for free. That is `0.079 n` of headroom
above the measured growth, and the headroom is **shrinking**: the fitted slope
has risen at every extension, `0.842` at `n<=27`, `0.851` at `n<=28`, `0.871` at
`n<=29`, and the three highest slacks rise rather than fall. Read the next
census row for the slope. If two more lengths move it the same way, this
correction expires and the route goes back where it was. The route's remaining cost is a lossy asymptotic
bound plus a finite check, not a uniform induction retaining both boundary
equations, and the success criterion in the table below is amended to say so.

This does not raise `(BWH+)` above SEP. SEP retains actual reachability and the
hard-core and terminal predicates, which `(BWH+)` discards, and that ordering is
unchanged. What changes is the *kind* of argument the binary-wedge route is
waiting for, and therefore who could pick it up.

### Boolean degree: composition gives an upper bound, not equality

The first database record asserted that eliminating intermediate rows gives
degree exactly `2^n` and used this as an impossibility argument. That is
false for the Boolean coordinate function. Literal neighborhood evolution
and an independent truth-table Möbius transform give degrees `2,3,5,7` at
times `1,2,3,4`. Time three already contradicts the claimed equality.

The source's own later table reported degree five at time three. The faulty
paragraph in [ARM4](../ARCHITECTURE/ARM4-frequency-domain.md) is corrected, and record
`63545dd40d2eea5a` retains its original statement with status `refuted`, its
counterexample and its correction history. The correction does not provide
a fast singleton algorithm or a general computational lower bound.

### Sequential degree is not memory complexity

The PSI source had appended a correction that the original database omitted.
Its earlier assertion that every full-degree recursion needs unbounded state
is false: AND of n input bits has degree n and a two-state sequential
machine. The new records preserve the refuted inference and its exact
counterexample separately. The actual finite PSI degree measurements remain
valid within their measured range. The four-state single-column transducer
also remains valid; its growing source-level composite needs its own proof.

The old record that classified an independence heuristic as a refutation of
BWH+ is corrected. An unproved random model does not refute a deterministic
conjecture. Likewise, six R7 state counts no longer masquerade as a proof
that their ratios converge to four. These are substantive distinctions for
choosing a research direction.

## Which work could move the mathematics forward

The initial version of this review placed BWH+ first. That priority was too
strong: the source's current research ladder prioritizes the endpoint-derived
separator SEP, which retains actual reachability and the hard-core/terminal
predicates. The revised atlas corrects that choice and gives the new
capacity-18 case a concrete experimental role. BWH+ remains a lower-priority
relaxation to revisit only with a new algebraic move. This is editorial
judgment, not a success probability inferred from vectors.

| Route | Missing statement | Concrete success criterion | Scope of payoff |
|---|---|---|---|
| P1 endpoint-derived SEP / RW | Separate both constant tails from the actual hard-core inverse image | Uniform invariant, normal form or valid quotient retaining the complete ordered state | Nonconstant period two |
| P1 next capacity case | Uniform mortality for two-parameter capacity-18 families | A closed joint column-action set retaining every seam, suffix birth and chronological guard | Extends the proved Q_2<=17 base case; not unrestricted mortality |
| P1 binary wedge (lower priority) | `M_c(n)<=n+1` for all `n>=7` | Amended 2026-09-17: a *lossy* asymptotic bound, `g(n)<=0.95 n` for `n>=N_0`, plus the exhaustive census below `N_0` (free to `N_0<=30`), while the measured slope stays under `0.95`. A uniform induction retaining both boundary equations would also do it but is no longer the only route; preserve the n=15 control | Nonconstant period two |
| P1 repeat budget | For each `r`, some finite `B(r)` bounds all repeats | A history-dependent, independently checkable potential or amortized bound valid through seam switches and plateaus | Auxiliary mortality and the period-two reduction |
| P2 ordered energy | Seed-specific loss before shell scale | Force `V_(k,j_k)->0` while `k-j_k->infinity`, using signed adjacent-block contrast and explicit boundary terms | P2 |
| P2 quarter-wave potential | `max_(t<=T)|P_t|=o(T)` for the singleton seed | Phase-aware inequalities `|P_t|<=epsilon_h t+C_h`, uniform in time with `epsilon_h->0` | A separate spatial milestone; current cancellation still needed |
| P3 exact query cost | A justified cost theorem in an explicit uniform model | An exact composable summary with preprocessing, construction and decoding costs included | Initially an algorithm-class result, not general P3 |

The repeat-budget route only needs **some finite** bound. Its known lower
bound on repeats gives
`N<=2^(B(r)+1)(r+2)-r-1`; demanding the sharp `D<=r-1` is unnecessary.
However, raw ancestor counts have repeat plateaus and cannot serve as the
required strict descent. See [the repeat report](../RESULTS-other/RESULTS-repeat-budget-lower-bound.md)
and [the count obstruction](../RESULTS-other/RESULTS-fixed-origin-history-count.md).

For P2, the [flexible-scale criterion](../RESULTS-p2/RESULTS-p2-flexible-scale-audit.md)
is an equivalence, not a newly established decay bound. Preserve exact
ordered contrast: at the recorded `k=28,j=26` example, a sign-diversity
certificate detects no loss while over 99.85% of normalized energy vanishes
in two merges. A next certificate should survive this control and actual
zero-loss levels. Larger simulations alone do not supply the missing
uniform seed estimate.

The [quarter-wave milestone](../RESULTS-other/RESULTS-quarter-wave-current-target.md) is
useful because it isolates a spatial theorem without claiming a density
solution. A first meaningful result is a uniform coefficient below the
trivial `1/4`. Preserve the singleton seed and positions modulo four:
[other finite origins](../RESULTS-other/RESULTS-quarter-wave-origin-obstruction.md) can
reach maximal coherence. A spatial phase matrix has undamped modes, and a
fitted stochastic boundary model is not the singleton temporal law.

## Database and artifact behavior

- Reported status and recorded evidence have separate fields and filters.
  Missing scope means unknown. Source snapshots record portable paths,
  source lines and SHA-256 hashes. Line existence is checked; semantic claim
  anchoring is not automatically certified.
- The declared-reference graph contains 189 resolved declared prerequisite references.
  Its direction is claim to prerequisite. Only explicit IDs and unique
  exact titles resolve. The 296 unmatched or ambiguous references stay
  visible. Word-overlap candidates are suggestions, never proof edges.
- Transitive open/negative prerequisites and cycles are review diagnostics.
  A reference to a refutation may itself support a valid obstruction;
  automatic status propagation would be unsound. No such propagation is
  performed.
- A separate curated map contains 14 proof nodes and 11 typed relations:
  sufficient implication, equivalence, partial case, proposed extension and
  invalid inference. Partial cases never automatically prove their targets.
- The vectors include operator definitions, scope and assumptions. Model
  names and text hashes identify cached vectors; similarity search refuses
  stale content and matches by record ID. A semantic neighbor is not a
  logically compatible premise.
- Merging preserves distinct claims on one source line and existing IDs.
  Status conflicts, duplicate IDs, malformed JSON and missing input files
  fail visibly. Atomic writes check for concurrent database changes.
- Hybrid source retrieval fuses lexical BM25 and semantic ranks, returning
  complete source context and links to later amendment sections. For the
  query “algebraic degree bounded sequential memory”, the missing PSI
  section-11 correction ranked first in the checked run. Scores are search
  rankings, not truth probabilities. Source/code hash mismatches fail
  explicitly rather than silently serving a stale snapshot.
- The offline artifact supports seven route cards, a typed proof map,
  operator comparisons, a complete source library, filters, a pan/zoom semantic
  plot, accessible claim lists, source excerpts, matrix definitions,
  prerequisite/unresolved-reference inspection, correction history, a
  review queue and export of the filtered view.

No status-count progress bar is used. Git first-added dates in the legacy
projection describe source files, not proof dates or status transitions.
The archive still needs systematic re-extraction of flagged sections into
atomic claims with exact hypotheses, quantified domains, source anchors and
explicitly reviewed logical relationships.

## Reproduction and limits

[verify_catalog_math.py](../../../scripts/research-pipeline/verify_catalog_math.py) replays the Boolean
ANF checks, the literal wedge census through length seven, the n=15 witness,
and 6,152 comparisons between literal and bit-sliced continuation cells.
[The saved output](../../../data/research-metadata/catalog_math_verification.json) records the results.
This is a finite exact audit, not a replay of every recorded experiment or
a proof of a conjecture.

The extended capacity certificate independently checks every periodic
family using frozen whole-row scans, every chronological guard and scalar
tape, all repeat maxima, and all source fingerprints. It also cross-checks
10,922 small original frontiers against the inverse-count formulation.
The new tests reject a missing grammar family, a wrong capacity label,
unclosed periods and invented scalar tapes. Signed matrix identities are
checked in all 32 local cases; all eleven integer recurrence moments are
recomputed exactly. The computational proof is not a proof-assistant
formalization.

The 36 catalog, source-index, mathematics, query and merge tests also cover
ambiguous references, cycles,
status conflicts, same-line distinct claims, stale/reordered vectors,
missing scope, source drift and non-claim filtering. The browser integration
test exercises the generated artifact offline, including routes, record
details, structured operators, filters, pagination, map interaction, JSON
export and a mobile viewport. Commands and rebuild instructions are in
the [database guide](../../reference-docs/VECTOR_DATABASE_GUIDE.md).
