# Bounded-run invariant SFT census

Date: 2026-09-29. **Exact finite-memory census; no counterexample exists in
the searched range. P1, P2 and P3 remain open.**

## 1. Question and status

The [zero-background rigidity report](../invariant-sft-zero-rigidity/RESULTS.md)
(record `r30-invariant-sft-finite-seed-rigidity`, Section 8) proves that every
binary shift of finite type `X` with `F^p(X) subseteq X` that contains a
nonzero finite-support row is the full shift, and that a proper irreducible
positive-entropy invariant SFT must exclude both constant rows, hence forbid
some `0^(M_0)` and some `1^(M_1)`. Whether such a bounded-run support exists
was left open. The [sofic zero-loop report](../invariant-sofic-zero-rigidity/RESULTS.md)
(record `r30-invariant-sofic-zero-loop-rigidity`) needs a zero-labelled cycle
and does not address it either.

This report decides the question exactly for every memory `m<=8` (every SFT
whose forbidden words have length at most `m+1`) and iterates `p=1,2,3`,
and for `m<=7` at `p=4`. The `(m,p)=(8,4)` case is at the feasibility wall
(Section 4).

| status | claim |
|---|---|
| computed and verified | Sections 3 and 4: no proper irreducible positive-entropy `F^p`-invariant SFT of memory `m<=8`, `p<=3`, or of memory `m<=7`, `p=4` |
| computed and verified | Section 5: for `m<=7`, `p<=4` and for `m=8`, `p<=2`, every constant-free `F^p`-invariant SFT, reducible or not, has zero entropy |
| conjectured | Section 6: no proper positive-entropy `F^p`-invariant SFT exists at any memory |
| proved | Section 2: the exact propositional reduction and the reducible-to-irreducible transfer |

## 2. Exact reduction

**Essential-word reduction.** An `(m+1)`-block SFT `X` is determined by its
essential word set `E=L_(m+1)(X)`, and `F^p(X) subseteq X` holds exactly when
`F^p(u)` lies in `E` for every word `u` of length `m+1+2p` all of whose
`(m+1)`-windows lie in `E`.

A word set `E` is essential when each member has a left and a right extension
in `E`. Every path in the corresponding de Bruijn subgraph then extends to a
bi-infinite path, so `L_n(X)` is the set of length-`n` words whose windows all
lie in `E`, and distinct essential sets give distinct shifts. A row belongs to
`X` iff every `(m+1)`-window lies in `E`; each window of `F^p(x)` is the image
of a length-`(m+1+2p)` window of `x`. This gives the stated equivalence. The
conditions are clauses over the `2^(m+1)` membership bits: two essentiality
clauses per word and one invariance clause per word of length `m+1+2p`.
Excluding the constant rows adds the unit clauses `not 0^(m+1)`,
`not 1^(m+1)`. For an irreducible `E`, positive entropy is equivalent to a
vertex with both out-edges in `E`.

Rule 30 has no reflection or complementation symmetry (its images under
those maps are rules 86, 135 and 149). The spatial shift is quotiented by the
block presentation. No other symmetry reduction is sound, and none is used.

**Component transfer.** If `X` is any `F^p`-invariant SFT with a
positive-entropy irreducible component, then some positive-entropy component
is `F^(pk)`-invariant, where `k` is the length of a cycle of the component map.

`F^p` maps an irreducible component `C` onto an irreducible sofic subshift of
`X`, which lies in one component `phi(C)`. Rule 30 is surjective, hence
finite-to-one, so `h(F^p(C))=h(C)`; positive-entropy components are sent to
positive-entropy components. Some such component lies on a cycle of `phi` of
length `k`, and it is `F^(pk)`-invariant. Because `F^p`-invariance implies
`F^(pk)`-invariance, a census at iterate `q` covers every reducible support
whose component cycle satisfies `pk<=q`. Section 5 removes this restriction in
its range for constant-free supports only, by enumerating them directly. A
reducible support containing a constant row, such as `{0^Z}` together with a
disjoint bounded-run component, is covered only through this cycle argument.

## 3. Irreducible census

**Irreducible bounded-run census.** For every `m<=8` and `p in {1,2,3}`, and
for every `m<=7` and `p=4`, no essential, strongly connected, constant-free,
branching word set of length `m+1` is `F^p`-invariant. Equivalently, no proper
irreducible positive-entropy Rule 30 `F^p`-invariant SFT has forbidden words of
length at most `m+1`. The equivalence uses the rigidity theorem of
`r30-invariant-sft-finite-seed-rigidity`: an irreducible invariant SFT
containing a constant row is the zero singleton or the full shift.

The search ([census.py](census.py), CaDiCaL 1.5.3 through pysat) adds strong
connectivity lazily: a model that is not strongly connected yields a source or
sink component `S`, and the clause
`not e_in or not e_out or (some edge entering S)` (respectively leaving `S`)
is valid for every strongly connected set containing the inner edge `e_in` and
an edge `e_out` outside `S`. Before a cut, every nontrivial component of the
model is itself tested as a candidate. Every model is re-checked by explicit
path enumeration. Each row below ends in UNSAT.

| m | p=1 | p=2 | p=3 | p=4 |
|---|---|---|---|---|
| 1-4 | 0 cuts | 0 cuts | 0 cuts | 0 cuts |
| 5 | 0 | 0 | 8 | 6 |
| 6 | 5 | 17 | 13 | 45 |
| 7 | 6 | 32 | 60 | 12 (199 s) |
| 8 | 5 (6 s) | 95 (123 s) | 90 (1450 s) | wall (Section 4) |

Entries are the number of connectivity cuts before UNSAT. Zero cuts means the
formula is UNSAT before any connectivity constraint: no constant-free
invariant set with a branching vertex exists at all.

## 4. The `(m,p)=(8,4)` case

**Memory-eight fourth-iterate wall.** The case `m=8`, `p=4` is undecided: the
lazy-cut search produced no model and no UNSAT verdict within 4200 seconds of
wall-clock time. The census checks its time limit only between solver
calls and recorded no row, so the process was ended by the outer time limit
during a solver call; that is an inference from the code, not a logged
event.

Solve times at `p=4` grow from 5 s (`m=6`) to 199 s (`m=7`); `p=3` grows
from 14 s (`m=7`) to 1450 s (`m=8`). The `m=8`, `p=4` formula has `2^17`
invariance clauses of width up to ten over 512 word variables. The `m=8`
supports invariant under `F` or `F^2` are settled in Section 3; the open case
is a memory-eight support invariant under `F^4` but not under `F^2`.

## 5. Reducible supports

**Reducible zero-entropy census.** For every `m<=7` and `p<=4`, and for
`m=8` and `p<=2`, every constant-free `F^p`-invariant SFT of memory at most
`m` has zero topological entropy: no strongly connected component of its
de Bruijn graph contains a branching vertex.

This is an exhaustive enumeration of all constant-free essential invariant
word sets having at least one branching vertex (necessary for positive
entropy, not sufficient), followed by an exact component test on each.

| m | p=1 | p=2 | p=3 | p=4 |
|---|---|---|---|---|
| 1-4 | 0 | 0 | 0 | 0 |
| 5 | 0 | 0 | 7 | 5 |
| 6 | 9 | 72 | 21 | 433 |
| 7 | 17 | 694 | 261 | 4899 |
| 8 | 4834 | 52171 | wall (8704 found by 915 s) | not run |

Entries count branching invariant sets; each has only single-cycle
components. They consist of finitely many periodic rows joined by transient
heteroclinic paths. At memory 6 and `p=1`, for example, the components are the
cycles of `(0001)^Z`, `(0111)^Z`, `(0011)^Z` and `(01)^Z`. Up to spatial
shift, `F` swaps the first two, sends `(0011)^Z` to `(1101)^Z` in the orbit
of the second, and fixes the last. The branching vertices lie on transient
edges between these cycles.
Such supports exist; none carries entropy.

The `m=8`, `p=3` enumeration reached its 900-second limit. Its irreducible
counterpart in Section 3 is complete. The reducible statement is not claimed
there.

## 6. Scope, conjecture and consequences

**Zero-entropy invariance conjecture.** For every `p>=1`, every proper
`F^p`-invariant binary SFT of Rule 30 has zero topological entropy.

The census supports it at every checked `(m,p)` and does not prove it. An
invariant SFT with forbidden words longer than nine symbols is not excluded.
Sofic, non-finite-type and measure-theoretic supports are not addressed. A
plausible proof route, which is not carried out here, is the zero-background
argument of the rigidity report with a periodic background replacing `0^Z`:
an irreducible invariant SFT contains a spatially periodic row lying on an
`F^p`-cycle, together with finite islands on that background. It would need
an unbounded-period mechanism for periodic-background islands, which the
[periodic-tail returns report](../invariant-sofic-zero-rigidity/RESULTS-PERIODIC-TAIL-RETURNS.md)
treats only in its own setting.

Singleton compatibility was pre-registered as a test on cone-interior windows
of `F^t(...010...)`. With no candidate found, the test has no object. A
whole-row version would have been vacuous: every row contains `0^(m+1)`, and
a proper SFT can contain no nonzero finite row by the finite-seed corollary.

For P2 the result narrows, within the census range, the one support class the
rigidity report left open. Let an actual singleton empirical limit be
spatially stationary, `F^p`-invariant and of positive entropy, with support an
SFT of memory at most eight (at most seven when `p=4`). If that support is
irreducible or constant-free, it is the full shift. If it is reducible and
contains a constant row, the census excludes a proper positive-entropy
component only when that component's cycle length `k` under the component map
satisfies `pk<=3` at memory eight or `pk<=4` below. The report supplies none of
those premises for the actual limit. Nothing follows
for P1 or P3.

## 7. Controls and verification

* Rule 51 (complement) preserves the shift forbidding `000,111`; the census
  code finds exactly that set at `m=2` and the independent search finds it
  too. Rule 170 (a shift) returns 5 solutions at `m=2`.
* Rule 30 with the constant-row exclusion removed returns exactly one
  irreducible positive-entropy invariant set for each `m<=4`, `p<=2`: the
  full shift, as the proved theorem requires.
* [verify.py](verify.py) shares no code with the census. It uses string words,
  the rule-number table and a different SAT backend (Glucose 4).
  For `m<=3` it enumerates every word subset (up to `2^16`), takes essential
  cores, and checks invariance for `p<=4` by explicit language enumeration.
  The invariant-core sets agree exactly with an independent SAT enumeration
  of all essential invariant sets, including the full shift and the zero
  shift. It re-enumerates every reducible row with `m<=7`, reproduces each
  count and re-checks each model's invariance and zero entropy. It
  independently re-solves every irreducible row not so covered whose census
  solve took at most 60 s. The irreducible rows `(8,2)`, `(8,3)` and the
  reducible rows with `m=8` rest on the census solver and its per-model
  exact re-check alone. Two corrupted inputs, Rule 51 presented as the
  census rule and a tampered solution count, must be rejected.
* [verification.json](verification.json) records the result and the sha256 of
  this report and each artifact.

```sh
uv run --no-project python experiments/rule30/bounded-run-invariant-sft/census.py --mmax 8 --ps 1,2,3,4 --timeout 1500
uv run --no-project python experiments/rule30/bounded-run-invariant-sft/census.py --mode reducible --mmax 8 --ps 1,2,3,4 --timeout 900
uv run --no-project python experiments/rule30/bounded-run-invariant-sft/verify.py
```
