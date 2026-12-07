# Deeper Rule 030 audit: the missing boundary term survives the recodings

Date: 2026-10-18. **No mechanism closing P1, P2 or P3 was found in this pass.**

The [canonical Rule 030 index](https://oeis.org/wiki/Index_to_OEIS:_Section_Ce)
and the [elementary-CA table](https://oeis.org/wiki/Index_to_Elementary_Cellular_Automata)
were inspected after the [42-entry audit](../oeis-research-audit-20261018/RESULTS.md).
This pass follows thirteen additional official records, prioritizing fixed
center information and location-sensitive defects. Raw source snapshots
are in `sources-rule30/`, with retrieval versions/hashes in
[sources-rule30.json](sources-rule30.json) and
[additional-sources.json](additional-sources.json). The wiki pages were
read through the web tool; direct snapshot downloads returned HTTP 403,
which is recorded rather than replaced by invented local copies.

## 1. The useful algebraic bridge: A074890 omits an actual boundary input

[A074890](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A074/A074890.seq)
iterates the zero-wall map

```text
H(q) = (q OR 2q) XOR floor(q/2),
```

which is [A387312](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A387/A387312.seq).
It is a modified one-sided automaton. Let `R_n=A110240(n)` be the actual
full Rule 30 row, and let `Q_n=R_n>>n` be its physical left half including
the center. Put `c_n=x(n,0)` and `b_n=x(n,1)`. Then the exact relation is

```text
Q_(n+1) = H(Q_n) XOR e_n,
e_n = (1-c_n)*b_n.                                    (1)
```

Here `e_n` toggles only the least significant bit, the physical center.
For `n>=1`, write `R_n=2^n*Q_n+v_n`, `0<=v_n<2^n`.
The leading bit of `v_n` is `b_n`. In
`R_(n+1)=R_n XOR (2R_n OR 4R_n)`, shifting right by `n+1` gives

```text
Q_(n+1) = (Q_n>>1) XOR (Q_n OR 2Q_n OR b_n).
```

The extra OR input can change only bit zero, and changes it exactly when
`c_n=0,b_n=1`. The initial step `n=0` holds directly. The same conclusion follows from
`left XOR (center OR right) = left XOR center XOR ((1-center)*right)`.

For the singleton orbit the first nonzero `e_n` is at `n=10`.
Consequently the first discrepancy between the unforced H orbit and the
true half-row is at time eleven: `A074890(11)=3559`, whereas
`A110240(11)>>11=3558`. This explains the finite-prefix agreement already
noted in the OEIS entry; it is not a proposed new agreement law.

The H map is also the zero-wall half-line map appearing in the
[finite-preimage certificate](../oeis-research-audit-20261018/DIAGONALS-AND-PREIMAGES.md).
Thus that counting result has an exact connection to the true left-half
dynamics, but the connection contains the unsolved boundary input (1).
Counting unforced one-step inverse fibers does not bound the sequence of
forced inverse choices.

**What would have to close.** An all-period exclusion argument still needs
an origin-sensitive restriction on the forced trajectory (1) and its
feedback times. Under a proposed periodic center, `e_n=0` at one-times,
but it retains the right-neighbor value at zero-times. Replacing `e_n` by
zero, or assuming it is periodic, discards that missing condition. The
listed entries provide no theorem excluding a periodic center under the
actual admissible feedback. Equation (1) is a concrete interface for the
existing obstruction, not a new finite resource or descent invariant.

## 2. Fixed-center encodings: exact objectives, no new estimate

| Source | Information retained | Exact closing implication still missing |
| --- | --- | --- |
| [A092539](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A092/A092539.seq) | Center prefix as a binary integer, with `P_(n+1)=2P_n+c_(n+1)`. | This recurrence uses the unknown next center bit. It supplies neither a bounded-order recurrence nor a fast digit extractor. |
| [A261299](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A261/A261299.seq) | The same center prefix written as decimal digits 0 and 1. | Changing the numeral encoding establishes no nonperiodicity or complexity growth. |
| [A365254](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A365/A365254.seq) | Decimal digits of `alpha=sum c_n/2^(n+1)`. | Irrationality of this particular constant would prove singleton P1, since rational numbers have eventually periodic binary expansions. No irrationality proof or arithmetic estimate is supplied. |
| [A092540](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A092/A092540.seq) | Prime values among the binary prefix integers. | The entry gives no theorem forcing infinitely many primes or excluding eventual periodicity of the underlying digits. |

For A365254, P2 is simple normality in base two, namely equal limiting
frequencies of the two single digits. Full normality is stronger and is
not implied by the decimal expansion. P3 would require a proved exact
digit algorithm with its charged work analyzed; a computable real or a
new numeral representation alone gives no such bound.

These are legitimate alternate targets, but each required implication
needs new mathematics about the fixed singleton orbit. The inspected
records do not turn their own numerical data into those premises.

## 3. Row statistics lose the center's location

Write `W_n=A070952(n)` and let `B_n` be the number of ON runs at time n.
The newly followed records satisfy elementary counting identities:

```text
A110266(n+1) = B_n = (A226482(n)+1)/2,
A110267(n)   = sum_(j=0..n) W_j,
A151929(n)   = W_(n+1)-W_n,
A265224(n)   = (n+1)^2-A110267(n).
```

The first identity uses the occupied endpoint ones: ON and OFF runs
alternate, beginning and ending with ON. The other identities are partial
sums or differences. Sources:
[A110266](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A110/A110266.seq),
[A110267](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A110/A110267.seq),
[A151929](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A151/A151929.seq),
[A265224](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A265/A265224.seq).

These aggregate observables do not determine the center even for finite
rows with the same occupied endpoints: `1010011` and `1001011` have four
ones, three ON runs and maximum OFF-run length two, but opposite center
bits. These are other finite rows, not singleton-orbit counterexamples;
they show why an additional seed-specific theorem is necessary.

The exact update `W_(n+1)=3B_n-2H_n`, with `H_n` the number of `101`
occurrences, was already proved in the repository's
[defect/run count report](../../../docs/rule30/RESULTS-other/RESULTS-defect-frequency-polytope.md).
It adds another local count rather than closes the hierarchy. It should
not be rediscovered as a new Rule 30 recurrence.

[A100054](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A100/A100054.seq)
and [A100055](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A100/A100055.seq)
record maximum spatial zero-run values and their times. They retain no
position of the zero interval. To exclude a center period using long
zero triangles, one needs unbounded triangles crossing that fixed
observation line, not merely increasing runs somewhere in the row. The
corresponding location-sensitive estimate remains the already identified
gap. [A245549](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A245/A245549.seq)
is a full-row digit representation, so supplies no extra dynamical input.

## 4. Search outcome and verification

The direct references in these entries lead to the same NKS, MathWorld,
Wolfram Atlas and prize-announcement material already inspected, rather
than a newly located primary paper giving a fixed-center bound. The
canonical Rule 030 index contains no additional unseen fixed-center
complexity or unbounded-run theorem. This is a statement about the
inspected links, not a completeness claim for the literature.
The A365254 bibliography also names Wolfram's *Twenty Years of A New Kind
of Science* (2022), page 290. That book page was not retrieved; its OEIS
mention is not treated as a verified theorem or a claim about the rest of
the book.

The pass stops at a specific unresolved boundary input and standard
recodings. No further finite table extension, SAT search or moving-edge
period census was run. No state document, catalog, atlas or manuscript
was edited by this pass.

The only computational check targets the first omitted boundary term:

```sh
uv run --no-project python experiments/rule30/oeis-deep-audit-20261018/check_boundary_feedback.py
```

It checks all eight local truth-table cases and the singleton through
time twelve, including the exact first disagreement.
[boundary-feedback-verification.json](boundary-feedback-verification.json)
records the witness and source hashes. The all-n identity (1) follows
from its algebraic proof; this finite witness only disproves the proposed
unforced substitution. It establishes no new all-period, density or
query-complexity conclusion.
