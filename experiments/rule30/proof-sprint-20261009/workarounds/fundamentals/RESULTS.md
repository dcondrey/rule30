# Fundamentals of the 0011 response: gates, phase ablation and an exact changed-rule trace

2026-10-10. Code and independent finite certificates accompany the analytical
changed-rule theorem below. The original Rule 30 period-four question remains
open. The general Rule 150 linearization was already explored in the archive;
the purpose here is to isolate what it changes in the specific 0011 response
obligation. No literature-priority claim is made.

## 1. The original response is a gate accepting arrivals from the right

At a 0011 block boundary put e=x1, a=x2, b=x3, c=x4, d=x5. In the closed
set A={e OR a=1}, the prior exact transducer gives

    e_next XOR e = R * D,
    R = c OR d,
    D = (1-e)*b + e*(1-a)*(1-b).

Products are Boolean AND; the sum is XOR, with disjoint summands. R says
whether an arrival is present in cells 4 or 5. D says whether the nearest
three cells accept it. If e=0, acceptance requires b=1. If e=1, acceptance
requires a=b=0. A rise resets the first three cells to 111; a fall resets
them to 010 or 011. This is the exact change law already certified in
`../returns.json`, expressed as two interacting gates.

It separates two proof tasks: the reset state of the near cells and the
subsequent legally generated arrival stream. The latter must come from
the evolving right half-line, retaining complete singleton prehistory if
an actual-origin claim is used. Allowing a new arbitrary arrival word at
each block enlarges the problem.

## 2. Exact minimal machines and the four individual phase deletions

Write the local rule as

    f_lambda(l,c,r)=l XOR c XOR r XOR lambda*(c AND r).

Lambda=1 is Rule 30; lambda=0 is Rule 150. Hold the boundary drive 0011
fixed and choose lambda separately at its four update phases. A mask has
phase p equal to bit p, counting from zero. The experiment exhausts all
sixteen masks, all 32 five-cell prefixes and all sixteen incoming words
(cells 6..9). Radius four makes this an exact local transfer table for
every exterior row.

The Moore machine outputs x1. Its minimized classes identify exactly those
prefixes with the same output for every finite future incoming-word sequence.
The certificate proves congruence and distinguishes every pair of classes
by an independent product-graph search. "Sensitive" means incoming words
can select different successor classes, even though the immediate output
bit is unaffected by cells beyond 5.

| Nonlinear term removed at | Mask | Domain used | Minimal classes | Sensitive classes | A closed? |
|---|---:|---:|---:|---:|---|
| nowhere: original Rule 30 | 15 | 24 states in A | 24 | 21 | yes |
| phase 0 | 14 | all 32 states | 32 | 32 | no |
| phase 1 | 13 | all 32 states | 32 | 32 | no |
| phase 2 | 11 | all 32 states | 32 | 32 | no |
| phase 3 | 7 | all 32 states | 32 | 32 | no |
| all four phases: Rule 150 | 0 | all 32 states | 4 | 4 | no |

Every mask has some delayed incoming dependence. Only mask 15 preserves A.
The differing domains are explicit: this table does not claim a general
increase in computational complexity after a phase deletion.

For example, under original Rule 30, source prefix 2 has successors 2 and
10 for incoming words 0 and 1. Both successors initially output zero.
Feeding both the same subsequent words (2,0,0) distinguishes their outputs.
That saved witness explains why a visually quiet prefix can hide a pending
return event.

The all-linear machine admits a simple two-bit description:

    E=x1, P=x3 XOR x5,
    E_next=E XOR P,
    P_next=P XOR x7 XOR x9.

All 512 nine-cell assignments verify these equations. Removing nonlinear
gates simplifies the response to two bits, but their input remains generated
by the spatial tail. Four states alone therefore do not imply periodicity.

## 3. An all-time counterexample to the changed-rule response obligation

**Theorem (changed rule only).** Replace OR by XOR at every cell and time,
retain the externally imposed boundary 0011, and start the right half-line
from the finite seed y=4 (only x3=1). Then

    e(k)=x1(4k)=v2(k+1) mod 2,  k>=0.

This response is not eventually periodic. Consequently, the all-finite-seed
0011 response obligation is false for this modified rule. This is neither a
counterexample to Aux_0011 for Rule 30 nor an actual singleton center trace.

**Proof of the formula.** Let H be the linear half-line update with zero
boundary and let K_t(z)=(z^-1+1+z)^t over F2. Extend a half-line seed y to
the symmetric full row with copies at +j and -j and value zero at zero.
Symmetry preserves that zero, so its restriction evolves by H. In particular

    (H^t delta_j)_1 = [z^(1-j)]K_t + [z^(1+j)]K_t.

Four boundary-driven updates from zero give precisely delta_2: rows
0,0,0,1,2 at times 0..4. Linearity thus gives the affine block map

    G(y)=H^4 y + delta_2,
    G^k(y)=H^(4k)y + sum_(r=0)^(k-1) H^(4r)delta_2.

Frobenius gives K_(4r)(z)=K_r(z^4), supported only at multiples of four.
For delta_2 the two offsets at site 1 are -1 and 3, so every forcing term
in the sum vanishes there. For delta_3 the offsets are -2 and 4, yielding

    (G^k delta_3)_1 = [z^1]K_k =: a(k).

Every K_k is symmetric. Its constant coefficient is one: multiplying by
z^-1+1+z adds the two equal neighboring coefficients, which cancel in F2.
Frobenius now gives

    a(2n)=0,
    a(2n+1)=1 XOR a(n),
    a(0)=0.

For odd k, each recursion removes one trailing binary one and complements
the result, stopping at an even index. The number of such ones is v2(k+1),
which proves the formula for every k.

**Proof of nonperiodicity.** Suppose an eventual period p>=1 starts after T.
Choose m large enough that 2^m>p, 2^m-1>=T, and m has parity opposite to
v2(p). At k=2^m-1,

    e(k)=m mod 2,
    e(k+p)=v2(2^m+p) mod 2=v2(p) mod 2.

They differ. Such m exist above every T; hence no eventual period exists.
The independent verifier checks 513 direct scalar blocks and finite witness
instances for p=1..256. Those measurements validate the implementation;
the displayed identities and arbitrary-T argument prove the theorem.

## 4. What the rule change reveals

Finiteness of the initial right seed, a periodic boundary, and left
permutivity do not by themselves force a periodic masked response: the
changed-rule theorem retains all three and gives an explicit nonperiodic
response. Here the mask under drive 0011 observes e(k) in its zero phases,
so nonperiodicity of e(k) is already nonperiodicity of the masked response.

The original rule's nonlinear terms preserve A together across the four
phases and implement the event reset law. A proof for original Rule 30
must use those specific coupled resets or use exact origin compatibility.
An autonomous short-prefix summary loses the delayed arrival constraints.
This identifies the useful target: recurrence of legally generated arrivals
after a reset, rather than a generic theorem for every periodic drive.

## 5. Reproduction and scope

From the repository root:

```sh
uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/fundamentals/phase_probe.py
uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/fundamentals/verify_phase.py
```

`phase_probe.json` contains every transfer table, Boolean polynomial,
quotient class and delayed-input witness. `verification.json` contains the
independent replay and source fingerprints. The empty distinguishing-suffix
negative control is rejected. The previous finite-seed first-return times
2 and 4 for seeds 27 and 59 remain the unmodified-rule control.

Prior linear-source work is recorded in
`docs/rule30/RESULTS-p2/RESULTS-p2-defect-route-investigation.md` and
`experiments/rule30/proof-sprint-20261009/gpt/independent/RUN_STACK_INTERFACE.md`,
both relative to the repository root. Their general reductions are used
as context, not reported as new discoveries here.
