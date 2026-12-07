# Existing OEIS records this project can improve

Date: 2026-09-25. Scope: entries already published on OEIS, not new-sequence
submissions (those are tracked separately in
`experiments/rule30/p1-period2-invariant/r-structure/theory-s3/OEIS-DRAFT-2026-09-18.md`).
Live OEIS content below was fetched 2026-09-25 from the raw OEIS data
records and cross-checked against each entry's own generating function
before any claim was written down. Submission, if pursued, is David's,
through his OEIS account.

This document supersedes an "Already in OEIS" triage done in a prior
session's temporary scratchpad (outside this repository, not recoverable).
That triage correctly located A094604/A094605/A094606 but did not verify
them against live data or check the two findings below.

## 1. A078044 and A077949: undocumented direct relation (recommended)

**Finding.** For n >= 1, `|A078044(n)| = A077949(n) + A077949(n-1)`. Neither
entry currently cross-references the other; both route only through
A077974 (A077949: "Unsigned version of A077974"; A078044: "First
differences of A077974"), and neither states this direct sum identity.

**Proof, from the two entries' own stated generating functions alone** (no
dependence on A077974, and no dependence on this repo's Rule 30 construction):
A077949's g.f. is `1/(1-x-2x^3)`. Substituting `x -> -x` gives
`1/(1+x+2x^3) = Sum A077949(n)(-x)^n`. A078044's g.f. is
`(1-x)/(1+x+2x^3)`, i.e. `(1-x)` times that same series. Taking the
coefficient of `x^n` in `(1-x) * Sum A077949(n)(-x)^n` gives
`(-1)^n[A077949(n) + A077949(n-1)]`. This equals `A078044(n)` termwise
(not just up to sign) because A078044's live data has sign pattern exactly
`(-1)^n` (confirmed from the fetched terms, not assumed): `+1,-2,+2,-4,+8,...`.
A sequence's sign pattern does not have to be `(-1)^n` just because its
g.f. is a Mobius transform of a positive series in `-x`, so this check is
load-bearing, not a formality. With it, `|A078044(n)| = A077949(n) + A077949(n-1)`
follows as a closed derivation from published data, independent of any
claim in this repository. Both entries' offsets begin at `a(0)` (A078044:
`0,2`; A077949: `0,4` — the second offset number is where `|a(n)|` first
exceeds 1, not an index shift), so the `n >= 1` indexing below is direct,
with no re-basing between the two sequences.

**Numeric cross-check, both directions.** The repo's Rule 30 computation
(`experiments/rule30/p1-period2-invariant/r-structure/theory-s3/attempt-backward-tree.md`,
Lemma 1) counts, for L = 2..18, the number of finite Rule 30 rows of width
L with exactly one finite preimage under the Rule 30 map with a fixed zero
boundary cell:
`1, 2, 2, 4, 8, 12, 20, 36, 60, 100, 172, 292, 492, 836, 1420, 2404, 4076`.
Checked by hand against `a(n) = a(n-1) + 2a(n-3)` (the recurrence implied
by g.f. `(1+x)/(1-x-2x^3)`, i.e. `|A078044|`'s g.f. under `x -> -x`)
across all 17 terms: exact match. Checked independently against live
A077949 data, `A077949(n)+A077949(n-1)` for n=1..9 gives
`2,2,4,8,12,20,36,60,100`: exact match to the repo's sequence.

**Confidence.** High on the pure identity (proved twice, algebraically and
numerically, from data OEIS already publishes). Lower, and unverified from
scratch here, on the Rule 30 combinatorial interpretation itself — that
rests on this repo's Lemma 1, not independently re-derived in this pass.

**Proposed changes.**
- A078044, add `%C`: "|a(n)| = A077949(n) + A077949(n-1) for n >= 1." Add
  `%Y`: "Cf. A077949."
- A077949, add `%Y`: "Cf. A078044 (|A078044(n)| = a(n) + a(n-1))."
- Optional, lower confidence: a second A078044 `%C` giving the Rule 30
  reading — "|a(n)| is also the number of elementary cellular automaton
  Rule 30 rows of width n+2, with a fixed zero boundary cell, having
  exactly one finite preimage under the Rule 30 map."

## 2. A087206: ruled out, do not submit

The repo's defect-mask flux quantity
(`docs/rule30/RESULTS-other/RESULTS-defect-mask-flux.md`, section 2,
`S_k = 1,4,12,40,128,416,1344,...`, recurrence `S_k=2S_(k-1)+4S_(k-2)`)
is an exact match to A087206 (same recurrence, same initial conditions,
hence the identical sequence, not a prefix coincidence). This looked at
first like an unlisted Rule 30 connection. It is not: the source section
is explicitly titled "Exact variation growth of the **Rule 150** mask,"
and `w_n(j) = [z^j](z^-1+1+z)^n` over GF(2) is Rule 150's own n-step
evolution from a single seed, used in the source document only as an
auxiliary weight inside a Rule 30 P2 argument. A087206 already carries a
citation to Claussen, "Time-evolution of the Rule 150 cellular automaton
activity from a Fibonacci iteration" (arXiv:math/0410429) — almost
certainly the same result already published there. Recorded so this
connection is not re-discovered and mis-attributed to Rule 30 in a later
pass.

## 3. A094604 / A094605 / A094606: no extension available

Rowland's diagonal-period sequences (`docs/rule30/RESULTS-other/RESULTS-diagonal-periodicity.md`)
are independently reproduced here and match published data exactly, but
live OEIS is ahead of the repo's own computation on all three: A094604
carries 58 terms against the repo's 27 (period-doubling diagonal indices,
memory-bound at the same wall Rowland's engine hits); A094605 carries 47
terms against the 30 the repo's document prints ("the first thirty
periods"); A094606 carries 70 terms against the repo's 65 (`j=0..64`).
No b-file contribution is currently possible; the repo would need to
extend its own computation past OEIS's current holdings first.

One minor, unverified-liveness item: A094604's `%H` cites Rowland's paper
via a working DOI (`10.25088/ComplexSystems.16.3.239`); A094605 and
A094606 still cite it via the legacy `complex-systems.com` URL. Worth
filing the same DOI update on the two sibling entries if that URL is
confirmed dead — not confirmed here.

## 4. A051023: no strong candidate yet

Live A051023 has no `%C` or `%F` mentioning linear complexity, Berlekamp-Massey,
Hankel rank, decimation, or dilation — a real gap. Two repo results were
checked against it, and both are thinner than they first looked:

- **`docs/rule30/ARCHITECTURE/ARM4-frequency-domain.md:119`** (atlas record
  `ea4c789fd2294772`, atlas summary text: "exactly the maximal-complexity
  profile... at every prefix through 16384"). The source table is not a
  dense sweep; it is 5 geometrically-spaced checkpoints, Berlekamp-Massey
  linear complexity `L` over GF(2) against the ratio `L/(length/2)`:
  `length=64: L=33 (1.0312)`, `256: L=128 (1.0000)`, `1024: L=513 (1.0020)`,
  `4096: L=2049 (1.0005)`, `16384: L=8192 (1.0000)`. "Maximal" here means
  matching the complexity expected of a random sequence (`L ~ length/2`),
  not the trivial worst-case `L=length`. Exact at the 5 sampled lengths,
  absent from the live entry, but too sparse on its own to write as an
  OEIS comment, and the atlas's own "at every prefix" phrasing overstates
  what the source table actually shows. Also marked
  `independently_reproduced: false` and `anchor_verified: false` in this
  repo's own tracking.
- **`docs/rule30/RESULTS-followup/RESULTS-followup-rationality-obstruction.md:134`**
  (atlas record `7a656f9e4beb60b0`, "Linear-complexity (Hankel-rank)
  profile of A051023 vs controls"): only 6 sparse checkpoints (N=50..2000),
  self-tagged `cls:negative_result`, explicitly weaker than the repo's own
  automaticity-ladder result. Not usable as an OEIS comment as-is.

Neither clears the bar for a submission. A real candidate needs a dense
or fully independent Berlekamp-Massey run (e.g. every power of 2 from
2^6 through at least 2^16, reproduced by a second implementation) before
drafting `%C` text — not a re-statement of either sparse table above.

The independent million-bit reproduction (SHA-256
`6fc1e4e2abfb382255b94955467f259be88c1044d09ec361c5039970985a1669`,
matching Wolfram's already-published million-bit column exactly) is
validation of existing published data, not new content; low priority for
a comment addition.
