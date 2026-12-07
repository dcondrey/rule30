# Pre-registration: does a fixed-width chronological window determine the index-15 guarded lift?

Date: 2026-09-17, written before the run and before the script exists.
Script (to be written): `seam15_suffix_quotient_probe.py`. Artifact: `seam15-suffix-quotient-probe.json`.

## 1. What is already settled, and is therefore not the question

- The slice-global identity `Phi_121313 = Phi_131213` with entering high bit `1`
  is false at temporal depth one (`RESULTS-column-seam-intertwining.md` section 3).
  The index-15 family `213(13)^a1213(13)^b03` therefore does not reduce to `a+b`
  the way indices 5, 12 and 27 do. That is a statement about moving spatial
  blocks across the seam. It is not a statement about merging columns, and this
  run does not re-test it.
- The saved guarded lift layers already cover every independent `(a,b)` at
  depths 13, 14 and 15 (`RESULTS-capacity18-joint-mortality.md` section 4).
  The parameters are already quotiented out. Survivor counts grow 216, 351, 545;
  transport-route records grow 107008, 340480, 1003008.

## 2. The open question

A proposal (2026-09-17, from an unverifiable source, see section 6) asserts that
two index-15 columns sharing their last `k ~ 6` chronological pairs have
identical branching behaviour at the next depth, so the lift could be quotiented
to a fixed finite automaton independent of depth.

A necessary condition for any such quotient is one-step consistency: the
next-depth outcome must be constant on every class. This run tests that
necessary condition on the three complete layers. It cannot confirm the
quotient, only refute it or leave it standing.

## 3. Protocol

- **Source.** `capacity18-guarded-15.json` and its depth-13, 14, 15 `cover.bin`
  and `routes.bin` sidecars. The sha256 of every sidecar must equal the value in
  the primary manifest or the run aborts.
- **Objects.** For a layer at new depth `D`, old depth `n = D-1`, the old
  survivors `q` (the terminal route states, `2n+1` bits: bit 0 is the original
  high bit `p`, pair `j` at bits `2j+1..2j+2`, `j = 0` earliest).
- **Outcome.** `O(q) = (R(q), L(q))`, where `R(q)` is the set of new-pair sheets
  `s in {0,1,2,3}` with a cover row projecting to `q`, and `L(q)` is the subset
  whose cover row is live at depth `D`.
- **Keys, all fixed now.**
  - Primary, `newest-k`: the `k` most recent temporal pairs of `q`, `0 <= k <= n`.
    This is the proposal's "chronological boundary suffix".
  - Secondary, `newest-k+p`: the same plus the original high bit.
  - Secondary, `oldest-k`: `p` plus pairs `0..k-1`.
- **Reported per layer and key family.** For every `k`: number of classes,
  number of non-singleton classes, number of mixed classes (more than one
  distinct `O`). `k_min` = the least `k` with zero mixed classes. At `k_min`, the
  number of non-singleton classes, because a pass in which every class is a
  singleton is compression of nothing.
- **Power control.** At `k_min` and at `k = 6`, 1000 seeded permutations
  (`numpy.random.default_rng(0)`) of the outcomes over the same states and
  classes. Report the fraction of permutations with zero mixed classes. A pass
  that random outcomes also pass is uninformative.
- **Witness.** For every mixed class at `k = 6` in the primary family, the two
  lexicographically smallest columns with distinct outcomes, both outcomes.

## 4. Outcomes, fixed before the run

- **(K1) Width-6 kill.** Any mixed `newest-6` class in any of the three layers
  refutes the proposed width-6 quotient. Reported as a kill with its witness.
- **(K2) No-fixed-width signal.** If primary `k_min` strictly increases across
  the three layers, or equals `n` in every layer, the data give no support to
  any depth-independent window width. Reported as a kill of the fixed-width
  hypothesis on this data, not as a proof that no finite quotient exists.
- **(P) Positive.** Primary `k_min` constant across all three layers, at most 6,
  with at least one non-singleton class, and a permutation pass rate below 0.05.
  This is finite consistency evidence only. Promotion to a certificate still
  needs a closed product showing the successor relation factors through the
  quotient at every depth, in the manner of the 143-state product for
  identity (1).
- **Expected outcome.** K1 fires. The proposal's window is spatial reasoning
  (seam length plus padding period) applied to a state whose size grows with
  temporal depth.

## 5. What this run cannot do

One-step consistency is necessary for bisimulation, not sufficient. A pass says
nothing about depth 16 or beyond. A failure of every window key does not rule
out a quotient on some other invariant of the column. Index-15 mortality, the
capacity-18 rung, and P1 remain open whatever this run reports.

## 6. Provenance of the tested proposal

The width-6 proposal was motivated by a preprint the proposer described as
belonging to a "simulated timeline". No such paper is cited or relied on here;
the proposal is tested as a bare hypothesis.
