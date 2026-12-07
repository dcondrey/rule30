# Review queue: `proved` records carrying no evidence method

Opened 2026-09-15. Source: `research_catalog.inspect_record`, the
`proved_label_without_evidence_method` flag, which fires when
`status == "proved"` and `verified_by.method == "none"`.

**32 records, 27 source files** when opened; the flag counts 22 as of
2026-09-16, the queue having been drawn down by later source reviews rather
than by this document, which still proposes nothing. `eee31f363c16716b` is
one of the ten: the 2026-09-16 eventual-period review set its
`verified_by.method` to `analytical` on the derivation quoted below.

This document records, per record, what the
cited source document actually says about how the claim was verified, quoted
rather than characterised. It proposes nothing to the catalog: deciding what a
record's `verified_by.method` should hold is a research-review call, and
`verified_by.method` drives `evidence.kind`, so writing to it from a source
reading would convert a reading into machine-visible verification provenance on
a claim labelled `proved`.

## Why `none` is not simply "this one is a prose proof"

`analytical` is a legal and dominant value of `verified_by.method`: 558 records
carry it, 441 of them `proved`. The full vocabulary in use is `analytical` 558,
`exhaustive` 431, `none` 289, `numerical` 125, `SAT` 90. So the corpus already
has a way to record "proved by written argument, no computation", and these 32
are not using it. The flag is measuring a real gap, not a stylistic one.

## What this review cannot establish

All 32 records carry
`evidence: {"kind": "unspecified", "basis": "method_metadata_only",
"independently_reproduced": false}`, and **zero of the 32 carry
`proof_and_checker_artifacts`** -- no checker source, no certificate, no
fingerprint. No amount of source reading changes that. Even where a source
states plainly that an exhaustive check was run, the catalog holds no artifact
by which anyone could re-run it, so the best this review can reach is *what the
document claims*, never *independently reproduced*. Any record promoted out of
`none` on the strength of this document is still a reported method, and its
`evidence.basis` stays `method_metadata_only` until a checker artifact exists.

## Buckets

- **A, computational.** The source states a finite or computational check was
  run for this claim, and names its kind and usually its size.
- **B, derivation.** The source gives a written mathematical argument for this
  claim and states no computation for it.
- **C, nothing.** The source says nothing about how this claim was verified: it
  is asserted, cited to an external result, or only summarised.

C is the bucket that matters. A `proved` label in bucket C has no support in its
own source.

## Result

**A 7 · B 15 · C 10.**

Fifteen of the 32 are written derivations whose sources say so plainly, and
several of those sources go out of their way to deny that their computation is
the warrant -- "the finite checks validate implementations and indexing rather
than extrapolating a prize conclusion", "a finite local proof of an arbitrary-word
identity, not bounded enumeration", "the loop over windows is a regression check
for the formulas, not the source of the all-window quantifier". For this group,
`verified_by.method: "none"` looks like an extraction gap against a corpus that
already uses `analytical` 558 times.

Seven state a real computation with a bound, and in five of those seven the
source itself refuses to call the claim proved on that basis.

Ten have no support in their own source. Two of the ten are pointers into another
document (`bba8b9f466f22ce0`, `af0d5884960f3719`), three are summary or index
files restating a result established elsewhere (`1923942dd4da0091`,
`eccd41129c3e0743`, `efc2968ef935bc81`), and the rest describe work still open.

### Seven records do not faithfully state their source

This is the sharper finding, and it is independent of the method question. Seven
of the 32 carry a statement that the cited source does not support as written:

| record | defect |
|---|---|
| `4f7de6ae81c53071` | statement appears nowhere in the file; cited line is unrelated prose |
| `00f6ba1f75d06be2` | statement is transposed -- the source fixes the right half and derives the left |
| `980dbb5bf3ef92a1` | cited line 78 is a different item ("The Rule 90 split") |
| `3b2a76c18a822df5` | statement is a truncated sentence fragment, not a claim |
| `bba8b9f466f22ce0` | statement is a citation line pointing into another file |
| `efc2968ef935bc81` | cited line is a Markdown table delimiter; the stored clause "all reachable implications certified" is contradicted at L23-24 of the same file |
| `4b71c393e0c9ffb2` | session checkpoint narrative stored as `type: bound`, `status: proved` |

All seven are `status: proved`. Two of them, `efc2968ef935bc81` and
`4b71c393e0c9ffb2`, are not mathematical statements at all.

This is what `provenance.anchor_verified` does not catch: it is `false` on all 32,
but also on 1,278 of the 1,493 records corpus-wide, so it records that semantic
alignment was never checked rather than that any particular record is wrong.

## Anchor review, 2026-09-15

The seven mis-stated records were taken back to their sources. Only two were
repairs. Three state a claim that another record already carries correctly, so
"re-extracting" them would manufacture a duplicate, and two are not mathematical
statements at all. Withdrawing a record from a research catalog is a decision for
the maintainer, so the five are written up here and not applied.

### Repaired

Applied through `review_catalog_records.py` under review id
`2026-09-15-anchor-review`, which preserves each original in
`revision_history`.

| record | was | now |
|---|---|---|
| `3b2a76c18a822df5` | the fragment "Let \`I\` be the inverse-terminal diagonal and", line 11 | identity (1), `P^n(I(f)) = sigma^(2n) I(E)`, line 30 |
| `bba8b9f466f22ce0` | the citation line "\`MEMO-PHI-OVER-4-FIRST-MOMENT.md:38-41\` states the Fibonacci-times-fiber bound:", line 8 | the bound itself, `|S_k| <= Fib(k+1) * max_fiber = 2^n (phi/4)^k`, line 13 |

`bba8b9f466f22ce0`'s scope now records that the bound is quoted rather than
established in the citing document, whose own header reads "This is a
**synthesis of results already on record** [...] it is not a new proof".
`MEMO-PHI-OVER-4-FIRST-MOMENT.md`, the stated origin, carries **no catalog
records of its own** — the bound everything reduces to has never been extracted
from the file that states it.

### Applied, 2026-09-15

All of the below went through `review_catalog_records.py` under review id
`2026-09-15-anchor-review`, which keeps each original in `revision_history`.
Nothing is deleted: ids stay resolvable, and nothing in the catalog, the
synthesis, the operators or the routes referenced any of them.

**Seven retracted.** Four are statements their cited source does not contain,
three are duplicates or non-claims:

| record | why |
|---|---|
| `4f7de6ae81c53071` | statement absent from the file; already recorded as `b73d29804e858707` |
| `2e58793889dde5b2` | "odd-length", "right cone" appear nowhere in `RESULTS-zero-tail.md` |
| `72267d3b143d3026` | the bound `O(log r)` has no basis in the file |
| `7c67eddcfea00140` | "five language classes L_0 through L_4" describes a classification the source does not contain |
| `980dbb5bf3ef92a1` | duplicate of `f970c5d83483e733` and `e186a5b52c7a2597` |
| `efc2968ef935bc81` | an index row in a file that disclaims being a source |
| `4b71c393e0c9ffb2` | a session checkpoint note stored as a `bound` |

**Four of the seven are on one file.** `docs/rule30/RESULTS-other/RESULTS-zero-tail.md` carried
five records; four were fabricated and the fifth had its statement transposed.
The document's real content — the zero-tail theorem, the closed invariant classes
`C_m`, the bounded constraint certificate — is not in the catalog at all. It is
not a record-level defect there; the file's extraction was wholesale wrong, and
it belongs in the re-extraction backlog.

**One corrected rather than retracted.** `00f6ba1f75d06be2` now states the
triangular uniqueness theorem in the source's direction — fix the right half,
derive the left — anchored at line 64. Its scope names `4df598efc9aa5d84`
explicitly, so the pair reads as the zero-tail proof step restating the
inverse-trace theorem rather than as undetected duplication.

**Bucket C resolved.** Of the ten, three were retracted above and one
(`bba8b9f466f22ce0`) was repaired. The remaining six split as the evidence
required, not by a uniform rule:

- `af0d5884960f3719` and `6754dfe3f1802380` **overclaimed against the catalog
  itself.** Each imports a theorem from a named sibling document, and in both
  cases that document's record is `conditional`: `fb4fd1c6ef41f1f9` and
  `f9eeeaff1b4cb142`. Both are now `conditional` with a `depends_on` edge to the
  record that establishes them, so the pointer resolves.
- `0290d949583c4260` and `38c70cc0a2d146ae` are `conjectured`. Their sources say
  so: "Neither target follows from the existing finite ranks", and "What remains
  is to define the common coordinate map [...] and prove that a token [...]
  cannot be reused".
- `1923942dd4da0091` and `eccd41129c3e0743` keep their recorded status and gain a
  scope line saying they are synthesis restatements with no establishing report
  identified. The review found no evidence either way, only that the citing
  document does not establish them; asserting otherwise would be the same
  overclaim in the opposite direction.

### The candidates as first assessed

**`4f7de6ae81c53071`** — `docs/rule30/RESULTS-other/RESULTS-zero-tail.md:12`, "OR-latch pin
invariant". Its statement, "Whenever center is 1, left at next time must be
NOT(center) = 0", appears nowhere in that file. It is a paraphrase of
`RESULTS-inverse-trace.md:98`: "if the center is eventually one, the same
recurrence forces its left neighbor eventually zero, making the width-two trace
`(-1,0)` eventually constant, contrary to Kopra's width-two theorem." That
sentence is already record **`b73d29804e858707`**, "Constant-one period word
ruled out via Kopra's width-two theorem". There is nothing at the cited line to
extract and nothing missing from the catalog.

**`980dbb5bf3ef92a1`** — `docs/rule30/RESULTS-ordered-wedge-glide.md:78`, "Glide
isometry preservation". Line 78 is inside item 4, "The Rule 90 split", whose
content is already record **`f970c5d83483e733`** ("Rule 90 OR-absorbing
failure", same file, line 134). The glide form it seems to be reaching for, at
lines 53-62, is already record **`e186a5b52c7a2597`** ("Light-cone frame
left-region glide", same file, line 43). Both halves of this record are covered;
it adds a third, vaguer copy.

**`00f6ba1f75d06be2`** — `docs/rule30/RESULTS-other/RESULTS-zero-tail.md:42`, "Triangular
uniqueness of center tail". Correctable in principle: the real claim is at lines
64-65, "Fix a complete right half `a(x)` for `x >= 0` and a desired center trace.
At most one left half realizes them." But that is the same theorem as
**`4df598efc9aa5d84`** (`RESULTS-inverse-trace.md:17`), which states it in full
with its left-permutivity justification. Repairing this record turns a wrong
statement into a duplicate one. Either retract it, or keep it with a scope line
saying it is the zero-tail proof step restating `4df598efc9aa5d84`.

### The two that are not mathematical statements

**`efc2968ef935bc81`** — `docs/rule30/START-HERE.md:12`, `type: lemma`,
`status: proved`, statement "The period-two same-orbit rung is currently at the
frontier of P1 work; all reachable implications certified".

Line 12 is the Markdown table delimiter `|---|---|---|`. Line 13 is an index
row: `| P1: center-column nonperiodicity | **OPEN** | R1's OR-specific zero-set
obligation; within it, the period-two same-orbit rung |`. The file disclaims
being a source at all:

> Purpose: resume this project with the fewest tokens consistent with not
> repeating work.  This file routes to authoritative sources; it is not itself a
> source for publication claims. (L5-7)

And the record's second clause is contradicted ten lines below the row it came
from:

> No document proves a nonconstant-period exclusion, density convergence for the
> lone seed, or a computational lower bound. (L23-24)

So a navigation file's own "OPEN" row became a `proved` lemma asserting
certification, in direct contradiction to the same file. There is no correct
extraction: an index row is not a claim.

**`4b71c393e0c9ffb2`** — `experiments/rule30/p1-period2-invariant/RESULTS-KSTAR-GAMMA-EXTENDED.md:161`,
`type: bound`, `status: proved`, statement beginning "This is an autonomous
extended run; no user has taken over the write-up."

The extraction is faithful to the line; the line is a session checkpoint note:

> ## Checkpoint pass (2026-09-04, ~22:15) -- background jobs still running,
> unattended session continuing (L161)

Stored as a `bound`, it has no quantity, no expression and no mathematical
content. The document's real verification apparatus — "**Verified bit-for-bit
identical** [...] by exhaustive comparison over all edge histories up to length
9 (`equivalence_check`, 3,029,220 incremental steps, zero mismatches)" (L66-69)
— belongs to other statements. There is no correct extraction here either.

### This is a class, not seven records

One spot check outside the 32 found an eighth. **`7c67eddcfea00140`**
(`RESULTS-zero-tail.md:67`, `status: proved`) states "Every center tail belongs
to exactly one of five language classes L_0 through L_4 based on longest run
structure". The file's section 2 (line 81) is "Closed invariant classes",
defining `C_m` for every `m >= 1` — an infinite family indexed by `m`, not five
classes. The token `L_0` occurs once in the whole file, at line 31, as part of
`R_0 = L_0 = 0`. The statement is not a mis-anchor or a truncation; it describes
a classification the source does not contain.

Eight fabricated or mis-anchored statements surfaced from 32 flagged records plus
one spot check. Whatever extraction pass produced them did not verify its output
against the text, and `provenance.anchor_verified` is `false` on 1,278 of 1,493
records, so nothing downstream would have caught it. A re-extraction pass over
the corpus is worth sizing on this evidence; auditing eight records is not.

## Records

### `3c6c018ac0951c51` — B, derivation
`docs/rule30/RESULTS-boundary-ensemble-transfer-obstruction.md:50`

> The preceding triangular bijections imply the exact trace law [...] For every
> finite tail length n, each of the 2^n possible center tails has probability
> exactly 2^-n. This proves joint independence, not just fair one-bit marginals.
> (L47-54)

The document runs a large finite audit in §8 and then assigns it away from this
claim: "All passed. The infinite-length claims are proved in Sections 1-7; the
finite checks validate implementations and indexing rather than extrapolating a
prize conclusion." (L233-235)

### `27c86cefa35ce5b2` — B, derivation
`docs/rule30/RESULTS-constant-high-history-family.md:70`

The erasure lemma (2) carries its proof immediately below the cited line:

> **Proof.** At input site i>=1, if a_(i-1)=1 then `previous_a OR b_i=1`,
> independently of b_i. [...] Each assignment to V(a) represents exactly
> 2^(r-k(a)) original low rows. This proves (2), including the empty tape.
> (L71-77)

The computations in §4 verify the §1/§3 all-length certificate, not this lemma.

### `6754dfe3f1802380` — C, nothing
`docs/rule30/RESULTS-cross-route-synthesis-2026-09-02.md:80`

The claim is asserted as exact with no proof and no check:

> For every nonsingleton endpoint-derived queue, the event letters are exactly
> the three hard-core endpoint transitions [...] (L78-84)

The nearest supporting text is a bare exactness assertion covering six objects
at once (L42-44) and one illustrative example (L86-89). The large counts in the
section ("zero failures on 392,830 word/tail cases through length 23") belong to
a different claim and are labelled "finite evidence only" (L134-136). The
document is itself a synthesis over 58 result reports.

### `4f7de6ae81c53071` — C, and the record is mis-anchored
`docs/rule30/RESULTS-other/RESULTS-zero-tail.md:12`

The record states "Whenever center is 1, left at next time must be
NOT(center) = 0" with title "OR-latch pin invariant". Line 12 is:

> center.  It does **not** rule out a nonconstant eventual period. (L12)

No sentence in the file states the record's claim. The only OR-latch material is
a derivation at L118-126 and a line at L219-220 using the term the other way.
The file's global posture is explicit: "Computation was used only to discover the
recurrence and to check independent implementations; no finite measurement is
used as evidence for the theorem." (L14-16)

### `0290d949583c4260` — C, nothing
`experiments/rule30/p1-period2-invariant/RESULTS-CARTIER-ROUTE-DISPOSITION.md:116`

The cited section states what remains **open**, not a result:

> Two honest all-size targets remain: 1. **Hankel formulation.** Prove that the
> infinite matrix [...] has unbounded rank over `F_2`. (L116-131)

> Neither target follows from the existing finite ranks. (L133)

§7 disclaims the existing computations for it: "Their finite measurements are
retained as calibrated complexity lower bounds, not as evidence for an infinite
conclusion." (L153-166)

### `d9f33e6fbcda38cf` — B, derivation
`experiments/rule30/p1-period2-invariant/RESULTS-CORE-CRAIG-MORPH.md:141`

The disposition rests on parametric law (7), proved in prose at L69-74 ending
"This exhausts the hard-core alphabet.  QED." The source rules out a search
reading directly:

> The failure is structural and parametric, not a failed small-template search.
> (L82-84)

The named script is a regression control (§6, L153-163).

### `85f2fb8d0d5c5056` — B, derivation
`experiments/rule30/p1-period2-invariant/RESULTS-ENDPOINT-RESTART-COCYCLE.md:62`

> Equation (1), followed by one lookup in (4), proves the prefix transition
> [...] Induction gives the indexed restart law (L62-82)

> This is a finite local proof of an arbitrary-word identity, not bounded
> enumeration. (L46-49)

§5 names the computation explicitly as a control: "The printed arbitrary-word and
prefix counts are regression controls.  The all-length proof consists of the
local-square calculation (2)--(3), the induction (6)--(7) [...]" (L196-206)

### `dcfb460911c61b26` — A, computational
`experiments/rule30/p1-period2-invariant/RESULTS-HALVING-ROUTE-DISPOSITION.md:39`

Explicit finite witnesses, replayed by a named solver-free script. No search
horizon is claimed, so no bound is quoted:

> `constant_tail_halving_morph_audit.py` checks these statements literally.
> (L85)

> The collision kills the stated universal parent-only morph without relying on
> any search horizon. (L112-120)

The only A in this group. Note the script is named but is **not** recorded in the
record's `proof_and_checker_artifacts`, which is empty.

### `c3950204cbe085dc` — B, derivation
`experiments/rule30/p1-period2-invariant/RESULTS-LATE-PULL-DIAGONAL.md:31`

An index-arithmetic proof placing a late pull in rows {n, n+1, n+2} (L31-46).
The file's large enumerations (392,830 cases, then 4,194,300) are evidence for
the DLP exclusion, a different claim whose own status block reads "THE EXCLUSION
HAS STRONG FINITE SUPPORT BUT IS NOT PROVED" (L5-7).

### `af0d5884960f3719` — C, imported from another document
`experiments/rule30/p1-period2-invariant/RESULTS-PULL-RAY.md:161`

The recorded bound is attributed, not proved here:

> The third-last pivot theorem gives an exact temporal recurrence for those
> depths and proves `#pulls <= 2 max pull-depth`. [...] See
> `RESULTS-PULL-ANCESTRY-DEPTH.md`. (L161-175)

The 4,115,168-case number in the same paragraph belongs to the adjacent one-chain
claim, which the same sentence calls unproved, so it cannot be read as support
for this bound.

### `269928fd7f63d4c8` — A, formal check plus an external theorem
`docs/rule30/AUDIT-wryan2986-rule30-lab.md:239`

The source states the method in its own table row:

> | Method | elementary Boolean deduction (Lean-checked, no axioms) + correctly
> cited, correctly applied external theorem (Jen 1986-90, restated by Kopra 2023
> Cor. 3.7); no exhaustive search in the proof itself | (L240)

Lean theorem names are given at L36-40, "no `sorry`, no axioms". The source also
excludes finite search as a premise (L170-172). **This is the only record of the
32 whose load-bearing step is an external published theorem cited as a black
box** — the Boolean half is machine-checked here, the contradiction step is not.

### `2cb6433fdb933101` — B, derivation
`docs/rule30/RESULTS-bounded-capacity-language.md:73`

The `4*(K+2)^8` state bound is a saturation-and-commutation argument for all K:

> Fix K and replace every count n by min(n,K+1) after every update. This is
> exact [...] The resulting machine has at most `4*(K+2)^8` noninitial states.
> (L81-86)

The document's computation covers only the K=8 instance (47 states, 99 edges,
L106-108). Cited line 73 is a formula line inside the update block, not the
claim; the claim is at L81-86.

### `1923942dd4da0091` — C, nothing
`docs/rule30/RESULTS-cross-route-synthesis-2026-09-02.md:33`

Exactness of the reduction chain is asserted and attributed to the 58 underlying
reports, with no derivation or check in this file:

> The queue transition, the rotated Peel identity, the `D8` affine action, the
> 13-element Peel-lift monoid, the frontier graph, and the hard-core terminal
> language are exact. (L42-44)

The document's own status line reads "THE PERIOD-TWO REDUCTION IS EXACT, BUT ITS
FINAL UNBOUNDED SEPARATION LEMMA REMAINS OPEN." (L5-6)

### `eee31f363c16716b` — B, derivation
`docs/rule30/RESULTS-eventual-period.md:24`

> **PROVED.**  A finite configuration `x` has an eventually `p`-periodic center
> trace if and only if there is a nonzero finite row `y` on its forward orbit
> such that `Tr_0(y) = Tr_0(F^p(y))`. (L27-33)

The two-line argument follows at L35-40. The SMT exhaustion in the same document
(L15-17) is attached to the finite radius-8 / period-6 exclusions, which the
document calls falsifiers rather than evidence for the open statement.

### `00f6ba1f75d06be2` — B, and the record's statement is transposed
`docs/rule30/RESULTS-other/RESULTS-zero-tail.md:42`

The record reads "For any fixed left row, the center trace uniquely determines
the right column". The source reverses the roles:

> Fix a complete right half `a(x)` for `x >= 0` and a desired center trace.  At
> most one left half realizes them. (L62-66)

The proof is a left-permutivity argument (L67-79). Cited line 42 is `L_m = 1,`,
a line inside the inverse-classification code block, not the claim. **The
statement as stored is not the theorem the source proves.**

### `46a7661382878dda` — B, derivation
`experiments/rule30/p1-period2-invariant/RESULTS-COLUMN-DECOMPOSITION.md:217`

A double induction stated in full and closed with QED (L177-196), giving

> `|Col_L| <= 2^ceil((L+1)/2),     growth base sqrt(2) < 2.` (L198-204)

The finite census is explicitly declared unnecessary for the bound: "sharpness is
not proved at all lengths and is not needed for the bound." (L206-208)

### `3b2a76c18a822df5` — B, and the record's statement is a fragment
`experiments/rule30/p1-period2-invariant/RESULTS-DLP-ROTATED-WEDGE.md:9`

The stored statement is `Let \`I\` be the inverse-terminal diagonal and` — line
11, a truncated sentence, not a claim. The section's actual claim is identity (1)
at L25-30, derived cell by cell, with "No limit, periodic extension, or bounded-
data inference is used in (1)." (L40) The length-7 corpus is a code check:

> This finite corpus checks the implementation; the proof of (1) is the
> all-length rotated-Peel identity. (L104-105)

### `c182b6772c8e7a23` — A, DFA minimization to horizon 7
`experiments/rule30/p1-period2-invariant/RESULTS-EVENTUAL-CONSTANT-TAIL.md:360`

> `constant_tail_language_cocycle.py` constructs this regular preimage and
> minimizes it.  The minimized formula does not contract: for `h>=1` through the
> checked horizon seven it has `4^(h+1)+1` states [...] (L369-373)

The formula update itself (L362-367) is a transducer-closure derivation; the
section's titular finding, the failed contraction, rests on the bounded machine
computation.

### `38c70cc0a2d146ae` — C, an open bridge
`experiments/rule30/p1-period2-invariant/RESULTS-HARD-CORE-PULL-DEPTH.md:101`

Section 4 describes work still to be done:

> What remains is to define the common coordinate map from a pull edge to a
> projected zero-prefix change and prove that a token, or token/phase pair,
> cannot be reused on one ancestry chain. (L116-121)

The large census in §3 (317,811 endpoints at length 26, 514,229 at 27, zero
failures) covers (HCD), a different and also unproved statement: "These counts
are finite evidence only." (L99)

### `ce418eaf1aab9854` — A, exhaustive census, disclaimed as proof
`experiments/rule30/p1-period2-invariant/RESULTS-MIXED-ORIGIN-RETREAT.md:86`

> The same statement for all pulls, including a final unproductive pull, passes
> every invariant queue through length 14.  Consecutive pull positions strictly
> increased in all 16,544 pull events in that regression, but neither finite fact
> is promoted to a theorem. (L94-97)

The check is real and bounded; the source refuses to call the lemma proved.

### `607b3eeb3ad3381c` — B, derivation
`experiments/rule30/p1-period2-invariant/RESULTS-PULL-ROW-ALPHA-SUPPORT.md:32`

A written implication, PAS to the rank-zero separator to the period-two
exclusion (L43-49), resting on two previously established components. The
document's computations attach to PAS and the alpha identities: "These are finite
data only." (L117) Its status line reads "THE ALL-LENGTH SUPPORT LEMMA IS NOT
PROVED, SO PERIOD TWO REMAINS OPEN." (L7-8)

### `f0f0085940347bcd` — B, derivation, credited to a prior report
`docs/rule30/RESULTS-boundary-ensemble-transfer-obstruction.md:35`

Derived in prose from left permutivity (L23-36), and credited rather than
claimed:

> The triangular inverse theorem is standard left permutivity, already recorded
> in [the inverse-trace report](../RESULTS-other/RESULTS-inverse-trace.md). [...] No novelty claim
> is made for left permutivity or the general transfer warning. (L12-19)

The 64,548 earliest-difference checks in §8 test this exact object but are scoped
to implementation validation (L233-235).

### `206edc832ef9d982` — A, numerical simulation to T=2^24
`docs/rule30/RESULTS-checkerboard-growth-extended.md:8`

> All three fixed-point families are in regime (b), still growing, at
> `T = 2^24 = 16,777,216` [...] with intervals missing zero by 70 to 350 standard
> errors; no rate decline in any of 53-78 cells across 32 disjoint time windows
> (L7-14)

With a bit-exact reproduction gate (L58-75). The source states its own limit:
"unbounded growth is asymptotic and no finite horizon proves it." (L14-16)

### `eccd41129c3e0743` — C, nothing
`docs/rule30/RESULTS-cross-route-synthesis-2026-09-02.md:69`

The theorem is said to "survive" with no proof, no named check and no pointer to
where it was established (L66-71). The nearby computation attaches to the
restricted estimate `r >= 2h-1`, which the same section calls unproved (L73-75).
Document-level: "Finite searches remain falsifiers and structural probes.  No
horizon reported in this archive proves an asymptotic prize claim." (L25-26)

### `980dbb5bf3ef92a1` — A, finite windows, and the record is mis-anchored
`docs/rule30/RESULTS-ordered-wedge-glide.md:78`

The record reads "The glide transformation preserves the OR-absorbing property
of the left region". Line 78 is inside item 4, "The Rule 90 split", about
replacing OR with XOR — unrelated text. The nearest matching claim is item 2's
glide form, "verified directly in `(t,x)` coordinates on 5.5M cells at `T = 4000`
with zero exceptions" (L53-62). The document states plainly:

> * The glide identity is verified on finite windows and is not proved. (L201)

### `efc2968ef935bc81` — C, and the record contradicts its own source
`docs/rule30/START-HERE.md:12`

Line 12 is the Markdown table delimiter `|---|---|---|`; line 13 is an index row
naming P1 as **OPEN**. The file disclaims itself: "This file routes to
authoritative sources; it is not itself a source for publication claims."
(L5-7). The record's stored clause "all reachable implications certified" is
contradicted four lines later:

> No document proves a nonconstant-period exclusion, density convergence for the
> lone seed, or a computational lower bound. (L23-24)

### `68f8653a06ef71a7` — B, derivation
`experiments/rule30/p1-period2-invariant/RESULTS-CORE-CRAIG-MORPH.md:9`

> Equations (2)--(4) prove (3) for an arbitrary suffix; no finite-horizon
> inference is involved.  `core_craig_morph.py` checks all entries of (4)
> directly and then audits the resulting all-word identity on a finite control
> corpus. (L54-57)

The computation checks the finite table the proof uses, not the claim's
quantifier.

### `3e16ca35571188a2` — A, exhaustive to length 7 / length 16
`experiments/rule30/p1-period2-invariant/RESULTS-ENDPOINT-FLIP-COCYCLE.md:12`

> The checker exhausts the full four-state endpoint alphabet through length 7,
> the complete hard-core language through length 16, and the all-`2` window
> consequence on the same hard-core corpus. (L114-116)

Unlike its sibling reports, this one calls the script "the exact controls"
(L10) rather than demoting it to a regression check. Window (1) itself is
asserted as already proved elsewhere, with no local proof (L14-19).

### `bba8b9f466f22ce0` — C, the statement is a pointer into another file
`experiments/rule30/p1-period2-invariant/RESULTS-FIB-FIBER-UNIFICATION.md:8`

The stored statement is literally ``MEMO-PHI-OVER-4-FIRST-MOMENT.md:38-41`
states the Fibonacci-times-fiber bound:` — a citation line, not a claim. The
document labels itself: "This is a **synthesis of results already on record plus
one new exact identification**; it is not a new proof" (L3-6). It verifies
nothing about that bound.

### `4b71c393e0c9ffb2` — C, the record is session narrative, not a bound
`experiments/rule30/p1-period2-invariant/RESULTS-KSTAR-GAMMA-EXTENDED.md:161`

The extraction is faithful to the line, and the line is a checkpoint note:

> [process note omitted]
> Recording state and assessment at this checkpoint so a human picking this up
> cold [...] (L163-166)

Stored as `type: bound`, `status: proved`. There is no mathematical claim here to
verify. The document's real verification apparatus (L66-69, L82-90) covers other
statements.

### `2cccecb6ea866eb8` — B, derivation
`experiments/rule30/p1-period2-invariant/RESULTS-PHASE-GAP-HALL.md:108`

§4 is a written argument about what §3's proved cover does **not** imply
(L108-121). §5's controls belong to §3: "The second command is the all-length
proof control.  The first command's orbit enumeration is only a regression
check." (L134-135)

### `19caebc601d787d3` — B, derivation
`experiments/rule30/p1-period2-invariant/RESULTS-QUEUE-WINDOW-PHASE-NO-GO.md:154`

Rests on §4's theorem, proved and closed with QED (L132-147). The source
subordinates its computation explicitly:

> The loop over windows is a regression check for the formulas, not the source of
> the all-window quantifier; that quantifier is supplied by (2)--(6). (L184-185)
