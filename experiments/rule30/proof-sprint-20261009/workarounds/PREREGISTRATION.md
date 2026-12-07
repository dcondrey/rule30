# Period-four workarounds: preregistration

2026-10-09. Authorized experiment designs from the user's three required
workarounds. No result is asserted here. Existing experiment code and the
41-file protected set are read-only. No monitor, commit, push or submission.

## 1. Exact singleton origin

Define X_T=F^T(delta_0), Y_T=(X_T(1),X_T(2),...), retaining the entire
history X_0,...,X_T as the origin certificate. Test all onsets 0<=T<=64,
all phases, and each of 0001,0011,0111 with the full singleton evolution
encoded in CNF, including the zero exterior. Determine the longest matching
finite tail, then obtain UNSAT at one further sample. SAT at the preceding
horizon is the positive control; omission of the required onset disjunction
must invalidate the UNSAT trace. Solver output is replayed by an existing
independent RUP checker. This is bounded onset exclusion, not the restricted
response theorem for arbitrary T. A mismatched origin or a solver/replay
disagreement kills this certificate.

The restricted response theorem to attempt is: if the actual center from T
equals a rotation of w forever, its actual masked right response is eventually
periodic, with period and onset allowed to depend on T. Artificially replacing
the center drive without checking the left side is not origin compatibility.

## 2. Direct 0011 return description

Derive change triggers for e=x_1 at block boundaries in A={x_1 OR x_2=1}.
Construct the five-cell transducer driven by four exterior cells per block.
Exhaust all 9-cell inputs in A, checking outputs against four independent
local-rule updates. Record seed 94 as the established non-latching control.
Search increasing seed width 1..12 for two finite seeds in A with the same
five-cell prefix but different, finite, first-change times (cap 128 blocks).
A collision kills the autonomous five-cell return summary, not Aux_0011.
A timeout is not an infinite return time. Neither finite-state transducer
cycles with arbitrary exterior input nor fitted waiting times prove settling.

## 3. Twist-equivariant abstraction

At heights <=4, use the exact failure-ok SCC quotient. Each J-pair has an
orientation chosen by its smallest concrete state. At height 5 and above,
first try the same quotient on the bottom four upper levels, with an escape
class for prefixes outside the height-four failure-ok set; keep the lower
rho and adjacency flag. All projected edges are existential concrete edges,
and J swaps the laps and flips rho. The kill is a projected path from pi(s)
to pi(J(s)). Sweep heights 1..4 exactly, then find the first height-five
escape witness. Record concrete s, J(s), transition labels and lifting states.
If the kill fires, refine escape classes by their complete four-level prefix
and replay the witness. A spurious abstract path is never called an actual
failing history. Prefix projection must preserve every genuine cascade
transition; finite actual-singleton-row examples are additional validation.

Strong outcome: a height-inductive separating certificate. Fallback outcome:
the first failed height for this explicitly defined abstraction, with a
replayable witness and a refinement removing that witness. A successful
finite-height check is not a theorem for arbitrary height.

## Preservation and final gates

Use catalog_transaction for all catalog mutations; distinguish theorems,
finite solver checks and conjectures. Preserve the existing canonical draft,
its written position-two proof (audit section 3), all unrelated landings,
and every protected byte. Run the seven commands recorded in
query-restricted/consumer_final_verification.json on a copied snapshot, check
the live protected hashes, and rebuild catalog artifacts from a frozen copy
if the new records require it. Resolve source changes when encountered;
never arm a background monitor.
