# Complete inverse reset language and the finite-template obstruction

Status: the reset criterion, one-pass run compression, periodic-template
obstruction, and exact unary defect interface below are proved. General
LIFO compression, fixed-drive unary regularity, and P1 remain unresolved.
This continues `CORRELATED_FRONTIER.md`; it does not replace a physical
queue by a PDA.

## 1. The complete nonlinear reset criterion

Read output bits from high spatial index to low, using the existing maps

    T_0=(0,2,3,3), T_1=(2,0,1,1).

**Theorem.** A word synchronizes all four entering inverse pair states
if and only if it contains a factor

    0 1^(3k+1) 0 b, k>=0, b in {0,1}.                 (R)

This includes the earlier shortest factors 0100 and 0101, but also, for
example, 0111100. Synchronization occurs after the last letter of the
factor, not at its penultimate zero. The intervening one-run can be
arbitrarily long.

Here is a complete induction proof, rather than a bounded word search.
The image of all four states is classified by the six states of the DFA
for having seen (R). State N means no zero has appeared; A means the
suffix after the last zero has a one-run of length 0 modulo 3; B and C
mean lengths 1 and 2 modulo 3; E means the prefix has just ended in
`0 1^(3k+1) 0`, with its last letter still pending; S means reset.

| DFA state | on 0 | on 1 | Possible inverse-state images |
|---|---|---|---|
| N | A | N | {0,1,2,3}, {0,1,2} |
| A | A | B | {0,2,3}, {0,3}, {0,2} |
| B | E | C | {1,2} |
| C | A | A | {0,1} |
| E | S | S | {2,3} |
| S | S | S | singletons |

Every transition in this table follows by applying T_0 or T_1 to the
displayed sets. The empty word has image {0,1,2,3} in N. Thus induction
classifies every word of every length; only S has a singleton image.
The DFA reaches S exactly on seeing (R). This proves both directions.

For Rule 90 the inverse maps are permutations, so no word has a singleton
image. The run-residue reset criterion is a Rule-30-specific fact.

## 2. What one spatial run can actually compress

For an entering pair state s, the emitted predecessor bit after reading
a symbol is the high bit of the updated state. A nonempty zero-run emits
only zeros if s=0 and only ones otherwise. After at least two zeros its
exit state is 0 or 3 respectively. A one-run emits a prefix of the
period-three word indicated here:

| Entering s | Repeated emitted word |
|---|---|
| 0 | 100 |
| 1 | 010 |
| 2 or 3 | 001 |

For s=3 the first transition merges with s=2; the displayed output still
holds from the first letter. On states 0,2,1, T_1 is the three-cycle
0 -> 2 -> 1 -> 0. These facts prove the formulas at every run length.

Consequently an RLE output with m runs has an exact one-pass inverse
description with at most m repeated-word descriptors, finite pair state,
and residues modulo three. The two chosen outer bits and the final
boundary test are still required. Descriptor lengths are exact integers;
no run is clipped and no boundary clock is removed.

This is a compressed *spatial transduction*, not a stack transition over
chronological input. Its period-three outputs need not be RLE-compressed.
The generated descriptors must themselves be transformed at the next
earlier clock. Pushing them above unread source runs has the same storage
problem as pushing individual predecessor bits in the queue construction.

## 3. No fixed finite dictionary of spatial periods closes the frontier

A stronger template repair would store a bounded number of repeated
words from a fixed finite dictionary, plus a bounded number of exception
bits. That repair fails even for successful, physically seeded frontiers.
The statement does not rule out an unbounded stack of runs, nested
grammars, or a dictionary constructed separately for each input.

**Periodic preimage lemma.** Every bi-infinite spatially periodic Rule-30
row with period p has a spatially periodic predecessor of period at most
3p. Compose the inverse maps around one period, obtaining a function M
on four pair states. M has a cycle. Its image has at most three elements
because the first inverse letter already reduces the four-state image.
Choose a cycle of length q<=3 and scan q repetitions of the output period
from a state on that cycle. The exiting pair equals the entering pair,
so the emitted predecessor bits close into a periodic row. Every local
equation holds, including those across the cyclic seam. The predecessor
is shifted by one cell relative to the emitted stream when aligning its
coordinates to the output; that shift must not be discarded in a physical
implementation.

Begin with the uniform one row C_0 and recursively choose periodic
predecessors C_d with F(C_d)=C_(d-1). Then

    F^d(C_d)=1^Z, F^(d+1)(C_d)=0^Z.

Their primitive spatial periods are unbounded. Otherwise only finitely
many periodic rows could occur, including all possible coordinate phases.
If C_i=C_j for i<j, applying F^i gives C_0=C_(j-i), and hence
F^(j-i)(C_0)=C_0. This is impossible because every positive iterate of
C_0 is the zero row. Thus all C_d are distinct. This is an unbounded
proof; the finite example chain in the receipt is only a regression test.

To see why primitive period P defeats a bounded finite dictionary whose
words have lengths at most B<P, suppose a segment of C_d of length at
least P+b is b-periodic, with b<=B. Comparing positions separated by b
across one complete P-period forces the whole periodic row to be
b-periodic. Its primitive period would then divide b, a contradiction.
Every such dictionary piece therefore has length less than P+B. A bound
on the number of pieces and exception bits bounds the total representable
length. Arbitrarily long repetitions of C_d violate that bound.

These witnesses also occur in the exact one-bit queue recognizer with
finite physical seeds. Fix C_d of primitive period P and an arbitrarily
large terminal time N>=d+1. Set the initial right cells 1,...,N+1 equal
to C_d at those coordinates, with zero exterior. Supply at every clock
0,...,N-1 the actual cell-zero bit of F^t(C_d). Radius-one causality
then identifies the finite driven history with this periodic history
throughout the observation cone. The requested first bit at time N is
zero. Its unique accepting backward branch ends in precisely the stated
finite seed block of length N+1, containing arbitrarily many copies of
the primitive word. Its drive becomes constant zero after d+1 clocks.
The seed is finite, and the boundary word and seed are fixed together;
there is no independently resampled tail or seam phase.

The witness varies its seed and drive prefix with d and N. It establishes
a *global representation* obstruction, not failure of regularity on any
one fixed periodic drive and fixed finite seed. Rule 90 also has periodic
preimages and the same distinct-ancestor argument; that generic part is
explicitly not a nonlinear response theorem. Only sections 1 and 2 use
Rule 30's run/reset structure.

## 4. An exact unary period-defect interface for the weaker route

Fix a finite physical seed y, nonempty period word w of length p, a
zero-boundary phase r, and an integer q>=1. The exact defect language is

    D_(w,y,r,q)={a^k: x_1^y(pk+r) != x_1^y(p(k+q)+r)}.

Its queue recognizer can start with a *fixed-width correlated block*,
rather than independent queries at two clocks. Let M=pq+1. For every
block z of cells 1,...,M, evolve it for pq updates under boundary
`w[r:] w[:r]`, repeated q times, and retain z precisely when its initial
first bit differs from its final first bit. Higher cells cannot affect
that final observation. This finite set of initial queue alternatives
depends only on w,r,q, never on k or a newly chosen tail.

At input start, pull these blocks back through the r boundary letters
`reverse(w[:r])`. On each unary a, perform p more backward steps with
`reverse(w)`. At EOF test the whole remaining block against the actual
seed y, padded with physical zeros above its support. The boundary clocks
processed are exactly the reverse of `w^k w[:r]`. The terminal block
has length M+pk+r and is exactly the initial causal cone for both samples.
The correlated-frontier induction proves exact acceptance; determinism
from the terminal seed also proves unambiguity, including the initial
choice of z. A fixed seed can be checked by finite control: compare its
finitely many stored bits in high-to-low order after the leading zeros,
allowing the case where the cone omits higher seed bits.

The full masked response is eventually periodic if and only if there is
one q>=1 for which D_(w,y,r,q) is finite for every zero-boundary phase r.
If these languages are finite, take a threshold beyond all their lengths
and obtain period pq. Conversely replace an eventual masked period by a
common multiple with p and write it pq. Boundary-one phases are identically
masked zero. This formulation preserves both sample clocks and the seed;
it asks for eventual absence of period defects, not extinction of ones.

For Rule 90, w=0111, y=0, r=0, every q has infinitely many defects:
use k=2^m-q with 2^(m-1)>q in the supplied log-parity formula. The
logarithms of k and k+q have opposite parities for arbitrarily large m.
Thus the queue recognizer again supplies no finiteness theorem.

The template witnesses in section 3 have terminal observation zero after
their transient. Their harmless spatial complexity does not refute a
compression restricted to live period-defect obligations. This is why
the fixed-drive defect interface remains a distinct open route.

## 5. Same-orbit defect transport has a nonlinear blocking gate

Fix the *same* seed and periodic drive and compare its rows at times
t and t+pq. Set u_j=x_j(t), d_j=x_j(t) XOR x_j(t+pq). Both samples
receive the same boundary letter at their next update, so d_0=0. Boolean
expansion gives the exact equation

    d'_j = d_(j-1) XOR ((1 XOR u_(j+1))*d_j)
           XOR ((1 XOR u_j)*d_(j+1)) XOR (d_j*d_(j+1)).       (D)

Indeed OR(c,r)=c XOR r XOR cr; substitute c+d_j and r+d_(j+1)
and cancel the original OR. No independent source or background is
introduced: every u and d belongs to the two stated actual rows.

If the first differing right cell is J>=2, its earliest possible next
position is J-1, and

    d'_(J-1)=1 XOR u_(J-1).

Thus the front moves left exactly when the common preceding physical
cell is zero. A common one blocks that step. It need not annihilate the
front or force permanent retreat. If the rows are equal there is no
front. For Rule 90 the corresponding law is simply
`d'_j=d_(j-1) XOR d_(j+1)`, so its first front always moves left.
This is a concrete nonlinear gate missing from the affine control.

With G the exact p-update map for w, response periodicity asks for some
q for which the particular pair `(y,G^q(y))`, evolved under the same
phased drive, has eventually zero *masked first-cell difference*.
The comparison row G^q(y) is the actual physical row after pq updates;
it is not a freely chosen second seed. Proving this for arbitrary pairs
would assert the known-false seed-forgetting theorem at drive 0011.
Zero-boundary phase samples of this one pair give exactly section 4's
defect languages. This formulation retains the original finite seed,
every intermediate update, and the relative clock pq.

The remaining load-bearing question is to control obstructing crossings
in (D) for these same-orbit pairs, for some q depending on w,y. No rank,
finite number of crossings, or regular event language is proved here.
Spatial synchronization and one blocked front step do not imply that
termination. The supplied bridge has not been applied. P1 remains
unresolved.

Verification: run `check_run_reset_compression.py` in this directory with
`uv run --offline --no-project python`. Its durable JSON receipt checks
the full reachable product of the reset DFA and inverse image automaton,
run emissions, cyclic seams and physically truncated periodic ancestors,
exact unary defect cones, and paired defect transport against independent
forward truth tables.
The unbounded claims rely on the proofs above, not the test cutoffs.
