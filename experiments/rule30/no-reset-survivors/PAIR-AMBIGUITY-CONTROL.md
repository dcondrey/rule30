# Multiple recurrent-reset preimages of a nonperiodic reset-free tail

Date: 2026-09-27. Written all-length counterconstruction with finite local
verification. No invariant law with a nonzero reverse-entropy gradient is
constructed.

The retained [inverse-ambiguity report](../../../docs/rule30/RESULTS-r1/RESULTS-r1-inverse-ambiguity.md)
already supplies nonperiodic ambiguous targets and a binary return language.
Its Cantor branches contain recurrent 010 whenever the control word has
infinitely many zeros: each zero toggles the block phase, so both input
branches have infinitely many 010 blocks. The construction below is an
alternative explicit local control, not a new ambiguity theorem. Its
eight-cycle separately refutes invariance of the eventual-avoidance event.

## 1. The attempted bridge and its exact gap

For Rule 30,

\[
 (Fx)_i=x_{i-1}\oplus(x_i\lor x_{i+1}),
\]

the inverse pair maps \(T_y(b,c)=(y\oplus(b\lor c),b)\) synchronize on the
output words \(0010\) and \(1010\). Thus infinitely many occurrences of \(010\)
to the right give arbitrarily distant inverse resets, regardless of the
preceding bit.

Let \(E\) be the event that the right tail has only finitely many \(010\)'s.
A classification of rows whose every forward iterate lies in \(E\) would
not classify \(E\) under an invariant probability law: **\(E\) is not
\(F\)-invariant.** Writing full spatially periodic rows by their four-bit
words gives this exact temporal eight-cycle:

\[
 1110\longmapsto1000\longmapsto1101\longmapsto0001
 \longmapsto1011\longmapsto0010\longmapsto0111
 \longmapsto0100\longmapsto1110.
 \tag{1}
\]

Membership in \(E\) alternates true and false. The uniform law on these
eight rows is \(F\)-invariant and has \(\mu(E)=1/2\), while \(F\) exchanges
the two events on this orbit. Consequently an invariant measure cannot
simply be decomposed into its restrictions to \(E\) and \(E^c\) as
invariant components. This control has zero reverse conditional entropy:
the strict right tail determines the entire spatially periodic row.
It is an event-invariance counterexample, not an entropy counterexample.

One possible repair would assert that a reset-free output tail has at most
one recurrent-reset preimage, apart from periodic exceptional backgrounds.
The all-length construction below refutes this repair even for nonperiodic
output tails.

## 2. Exact pair-preimage return words

At spatial index \(i\), use the state
\(((x_i,x_{i+1}),(x'_i,x'_{i+1}))\), encoding each pair by \(2a+b\).
A transition appends the next bit on both tracks and requires equal Rule 30
outputs at the middle coordinate \(i+1\).

There are two return loops at the pair state \((00,11)\):

| Loop | First input word | Second input word | Common output word |
|---|---|---|---|
| \(Z\) | \(0\) | \(1\) | \(0\) |
| \(B\) | \(0000101\) | \(1101000\) | \(0011011\) |

In this table, input words start at \(i\), while output words start at
\(i+1\). Equivalently the displayed output is for the characteristic map
\((Gx)_i=(Fx)_{i+1}\). This single spatial shift has no effect on
right-tail recurrence or eventual spatial periodicity.

The full pair-state path for \(B\), in the numeric encoding, is

\[
 (0,3)\to(0,2)\to(0,1)\to(1,2)\to
 (2,0)\to(1,0)\to(2,1)\to(0,3).
 \tag{2}
\]

The first-input triples, second-input triples, and common middle outputs
along (2) are respectively

| First triple | Second triple | Output |
|---|---|---|
| \(000\) | \(110\) | \(0\) |
| \(000\) | \(101\) | \(0\) |
| \(001\) | \(010\) | \(1\) |
| \(010\) | \(100\) | \(1\) |
| \(101\) | \(000\) | \(0\) |
| \(010\) | \(001\) | \(1\) |
| \(100\) | \(011\) | \(1\) |

The loop \(Z\) uses \(000\) and \(111\), both with output zero.
Every loop ends at its initial pair state. Hence **every bi-infinite
concatenation of \(Z\) and \(B\)** supplies two full rows with the same
Rule 30 image. This is a finite local proof for arbitrary concatenations,
not an extrapolation from a finite prefix.

Every pair state in these loops is off the diagonal. In fact the common
output contains **no inverse-synchronizing word whatsoever**: such a word
would send both input pair states at its right endpoint to the same pair
at its left endpoint, contradicting the off-diagonal path. In particular,
an occurrence of \(010\), preceded by its actual bit, would give one of
the synchronizing words \(0010\) or \(1010\). Thus “reset-free” here is
valid for every inverse synchronizer, not only the two named examples.

## 3. Nonperiodic common images with two recurrent-reset inputs

**Counterconstruction.** There exist full rows \(x,x'\) such that:

1. \(Fx=Fx'\);
2. each input contains infinitely many \(010\)'s to the right;
3. the common output has no inverse-synchronizing word, and no \(010\)
   anywhere;
4. the common output is not eventually spatially periodic to the right.

For a concrete construction, repeat \(B\) indefinitely to the left and use

\[
 ZB\, Z^2B\, Z^3B\, Z^4B\cdots
 \tag{3}
\]

to the right. The common displayed output there is

\[
 0^{\,1}0011011\,
 0^{\,2}0011011\,
 0^{\,3}0011011\cdots .
 \tag{4}
\]

Every one-run in this output has length two. Thus it contains no \(010\),
including at block seams. Its zero runs have unbounded lengths while ones
occur arbitrarily far right. An eventually periodic binary sequence with
arbitrarily late ones has bounded zero-run length, so (4) is not eventually
periodic.

Every \(B\) block contributes an internal \(010\) to each input:
positions \(3,4,5\) in \(0000101\), and positions \(2,3,4\) in \(1101000\),
using zero-based positions. Therefore both input tails have recurrent
\(010\). The return-state identity proves equality of their entire images.
\(\square\)

The construction proves more than the elementary periodic collision
between two period-three preimages of the constant-one output. Nonperiodic
common outputs and recurrent resets on both input tracks persist under
arbitrary return-loop compositions.

## 4. Consequence and remaining invariant-measure question

This refutes a unique-recurrent-reset-predecessor repair of the proposed
entropy argument. It does **not** construct an \(F\)-invariant probability
law with a nonzero reverse-entropy gradient. The two rows and their common
image need not receive positive probability under a common invariant law.

An invariant-law argument must still explain why ambiguous fibers do or
do not carry invariant mass; a finite classification of tails avoiding
\(010\) for every forward time does not settle that issue. Neither
ordinary P1 nor P2 follows from the counterconstruction.

## 5. Verification

The checker uses the numbered Rule 30 table, independently verifies every
edge of both return loops, checks all four ordered two-loop seams, and
checks the event changes in (1). The unbounded concatenation and
nonperiodicity claims have the written proof above.

    uv run --no-project python experiments/rule30/no-reset-survivors/verify_pair_ambiguity.py

## 6. Opposite alternating two-update histories retain a free block language

Date: 2026-09-27. Written all-spatial-length counterconstruction, verified
by finite local gates. This amendment retains **two prescribed past
updates**, with opposite alternating center phases. Its rows are infinite
right tails; finite singleton ancestry is not asserted.

### 6.1 Claim card and distinction from retained controls

**Exact question.** Do the two right-half images under boundary histories
`01` and `10` intersect only in eventually spatially periodic tails?
The answer is no: their intersection contains an explicitly coded copy
of all infinite binary words, with a positive lower bound on prefix growth.

**Retained information.** Both inverse time layers, both wall bits, the
common present tail, every spatial seam and the initial boundary are
retained. The number of spatial blocks is arbitrary; the time depth is
exactly two.

**Closest results.** Sections 2–3 give one-step common-image loops. The
[Cantor return report](../../../docs/rule30/RESULTS-r1/RESULTS-r1-cantor-return-gap.md)
retains different fixed-drive inverse branches and their return failures.
The [sofic inverse-cover operator](../r1-zero-set-attack/construction/SOFIC-RETURN-COVER.md)
requires repeated covers under one fixed drive with both neighbor
observations. It does not compute the intersection of the two opposite
wall histories used here. This is an extension of the ambiguity control,
not a new general ambiguity theorem.

**Decisive test and stopping condition.** The depth-two paired inverse
graph has 256 states. A reachable component with two distinguishable
return words gives an exact all-length counterexample to the proposed
periodic-background reduction. That outcome requires no larger depth or
spatial census. Positive controls check every local gate and seam;
negative controls change the wall history and reflect the gate orientation.

### 6.2 Explicit common-image family

For an infinite right row \(r=(r_1,r_2,\ldots)\), define

\[
 (H_a r)_1=a\oplus(r_1\lor r_2),\qquad
 (H_a r)_j=r_{j-1}\oplus(r_j\lor r_{j+1})\quad(j\ge2).
 \tag{5}
\]

Set \(U=0110110\), \(V=1110110011\). For every infinite word

\[
 w\in\{U,V\}^{\mathbb N},\qquad y=0w,
 \tag{6}
\]

there are two past histories \(A^{(-2)},A^{(-1)}\) and
\(B^{(-2)},B^{(-1)}\) satisfying

\[
 H_0A^{(-2)}=A^{(-1)},\qquad H_1A^{(-1)}=y,
 \qquad
 H_1B^{(-2)}=B^{(-1)},\qquad H_0B^{(-1)}=y.
 \tag{7}
\]

Thus \(y\in H_1H_0(\{0,1\}^{\mathbb N})\cap
H_0H_1(\{0,1\}^{\mathbb N})\). Assigning present center phases zero
and one respectively makes the past center histories alternating on
both tracks, including the transition to the present phase.

The past rows in (7) are obtained by substituting each letter of the same
word \(w\) using this table and adding the indicated one-bit prefix:

| Past row | Prefix | Substitute for \(U\) | Substitute for \(V\) |
|---|---|---|---|
| \(A^{(-1)}\) | `1` | `0100011` | `0010100001` |
| \(A^{(-2)}\) | `1` | `1000001` | `1010111101` |
| \(B^{(-1)}\) | `0` | `0010100` | `0100011010` |
| \(B^{(-2)}\) | `1` | `1010111` | `1000001011` |

The current row \(y\) has no `010`, including at the prefix and every
block seam. Each immediate-predecessor block in both tracks contains
`010`. Consequently both immediate predecessors have arbitrarily distant
inverse resets, for every infinite choice of \(w\).

### 6.3 Finite local proof for every infinite concatenation

At a spatial cut \(j\), a depth-two state for one track stores

\[
 (a_1,b_1,a_2,b_2)
 =(x_j(-1),x_{j+1}(-1),x_j(-2),x_{j+1}(-2)).
\]

Encode it as \(s=a_1+2b_1+4a_2+8b_2\), and encode the two tracks as
\(q=s_A+16s_B\). If the next current output bit is \(z\), a state on the
right determines the state on the left by

\[
 a'_1=z\oplus(a_1\lor b_1),\quad b'_1=a_1,\qquad
 a'_2=a_1\oplus(a_2\lor b_2),\quad b'_2=a_2.
 \tag{8}
\]

In particular, the second layer uses the *same right state's* \(a_1\);
it does not reuse the current output bit \(z\).

Reverse the edges of (8) to read the output from left to right. There is
a boundary edge and two closed paths:

| Output | Successive paired states |
|---|---|
| prefix `0` | `203,205` |
| \(U\) | `205,70,161,80,160,210,203,205` |
| \(V\) | `205,100,26,5,10,45,188,92,164,218,205` |

At boundary state 203, the track-A pairs are \((1,1),(0,1)\), and
the track-B pairs are \((0,0),(1,1)\). Their first coordinates are
exactly the boundary values at times \(-1,-2\): \((1,0)\) for A and
\((0,1)\) for B. At the common return state 205, the pairs are
\((1,0),(1,1)\) for A and \((0,0),(1,1)\) for B.

Each row of the preceding table satisfies (8). Equivalently, at each edge
the overlapping predecessor coordinates agree, and the numbered Rule 30
table sends each predecessor triple to the specified next-time cell.
There are 18 edges and four such gates per edge, for 72 comparisons.
Reading \(a_1,a_2\) from the successive right states gives precisely
the substitution table in section 6.2.

Both paths end in the state in which they began, so all four ordered
block seams satisfy the same local equations. The prefix starts with the
required walls and ends at that state. Arbitrary infinite concatenation
therefore supplies actual infinite rows satisfying every gate at every
spatial position in both time layers. This proves (7); there is no
independent choice of a right exterior or passage from a finite-prefix
solution to an unproved infinite trace. \(\square\)

For reproducibility, exhaustive construction of the fixed 256-state graph
has 16 boundary states, 160 reachable states and one cyclic strongly
connected component with 50 states and 88 internal edges. The explicit
paths above are a sufficient certificate independently of those counts.

### 6.4 Prefix growth, future completion and the temporal obstruction

The words \(U,V\) start with different bits, so they form a prefix code.
Different sequences of \(m\) block choices differ within their encoded
prefixes, whose lengths are at most \(10m\). Extending each choice by
\(U^\infty\) proves that the family (6) has at least \(2^m\) distinct
prefixes of length \(10m+1\), for every \(m\ge1\). Its prefix growth is
therefore at least \(1/10\) bit per cell asymptotically. The coding is
injective on all infinite binary words, so its image is uncountable;
only countably many binary tails are eventually periodic. In particular
the common image contains non-eventually-periodic tails.

**Full future periodic-center completion.** Each of the two histories
extends uniquely to a full Rule 30 diagram for every integer time
\(t\ge-2\), with opposite alternating centers. Prescribe
\(x_0(t)=b\oplus(t\bmod2)\), where \(b=0\) for A and \(b=1\) for B,
and continue the right half forward from time zero using these boundary
bits. The two past updates already agree with this drive by (7).
Inductively define the negative columns, for every \(t\ge-2\), by

\[
 x_{j-1}(t)=x_j(t+1)\oplus\bigl(x_j(t)\lor x_{j+1}(t)\bigr),
 \qquad j=0,-1,-2,\ldots .
 \tag{9}
\]

At each spatial induction step the columns on the right are defined for
all the required future times. Equation (9) both supplies the unique
new column and verifies the Rule 30 equation at its right neighbor.
Hence it constructs the entire diagram, rather than only compatible
finite cones. This is the retained left-completion mechanism applied to
the two explicit histories.

For any fixed \(w\), the fair mixture of the two completed present rows
has \(H(X_0\mid X_{>0})=1\): the strict right tail is the same in both,
and their center bits differ. This two-atom law is **not invariant**.
Its first right bit is always zero, while after one step that bit is
\(b\oplus y_2\), which is fair under the two choices of \(b\). Thus even
the whole future alternating center, together with two past updates,
does not determine the phase from the present strict right tail without
an invariant-law hypothesis.

This refutes the depth-two proposal that opposite alternating wall
histories force common tails onto eventually periodic backgrounds. It
does not establish overlap at every backward depth, invariance of a
phase-conditioned measure, or recurrence of the constructed histories.
Indeed, both displayed depth-two predecessor rows begin with `1`, whereas
the common family (6) begins with `0`; these particular inverse branches
do not return to that family. A different proper subset or a later return
is not excluded. No conclusion about the singleton center's P1 or P2
follows from this finite-time construction.

### 6.5 Independent checks and negative controls

The checker verifies all 512 inverse-graph edges against the numbered
Rule 30 table, giving 2,048 gate comparisons. It separately verifies the
72 certificate gates and replays all 16 four-block concatenations with
an additional right guard, giving 2,240 forward cell comparisons, including
64 initial boundary cells. Every
one of the 64 wall-perturbed transitions fails at its first output cell.
Reflecting the forward gate rejects 63 of the 64 transitions; the one
remaining coincidence is not treated as evidence for the wrong
orientation. Reversing each complete return path also fails. Output
reset avoidance and immediate-predecessor reset occurrence are checked
at all block and prefix seams.

    uv run --no-project python experiments/rule30/no-reset-survivors/verify_phase_history.py

The written all-length proof and these finite controls are recorded in
`phase_history_verification.json`. They establish precisely two past
updates on infinite right tails, not finite-origin realization or an
invariant-law counterexample.
