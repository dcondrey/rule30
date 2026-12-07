# Deeper OEIS research audit

October 18, 2026. This follows the [first source audit](../oeis-research-audit-20261018/RESULTS.md)
and its all-width preimage and closed-edge-cycle proofs. No all-period
exclusion, density theorem, or query lower bound was found in this deeper pass.
The near-range all-buffer claim (219) remains open.

## What changes the research plan

| Lead | Verified connection | Exact missing theorem |
|---|---|---|
| [A074890](https://oeis.org/A074890), [A387312](https://oeis.org/A387312) | The true singleton half-row obeys their wall map with feedback `(1-center)*right_neighbor`. Dropping it first changes the half-row at time 11. | A restriction on the actual origin-compatible feedback that excludes every proposed center period. |
| [A078044](https://oeis.org/A078044), [A077949](https://oeis.org/A077949) | The earlier fourteen-state inverse counter proves an all-width counting recurrence. Two finite-image rows show its state is not a forward congruence. | A different forward invariant or rank, retaining admissible feedback and distinguishing the singleton trajectory. |
| [A331838](https://oeis.org/A331838), [A036987](https://oeis.org/A036987), [A265025](https://oeis.org/A265025) | Published apwenian criteria supply exact all-order Hankel identities. The selector completion manufactures these identities for any input, including a constant input. | An actual-moment comparison: for example, a rational correction making the center apwenian, or an error-rank bound with unbounded `N-r_N`. No such correction or bound was found. |
| [A327983](https://oeis.org/A327983) and temporal factor complexity | Equal center factors ending in one, with different left seam cells, have different next bits. Such witnesses at unbounded lengths would prove P1. | Construct these witnesses in the same singleton evolution at unbounded lengths. Free initial rows and changing realizers do not suffice. |
| Return-block/substitution sequences | A finite common charge-contraction identity proves balance if actual center-tail blocks cover every level. | Prove arbitrary-level singleton coverage and concatenation rules for a concrete block family. No such family was found. |

The first two rows are the most direct connection to the existing finite-core
work. They identify why the known counting theorem is insufficient, rather
than supply a new extinction invariant. The Hankel and seam routes expose
precise sufficient conditions; neither has its Rule 30 hypothesis established.
Further finite horizon extensions would not prove any of these conditions.

## Reports and controls

- [RULE30-LEADS.md](RULE30-LEADS.md): thirteen additional Rule 30 records,
  the forced half-row identity, and the limits of center recodings and
  location-free spatial statistics.
- [PREIMAGE-TRANSFER.md](PREIMAGE-TRANSFER.md): two explicit counterexamples
  to turning the inverse scanner into a deterministic forward observer.
- [HANKEL-LEADS.md](HANKEL-LEADS.md): five comparison entries and primary
  determinant papers; an infinite-domain nontransfer proof, with the published
  construction credited and a separate uniform query-work argument.
- [TRACE-COMPLEXITY.md](TRACE-COMPLEXITY.md): fifteen comparison entries,
  the biased automatic Rote control, and the conditional seam and balance
  certificates. The fast Champernowne control was already in the repository.

A189820 has complexity `2n` and arbitrarily long one-runs, yet density one
and an efficient digit query. Maximal-complexity Champernowne words also
have efficient queries. Apwenian completions can have perfect Hankel rank
regardless of the input's periodicity. These are controls against transferring
an impressive property of a comparison sequence without an actual Rule 30
identity. They are not counterexamples to a Rule 30 conjecture.

Macfarlane's author-hosted *Generating Functions for Cellular Automata of
Even Rule Number* was also inspected. Its abstract explicitly excludes
CA(30) and CA(110) from the studied class. It therefore provides no missing
generating-function theorem for the center. The [source receipt](macfarlane-source.json)
records the URL and hash; the third-party PostScript is not redistributed here.

## Verification and source limits

`check_boundary_feedback.py` checks the local identity and the first omitted
feedback; `check_preimage_transfer.py` verifies exactly the two displayed
rows and their finite preimages using an independent numbered-rule update.
The written all-index algebraic arguments are distinct from these small
counterexample checks. No SAT search, moving-edge census, or claimed full
mathematical re-audit was performed.

Source manifests record inspected OEIS versions, URLs, hashes where a raw
snapshot was retained, and unretrieved references. Local complete paper
snapshots are research copies; their presence is not redistribution permission.
Publication should use source links unless a redistribution basis is established.

The [A077949 correction](../oeis-research-audit-20261018/FOLLOW-UP.md) is
queued until an OEIS draft slot opens. It is a follow-up item, not a
scheduled notification. No OEIS edit or external message was sent.
