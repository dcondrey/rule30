# Correlated spatial frontiers eliminate time alternation, using a queue

Status: exact recognition with one spatial queue proved below. Ordinary
pushdown recognition, fixed-drive unary regularity, and P1 remain open.
This is a storage repair for the simultaneous obligations in
`EXACT_CFL_TRANSFER.md`, not a context-freeness theorem.

## Four complete predecessors, rather than independent cell guesses

Suppose a block of L output cells is specified as z_1,...,z_L, with
L>=1. Its predecessor cone is x_0,...,x_(L+1). For Rule 30,

    x_(j-1) = z_j XOR (x_j OR x_(j+1)), j=L,...,1.       (C)

Choose the outer pair (x_L,x_(L+1)) in {0,1}^2. Equation (C)
determines all remaining cells, in descending spatial order. Thus every
specified output block has exactly four complete predecessor blocks:
they have distinct outer pairs, satisfy every local equation, and exhaust
all solutions. If x_0 is an imposed boundary bit, retain precisely the
candidates with that bit. There can be between zero and four survivors.
There is no independently guessed value for an overlapping physical cell.

This is the existing left-permutative inverse scanned across one entire
obligation block. The new interface carries that block between clocks,
rather than revisiting its cells in different alternating branches.

## A nonlinear adjacent-zero compression

For z_1=...=z_L=0, the four predecessors, in order x_0,...,x_(L+1), are

    0^(L+2), 1^L 01, 1^(L+1)0, 1^(L+2).                (Z)

Proof for all L>=1. If x_0=0, its zero-output equation forces x_1=x_2=0;
successive equations force the whole block zero. Otherwise, if the first
zero is at index q with 1<=q<=L-1, the equation at q+1 forces x_(q+1)=0,
while the equation at q requires x_(q+1)=1, a contradiction. Therefore
x_0,...,x_(L-1) are all one, and the last equation requires
x_L OR x_(L+1)=1. Its three choices give the other words. Direct
substitution covers L=1 as well.

Consequently a simultaneous interval of zero obligations can be replaced
by four correlated whole-block alternatives. At the physical boundary,
boundary zero keeps only the all-zero candidate; boundary one keeps the
other three. This recovers the existing long-zero valuation condition
without relaxing the adjacent OR-zero obligations.

The nonlinear distinction survives an explicit control: for Rule 90,
zero outputs impose x_(j-1)=x_(j+1), so the four predecessors are the
four length-(L+2) prefixes of period-two words. For L=2 they are
0000,0101,1010,1111; Rule 30 gives 0000,1101,1110,1111.
The four-candidate count itself is shared by both rules.

## An exact nonalternating queue recognizer

Read the chronological drive word in reverse. Initially the queue contains
the single desired output bit, normally one. Maintain one complete
candidate block, stored from high spatial index to low. If its length
is L, it describes cells 1,...,L at the current backward clock.

For the next reversed drive letter d, nondeterministically choose the
outer predecessor pair (x_L,x_(L+1)). Enqueue x_(L+1), then x_L behind
an end marker placed after the old block. Dequeue the old bits in order
z_L,...,z_1 and use (C), storing the current predecessor pair in finite
control. Enqueue each newly computed x_(j-1) for j>=2. At j=1, verify
x_0=d and discard it. Remove the old-block marker. The queue now contains
x_(L+1),...,x_1, a block of length L+1, at the preceding clock.

At EOF accept exactly when every queued bit is zero. For a fixed finite
seed y, replace this terminal test by equality to its lowest L bits;
bits of y above this cone cannot affect the requested observation.
The zero-seed case needs no unbounded seed data in finite control.

Correctness is an induction on backward steps. Every chosen new block
maps to the entire old block under the actual boundary at that clock.
Conversely the actual predecessor block occurs among the four choices.
After n letters, the terminal block consists of the initial cells
1,...,n+1. Fixing those cells to zero forces, by forward determinism,
the actual observation after exactly n updates. Higher initial cells
lie outside its radius-one cone. Thus a successful branch is neither
a relaxed independent-tail assignment nor a second physical history:
all overlapping cells and every boundary letter have the same clock.
The recognizer accepts precisely the reversal of K_30.

Moreover it is unambiguous: fixing the terminal initial block and the
drive fixes every successive shrinking forward block, hence every outer
pair chosen by an accepting backward branch. There is at most one
accepting computation. More generally, different intermediate candidate
blocks have disjoint predecessor sets, because each predecessor has a
unique forward block under the fixed boundary. This does not bound the
number of rejecting branches.

This is one queue plus two predecessor bits and finite control. During
the last pass at most 2n+3 bit tokens coexist, so storage is linear in
input length. It uses O((n+1)^2) queue operations per computation branch.
The end marker prevents newly enqueued bits from being mistaken for old
ones. No second queue, input rereading, or alternating obligations are
needed. These bounds concern individual branches, not enumeration of all
branches or a deterministic polynomial-time algorithm.

## Why this has not proved the recognition hypothesis

A FIFO queue is not a pushdown stack. It allows unread old bits to be
processed before newly produced bits. On a stack, pushing a computed
predecessor bit hides the remaining output bits. The construction gives
no operation that moves the new bit below those unread bits.

Likewise (Z) cannot be iterated just by retaining a zero-run flag: its
three nonzero candidates contain long one blocks. Their next pullbacks
use the inverse T_1 cycle and can create period-three spatial patterns;
arbitrary output patterns still require the whole correlated block.
The existing spatial reset lemma does not bound this block length or
prove eventual stabilization of its effect at a fixed seed.

Rule 90 has the identical unambiguous queue construction, using
x_(j-1)=z_j XOR x_(j+1). Its global observable language is already
non-context-free, and its fixed-drive 0111 unary control is nonregular.
Therefore the queue recognition and linear storage bounds cannot be
used as a CFL or unary-regularity closure theorem. Only (Z) identifies
a nonlinear compression unavailable to that control.

The next load-bearing question is whether the correlated blocks on a
fixed periodic drive can be represented with LIFO-compatible storage,
or whether their terminal-seed test is eventually periodic without that
global representation. For the weaker route the exact target remains,
for every finite y, drive w, and zero-boundary phase r,

    {a^k : x_1^y(k*|w|+r)=1} is regular.

The queue terminal test retains y and every earlier drive bit, so it
provides a faithful interface for that question. No proof of its unary
regularity, of K_30 context-freeness or non-context-freeness, or of P1 is
asserted. In particular the supplied bridge must not yet be applied.

The next [run/reset audit](RUN_RESET_COMPRESSION.md) proves the complete
reset-word criterion and exact one-pass run compression, while refuting
only a bounded-piece, fixed-finite-template repair. It retains successful
finite-seed branches and does not rule out arbitrary stack compression.
Its weaker fixed-drive route recognizes exact same-orbit period defects
with one queue and supplies the nonlinear front gate; eventual defect
termination is still the missing theorem.

Verification: `check_correlated_frontier.py` compares every predecessor
block through length eight against independent local truth tables;
checks (Z) through length ten and the Rule-90 contrast; and compares the
complete terminal-seed sets for both rules, both observations, and every
drive word through length seven against exact forward evolution. These
are regression checks. The unbounded assertions above follow from (C),
the zero-block argument, and the clock-preserving induction.
