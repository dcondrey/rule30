# Original Rule 30: uniform 0011 capture for two-domain seeds

2026-10-10. This closes an unbounded seed-family subcase of Aux_0011,
using the unchanged Rule 30 and actual evolving finite right tails.
It does not close Aux_0011 for every finite seed or exclude a period-four
tail of the singleton center. The actual-origin and twist obligations
remain as recorded in [the parent results](../RESULTS.md).

## 1. All-width, two-parameter capture theorem

Use the imposed left boundary c=(0011)^infinity. A word is written with
x1 first, so its first character is the least significant bit of the
finite-row integer. Set A=0100000, B=1111110. Let X and Y be the exact
14-cell, 15-state and 13-cell, 18-state caps in
[caps.json](../../../safe-invariant-multi/caps.json). These cap sets and
the relay identities were already known; the new result below concerns
their mixed, two-domain prefixes.

**Theorem.** For every pair of nonnegative integers m,n, every finite
seed of either form

    A^m B^n Y,        B^m A^n X

enters one of the closed prefix families A^q X or B^q Y by block 209.
Here X or Y means any listed cap state, and every cell beyond the
specified initial word is zero. Both m and n are unbounded. Consequently
e(k)=x1(4k) is constant from block 209 onward, and the masked response
h(t)=(1 XOR c(t))*x1(t) has period dividing four from time 836 onward.
The final response can depend on the seed.

For the large-run entrances used below, the stronger statement holds
for every right continuation, even when it is not finite. The residual
finite trajectories retain the stipulated zero exterior; no arbitrary
input stream is substituted for their true tails.

The proof is a finite reduction with symbolic relay padding, not an
extrapolation of the sampled m,n. Its evidence is
[pumping.json](pumping.json), [entrances.json](entrances.json), and the
independent [verification.json](verification.json).

## 2. Restricted relay commutation

At block boundaries the set A0={x1 OR x2=1} is closed. For a row in A0,
the first-column trace over one block is (e,1,1,0). Thus a constant e=0
gives masked response 01, and a constant e=1 gives masked response 11.
The independent checker verifies this identity on every nine-cell
assignment whose first pair lies in A0. Radius-four locality extends
that check to every exterior.

The known relay identities, independently rechecked including every
choice of right-neighbor bits at the drive's two one phases, are:

| Relay | Incoming masked pattern | Outgoing masked pattern | Terminal trace |
| --- | --- | --- | --- |
| A | 01 | 01 | 0011 |
| B | 11 | 11 | 0011 |

Each relay returns to its initial word after four steps. Suppose a
driven tail y has masked response 01 for all time. Construct the combined
trajectory by adjoining A on the left of that trajectory. Its terminal
cell is exactly c(t), so the trajectory of y continues to satisfy its
original boundary condition. The relay identities satisfy every local
update of the added word. Determinism gives the actual combined orbit.
Repeat this argument to prepend any number r of A relays. At block
boundaries, with E_A denoting prepending A and G four driven updates,

    G^k(E_A^r(y)) = E_A^r(G^k(y))       for every k,r >= 0.

This equality is asserted only for tails with the specified all-time
masked response. The identical proof uses B and response 11. It is not
an unconditional commutation law.

If y reaches A^q X at block K, its A-padded version reaches A^(q+r) X
at the same block K. The B version reaches B^(q+r) Y. The cap closure
test includes all sixteen four-cell exteriors, so the response after
capture is proved for all future time.

## 3. Three causal entrances remove the large parameters

Evolving only a known prefix loses one known cell per time step. No
unknown exterior can affect the surviving prefix. The three base
entrances are:

| Initial known prefix | Blocks | Known cells remaining | Closed cap reached | Masked trace before capture |
| --- | ---: | ---: | --- | --- |
| A^2 B^13 | 22 | 17 | X state 10762 | 01 throughout |
| A B^63 | 108 | 16 | Y state 7511 | saved 108-block trace |
| B A^4 | 4 | 19 | Y state 7037 | 11 throughout |

The checker uses shrinking cell lists and the Rule 30 truth table,
verifies the exact remaining row, and checks that the whole cap fits
inside the known prefix. These are universal-continuation certificates.

Together with Section 2, they imply:

* A^m B^n with m>=2,n>=13 captures in 22 blocks, with constant masked
  response 01 from the start.
* A B^n with n>=63 follows the saved 108-block response and then has
  constant masked response 11.
* B^m A^n with m>=1,n>=4 captures in 4 blocks, with constant masked
  response 11 from the start.

In each statement an arbitrary right continuation is allowed. Padding
in n uses the identical known prefix; padding in m uses the proved
relay identity. Neither requires enumeration of larger parameters.

## 4. Exhaustive finite remainder and exact return description

For A^m B^n Y with n=0..12, and B^m A^n X with n=0..3, fix n and the
initial cap state. Starting at m=1, the saved proof searches for the
first M whose entire pre-capture masked trace equals the left relay's
pattern and whose final cap has that pattern. Every m<M has its own
complete finite trajectory to a closed cap. Section 2 covers every
m>=M with the same base trajectory and symbolic padding. There are 294
such n,cap-state groups and 553 finite trajectories; every group closes.
The largest M is 5 on the A side and 2 on the B side.

The remaining A-side cases m=1,n=13..62 have 900 independently replayed
finite trajectories, one per n and Y state. All capture. The cases m=0
are the already closed B^n Y and A^n X families.

These regions cover every m,n>=0 without overlap gaps. The largest
capture time among the 1,453 finite proof trajectories is 209; the
three universal entrances take at most 108 blocks. Relay padding leaves
capture times unchanged. This proves the theorem in Section 1.

[describe_returns.py](describe_returns.py) implements that exact return
description. It selects a finite proof trajectory or causal entrance
and retains the symbolic padding count. It returns every response
change before capture, the final masked pattern and a closed-prefix
certificate. It does not allocate the potentially enormous initial
row. For example, both exponents can equal 10^12: the A-side entrance
captures in 22 blocks and the B-side entrance in 4. Their descriptions
are saved in [description_examples.json](description_examples.json).
The independently replayed 1,716 validation cases check that the
description agrees with the original finite-row dynamics.

Return does not mean permanent latching at the first change. One proof
case, A B^9 followed by Y state 3965, has 36 changes before entering X
state 4770 at block 209. Its exact initial finite-row integer is
4681631423956387762265986. The last change is at block 208. The return
description preserves all those events; it does not infer permanence
from the first transition.

## 5. Rigid fronts were the wrong return template

Both A and B, viewed as full-line spatially periodic rows, return after
four Rule 30 steps. A direct interface which periodically translates is
a different claim from the capture theorem above.

**Speed lemma (left-permutivity argument).** If two configurations agree
sufficiently far right and their rightmost difference is r, their next
rows have rightmost difference exactly r+1. At r+1 only the left input
differs, and Rule 30 is permutive in that input; all farther cells have
identical neighborhoods. If F^T(x)=shift_d(x), and its right background b
also satisfies F^T(b)=shift_d(b), comparing the rightmost differences
gives r+T=r+d, hence d=T. This excludes all submaximal-speed rigid
interfaces, independent of width. The earlier twenty-four UNSAT SAT
templates are retained as solver verdicts; the analytical argument is
the exclusion certificate.

At the remaining speed d=T, use moving diagonals
d_k(t)=x(L-k+t,t). They satisfy

    d_k(t+1) XOR d_k(t) = d_(k-1)(t) OR d_(k-2)(t).

For a period-T pair (u,v), even parity of u OR v permits precisely two
cyclic integrals, while odd parity permits none. Keep depth modulo seven.
Any finite interface can be enlarged to width divisible by seven without
changing it, so a front would yield a path from the right background's
pair to the left background's pair at depth zero.

The exhaustive reachable sets, independently checked for every edge,
every cyclic integral, and target absence, have these sizes in each
direction:

| Clock T | Reachable states | States admitting an infinite continuation |
| ---: | ---: | ---: |
| 28 | 14 | 7 |
| 56 | 28 | 7 |
| 112 | 112 | 7 |
| 224 | 896 | 7 |

None reaches the other background. These are all-interface-width
exclusions at the four listed clocks; they give no uniform assertion
over other clocks. The successful proof in Sections 1–4 uses finite
capture and conditional relay lifting instead of a rigid front.

The single-relay universal-buffer claim also fails with real finite
tails: seed 126466 begins with A and has opposite head bit at block 4;
seed 8589829183 begins with B and has opposite head bit at block 8.
Both are independently replayed. The theorem requires its exact
two-domain/cap restriction or the specified causal entrance.

## 6. Scope and reproducibility

Run with the repository's Python environment:

    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/original_returns/verify_original.py

The checker independently verifies the cap and relay identities, every
finite proof trajectory, every shrinking-cone entrance, the parameter
coverage, the return descriptions, and the four clock graphs. It rejects
a changed capture row, a missing parameter group, a falsely asserted
lifting base, and a missing graph state. These negative controls protect
the substantive claims rather than merely matching generated metadata.

The unrestricted Aux_0011 obligation remains open: an arbitrary finite
right seed need not have this two-domain form or a certified entrance
prefix. The singleton restriction still needs its exact finite
prehistory and hypothetical future-center compatibility; this theorem
does not replace either condition with a boundary shape. Run-position
two of the Lemma M audit remains an existing result, not a new claim here.
