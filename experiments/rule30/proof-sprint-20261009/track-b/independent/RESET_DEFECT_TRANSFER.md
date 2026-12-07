# Reset-to-defect transfer and source-consumption obstruction

The actual all-period singleton P1 theorem remains open. This branch
proves the precise inverse cut supplied by a reset and an all-time
restriction on its defect corridors. A complete same-orbit quiet episode
refutes consuming a finite initial defect source when such a cut occurs.
A second witness retains the joint singleton origin. Neither witness
refutes the requested theorem or the sufficient driven target.

Baseline: `main`, HEAD `d145837f9f1a0e5b0c1f0eef27716913f1bc0de9`
when this branch began. Existing modified and untracked sources were
preserved. No shared-atlas or track-A files are changed.

## Imported premises and exact target

Import (D), the finite-origin inverse maps, and the corrected receipt
from [RUN_RESET_COMPRESSION.md](RUN_RESET_COMPRESSION.md), sections 1,
2, 4, 5, and [CHRONOLOGICAL_DECODER.md](../CHRONOLOGICAL_DECODER.md),
sections 1, 3. The complete reset word is

    0 1^(3k+1) 0 b, k>=0, b in {0,1},

read from high spatial index to low. It synchronizes all four entering
inverse pair states only after reading `b`. State `s=2*x_j+x_(j+1)`
updates through `T_0=(0,2,3,3)`, `T_1=(2,0,1,1)`; the high bit of the
updated state emits predecessor cell `j-1`. At output cell 1 this emits
the imposed predecessor boundary, not a freely updated cell 0.

The prior 12-state/24-transition reset-product check, 75,048 defect-seed
checks, 2,074 physical-ancestry checks, and transport controls are imported
from [run_reset_compression_checks.json](run_reset_compression_checks.json).
They are not rerun. The new checker verifies the imported forward/inverse
source hashes before using their implementations. The unbounded
primitive-period witnesses obstruct bounded-piece storage over a fixed
finite template dictionary, with no stronger language-theory conclusion.

The unchanged sufficient target is: for every periodic word `w` and
finite seed `y`, there exist one fixed `q>=1` and `K>=0` such that every
zero phase `r` has

    B_(w,r)(G_w^k(y)) XOR B_(w,r)(G_w^(k+q)(y)) = 0
    for all k>=K.

It is the existing visible-periodicity target in defect coordinates,
stronger than P1, not a new reduction. Both clocks, the actual seed, and
every phase remain fixed. No all-seed forgetting or fixed choice of `q`
is inferred.

## 1. Precisely what the inverse reset cuts

**Inverse-cut lemma.** Take two actual finite parent rows and their
outputs under the same boundary update. Suppose the outputs agree on
cells `L,...,H`, and the common word read `H,...,L` contains a reset
ending at output cell `e`. Irrespective of the entering parent pairs at
`H,H+1`, the parent pairs at `e-1,e` coincide. All subsequently emitted
parent defects down to cell `L-1` vanish.

Proof: the reset makes the two entering pair states equal after its
last letter. Equal common letters thereafter preserve equality under
the imported deterministic maps. The paired emissions before that
last letter need not be equal. This is a transfer within the actual
two-clock history, because the entering states are those of its two
physical parents. It eliminates high-index entering-state dependence
of these particular lower predecessor bits. It does not eliminate the
earlier emitted defect block, any higher parent defects, or subsequent
forward dependence on those cells.

For a forward interval, a return can be restored by a surviving defect
outside an equal prefix reaching inward, or by a surviving difference
that was temporarily hidden by a common-one gate or cancellation.
At a quiet first cell, (D) says that a return at the next update needs
a defect at cell 2 and a common zero at cell 1. This is only the imported
gate, not an all-time restriction on its repeated use.

## 2. An all-time reset-free corridor restriction

Write `S_n={j>=1: u_n(j) != v_n(j)}` for two unequal finite rows
under a common boundary sequence. The sequence may be periodic, and
the rows may be the specified same-orbit pair; neither qualification
is needed for this lemma.

**Escaping-corridor lemma.** Every `j in S_n` has the canonical successor

    H_n(j)=min(S_(n+1) intersect {j+1,j+2,...}).

The successor exists. The common output word from `H_n(j)-1` down to
`j+1` contains no reset. Iteration therefore gives an infinite chain
`j_(n+1)=H_n(j_n)>j_n` of such reset-free corridors, anchored at the
original defect. Also

    max S_(n+1) = max S_n + 1.

Proof: if there were no output difference at or above `j+1`, scanning
from the physical zero tail would give equal parent pairs at `j,j+1`,
contrary to `j in S_n`. Choose the nearest differing output above `j`.
All intervening output letters agree. A reset in that common span would
give equal parent pairs at `j,j+1` by the inverse-cut lemma, the same
contradiction. For the maximum, apply imported (D) at `R+1`, where
`R=max S_n`. Its only nonzero term is `d_R`; every cell above `R+1`
has zero defect. This is an interior application since `R+1>=2`.
Induction proves the unbounded chain statement.

These certificate edges need not be nearest-neighbor causal edges.
Chains can merge, and they need not include later first-cell returns.
Thus this is a restriction on actual paired histories, not a descending
rank or a closing mechanism. In particular, it establishes why a reset
cannot be interpreted as loss of the whole finite defect source: a
rightmost defect survives forever. A recurrence argument must handle
return branches as well as these escaping certificates.

The carrier and maximum statements also hold for Rule 90. Its inverse
maps are permutations and have no reset, so the reset-free qualification
is vacuous there. No P1 conclusion is drawn from these shared facts.

## 3. A complete quiet episode reuses a single initial source

There is a finite-history source certificate, without referring to the
future number of returns. Give each nonzero initial defect its own cell
label. At a nonzero next defect, retain the labels of all input defects
in nonzero Boolean contributions to (D); for its product contribution,
retain labels of both factors. At least one contribution is nonzero.
Let `A_n` be the union of labels over the current nonzero defect cells.
Then `A_(n+1)` is a subset of `A_n`: a disappeared label cannot be
created without an input defect carrying it. This proves a global
source-set restriction, accounting for cancellations by retaining only
actual nonzero output cells. These are ancestry certificates, not claims
of counterfactual essential dependence.

The candidate episode rank `R_n=|A_n|` is defined from the current finite
history. Its monotonicity is genuine, but strict decrease at a
reset-containing return episode is false, as follows.

Consider the exact zero-seed driven orbit with `w=001`, `p=3`, `q=1`.
Its compared rows initially are `(0,G_w(0))=(0,1)`. The only initial
physical defect is cell 1. At clocks `(21,24)` the two rows are

    u=385444, v=3392196.

Their cells 4 through 1 read the common reset `0100`. The actual inverse
entering states and subsequent paired states are

    (3,0) -> (3,0) -> (1,2) -> (2,3) -> (3,3).

The emitted predecessor defect block is `1100`, in cells 3,2,1,0.
The last two predecessor emissions agree, including the boundary.
The first two disagree. The physical predecessors are `208669` and
`1465987`, at clocks `(20,23)`.

The masked defect is one at clock 19, zero throughout clocks 20 through
33, and one again at clock 34 (paired with clock 37). Thus the reset
lies inside a complete quiet-return episode. Both clocks and seed are
preserved; the period word is not an output-row word.

Here `A_n={1}` at every clock: the source-set inclusion prohibits other
labels, and the escaping rightmost defect prohibits the empty set.
Thus `R_20=R_21=R_34=1`. The observable source count instead goes from
zero in the quiet interval to one on return. This disproves strict
descent of the source-count rank and the proposed stronger claim that
a common inverse reset during a complete quiet episode removes an
initial source from all subsequent observable returns. Quiet intervals,
gates, regeneration, and cancellations do not allow a fresh independent
seed to be introduced; they also do not force consumption of that root.

This is a finite refutation for `q=1`, not a refutation of choosing a
different fixed `q` for the whole tail. No infinite-return assertion
for this example is needed or made.

## 4. Joint singleton origin does not repair the local implication

In the full actual orbit `F^t(delta_0)`, compare clocks `t` and `t+125`.
At `(22,147)` both right prefixes read the common reset `0101` in cells
4 through 1. The inverse trace at physical parents `(21,146)` is

    (0,3) -> (0,3) -> (2,1) -> (3,2) -> (1,1),

again emitting predecessor defects `1100`. The two center sequences
agree on the entire paired interval `21,...,32`:

    011101011100.

Every masked right defect at clocks 22 through 31 is zero. At `(32,157)`
both centers are zero and the right first cells differ. Their low eight
right bits are respectively `35` and `248`.

The checker starts once from the whole physical singleton, with a fixed
zero boundary at coordinate -161 beyond the light cone through time
157. It compares the existing truth-table and packed forward updates.
The two halves are never initialized independently. Consequently a
finite equal-center interval plus common inverse reset plus joint
singleton origin does not imply no return during that interval.

This does not impose or contradict a forever periodic center. A narrower
P1 argument must actually use the forever equality hypothesis, not just
the finite episode and singleton origin verified here.

## 5. Distinct source masks exchange order in an observable history

One explicit candidate for the existing LIFO route is physical-order
nesting of defect-source obligations: adjacent defects carrying distinct
singleton initial-source masks cannot exchange their positions across
one update inside an observable causal cone. This is a proposed order
invariant for that particular storage construction, not a necessary
condition for arbitrary pushdown recognition.

Use (D) with its coefficients frozen to the actual two rows. Grouping
its right-source terms gives the exact coefficient accounting

    E'_j = E_(j-1) XOR ((1 XOR u_(j+1))*E_j)
           XOR ((1 XOR v_j)*E_(j+1)),

where `E_j` is a bit mask over initial nonzero defect cells. Initialize
one unit mask at each such cell. The parity of `E_j` equals the actual
defect `d_j` at every clock, by induction from (D). This keeps path
cancellations. It is not counterfactual sensitivity of the nonlinear
orbit: changing a seed would also change these frozen coefficients.

**Finite-source coefficient conservation.** For each initial source
cell `a`, its coefficient column has rightmost nonzero entry exactly
at cell `a+n` after `n` updates. Consequently all initial source columns
remain linearly independent at every clock. Indeed, for any finite
nonzero vector with rightmost nonzero cell `R`, its next value at
`R+1` is its old value at `R`, and all higher values vanish. Apply this
to each unit column; distinct sources have distinct rightmost cells.
This proves an all-time restriction using the finite physical origin.
It also rules out strict source-coefficient-rank descent across any
return episode: that rank stays equal to the initial number of sources.
The proof applies to Rule 90 as well. Projection to the observed cell
can vanish while this full-row rank remains constant.

Unlike the nonzero-defect ancestry set `A_n` above, these coefficient
columns can pass through cells with zero actual defect: an even nonzero
mask cancels in parity. The two certificates are not interchangeable.

For the same zero-seed drive `001`, take `q=3`, hence clock gap 9.
The initial rows are `(0,92)`, with source cells `3,4,5,7` and masks
`1,2,4,8` respectively. At clocks `(62,71)`, cells 19 and 20 carry
masks `(1,4)`. After one update, at `(63,72)`, those same cells carry
`(4,1)`. Both actual defects are one before and after the update.
The coefficient from cell 19 to 20 is one; the coefficient from cell
20 to 19 is also one, since the actual `v_19` is zero. The two edges
cross in the physical spatial order, and the distinct masks exchange.

This is not solely an irrelevant far-right event. At clocks `(364,373)`
the phase is `r=1`, the elapsed unary clock is exactly `k=121`, and the
actual masked first-cell defect is one. Its full initial-source mask
is `7`, so sources 3,4,5 all have odd transmission parity. Separately
propagating unit masks from the two exchanged cells at time 63 gives
first-cell mask `3` at that observation: both exchanged branches have
odd transmission coefficients into this physical observation. Their
two contributions cancel each other in parity; other contributions
remain. No cancellation is replaced by an independent witness choice.

This refutes the stated physical-order nesting invariant. It does not
exclude storage that handles crossings, merges, cancellations, or a
different obligation encoding. No context-free-language, regularity,
or queue-recognition conclusion is drawn. The receipt preserves the
physical seed, both clocks, phases, masks, and exact unary time.

## Remaining implication and continuation

The attempted strictly descending source-consumption relation fails
even with one initial source. The monotone source set, inverse cut,
and escaping corridors, together with the source-order swap, leave the
same open implication: control complete recurring observable episodes
for some fixed `q`, despite persistent escaping defects and reused
sources. No source rank, LIFO transfer, unary regularity, or all-time
visible-periodicity theorem has been proved.

The next mathematical operation must use a genuinely additional global
hypothesis: either establish a restriction on the return branches for
an appropriate fixed `q`, or exploit forever equal centers of the joint
singleton pair to rule out such branches. Another local reset, another
restatement of (D), and finite center agreement are insufficient. The
masked-response bridge remains unapplied, pending that theorem.

New targeted verification:

    uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/track-b/independent/check_reset_defect_transfer.py

The durable receipt is
[reset_defect_transfer_checks.json](reset_defect_transfer_checks.json).
Finite enumeration checks the new corridor lemma on small pairs for
Rule 30 and the matched Rule 90 control. The universal statements above
follow from the proofs, not the enumeration cutoff. Full witness clocks,
emissions, source, and phase data are preserved in that receipt.
