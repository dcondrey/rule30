# Phase ablation and minimal 0011 response machines

2026-10-10. The user authorizes translating the period-four question into
fundamental dependencies and changing a rule to expose useful structure.
Existing experiment sources, certificates and the 41 protected files are
read-only. No monitor, commit, push or submission.

## Design

Use f_lambda(l,c,r)=l XOR c XOR r XOR lambda*c*r. Lambda=1 is Rule 30;
lambda=0 is Rule 150. The general linearization and its forced-source
description already exist in the catalog; those are validation controls,
not proposed discoveries. The new experiment retains the 0011 boundary
drive but lets lambda depend on its four phases. Sweep all sixteen masks,
including unchanged Rule 30, unchanged Rule 150, and the four individual
phase deletions. Each mutation applies at every right-hand cell in that
phase. It does not describe the original automaton's singleton orbit.

For every mask, exhaust all 512 nine-cell inputs. Save the exact five-cell
four-step transfer table (32 states, sixteen incoming words). Test closure
of A={x1 OR x2=1}; if closed, use its 24 states, otherwise use all 32.
Compute the first output bit's algebraic normal form on all 32 five-cell
prefixes. A larger exterior must not affect that bit, by radius four.

Minimize the input-driven Moore machine with output x1. Repeated partition
refinement compares the output and all sixteen labelled successors. Record
the number of equivalence classes and, for each class, whether incoming
words can select different successor classes. The exact control for
autonomy is zero such classes; fewer classes alone is not autonomy. A
negative result must retain a pair of successors and an explicit finite
input word distinguishing their future outputs. This also tests whether
apparently irrelevant input can reappear only after a delay.

Strong outcome: one phase deletion produces an autonomous response machine
and identifies the corresponding unmodified feedback gate. Fallback:
explicit minimal-machine certificates and delayed-input witnesses showing
which deletions fail. No finite graph with arbitrary incoming words proves
eventual periodicity for the dynamically constrained right half-line.

## Independent replay and preservation

A separate verifier uses scalar truth-table rules 30/150, reconstructs every
table, evaluates each saved Boolean polynomial, checks quotient congruence,
and independently distinguishes every pair of quotient states by product
graph search. Removing a required distinction must fail the checker.
The unchanged Rule 30 first-return witness 27/59 is the positive control.
Record the conclusions with catalog_transaction, attach only context to P1,
run the seven existing checkers on a frozen copy, verify all protected hashes,
and rebuild the catalog snapshot after recording claims. Retain concurrent
period-two landings and resolve any new foreign landing immediately.

## Adaptive amendment: exact linear-control trace

After the phase sweep: no mask has an autonomous quotient, and only the
unaltered mask preserves A. The all-linear control has a four-state minimal
quotient. Before measuring any long trace, test the proposed exact reduction
for that control: under boundary 0011 and finite seed x3=1, does x1(4k)
equal v2(k+1) modulo two? Derive the response from reflection across the
zero boundary and the Rule 150 Laurent kernel, retaining the affine forcing
from the actual boundary drive. A counterexample at any k kills the formula.
An eventual period p would be refuted by k=2^m-1, with 2^m>p and m of
opposite parity to v2(p). Independently check the kernel recurrence, direct
scalar response through 512 blocks, and finite instances of these witnesses
for periods 1..256. An analytical proof, rather than that finite range, must
justify any all-time or all-period statement. Do not infer a theorem for
unmodified Rule 30 from a theorem for this changed rule.
