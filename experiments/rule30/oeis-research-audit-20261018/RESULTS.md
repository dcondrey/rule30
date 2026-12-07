# OEIS audit: what Rule 30 sequence records do and do not imply

Date: 2026-10-18. **Source and definition audit; no prize problem closed.**

The first pass fetched 22 core entries from the official OEIS data mirror.
The [source manifest](sources.json) records URLs, retrieval times, record
versions, byte counts and SHA-256 hashes; [source snapshots](sources/) preserve
the inspected content. An additional entry distinguishes the unrelated
two-dimensional automaton also called Rule 30. The audit also inspected
the published A400323 proof and A319606 source attachment.

This extends the [September survey](../../../docs/rule30/REFERENCE/OEIS-EXISTING-RECORDS.md)
and [October literature inventory](../../../docs/references/literature-2026-10-04/cx-records-and-claims.md).
It does not repeat the closed A078044/A077949 identity or A087206 triage.
The diagonal-period and finite-preimage families are audited separately.
The companion [diagonal and finite-preimage audit](DIAGONALS-AND-PREIMAGES.md)
adds thirteen official records and an independently reviewed all-width
transfer-matrix certificate for the half-line one-preimage count. The
finite-preimage interpretation was not independently proved by the September
survey. A further [XOR/left-edge audit](XOR-LEFT-EDGE.md) adds six related
records and proves the conjecture in A327972. Together the three manifests
retain 42 OEIS entries and four additional primary attachments/references.

## 1. The strongest concrete findings

**A327972's published leading-bit conjecture is proved for all n>=2.**
The first six inward cells of Rules 30 and 150 form a closed moving-edge
subsystem. Their joint orbit has transient two and an exact eight-cycle,
which proves
`floor(log2(A327972(n)))=2n-(1,2,1,4,1,2,1,5)[n mod 8]`.
The conjecture is attributed to Alan Michael Gómez Calderón in the live
entry; no priority claim beyond the repository is made here. The proof is
an exact cycle certificate, not a fit to additional terms. It concerns the
leading discrepancy near a moving edge and yields no fixed-center theorem.
[Proof, scalar checks and attachment draft](XOR-LEFT-EDGE.md),
[official record](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A327/A327972.seq).

**Positive result: the half-line preimage interpretation now has an
all-width certificate.** For the zero-wall half-line map specified in the
companion report, the number `C_L` of outputs ending at position `L` with
exactly one eventually-zero preimage satisfies
`C_L=|A078044(L-2)|` for every `L>=2`. A fourteen-state paired-candidate
transfer operator has the exact integer residual
`(M^3-M^2-2I)t=0`, proving the recurrence at every width. Independent review
confirmed the indexing and tail criterion. This closes the interpretation
gap left in September, rather than fitting a longer finite prefix. It
does not impose the complete history needed by the remaining all-buffer
claim. [Full proof, source definitions and checker](DIAGONALS-AND-PREIMAGES.md).

**A399055 counts cycles modulo spatial rotation.** Its code replaces each
new state by the least rotation before testing recurrence. It is not a
count of cycles in the graph of labeled ring states. At width eight, the
entry has four quotient cycles; the labeled graph has five cycles, with
lengths `1,1,1,8,40`. This distinction matters when importing finite-ring
examples as controls. [Official record](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A399/A399055.seq).

**A319606 detects an exact maximal zero run anywhere in a row, not the
row's longest zero run.** The C attachment checks a zero run bounded by
ones and requires its length to equal the current target. Hits must occur
strictly after the previous hit. Its Mathematica program instead selects
rows by their maximum zero-run length, so the two programs already
disagree at index two: the data and C interpretation give generation five,
whose zero runs have lengths two and three. The maximum-only program
cannot select that generation for target two. This is a reproducible
code/definition clarification for a possible OEIS correction, not a
mathematical breakthrough. No edit was submitted.
[Record](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A319/A319606.seq),
[C attachment](https://oeis.org/A319606/a319606.txt).

**A327983 already records temporal center-run lengths.** The older literature
inventory's sentence that no OEIS entry records center run-length statistics
is too broad: the exact run-length sequence exists. The absence of a proved
asymptotic law is a different question.
[Record](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A327/A327983.seq).

**A400323 is published, and its attachment already includes the bounded-walk
edge case.** If the center walk is bounded, its record-time sequence is
finite and density one-half follows. If the walk is unbounded, all hitting
times exist and their superlinear growth is equivalent to density one-half.
The entry's short comment omits that qualification; the linked proof states
it correctly. Its random-walk benchmarks supply no Rule 30 estimate.
[Record](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A400/A400323.seq),
[published proof](https://oeis.org/A400323/a400323.txt).

## 2. Scope map of the inspected entries

| Entries | Observable and caution |
| --- | --- |
| [A051023](https://oeis.org/A051023) | Fixed spatial center column of the singleton orbit. |
| [A110240](https://oeis.org/A110240), [A269160](https://oeis.org/A269160) | Packed whole rows and the integer update map. The latter is a one-step function on arbitrary finite bit strings, not a formula extracting the nth center bit cheaply. |
| [A070950](https://oeis.org/A070950), [A070951](https://oeis.org/A070951), [A070952](https://oeis.org/A070952) | Flattened rows, zero counts, and one counts. Row weights concern spatial averages, not temporal center density. |
| [A327974](https://oeis.org/A327974) | Temporal changes of the center bit, expressed as adjacent-time XOR. |
| [A327982](https://oeis.org/A327982) | Center partial sums, an exact P2 restatement. |
| [A327983](https://oeis.org/A327983) | Temporal lengths of alternating constant runs in the center column. |
| [A327984](https://oeis.org/A327984), [A327985](https://oeis.org/A327985) | Time positions of center ones and zeros, using one-based enumeration of zero-based times. |
| [A328100](https://oeis.org/A328100), [A328101](https://oeis.org/A328101), [A328102](https://oeis.org/A328102) | Fixed columns at spatial offsets `+2,+1,-1`. These are not moving edge diagonals. |
| [A226481](https://oeis.org/A226481), [A226482](https://oeis.org/A226482) | Spatial run lengths and the number of runs in each complete row. They are different objects from A327983. |
| [A100053](https://oeis.org/A100053) | The largest zero run inside each occupied row span; the infinite exterior zero background is excluded. |
| [A319606](https://oeis.org/A319606) | Sequential generation records for a maximal zero run of exactly the target length, as specified by its C code and data. Generation one is time zero. |
| [A334496](https://oeis.org/A334496) | The posted Mathematica follows the full ring state from one initial ON cell. Its wording about a single cell describes the seed; it does not specify an observed-column period. |
| [A334497](https://oeis.org/A334497) | Largest labeled full-state cycle period over all initial states at each ring width. |
| [A399055](https://oeis.org/A399055) | Number of terminal cycles after identifying spatial rotations. |
| [A400323](https://oeis.org/A400323) | Center-walk record hitting times, with a conditional infinite-sequence interpretation. |
| [A327972](https://oeis.org/A327972) and siblings A327971/A327973/A327976/A328103/A328104 | Whole-row XOR comparisons, time-aligned differences and an OR transform. The leading-bit conjecture in A327972 is proved by the separate closed-edge certificate. |
| [A274474](https://oeis.org/A274474) | An axis of a two-dimensional von Neumann-neighborhood CA labeled Rule 30. Its rule numbering and dynamics differ from the one-dimensional ECA studied here. |

The official raw URL for every row is in `sources.json`; direct OEIS pages
can be inaccessible even when the raw source or attachments are available.

## 3. Exact deductions and useful research questions

### Rotation-quotient cycles lift with a computable twist

Let `F` commute with rotation `R` on a width-n ring. Suppose a rotation
class has least quotient period `q`. For a representative `x`, write
`F^q(x)=R^s(x)`, and let `d` be its least positive spatial rotation period.
Then the labeled temporal period is

```text
q*d/gcd(d,s),
```

and this quotient cycle lifts to `gcd(d,s)` labeled cycles. Indeed, a
temporal return must take a multiple `q*m` of the quotient period;
equivariance gives `F^(q*m)(x)=R^(s*m)(x)`, which returns first when
`d` divides `s*m`. Every class on the cycle has the same rotation-orbit
size `d`: maps between the finite rotation orbits are bijections because
their full composition is a rotation. Thus the `q*d` lifted states
partition into the stated number of cycles.

This standard equivariance consequence explains the width-eight discrepancy
above. It is newly made explicit in this audit, not claimed as a new CA
theorem. Finite-ring cycles always exist; they do not prove or disprove
eventual periodicity at a fixed cell of the infinite-lattice finite-seed
evolution.

### Lossless center encodings give reformulations, not cancellation

For any binary sequence with infinitely many changes, its temporal run
lengths are eventually periodic if and only if the bit sequence is
eventually periodic. If a repeating run-length block has `q` runs and
total duration `L`, the bit tail repeats after `L` when `q` is even and
after `2L` when `q` is odd. Conversely, a nonconstant periodic binary tail
repeats its finite cyclic list of run lengths. Hence unbounded center-run
lengths would suffice to exclude every eventual period, but no such
unboundedness theorem is supplied by A327983.

If `p(m)` is the time of the mth one, density one-half is equivalent to
`p(m)/m -> 2`, provided these positions exist indefinitely. At a hit,
`A327982(p(m))=m`; between successive hits, sandwich the count using
`p(m) <= t < p(m+1)`. This proves the inverse-sequence reformulation.
It does not estimate the inverse sequence. A327984/A327985 therefore
provide alternate coordinates for P2 rather than a new method solving it.

The live sideways identity is also exact:

```text
c(t) = right(t+1) XOR (right(t) OR second_right(t)).
```

It is simply Rule 30 solved for the left input. Applying a theorem about
moving diagonal periods to these fixed neighbors would change the
observation path and invalidate the inference.

### Spatial zero runs need a location-sensitive bridge

A zero interval of length `2h+1` at a given time forces a forward zero
triangle of height `h`: at each step an all-zero interior loses one cell
at each end. To constrain the center, the triangle must actually intersect
that fixed observation line at the required times. A100053 and A319606
record lengths or first-hit generations without the needed location data.
They cannot alone force a long center run or a density bound.

The location-sensitive question is already present in the repository's
zero-triangle and alternating-interval work, including catalog records
`r30-kr-zero-run-stripe-triangle-remaining-obligation` and
`e5eef1914f504e71`. The useful next step is a proved center-crossing
estimate, not extending an unlocated length table. The present audit
adds no such estimate.

## 4. What the primary references actually add

[Sloane, *On the Number of ON Cells in Cellular Automata*, 2015, Section 6.1](https://arxiv.org/html/1503.01168v1#S6.SS1)
discusses Rule 30's row weights as a difficult case. His run-length-transform
theorem concerns additive odd-rule automata; Rule 30's nonlinear product
term prevents importing that theorem as a Rule 30 row-count recurrence.
The binary runs used by that transform are runs in the integer time index,
not the spatial runs of A226481 or temporal runs of A327983.

[Gage, Laub and McGarry, *Cellular Automata: Is Rule 30 Random?*, 2005](https://homes.luddy.indiana.edu/dgerman/2005midwestNKSconference/dgelbm.pdf)
studies wrapped finite registers and reports cycle computations and
statistical tests. It was already read in the October literature audit.
Its finite-register evidence is not an infinite-lattice center-density
theorem. A334497 makes that existing reference easier to locate; this
is not a newly discovered primary paper.

The A051023 links to Jen and Hecht were already classified in that
literature audit. No new relevant primary-paper theorem was found among
the additional inspected links. This is a bounded search result, not a
claim that no such theorem exists anywhere.

## 5. Verification, novelty, and limits

Run from the repository root:

```sh
uv run --no-project python experiments/rule30/oeis-research-audit-20261018/verify.py
```

The dependency-free checker independently uses Rule 30's numbered truth
table through singleton time 512, compares packed rows and all listed
prefixes for 16 related entries, checks the integer update prefix, and
checks the sideways identity at 510 times. It also checks the published
A400323 hit prefix and the exact-run interpretation of A319606. The final
incomplete temporal run is excluded when comparing A327983.

For widths one through eight, it compares labeled functional graphs,
rotation-quotient graphs, the cycle-lifting formula, and the posted
A399055 program. This is a small definition check, not a new cycle search
or an asymptotic argument. [verification.json](verification.json) records
the counts and input hashes.

New to the combined audit are the all-time proof of A327972's conjecture,
the independently certified all-width finite-preimage interpretation,
the exact-run/max-run code discrepancy, the explicit
rotation-quotient warning and lift formula, the correction to the historical
run-length inventory, and the published A400323 edge-case clarification.
The elementary reductions are useful cross-links, not original solution
claims. No OEIS entry or GitHub visibility setting was changed.
Raw mirror freshness is limited to the retrieved versions;
unpublished draft-account content was not accessed. Upstream OEIS authorship
and attribution remain in the retained `.seq` records.
