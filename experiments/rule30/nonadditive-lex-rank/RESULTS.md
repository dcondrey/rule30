# Iterated tight-edge lexicographic reduction on the four additive-infeasible P1 targets

Date: 2026-09-29. Pre-registration: `SCOPE.md`. Verifier: `verify.py`, which
writes `verification.json`.

Outcome: **refuted for every target.** Lexicographic vectors drawn from each
refuted additive rank class do not rank the RW survivor graph, the
constant-tail queue, the M_2 scan, or the OBOC observer transitions, with one
exception. On RW, under the weakest lower-bound convention with every position
free, the reduction succeeds. That success is the depth-peeling tautology: the
number of stages equals the observed longest run in every cell. None of the
four transition systems has a genuine cycle. Each obstruction is instead a
self-contained homogeneous Farkas witness.

The method is the greedy lexicographic linear ranking function (LLRF)
synthesis of Alias, Darte, Feautrier and Gonnord (SAS 2010), which is what the
tight-edge reduction of 1afc245729e6eb60 amounts to. Ben-Amram and Genaim
(2014/15) classify its bounded-below variants. The catalog had no LLRF record
before this.

## 1. Proved: lexicographic closure of a fixed class

**Lexicographic closure lemma.** Let the transition rows have difference
vectors D_i. Let a rank class be a polyhedral cone C of weight vectors, cut out
by sign constraints, equalities and lower-bound rows, with dual cone C*. Call
y >= 0 on transition rows, with sum_i y_i D_i in C*, a homogeneous witness. Then
two things hold. First, no lexicographic component from C that is
nonincreasing on supp(y) is strict on any row of supp(y). Second, under
convention A (every component satisfies the same lower-bound rows), the
iterated tight-edge reduction stalls after one stage. Its residual is the union
of the supports of all homogeneous witnesses, and a lexicographic rank from C
exists iff a single additive rank from C does.

Proof. If z is in C and D_i.z <= 0 on supp(y), then sum y_i (D_i.z) >= 0 because
sum y_i D_i is in C*. So every term vanishes. By induction, each support row is
tight at every stage. At the stall set E*, Motzkin transposition gives, for each
row of E*, a witness with a positive entry on that row, using rows of E* only.
Their sum has full support on E*. The first-stage maximal strict set has as
complement exactly the union of these supports, so E_1 = E*. On a finite row set
a lexicographic rank (z_1, ..., z_m) yields the additive rank
sum_k M^(m-k) z_k for M large, which proves the converse. QED.

Under convention B (the ADFG convention), component k need be bounded below
only on the source states of rows still unranked at stage k. A witness then
blocks the extension iff its lower-bound rows involve only sources of its own
residual. Within a single class, this is the only way a lexicographic vector can outdo
its additive class. The lemma does not cover 1afc245729e6eb60 followed by
8e0efab9e8f1911c: those use different feature classes (length-3 factor counts,
then a phase/SFT weight class). Changing the class between stages is the
direction left open in section 6.

**No genuine cycle theorem.** None of the four transition systems has a closed
walk of actual transitions:

- a RW survivor step lengthens the anti-diagonal by one (checked on every edge
  of every census, `len+1=True` in `rw-lex.log`);
- a queue step appends one symbol (asserted on every corpus transition);
- an OBOC forced macrostep sends T to T+2 (checked on all 552 sampled
  transitions);
- Z appends exactly one symbol to an M_2 word (by construction of the descent
  graphs, `repeat-budget-rank/synthesize.py`).

So the pre-registered genuine-cycle test never fires on any target. Every
negative below instead comes from the closure lemma. The M_2 witness does
contain a product-graph cycle: the `30` pump, the 2-cycle
(6,0,1,11) <-> (1,0,2,15) of the phase-0 nonnegativity graph (section 4). That
cycle is a pumping family u(30)^m v in word space, not a closed walk of
Z-transitions. It constrains a rank only through its lower bound on the pumped
words, so on its own it does not block every rank.

## 2. RW survivor graph (node rw; e35bcbc156742113 is not attached to any node)

**RW lexicographic obstruction.** On the complete RW census, the iterated
tight-edge reduction stalls with an exact integer witness y >= 1 on every
residual edge in all of the following cases:

- the nonnegative class (arm 1) at K = 0, 8, 40;
- the signed contrast class with the survivor-state lower bound (arm 4),
  under convention A, at K = 0, 8, 40;
- arm 4 under convention B at K = 0 and K = 8.

This covers both target cells c = 2, 3 at n = 10..13, and n = 14 except for
the five starred cells below, which are LP-only.

| n | c | edges K=0/8/40 | arm1 A residual K=0/8/40 | arm4 A residual K=0/8/40 | arm4 B residual K=0/8/40 | arm4 B K=40 stages |
|---:|---:|---|---|---|---|---:|
| 10 | 2 | 199/215/215 | 199/215/33 | 199/215/215 | 199/215/0 | 5 |
| 10 | 3 | 210/227/227 | 210/227/0 | 210/227/227 | 210/227/0 | 7 |
| 11 | 2 | 320/348/348 | 320/348/39 | 320/348/348 | 320/348/0 | 6 |
| 11 | 3 | 387/427/428 | 387/427/40 | 387/427/428 | 387/427/0 | 7 |
| 12 | 2 | 678/752/754 | 678/752/109 | 678/752/754 | 678/752/0 | 9 |
| 12 | 3 | 649/738/742 | 649/738/76 | 649/738/742 | 649/738/0 | 8 |
| 13 | 2 | 1070/1276/1282 | 1070/1276/168 | 1070/1276/1282 | 1070/1276/0 | 7 |
| 13 | 3 | 1077/1282/1288 | 1077/1282/105 | 1077/1282/1288 | 1077/1282/0 | 9 |
| 14 | 2 | 1859/2292/2310 | 1859/2292/316 | 1859/2292*/2310* | 1859/2292*/0 | 10 |
| 14 | 3 | 1856/2306/2321 | 1856/2306/166 | 1856/2306*/2321* | 1856/2306/0 | 8 |

A residual equal to the edge count means that no component is strict anywhere.
Every unstarred nonzero residual carries an exact integer witness with y >= 1
on every residual edge. A star marks an LP stall (optimum 0 strict edges) whose
integer witness search hit its 300 s limit. Those five n = 14 arm-4 cells are
solver results, not certificates. The certified range for arm 4 under both
conventions is therefore n = 10..13, and n = 10..14 for arm 1 and for arm 4
convention B at c = 3, K = 8.

Arm 1 needs no stages. By the closure lemma its residual equals that of the
single additive LP, and at K = 40 it reproduces the certificate cores of
`p1-period2-invariant/RESULTS-SUBINVARIANT-CERTIFICATE.md`. At n = 10, c = 3,
K = 40, arm 1 ranks everything in one stage, which is the additive feasibility
already recorded there (alpha_hat = 39.73, not a bound).

**RW depth-peeling tautology.** Arm 4 under convention B at K = 40 ranks every
survivor edge. In every completed cell, the number of greedy stages equals the
longest actual survivor run of that census. `verify.py` asserts the equality
(`rw_convB_stage_count_equals_longest_run`). The stage-1 component is nonzero
only on diagonal positions k >= n, which are created by survivor steps and not
by the source, and there it takes contrast values +-10^6. The inferred reading
is the arm-3 degeneracy again. Under convention B a sink state never has to be
bounded below, and a contrast weight on the deep positions acts as a depth
threshold, so each stage peels one depth layer off the DAG. This mechanism is
read off the fitted weights, not proved. What is measured is that the greedy
dimension equals the longest run and grows with n. The result is a depth
tautology, not a rank.

## 3. Constant-tail queue (node sep; 51f05c0b0346405e is not attached to any node)

**Queue lexicographic obstruction.** On the corpus of 3,719 invariant queues
through length 10 (1,452 transitions, 526 retreats), consider lexicographic
vectors of width-w factor ranks for w = 1..4. The components are bounded below
either by nonnegative weights or by the de Bruijn normal form, meaning bounded
below on all words over the queue alphabet. Each must be nonincreasing on every
unranked transition. No such vector makes every retreat strict. The reduction
stalls after one stage, and an exact integer witness with y >= 1 covers every
residual transition:

| width | removed in stage 1 | residual transitions | residual retreats |
|---:|---:|---:|---:|
| 1 | 0 | 1452 | 526 |
| 2 | 449 | 1003 | 361 |
| 3 | 1166 | 286 | 93 |
| 4 | 1337 | 115 | 49 |

At every width the two classes leave the same residual transition set,
compared edge by edge. The shortest residual retreat is `2121 -> 21102`. On the
length-7 corpus (`queue-lex-len7.json`) the width-4 classes rank all 125
transitions. That success disappears at length 10, the same memorization
pattern that 51f05c0b0346405e warns against. The target here is the
homogeneous finite-retreat form (Phi >= 0, nonincreasing, strict on retreats),
which is weaker than the refuted budget `rank <= mixed_budget`. A signed class
bounded below only on the corpus was not run: its pad-constant-minus-length
direction makes it vacuous on any finite corpus, as RW arm 3 showed.

## 4. M_2 scan (node potential)

**M_2 lexicographic stall theorem.** Consider lexicographic vectors of
phase-aware additive scan ranks
Phi_q(w) = C_q + sum_i omega(q,h_i,w_i) + tau(q,h_final) on the actual second
image M_2. Each component is nonincreasing on every unranked transition, and
bounded below on all of D_q (convention A) or only on the unranked source words
(convention B). In both sectors and under both conventions, no such vector
makes the q = s transitions strict.

- The first component removes exactly the transitions whose final output-scan
  memory ho = 4u+2v+a has u != v. These are ho in {2,4} for s = 0 and
  ho in {3,5} for s = 1. It removes 12 accepting rows, taking the 0->0 and
  0->1 graphs from 8 to 4 ends and the 1->0 and 1->1 graphs from 4 to 2.
- The reduction then stalls on a residual regular language: every M_2 word
  whose output-scan end state has u = v. The residual retains all 736/739
  (sector 0/1) descent edges of the q = 0 graphs and 784/787 of the q = 1
  graphs.

The stall carries an exact rational witness: y >= 1 on every tight descent row
(3,056 in sector 0 and 3,068 in sector 1), y >= 0 on the lower-bound rows, and
exact cancellation of every weight and potential. The lower-bound rows are the
original nonnegativity graphs under convention A, and under convention B their
product with the tight descent automata. So the residual is the fixpoint for
every order of stage choices. This is an all-word statement. The product-graph
rows are equivalent to the word-level inequalities on the regular domain
(shortest-path equivalence, `docs/rule30/RESULTS-other/RESULTS-repeat-budget-phase-reset.md`
section 3). The M_2 check in `verify.py` shares its graph construction with
`m2_lex.py`. It is anchored to the original synthesis only by the frozen
per-graph edge counts in `repeat-budget-rank/sector{0,1}.json`, which it
asserts. It is an exact re-check, not an independent reimplementation.

**M_2 witness classification.** The saved additive witness of
6955b6a12d24974b is not self-contained under convention B by itself. Its
lower-bound part is two nonnegativity 'edge' rows per phase, forming the
2-cycle that reads `30` (vertices (6,0,1,11) and (1,0,2,15) in phase 0). That is
the pumped family of refill identity (4) of that document. No cycle of its
descent support projects onto that 2-cycle (`m2-lex.json`). The reduction
therefore had to be run. It stalls with a larger witness on the residual above.

## 5. OBOC (node rw; 1890167fe4585517 is not attached to any node)

**OBOC lexicographic obstruction.** Both saved OBOC witnesses (1890167fe4585517)
are homogeneous: they use transition rows only, with aggregate edge count >= 0
and terminal incidence = 0. The cost class (1) of `p1-period2-oboc/RESULTS.md`
(u >= 0, beta free) is a fixed cone. By the closure lemma, no lexicographic
vector of such costs strictly decreases on either witness's transitions:

- the two carry4 transitions from seed `1010`;
- the ten-transition D8 multiset.

On the sample of seeds through length 8 with follow depth 16 (552
transitions), the one-stage reduction ranks 63 of 136 distinct carry4 rows and
64 of 138 D8 rows. It stalls on 73 and 74 rows respectively, and exact integer
witnesses y >= 1 cover each residual. D8 x parity was never resolved and is
excluded.

## 6. Status and scope

- **Proved:**
  - the lexicographic closure lemma;
  - the no-genuine-cycle facts (length monotonicity);
  - the M_2 lexicographic stall theorem, as an all-word statement on M_2 for
    the stated class and both conventions.
- **Computed and verified (finite census or corpus, exact certificates):**
  - the RW obstruction at n = 10..13, plus n = 14 outside five arm-4 cells
    that are LP-only;
  - the queue obstruction through length 10;
  - the OBOC residuals on the stated sample.

  The saved OBOC witnesses themselves are finite and exact, so they refute the
  lexicographic class outright.
- **Refuted:**
  - "a lexicographic vector of the refuted additive class succeeds where the
    additive rank failed", on all four targets;
  - the RW convention-B K = 40 success as a rank. It is the depth tautology.
- **Not touched:** ranks outside these classes, including ranks built from
  nonlinear features, stack or ancestry intervals, ordered matchings, or
  richer automata. The obstruction concerns lexicographic stacking of one
  additive class, not nonadditivity in general. A different feature class per
  component, as in 1afc245729e6eb60's move to a new language, remains open.

## 7. Reproduction

```sh
cd experiments/rule30/nonadditive-lex-rank
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python rw_lex.py --n 10 11 12
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python rw_lex.py --n 13 14 --out rw-lex-13-14.json   # about 40 min
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python queue_lex.py --max-length 10
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python oboc_lex.py
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python m2_lex_check.py
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python m2_lex.py
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python verify.py
```

`rw-lex.json` (8 MB) and `rw-lex-13-14.json` (20 MB) hold the residual state
pairs and witnesses that `verify.py` re-checks. They are regenerated by the two
`rw_lex.py` commands above, and `verification.json` records their sha256.
`rw-lex-summary.json` is the compact per-cell table.
