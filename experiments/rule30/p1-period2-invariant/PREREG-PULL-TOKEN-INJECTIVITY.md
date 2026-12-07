# Preregistration: pull-token nonreusability on a single ancestry chain

Date: 2026-09-06. Frozen before any run. Scripts `pull_token_injectivity.py`
(instrumentation + tests), results to `RESULTS-PULL-TOKEN-INJECTIVITY.md`.

## 0. Why this is not the fixed-window/D8 no-go

`RESULTS-QUEUE-WINDOW-PHASE-NO-GO.md` proves that no state class consisting of
**fixed-radius two-ended queue windows + length + endpoint/event data + the
exact total `D8` action** is a transition congruence, for either tail. Its
counterexample family works by placing two neutral blocks (`00`/`11` for tail 2)
in the queue INTERIOR, arbitrarily far from both ends, where no fixed window of
radius `r` can see them and where the total `D8` action is identical.

The present target is not in that class, for two reasons, and the killed
document says so itself:

1. **The object is the whole ordered queue, not a bounded summary of it.**
   The no-go closes the bounded-representation route. Its own §5 names the
   continuation this prereg follows, verbatim: "A continuation should use the
   complete queue to prove pull-token nonreusability, a scale-aware gap descent,
   or the actual syndetic pull-ray exclusion." Nothing here is a bounded
   quotient, so the neutral-block construction does not apply: two queues that
   differ in an interior neutral block are DIFFERENT queues and are permitted to
   carry different tokens.

2. **The claim is per-chain injectivity, not closure of a transition system.**
   The no-go's theorem is that equal summaries can have unequal successors. That
   statement has no content against a map defined on pull EDGES of one ancestry
   chain, whose codomain is the initial strip and which never asserts that a
   bounded state determines the next one.

The `D8` decoration below therefore appears in a different role than in the
no-go: there it augmented a bounded window and still failed; here it only
enlarges a token codomain from `N` to `8N`, and even the undecorated `h <= N`
would suffice. If a reader can exhibit the no-go's neutral-block family as a
counterexample to a token candidate below, that candidate is dead and this
prereg records the kill; that is a test, not a rebuild.

## 1. The gap being attacked

`RESULTS-HARD-CORE-PULL-DEPTH.md` §2 proves root localization: for a queue of
length `N` derived from a hard-core endpoint, every appended node has initial
root in `{N-3, N-2, N-1}`. §4 states the remaining bridge: define a coordinate
map from a pull edge to a projected zero-prefix change, and prove a token (or
token/`D8`-phase pair) cannot be reused on one ancestry chain. That gives
`h <= N` (or `h <= 8N`), either sufficient.

The map is not defined anywhere in the archive. Defining it is the work. This
prereg does the step before that: instrument the ancestry chains, enumerate
candidate token maps, and test per-chain injectivity, so that a proof attempt is
aimed at a candidate that has not already been falsified.

**Note on the obvious candidate, recorded before running.** The projection
`roots[pivot]` is CONSTANT along an ancestry chain by construction (children
inherit the root). Any token map that factors through the root alone is
therefore maximally non-injective for `h >= 2`, and the closely related
per-root Hall count `h <= feature_counts[root]` is ALREADY FALSE
(`constant_tail_pull_coordinate_depth.py`, `FEATURE_COUNTEREXAMPLE`,
`feature_failures >= 1`). The root map is carried below as candidate `c_root`
purely as a negative control: an instrumentation that does not report it as
non-injective is broken.

## 2. Instrumentation

For a queue orbit from initial queue `R` (length `N`), tail `c`, replayed by
`queue_step`/`normalize_queue` exactly as `constant_tail_pull_coordinate_depth.audit`
does, record for every update `t` with event kind `C` (a pull):

```text
time t, pivot p, root roots[p], depth depths[p]+1,
the full queue Q_t, the successor, the scan states,
the ancestry chain id (the node's root-to-node path).
```

The ancestry chain of the node appended at time `t` is
`t -> pivot(t) -> pivot(pivot(t)) -> ... -> initial coordinate`. A pull edge
belongs to every chain that contains it. Tests are per (maximal) chain.

## 3. Candidate token maps

Each candidate assigns a token to a pull edge. All are computed on `Q_t`, the
complete ordered queue at the time of the pull, and are then projected into the
initial strip through `roots` where a projection is needed.

| id | token |
|---|---|
| `c_root` | `roots[p]` (NEGATIVE CONTROL, must be non-injective) |
| `c_pivot` | the current pivot index `p` |
| `c_feat` | index of the feature start (`feature_starts(Q_t)`) at or below `p`, projected by `roots` |
| `c_count` | `feature_prefix_counts(Q_t)[p]`, the number of zero-prefix tokens strictly below the pivot |
| `c_zrun` | `(root of the maximal zero run containing p, its length)` |
| `c_phase` | the scan state (`D8` phase) at `p` in `Q_t` |
| `c_feat_phase` | `(c_feat, c_phase)` |
| `c_count_phase` | `(c_count, c_phase)` |
| `c_zrun_phase` | `(c_zrun, c_phase)` |

`c_phase` alone has codomain size 4 and cannot give `h <= N`; it is carried
only to see whether it separates edges the others merge.

## 4. Populations

- **(A) The live subcase.** Queues derived from hard-core endpoints via
  `normalize(reverse(D(e)), D(e)[-1])`: all endpoints exhaustively to length
  20, plus random endpoints at lengths 64..512. This is the population the
  root-localization theorem covers and the only one the `h <= N` target needs.
- **(B) General invariant queues.** `invariant_queues` exhaustively to length
  19 and the sparse family, plus `FEATURE_COUNTEREXAMPLE` and
  `COORDINATE_COUNTEREXAMPLE` individually. This population contains the known
  abstract counterexamples; `RESULTS-HARD-CORE-PULL-DEPTH.md` §1 argues they
  are outside (A).

Both are reported separately and never pooled. A candidate that is injective on
(A) and fails on (B) is the OUTCOME CONSISTENT WITH root localization, not a
failure, and is reported as such with the (B) failures shown.

## 5. Outcomes and kill conditions

**(Q1) Per-chain injectivity.**
- STRONG: some candidate other than `c_phase` is injective on every ancestry
  chain in population (A), with zero collisions across the whole corpus.
- KILL: every candidate collides on (A). Then no token in this list is the
  bridge and the `h <= N` route via zero-prefix tokens is not available in the
  form §4 proposes; report which structural feature causes the collision.

**(Q2) Codomain bound.**
- A candidate that is injective must also have codomain size `<= N` (for
  `h <= N`) or `<= 8N` (decorated). Measured directly: `max token count` vs `N`.
- KILL: injective but codomain unbounded in `N`, which buys nothing.

**(Q3) Negative control.** `c_root` MUST collide whenever some chain has
`h >= 2`. If it does not, the chain reconstruction is wrong and NOTHING in this
run may be reported. Reported first, before any other number.

## 6. What a positive result would and would not buy

A candidate injective on (A) with codomain `<= 8N` makes `h <= 8N` a PROOF
TARGET, not a theorem: the empirical injectivity is finite evidence over a
corpus, exactly the status `RESULTS-HARD-CORE-PULL-DEPTH.md` §3 assigns to
`(HCD)` itself. The deliverable of a positive is a named candidate and the
noncrossing statement to prove about it, plus the corpus that failed to refute
it. It is not `(SEP)`, not TP2, and not period two.

A negative is worth the same as the archaeology negatives: it removes the one
concrete bridge §4 names and forces the continuation onto the syndetic-chain
exclusion or the diagonal-support/halving lemma, which §4 lists as the
alternatives.

## 7. Not tested here

Whether `h <= N` implies mortality (assumed from §4's framing, not re-derived).
The syndetic-chain exclusion. The halving lemma. Any claim about period two.
