# Driven right-half-line: periodic response versus seed forgetting

## Status

This note does not prove Rule 30 settling for the 0111 drive, exclude that word,
or solve a Rule 30 prize problem. It clarifies the target using exact algebra
and replays two previously supplied protected-core certificates. No new
well-founded rank or certificate-family completeness theorem is claimed.
The 2026-10-07 checkpoints add exact history-embedding obstructions,
kernel involutions and compatible physical-source cancellation. C4 in
section 17 is the live P1 frontier; section 18 records the user-directed
P3 frontier D1. RP remains unproved.

## 1. Three different targets

Let w be a binary word of period p, with its phase specified. Let x^y_j(t)
(j >= 1) be the actual Rule 30 right half-line from finite initial row y and
infinite zero right tail, with x^y_0(t)=w(t). Define

    h_y^w(t) = (1 XOR w(t)) x^y_1(t).

The response-periodicity target is: for every periodic w and finite y, h_y^w
is eventually periodic. Its eventual period may depend on both w and y.
It can always be replaced by a multiple of p.

The stronger synchronization target is: for every w and finite y,z,
h_y^w(t)=h_z^w(t) for every sufficiently large t. This is false for Rule 30
at w=0011, by section 3 below.

At the specific wall 0111 the stronger proposed target is eventual h=0,
equivalently finitely many phase-zero samples with x_1=1. The results below
do not prove this target.

## 2. Response periodicity is sufficient for P1, not an established equivalent

For a genuine full diagram write c=x_0, l=x_-1, r=x_1. The exact equation is

    l(t) = c(t+1) XOR c(t) XOR ((1 XOR c(t)) r(t)).

If c and the masked response h are eventually periodic, l is eventually
periodic with a common-multiple period. The inverse local rule then propagates
that same eventual period and onset to every column farther left. In a
nonzero finite-seed evolution, the leftmost one moves left every time step,
so the left rows cannot be equal at times separated by that period. This is
the adjacent-column/moving-edge contradiction.

Thus response periodicity for all periodically driven finite right seeds
would prove P1, and also a stronger all-nonzero-finite-seed assertion. P1 only
concerns the singleton. It does not by itself supply a theorem about arbitrary
right seeds under arbitrary external drives: such a driven system need not
admit a compatible finite left half, let alone lie on the singleton orbit.

## 3. Nonconstant drive with permanent visible seed memory

The supplied README.md, titled "Four-cell guarded families for the 0011- and
0001-driven Rule 30 half-line," gives certificates X and Y under drive 0011.

X has core width 10, total window 14, and these (core, allowed guards):

    522: 0,1,2,4,6,9,10,14
    674: 0,1,4,8,9,12,13

Y has core width 9, total window 13:

    343: 0,3,6,7,8,11,14,15
    381: 0,1,2,6,7,9,10,13,14,15

Each prefix is core+(guard<<core_width). The supplied note states that X
protects zero-phase samples 01 and Y protects samples 11. Seed 0 reaches X
at t=12 with full finite right row 522. Seed 1 reaches Y at t=8 with full
finite right row 381.

The accompanying verifier independently checks all 16 four-cell exteriors
for every prefix: 240 X paths and 288 Y paths. It verifies the sample patterns
and that the updated prefix returns to its certificate. Radius-one causality
means those four exterior cells contain every possible exterior influence
over four updates. Consequently certificate closure proves the behavior for
all future macro steps, regardless of the actual tail.

For all k >= 3:

    h_0^(0011)(4k)=0,
    h_1^(0011)(4k)=1.

Both masked responses are eventually periodic (period 4), but they remain
different forever. This is preserved seed information in the selected
periodic response, not a failure of response periodicity.

## 4. Rule 210 regularizes at 0111 without any finite-seed assumption

The local truth table for Rule 210 is

    f(a,b,c)=a XOR ((1 XOR b)c).

Suppose its imposed left boundary is 1 for two consecutive updates. Write
q,r,s for its first three cells before these two updates. Over F_2:

    q' = 1 + (1+q)r,
    r' = q + (1+r)s,
    q'' = 1 + (1+q')r'
        = 1 + (1+q)r[q+(1+r)s]
        = 1.

The last equality uses q(1+q)=r(1+r)=0. A further boundary-one update keeps
the first cell at 1. Every 0111 block therefore ends with first cell 1,
for every initial half-line, finite or infinite. Its masked response is 1
at every phase-zero time after the first block and 0 on the three one phases.
It is eventually period 4.

Therefore eventual visible periodicity at the individual wall 0111 is not
a theorem that must fail for Rule 210. The stronger Rule-30-specific goal
of eventual zero samples does fail for Rule 210. A control must be tested
against the precise claimed conclusion and drive, not merely against a
rule-independent slogan about forgetting.

The verifier also checks the complete 32-case first-cell four-update truth
table for Rules 30, 90 and 210, and the eight-case two-one forcing identity.

## 5. The exact open 0111 first-return target

For Rule 30, encode x_j in bit j-1 of y. One update with boundary b is

    U_b(y) = ((y << 1) | b) XOR (y | (y >> 1)),

and G=U_1 o U_1 o U_1 o U_0. No width truncation is used.

The existing BARE_WALL_REDUCTION.md gives

    G(y) mod 2 = 1_H(y),
    H = {y: y mod 32 in {8,16,24}}
      = {2^ell u: ell in {3,4}, u positive odd}.

Thus the total number of phase-zero ones is

    (y mod 2) + sum_(k>=0) 1_H(G^k(y)).

Finite phase-zero activity for every finite y is equivalent to the actual
first-return relation on H having no infinite chain. Here h -> h' means
h'=G^tau(h), tau>=1, with no H visit at times 1,...,tau-1.

An explicit rank rho:H -> W into a well-founded order, decreasing on every
actual first return, would prove finite phase-zero activity. It need not
be monotone during intervening quiet blocks. The whole unbounded row must
be retained when defining returns; tau is not a bounded simulation cutoff.

Existing witnesses, replayed by the verifier, are

    8 -> 141 -> 2128
    56 -> 953 -> 14542 -> 242872.

These show that numeric value and support width are not decreasing across
returns. They do not refute every possible rank. No new rank is provided here.

Safe-set entry is one way to establish a terminal orbit. Closure of a union
of safe certificates does not prove that every settled orbit enters that
union; a separate completeness theorem would be needed for that converse.

An all-seed 0111 result would exclude the infinite center word (0111)^omega
and its phase shifts. Other primitive period-four word classes, including
0001 and 0011, still require their own all-seed proofs.

## 6. Verification

    python3 check_targets.py

The script uses Python's standard library only. It builds outputs both from
the eight-entry truth table and from independent packed Boolean updates.
Its local checks and the written closure arguments support only the scoped
results above, not an all-seed Rule 30 entry or termination theorem.

## 7. Proof checkpoint, 2026-10-07: two mechanisms, no prize solution

**Partial.** The new results below are an obstruction to admissible unary
history embeddings, an explicit walk-to-forest cancellation involution, and
an all-time counterexample to periodicity of the projected nonlinear
correction. The source decomposition itself is infrastructure: the earlier
`docs/references/literature-2026-10-04/linear-plus-source-decompositions.md`
already explains why a Duhamel identity alone supplies no closing theorem.
The changed auxiliary hypothesis here is to work with the exact half-line
kernel and a concrete involution on its paths, retaining actual source tags.
There is no claim that this discharges physical-source cancellation.

Sources read for this checkpoint: this note; `RETURN_WIDTH.md`;
`../bare-wall-return/RESULTS.md` (the named `BARE_WALL_REDUCTION.md` was not
found); relevant sections of `../safe-invariant/RESULTS.md` and its
`build_safe_set.py`; the 2026-10-06 literature review and source-review ledger;
and the primary sources linked below. The large censuses, SCC claims and
solver verdicts in those sources are not re-certified here or used in the
new proofs. Review passes were sequential, not separate agent reviews.

### 7.1 The singleton bridge with a uniform onset

Assume for contradiction that the actual singleton center c is p-periodic
from T. At time T its right row is finite. Its subsequent imposed boundary
is the actual periodic word c(T+t), with its phase retained. If RP holds,
the masked response is eventually q-periodic. Replace q by lcm(p,q), and
choose an absolute onset K at which both center and response are q-periodic.
The identity in section 2 makes column -1 q-periodic from the same K.

For every i, the inverse local equation is

    x_(i-1)(t) = x_i(t+1) XOR (x_i(t) OR x_(i+1)(t)).

Induction gives q-periodicity from **the same K** for all columns i<=0:
using t+1 does not delay the onset. For any t>=K, column -(t+q) is zero
at time t and one at time t+q. Indeed, finite propagation bounds the
singleton support by [-t,t], and its leftmost one is at -t: immediately
to the left the input triple is (0,0,1), whose Rule 30 output is one.
This contradicts the common-onset column equalities. Thus RP implies the
original P1 quantifiers, including exclusion of every eventual period.
The common onset is essential; separate onsets for increasingly leftward
columns would not license sampling the moving edge.

### 7.2 Mechanism A: an affine obstruction to any proposed embedding

[Anand, Schmitz, Schütze and Zetzsche, sections 3.1 and 4.3](https://arxiv.org/html/2405.10296v2)
define admissible embeddings with concatenative gap amalgamation and prove
regularity of the exact unary language when the run order is a wqo
(Lemma 4.3). This structural result does not require the additional
effectiveness assumptions of their algorithmic theorem.

**Affine-cone lemma.** Suppose accepted histories rho_n, rho_m have exact
elapsed-time yields a^n, a^m, with n<m, and rho_n embeds admissibly into
rho_m in a concatenative amalgamation system. Then every time

    n + d*l,  l>=0,  d=m-n,

is accepted. This holds with epsilon letters in canonical decompositions.

Proof: amalgamating two extensions of rho_n concatenates their gap yields,
so the new yield length is m_1+m_2-n. The amalgam still embeds rho_n.
Starting from its self-embedding and the hypothesized extension rho_m,
induction therefore gives n, n+d, n+2d, ... . Only unary yield lengths
are added; these are physical macrotime, not the number of observations.

**Exact witness against chronological prefix embeddings.** For w=0111,
y=8, packed updates and independent truth-table updates both give

    k       0    1     2      3       4        5
    G^k(8)  8  141  2128  36631  555562  9236516.

The actual language L_[0111,8,0] accepts lengths 1 and 3 and rejects 5.
Hence rho_1 -> rho_3 cannot be an admissible embedding in **any** exact
concatenative amalgamation presentation of this source's accepted
histories: its self-amalgam would have yield 2*3-1=5. Chronological
prefix inclusion of complete histories does allow that pair. Its wqo
property therefore does not repair its failed amalgamation property.
Equivalently, the H-visit language accepts 0 and 2 and rejects 4.

There is a general consequence for the stronger extinction target. A
finite unary language admits no positive-yield-gap embedding in such a
system. If embeddings are yield-rigid, their wqo property implies that
there are only finitely many distinct accepted lengths, by taking one run
per length. Thus replacing prefix embeddings by yield-rigid embeddings
does not provide an independent extinction proof: it moves extinction
into the wqo obligation. It does not refute other presentations of RP,
which allows infinite periodic event sets.

**Targeted repair and restoration obligation.** Restricting the proposed
embedding relation to source- and phase-compatible insertions must exclude
the witnessed pair and every positive gap whose affine cone contains a
rejected length. A sound relation still needs independently proved
composition, wqo and amalgamation. Defining admissibility by validity of
all future repetitions would assume the required conclusion. Restricting
to a proved tail is sound for RP, but no unproved tail threshold is available
for arbitrary finite seeds. This mechanism is retired at the prefix-order
hypothesis, rather than reported as refuting the external theorem.

## 8. Mechanism C: a concrete cancellation on the exact half-line kernel

Use the selector in the question, with lambda=0 or 1 only. On finite rows
let A be the Rule 90 update with boundary zero, let e_1 be the first-cell
unit row, and put

    Q_j(x) = x_j(1+x_(j+1)) over F_2.

Q marks exactly the right endpoint of each run of ones. One original
update is exactly A*x + w_j*e_1 + lambda*Q(x).

### 8.1 Exact initialized lift and its transfer direction

The lifted state (I,B,S,j) consists of three full finite rows and the clock.
Initialize it as (y,0,0,j_0) and evolve by

    I' = A*I,
    B' = A*B + w_j*e_1,
    S' = A*S + lambda*Q(I+B+S),
    j' = (j+1) mod p.

Projection pi(I,B,S,j)=(I+B+S,j) satisfies pi*T=D_w*pi exactly; its
observation is o_w*pi. Induction proves that the initialized lift
reconstructs the actual full right row at every time. This is an exact
simulation with a projection, not a bijective change of original states:
arbitrary decompositions need not be initialized lifts. No fixed window,
independent masks or resampled tail is substituted for the actual row.
An output theorem on every initialized lifted orbit would transfer to RP.
No such output theorem is asserted here.

Let K_[i,j](s) count nearest-neighbor walks from j to i of length s that
stay in cells >=1, reduced modulo two. Unrolling this lift gives

    x_1(t) = sum_j y_j K_[1,j](t)
           + sum_(s<t) w(s) K_[1,1](t-1-s)
           + lambda sum_(s<t) sum_j Q_j(x(s)) K_[1,j](t-1-s).     (C1)

The source is the actual Q(x(s)), not freely chosen data. Its tag includes
initial seed, boundary phase, s and j. Each sum is finite: K_[1,j](a)=0
for j>a+1. The full-row version with K_[i,j] reconstructs every cell.
Equation (C1) is infrastructure; the explicit cancellation below is the
additional structural statement.

### 8.2 Reflection and a single involution at every size

If s+1-j is odd or negative, K_[1,j](s)=0. Otherwise set
m=(s+1-j)/2. Reflect the initial segment through its first visit to cell
zero to biject boundary-crossing walks j->1 with all unrestricted walks
-j->1. Retain j as the original source tag on the reflected copy.
Consequently the integer number of surviving paths is

    binom(s,m) - binom(s,m-1),

where an out-of-range binomial coefficient is zero. Modulo two, Pascal's
identity gives

    K_[1,j](s) = binom(s+1,m) mod 2
              = [every one-bit of m is a one-bit of s+1].        (C2)

The last equality follows by expanding (1+z)^(s+1) over F_2 as the product
of (1+z^(2^h)) for the one-bits h of s+1. No external Lucas theorem is
needed as a premise.

There is an explicit further cancellation on the positive paths. Append
one formal down-step 1->0, and read increments +1 as an internal node
and -1 as a leaf in preorder. Starting with j unfilled root slots, this
is a bijection to an ordered forest of j full binary trees with m internal
nodes: an internal node changes the slot count by +1 and a leaf by -1.
The slot count remains positive until the last leaf. Removing the appended
step reconstructs the original path. Its physical elapsed time remains s;
the formal last step is only the encoding convention.

**Perfect-forest involution.** At a node call its two child trees
asymmetric if they are unequal as ordered rooted trees. If any asymmetric
node exists, choose one at maximum depth, breaking ties by root index and
then lexicographic binary address, and swap its two child trees. If none
exists, fix the forest.

Proof of involutivity: below a deepest asymmetric node every tree is
locally symmetric and hence perfect, by induction from leaves. Its two
child trees therefore have distinct heights. Swapping them leaves no
asymmetric descendants, keeps the chosen node asymmetric and does not
change any other asymmetric node at that depth. Ancestors may change but
have smaller depth. The same node is therefore selected on the second
application. Node count, root count, original s,j, drive phase and source
tag are preserved. Nonfixed forests occur in pairs.

The fixed forests have perfect component trees, with heights r_1,...,r_j
and

    sum_(i=1)^j (2^(r_i)-1) = m,  r_i>=0.                    (C3)

Thus every actual boundary, initial-row or nonlinear-source path family
has an explicit involution whose unpaired objects are these height tuples.
This is uniform in unbounded time and source depth. It is a kernel
cancellation, not yet cancellation between physical sources.

For j=1 the residual is a singleton exactly when m=2^r-1. Therefore

    K_[1,1](s)=1 iff s=2^(r+1)-2 for some r>=0.               (C4)

**External mechanism and exact missing transfer.** The finite-set version
of the [Garsia--Milne principle, as stated by Ekhad and Zeilberger](https://arxiv.org/html/2501.18061v1)
requires bijections between two larger finite sets and between their
complements of designated residual sets; alternating the bijections then
matches the residual sets. The source-tagged reflection and forest
involution above are explicit partial matchings. There is no supplied
second matching on the physical source families, nor a known residual
family for all periodic drives and finite seeds. The principle does not
create either missing object. In particular, (C2)--(C4) alone give no RP
theorem, just as a formally nonzero determinant gives no physical
nonvanishing theorem.

### 8.3 Physical source transport and an exact advection elimination

This supplies a new physical-gate relation and an exact composition law,
beyond the source-independent kernel involution. Work at lambda=1. For
four consecutive physical bits a,b,c,d, Boolean expansion gives

    (a+b+c+bc)(1+b+c+d+cd)
       = a(1+b) + (a+b)(c OR d).                            (C7)

These are the next run-end source and the preceding current source.
All products and sums are in F_2; OR remains the Boolean operation.
Consequently, writing P for a one-cell right shift with zero first cell,

    Q(t+1) = P*Q(t) + r(t),
    r_j(t) = (x_(j-1)(t)+x_j(t)) (x_(j+1)(t) OR x_(j+2)(t))
             + [j=1] w(t)(1+x_1(t)).                      (C8)

The boundary value x_0=w is used in the first term. For j>=2 a fresh
term occurs exactly when the preceding pair differs and the following
pair contains a one. Boundary injection and this interaction can cancel:
on the zero seed at time 3 they both occur at j=1 and r_1=0. They cannot
be counted as independent credits. At time 4, row 6 creates r_2=1.

**Advection-path bijection.** For every j>=1 and t>=0, even before reducing
modulo two,

    sum_(s=0)^(t-1) #K_[1,j+s](t-1-s) = #K_[1,j+1](t).      (C9)

Given a positive path on the right from j+1 to 1, let its first down-step
be after s up-steps. Delete that prefix of length s+1; its remaining
suffix starts at j+s and has length t-1-s, hence belongs to the s-th
summand on the left. Conversely prepend s up-steps and one down-step.
The path must have a down-step since its endpoint is below its start.
This is a bijection with no unbounded completion process. It preserves
the initial source j, the recorded emission time s and total physical
time t. For a source created later, shift every recorded time by its
actual creation time. No return duration is discarded.

Unroll (C8) in (C1) and use (C9). All terms descending solely by rightward
advection from one creator collapse to one shifted initial-source path.
This is an expansion over F_2, not a unique ancestry of observed source
events; canceled ancestry terms provide no consumable event credit.
Equivalently define

    z(t) = x(t)+P*Q(t) = x(t) OR P*x(t).

Since A*P*Q=P^2*Q+Q on the zero-boundary half-line, exact updates are

    z(t+1) = A*z(t) + w(t)*e_1 + P*r(t),
    z(0) = y OR P*y,               z_1(t)=x_1(t).           (C10)

Thus the exact original readout is

    x_1(t) = sum_j z_j(0) K_[1,j](t)
            + sum_(u<t) w(u) K_[1,1](t-1-u)
            + sum_(u<t) sum_j r_j(u) K_[1,j+1](t-1-u).      (C11)

This is a proved uniform cancellation of infinite advection families.
The actual interaction terms r, with their shared physical cells, remain.
It is not a bound on their number or a response-periodicity theorem.

**Adversarial adequacy check.** The dilation z alone is not an adequate
state abstraction. Seeds 5 and 7 both have z=15, but under the exact
0111 drive their rows at time 8 are respectively 1303 and 1800. The
visible responses then differ. Keep the original x (or a proved lossless
encoding) when evaluating r. The hypothesis change "retain only z"
fails at this explicit observation witness; retaining x restores (C8)--
(C11) exactly. In particular (C10) is an auxiliary identity, not a
conjugacy or a closed linear update for z.

**One-block physical composition.** At a zero phase of drive 0111, (C11)
specializes to

    x_1(t+4) = z_3(t)+z_5(t)+r_3(t)+r_2(t+1)+r_1(t+2).    (C13)

The two boundary contributions are w(t+1)+w(t+3)=0; all other terms
follow from (C2). Evaluating the r terms on the same physical history,
not independent masks, reduces (C13) to the existing trigger

    (1+x_1(t))(1+x_2(t))(1+x_3(t))(x_4(t) OR x_5(t)).       (C14)

The thirty-two assignments are causally complete because every term
uses only those five initial cells. Composing two blocks retains the
same nine initial cells throughout, so all 512 assignments are a complete
local check of that composition with an arbitrary farther exterior.
In particular the two resulting samples cannot both be one: the first
trigger makes the next row odd, ruling out the second trigger. This
re-derives an existing trigger/no-consecutive-events lemma, not a new
extinction theorem. The new content is its exact decomposition into
advected creators and correlated interaction terms. No all-time credit
bound follows from these local cancellations.

### 8.4 A source-regeneration obstruction survives advection elimination

For fixed j, (C3) bounds the number of nonzero K_[1,j](s) with s<=N by

    (1+floor(log2(N+j+1)))^j.                              (C12)

Every unpaired height tuple has sum_i 2^(r_i)=(s+j+1)/2, so every height
is at most floor(log2(N+j+1)). Count all such tuples; this may overcount
their distinct times, which is harmless. For fixed j the bound is o(N).
A finite set of source impulses, at arbitrary but fixed positions and
times, therefore has a zero-density projected response. This applies
both to the original source in (C1) and the shifted source in (C11).

The zero-seed control (C6) has dyadic prefix densities approaching 2/3
at lengths 2^(2m) and 1/3 at lengths 2^(2m+1): the count at length 2^h
is sum_(0<=i<h, i odd) 2^i. Its projection is not zero-density.
By (C11), whose initial z is zero, the r-projection has exactly the same
phase-zero values as (C6). Hence the actual protected zero-seed orbit
has infinitely many r impulses as well as infinitely many Q impulses.
Eliminating pure advection does **not** justify a finite total interaction
budget, even when the physical response is identically zero. A useful
cost must ignore a proved harmless regime or match its terms with the
periodic drive. Counting every r firing cannot prove RP.

## 9. All-time counterfactual and restoration test

### 9.1 Rule 90 control, derived rather than extrapolated

Set lambda=0, y=0, w=0111. At t=4k, k>=1, every boundary sample appearing
in (C4) is one: r=0 selects phase 3; r>=1 selects phase 1. The number
of eligible r is floor(log2(4k+1))=floor(log2 k)+2. Hence

    x_1^(90)(4k) = floor(log2 k) mod 2,  k>=1.                (C5)

For any proposed eventual period d>=1 choose arbitrarily large m with
2^(m-1)>d, and k=2^m-d. Then the values at k and k+d have log parities
m-1 and m. This disproves eventual periodicity of the visible response
in this modified system from one fixed finite seed; no compactness
argument or varying seeds is used. Rule 90's full-line singleton center
is instead eventually zero: at t=2m>0 it is binom(2m,m) mod 2=0 because
adding positive m to itself has a carry, and odd times have parity
incompatible with reaching the center. This control forbids inferring P1
from the rule-independent walk lemmas.

### 9.2 Restore the nonlinear term at the same seed and drive

For Rule 30, seed zero has visible response identically zero. This
existing scoped fact is independently certified here without relying on
the large safe-set table. The 26-state cap C_0 of
`../safe-invariant/RESULTS.md` consists of eight-cell cores

    Q_A=01010110 (integer 106),  Q_B=00100101 (integer 164)

followed by five guard bits (a,b,c,d,e). For Q_A require a=0 and
b=0 => c=d=0; for Q_B require a=1 => b=c=e=1 and c=d=1 => b=1.
All 26 prefixes have first cell zero. All 416 combinations of a prefix
and a four-cell exterior return to the cap after the four driven updates.
Radius-one causality makes this local check complete for an arbitrary
infinite exterior. Induction proves phase-zero safety forever after
entry. The actual zero seed has block rows 0,6,100,1642; the first three
are even and 1642 is the Q_A prefix with guard 6. It enters at time 12.
Thus x_1^(30)(4k)=0 for every k>=0 and h_0^(0111)(t)=0 for every t.

Let S be the actual lifted nonlinear-source row in section 8. Since I=0
and B is exactly the Rule 90 boundary response, (C1) and (C5) now prove

    S_1(4k) = floor(log2 k) mod 2,  k>=1.                    (C6)

This **Rule 30 source projection** is not eventually periodic, although
its physical visible response is zero. The added term is precisely what
cancels the lacunary linear forcing. A repair that asks only for finitely
many nonlinear pulses, eventual periodicity of S_1 on the zero phases,
or finitely many changes of that projection is false. The physical row
is positive from time 2 onward, and its rightmost one is a nonlinear
run-end source at every later step, so source credit is also regenerated.
The actual RP goal allows these harmless source firings.

Equal parity also does not supply a direct bijection between all boundary
paths and all source paths. At t=4 their integer cardinalities are 2 and
0; at t=8 they are 9 and 1. Both readouts are zero after reduction modulo
two. A Garsia--Milne construction must first remove the paired objects
and then prove a compatible physical-source identification. Finite-set
parity cannot replace its bijection hypotheses.

**Relaxation record.** Original: lambda=1 with exact finite seed zero and
drive 0111. Modification: only lambda becomes zero. This is a different
local rule, not a containing domain or a simulation implying RP failure
for Rule 30. Result: (C5) is a genuine infinite counterexample in the
modified system. Restoration: (C6) identifies the exact nonlinear
correction and the cap proof shows cancellation at the original seed.
Removing the restriction to this seed, and then to this word family,
remains open. No universal synchronization or eventual-zero claim has
been substituted for RP.

## 10. Compact proof-state ledger and acceptance checks

Only mechanism C has a live frontier. IDs below may be used in
`audit <ID>`, `relax <hypothesis>`, `counterfactual <change>` or `switch <ID>`.
These commands select mathematical obligations, not confidence scores.

**A0 / parent none — retired at the prefix-order hypothesis.**
Claim/scope: for each fixed w,y,r, actual accepting histories with exact
yield a^k admit chronological prefix embeddings satisfying concatenative
amalgamation. Premises: exact driven integer map; primary definition in
Anand et al. Map/transfer: exact history-to-unary elapsed-time yield;
regularity of each zero phase would imply RP and then P1 by section 7.1.
Delta: affine-cone lemma and seed-8 rejection at time 5. First failed
inference: prefix inclusion implies admissible concatenative insertion.
Control: no contradictory theorem is attributed to the external source.
Next obligation, if reopened: specify a changed embedding relation and
prove an insertion law before attempting its wqo property.

**C0 / parent none — proved kernel matching, infrastructure scoped.**
Claim/scope: every K_[1,j](s) path family has the source-preserving
perfect-forest involution of section 8.2. Premises: exact selector formula;
finite walks; the written reflection and slot-count bijections.
Map/transfer: bijection of positive walks with forests, preserving elapsed
time and source tag; a parity calculation, not a conjugacy of dynamics.
Delta: (C2)--(C4), including a uniform explicit involution.
First unresolved inference: cancellation of the residuals across actual
physical source terms. Control: kernel matching also holds for Rule 90;
it makes no nonperiodicity or response-periodicity assertion.
Next obligation: pass the exact source-tagged residuals, not an independent
mask approximation, to C1.

**C1 / parent C0 — partial restoration; superseded by C2.**
Claim/scope sought: for every periodic w and finite y, the actual masked
readout's residual path parity is eventually periodic, with a finite
family of source-initialized physical matching relations. Premises:
exact initialized lift and C0; cap closure only for the particular
0111 zero seed. Map/transfer: output preservation under the lift;
periodic residual parity would give RP and then original P1.
Delta: exact all-time (C5)--(C6); refuted periodic-source-projection
hypothesis and direct whole-family bijection by integer cardinalities.
First unresolved inference: a second matching compatible with shared
physical gates and actual source specialization. Counterexample status:
Rule 90 supplies a genuine modified-rule counterexample; the same seed
under Rule 30 is protected and supplies no counterexample to RP.
The gate-composition obligation is discharged by (C7)--(C11) in C2;
the remaining matching and progress obligation is stated there.

**C2 / parent C1 — gate obligation discharged; extended by C3 below.**
Claim/scope sought: eventual periodicity of (C11)'s actual masked readout
for every periodic drive and finite seed, through cancellation relations
on the remaining boundary and interaction sources. Premises: the
sixteen-case Boolean identity (C7), causal completeness of its four
inputs, and the written first-down-step bijection (C9). Map/transfer:
retain physical x, initialize z=y OR P*y and r by (C8); (C10)--(C11)
preserve the exact observation. Any proved eventual periodic residual
readout transfers to RP, then P1. Delta: every unbounded pure-advection
family is eliminated uniformly; regenerated interaction terms and their
boundary cancellation are explicit. First unresolved inference: a
source-initialized matching or bound for **phase-changing** residuals
after harmless driven cancellations, with actual adjacent-cell
correlations retained. Controls: seed 5 versus 7 refutes the z-only
quotient, and (C12) with the zero seed refutes counting all remaining
interaction firings. The one-block and two-block physical compositions
are (C13)--(C14), independently checked without exterior resampling.
Next executable obligation: on a complete first return h -> G^tau(h),
retain tau and use (C8)--(C9) to annotate each surviving path by its
actual creator; prove a relation pairing recurring harmless terms with
the drive, or give an exact repeated-creator witness to that pairing.
Any proposed event budget must charge a creator that cannot be restored
by the interaction term; unique consumption of the current Q token
alone is insufficient.
The verified protected cap is a restricted test case, not assumed to
contain every orbit. C1's unresolved matching is localized by (C7)--(C11).
Sections 11--17 extend this same mechanism; C4 is its live frontier.
The user-directed regeneration route D1 is recorded in section 18.

If RP fails in the original system, some **fixed finite seed** and drive
must have infinitely many phase slips for every proposed period. Infinite
H-visits alone would not suffice: their pattern could be periodic. No
such Rule 30 invariant family or infinite construction has been produced.
Arbitrarily long histories from growing seed widths do not establish it.

Verification:

    uv run --offline --no-project python experiments/rule30/right-response-target/cross_domain_checks.py

`cross_domain_checks.json` records exact witness replay by two row
implementations; all 416 cap transitions; reflection arithmetic against
an independent walk recurrence; explicit finite forest-involution and
path/forest reconstruction checks; 960 source-lift cases through time 24;
and 4096 blocks of the Rule 90 and actual Rule 30 correction controls;
the endpoint transport truth table; the integer advection identity and
its first-down-step bijection; all endpoint/dilation updates on ten-bit
rows; the complete nine-bit two-block source composition; and the
witnessed failure of the dilation-only abstraction.
The written inductions and involution argument, not these finite horizons,
establish the corresponding all-time claims. The missing matching and RP
are not verified. No research catalog, commit, external submission or
unrelated workspace file is changed by this checkpoint.

## 11. Actual-source packets: audited intake and visible overlap

The supplied `/Users/davidcondrey/Downloads/C2_SOURCE_PACKET_CONTINUATION.md`
is preserved verbatim in this directory. Its SHA-256 is
`ddc2a480aad16708df8004f19ad99556e09524503b003e7731451c591a9932d3`.
Its statements about an unmounted repository describe the supplying
environment. Only that note was located here; its advertised zip,
original checker and original receipt were not available. Their reported
check counts are not claimed as executions in this workspace.

The independent checker here is `check_c2_source_packets.py`; its receipt
is `c2_source_packet_checks.json`. It derives r independently as Q'+P*Q
after a truth-table physical update, and retains every actual creator,
boundary correction, endpoint birth/death, row and elapsed time in both
complete returns. No physical source is inserted by a formal identity.

### 11.1 Exact generating functions and the dyadic identity

In F_2[[v]] there is a unique zero-constant solution

    R=v(1+R^2)=sum_(a>=1) v^(2^a-1).

Let k_j(v)=sum_(n>=0) K_[1,j](n)v^n, with the kernel reduced modulo two.
The walk recurrence gives k_1=1+v*k_2 and
k_j=v*(k_(j-1)+k_(j+1)) for j>=2. Substitution shows

    k_j=R^j/v.

The constant coefficients and then each successive coefficient are
uniquely determined by those recurrences, so this is the actual kernel,
not a formal alternate solution. A source r_j(s)=1 and a boundary bit
w(s)=1 have contributions respectively

    J_(s,j)=v^s R^(j+1),       B_s=v^s R.                    (C15)

These preserve absolute observation time coefficientwise. They are
evaluations of the existing exact expansion (C11), not an autonomous
state encoding. The physical row and actual occurrence labels remain.

Since 1+vR=v/R, for d=2^a and j>=max(1,d-1), Frobenius gives

    J_(s,j)+J_(s+d,j+d)=v^(s+d)R^(j+1-d).                  (C16)

For j=d this is B_(s+d); for j=d-1 it is a single output pulse.
This is a parity identity, not an equality of integer path counts.
For non-dyadic d the Frobenius step is unavailable. The identity gives
no permission to assume that either source actually occurs.

### 11.2 Two all-time actual-source families

For a finite row of width M>=3 with x_(M-2)(0)+x_(M-1)(0)=1,
the rightmost one at time s is at n=M+s. Write
a_s=x_(n-2)(s), b_s=x_(n-1)(s). Direct updates give
a_(s+1)=a_s+1 and b_(s+1)=b_s+1. Thus

    r_(M+s-1)(s)=(a_s+b_s)(1 OR 0)=1 for all s>=0.

No boundary correction enters since n-1>=2. Also z_(M+1)(0)=1.
The first-down-step bijection (C9), now using this proved actual family,
matches that initial term to every contribution of the ray:

    #K_[1,M+1](T)=sum_(s<T) #K_[1,M+s](T-1-s).

All lower initial bits and every later boundary bit are arbitrary.
The ray and the initial term cancel in (C11) at every T. This includes
families of unbounded initial width and does not consume one firing per
initial bit. For example M=4, seed 12, includes a visible cancellation
at T=4 under 0111. For odd M the selected terms reach only odd times.

From zero right seed and boundary prefix 0111, rows at times 0..4 are
0,0,1,2,6. The actual source r_1(1)=1 and the edge ray from row 6
has r_(s-2)(s)=1 for every s>=4, for any later boundary continuation.
Their total contribution is

    vR^2 + sum_(s>=4) v^s R^(s-1)
      = vR^2 + v^4 R^3/(1+vR)
      = vR^2 + v^3 R^4 = v^3.                            (C17)

Every coefficient uses only finitely many actual sources. Since w(3)=1,
the whole family is invisible for any continuation of this prefix.
Other sources remain. The note's explicit path matching is valid:
at the source (1,1), exchange initial LR and RL excursions; paths with
q>=2 initial right steps before their first left step map to the actual
ray source at s=q+2 by deleting that prefix. Its sole leftover path
ends at T=3. Pairing that path with the immediate path of w(2)=1 does
not delete the other paths from that boundary occurrence.

### 11.3 Scope correction and packets that cancel visible contributions

A walk contribution J_(s,j) can reach only times

    T = s+j+1 (mod 2).                                    (C18)

Under 0111 every odd time is masked. The supplied packets
{(1,3),(2,4),(5,7),(6,8)} in the return 8->141->2128,
and {(0,4),(1,5),(4,8),(5,9)} in 56->953->14542->242872,
all have even j-s. Each selected source is individually invisible at
this wall. Their asserted unmasked identities remain correct; those
particular packets do not cancel a visible residual. This does not
reduce the arbitrary-continuation scope of (C17).

The same complete physical returns contain these additional sources:

| Seed | (s,j) | Entire row x(s) | Creator inputs | Q change |
|---|---|---:|---|---:|
| 8 | (4,1) | 141 | 0101 | +1 |
| 8 | (5,2) | 469 | 1010 | -1 |
| 8 | (7,4) | 2007 | 1010 | -1 |
| 56 | (6,1) | 4048 | 1000 | +1 |
| 56 | (7,2) | 4185 | 1001 | -1 |
| 56 | (7,4) | 4185 | 0110 | +1 |
| 56 | (11,8) | 71079 | 0110 | +1 |

For j=1 the boundary correction is included: source (6,1) in seed 56
comes entirely from it. At all listed labels r=1. Applying (C16) gives

    J_(4,1)+J_(5,2)+B_5=0,                                (C19)
    J_(6,1)+J_(7,2)+B_7=0,
    J_(7,4)+J_(11,8)+B_11=0.                              (C20)

All three boundary bits are actual ones. The two packets in (C20) are
disjoint in their source and drive occurrences, so they may be removed
together from the exact contribution expansion. They include visible
contributions at T=8 and T=12. Relation (C19) cancels the infinitely many
visible terms of B_5: T=2^a+4 for a>=2. These are identities at every
later observation time, not only through the return endpoint.

There is also the valid relation

    J_(5,2)+J_(7,4)+B_7=0.

It overlaps (C19) at the actual source (5,2). Their XOR is the valid
relation J_(4,1)+J_(7,4)+B_5+B_7=0. But their union, counting each
actual occurrence once, has residue J_(5,2), not zero. Explicitly

    J_(5,2)=v^5R^3=v^4+(v^5+v^3)R.

Its visible coefficients under 0111 are exactly

    T=2^a+4, a>=2.                                        (C21)

They are infinite with density zero, hence not eventually periodic.
Thus careless packet reuse loses an actual nonperiodic visible residue;
the earlier supplied overlap witness involved only invisible sources.
Working over F_2 repairs composition by retaining occurrence parity,
not by declaring both intersecting packets removed.

The supplied absent-mate witness is independently reproduced: in seed
56, r_4(2)=1 at row 247, whereas r_8(6)=0 at row 4048 (inputs 1111).
The next actual firing on j-s=2 is (9,11); the gap is seven. These facts
refute automatic actual-mate selection, not (C16) or arbitrary compatible
matchings. All three labels (2,4), (6,8), (9,11) have even s+j and
individually zero visible projection at this wall, including the formal
transfer at the absent label. Thus the absence at (6,8) is a physical
mate-availability control, not an obstruction to visible coverage.
No decreasing global measure has been obtained.

### 11.4 Projected rewriting, an actual three-source packet and provenance

For this subsection let u index the phase-zero observation times and set

    Pi_0 F(u)=sum_(k>=0) [v^(4k)]F(v) u^k, T=R(u).

This is the actual 0111 mask of (C11). Every exponent of R is odd, so
J_(s,j) has output parity s+j+1. Consequently

    s+j even implies Pi_0 J_(s,j)=0

at every time, not only through a finite cutoff. No mate is needed for
such a projected contribution. The individual visibility distinction
in section 11.3 was already in place, and sections 15--16 already omit
odd-output lifetimes from the drive-packet claims. The absent-mate labels
above all belong to this invisible sector.

There is also a complete individual projection formula. From the same
series equation and Frobenius,

    R(v)^2=v^2(1+R(v^4)),
    R(v)^(2h)=v^(2h)(1+R(v^4))^h,
    R(v)^(2h+1)=v^(2h+1)(1+R(v^4))^h
                  +v^(2h+3)(1+R(v^4))^(h+1).

The two summands in the odd case occupy different residues modulo four.
For n>=1, s>=0 and a=s+n this proves

    Pi_0(v^s R^n)=u^(a/4)(1+T)^floor(n/2)       if a=0 mod 4;
                  u^((a+2)/4)(1+T)^((n+1)/2)   if n odd, a=2 mod 4;
                  0                           otherwise.

Every displayed nonzero case has leading coefficient one. For sources
n=j+1, a source with even j is visible precisely when s is odd; a source
with odd j is visible precisely when s+j+1=0 mod 4. Thus parity is a
sufficient invisibility test, not the whole test: J_(4,1) has even output
parity but is phase-two-only and Pi_0 J_(4,1)=0. Setting n=1 gives the
boundary terms. The same formula holds at s=-1 for R^n/v, the initial
terms, since its retained monomial exponents remain nonnegative.
This projects the actual source, initial and drive contributions; it
does not change their physical generation.

**The actual three-source packet.** The complete return from seed 8 has
single-update rows

    8,28,39,120,141,469,596,2007,2128.

In that one history, the additional packet is

| (s,j) | Entire row x(s) | Creator inputs | Q change |
|---|---:|---|---:|
| (4,3) | 141 | 0110 | +1 |
| (5,4) | 469 | 1010 | -1 |
| (5,2) | 469 | 1010 | -1 |

All three actual sources have r=1, with no boundary-correction term.
The d=1 specialization of (C16), for j>=2, is

    J_(s,j)+J_(s+1,j+1)=J_(s+1,j-1).

It follows that J_(4,3)+J_(5,4)+J_(5,2)=0 as an entire unmasked series.
All three terms are individually visible, with exact projections

    Pi_0 J_(4,3)=uT,
    Pi_0 J_(5,4)=u^2 T(1+T),
    Pi_0 J_(5,2)=u^2(1+T).

Their first visible physical times are 8,12,8. Their sum is
uT+u^2(1+T)^2=0 because T=u(1+T^2). Thus this packet cancels visible
contributions against each other; it is not an individually masked packet.

**Original occurrence accounting.** A replacement J_(s+1,j-1) is an
effective transfer packet with the two original source IDs as leaves.
It asserts no new physical firing. In the three-source packet the actual
occurrence (5,2) occupies that coordinate, giving a zero certificate
with three distinct original IDs. In the same seed-8 return, the actual
sources (5,2) and (6,3) instead rewrite to J_(6,1), while r_1(6)=0.
At row 596 its creator is 1001: the collision and boundary correction
are both one and cancel. The replacement must remain a derived packet;
inserting an actual source there would change the physical accounting.

The new zero packet overlaps (C19) at the actual occurrence (5,2).
Their XOR is the valid zero relation

    J_(4,3)+J_(5,4)+J_(4,1)+B_5=0.

Their union, counting each occurrence once, has residue J_(5,2), with
the nonperiodic visible support (C21). Therefore these two packets
cannot both consume (5,2) independently. Retain typed source/drive IDs,
the common physical history, original leaves and each rewrite certificate;
compose their occurrence vectors by XOR rather than deleting their union.

This packet also fits C4's existing lifetime partition. The disjoint
lifetimes (4,1)->(5,2) and (4,3)->(5,4) each have gap two and lifetime
one, and each normalizes in (C33) to the actual drive occurrence B_5.
Their combined drive claim is zero by parity. Their four-source sum is
J_(4,1) unmasked and zero after projection, consistently with the new
three-source cancellation and the individual invisibility of J_(4,1).
No unmasked four-source cancellation is asserted.

The boundary rewrites are retained exactly:

    J_(s,1)+J_(s+1,2)=B_(s+1),
    B_s+J_(s+1,1)=v^(s+1).

An effective B term is not an actual drive occurrence without an actual,
appropriately accounted boundary bit. A pulse is deleted under Pi_0
only when its physical time is not a multiple of four. These finite
rewrites preserve the response; reducing packet size does not establish
local finiteness of an infinite packet stream or eventual periodicity.
The live C4 obligation remains control of the **total** projected residual
in (C39), including its modified-boundary term and front error.

The source-packet receipt independently checks 512 source, 16 boundary
and 32 initial projection formulas against half-line walk counts; the
initial check ends at time 188 to accommodate division by v. It checks
the three transfers by a separate half-line path recurrence through
time 192, retains their actual creator rows and provenance, and checks
the occupied/absent replacements and visible overlap residue. The
all-time conclusions follow from the series identities above. The
supplied C2 note remains verbatim, and this intake changes no D1 claim.

## 12. A bounded moving-edge strip has a sparse exact normal form

This uses the panel's triangular-edge principle with the correct
orientation for the driven right half-line. It is a new contribution
bound, not an inference from fixed diagonals to the moving observer.

### 12.1 Physical dyadic periodicity at each fixed edge depth

For any nonzero finite right seed of width M>=1, the rightmost occupied
site at time t is N(t)=M+t, for any drive. Define

    u_k(t)=x_(M+t-k)(t),   u_0=1, u_(-1)=u_(-2)=0.

For k>=1 use u_k only from t>=e_k=max(0,k-M+1), when its site is
physical. The original Rule 30 update, with no boundary substitution,
gives

    u_k(t+1)=u_k(t)+(u_(k-1)(t) OR u_(k-2)(t)).             (C22)

Induct on k. The preceding profiles have periods dividing 2^(k-1)
from time e_k. Over a period P=2^(k-1), the added sum has constant
parity, so applying the same P updates twice restores u_k. Thus u_k
has period dividing 2^k from e_k. This is valid for arbitrary boundary
drives: a fixed moving diagonal reads the boundary only before it enters
the physical interior. It does not establish any uniform period as k
grows or any periodicity of the fixed wall sample.

At a source of depth k, j=N(t)-k, after
K=max(0,k-M+2) one has j>=2 and

    r_j(t)=(u_(k+1)(t)+u_k(t))
              (u_(k-1)(t) OR u_(k-2)(t)).                  (C23)

Consequently its actual firing sequence is periodic with period dividing
D=2^(k+1) after K. A possible earlier occurrence at j=1 is retained
separately with its real boundary correction. Depth zero has no source.

### 12.2 Uniform algebraic reduction for one actual characteristic

More generally take one source line j=t+c>=1, with actual firing bits
rho(t) ultimately periodic with dyadic period D and onset K, chosen so
K+c>=1. Set q=vR. Then q^2+q=v^2 and

    F_c(v)=sum rho(t)J_(t,t+c)
          =v^(-c-1) sum rho(t) q^(t+c+1).

Finite pre-onset contributions are retained. The periodic tail equals

    sum_(a=0)^(D-1) rho(K+a)
       v^(-c-1) q^(K+c+1+a)/(1+q^D).

Since q(1+q)=v^2 and D is dyadic,

    1/(1+q^D)=q^D/v^(2D).

Thus F_c is a finite Laurent polynomial in v and q. Repeated reduction
q^2=q+v^2 gives

    F_c(v)=A_c(v)+B_c(v)R(v),
    A_c,B_c in F_2[v,v^(-1)].                             (C24)

This Laurent-polynomial pair is unique. Indeed R is not rational:
a rational formal series over F_2 has, after a finite prefix, a fixed
linear recurrence whose finite memory has finitely many states, hence
eventually periodic coefficients. R has infinitely many ones with
zero density and is not eventually periodic. Two different pairs in
(C24) would either have distinct polynomial parts alone, or express R
as a quotient of two Laurent polynomials, both impossible.

This is an exact contribution identity for the same physical history;
the firing sequence was proved first, not generated by the normal form.
The original sum is locally finite since its earliest arrival from time
t is 2t+c+1. Negative Laurent coefficients in the separated summands
cancel in their total. The full row is not reconstructed from A_c,B_c.

A fixed finite-width strip at the moving right edge is a finite union
of these lines by (C23). Its contribution has the form (C24). A finite
Laurent polynomial has finite support, and a fixed shift of R has only
O(log N) coefficients up to N. Therefore every such strip, despite
possibly containing infinitely many actual source firings, has

    at most C_D(1+log(N+2)) nonzero coefficients up to N>=0. (C25)

Here C_D is finite and may depend on the seed, strip width and relevant
finite drive prefix. This is a zero-density theorem, not an eventual
periodicity theorem.

### 12.3 Restoration attempt: the required correction is not sparse

Use the original zero seed and periodic drive 0111. From time 2 onward
the physical right edge exists, with N(t)=t-1. For every fixed D>=1 let
E_D(T) be the aggregate contribution of all actual sources after time 2
within depths 0..D-1 of that edge. By (C25), E_D has O_D(log N) support.
Let V(T) denote the aggregate of all actual r sources in (C11), and put
V_D=V+E_D, the remaining actual contribution. Section 9's independently
certified protected cap and exact Rule 90 boundary computation prove

    V(4k)=floor(log2 k) mod 2, k>=1, V(0)=0.

Thus V_D(4k) differs from this bit sequence in only O_D(log N) positions
k<N. At N=2^h, its number of ones differs by O_D(h) from
sum_(0<=i<h, i odd)2^i. Hence, for every fixed D,

    mean_(k<2^(2m)) V_D(4k) -> 2/3,
    mean_(k<2^(2m+1)) V_D(4k) -> 1/3.                      (C26)

In particular the remaining source projection is not eventually
periodic. No bounded moving-edge strip can carry the cancellation of
the positive-density boundary response in this already protected orbit.
The full masked physical response is still identically zero; (C26)
is not a counterexample to RP or a prize statement.

**Controlled hypothesis change.** Restrict the source aggregate to a
bounded moving-edge strip; its exact inclusion in the original history
is retained. This makes dyadic profile periods and the finite reduction
(C24) available. Restoration adds the omitted actual interactions.
Equation (C26) proves that their projected correction cannot be ignored,
bounded by a sparse error, or required to be eventually periodic.
Extending the finite strip theorem by simply dropping the restriction
is therefore invalid. It does not rule out a finite family of matching
schemas whose translations reach unbounded edge depth.

There is a second composition caution: (C24) may have negative powers.
For example the actual constant edge ray from seed 6 has
F=R^4/v=v^(-1)+v^(-3)+v^(-4)R, although its first arrival is at T=3.
Iterating R^2=1+v^(-1)R gives

    R^(2^a)/v = sum_(h=1)^a v^(-(2^a-2^h+1))
                  + v^(-2^a)R.

For M=2^a-1, a>=2, this edge-ray term has poles down to -M in A and
-(M+1) in B. Taking initial width M and top bits 011 in left-to-right
physical order realizes the actual ray of section 11.2. There is no
uniform nonnegative-power normalization of these terms. Before summing
separated A and B over infinitely many depths one must prove the sums
are locally finite, or supply a different exact summation rule. Finiteness
of each strip alone does not discharge that obligation.

**Selector control.** With f_lambda(a,b,c)=a+c+lambda*b*(1+c), the moving
edge increment in (C22) is u_(k-2)+lambda*u_(k-1)*(1+u_(k-2)). At lambda=0
it is u_(k-2); at lambda=1 it is the OR in (C22). Fixed-depth dyadic
periodicity and the walk algebra can hold in both systems without a
prize implication. The actual r transport, physical-source presence and
protected cap used in (C26) are Rule 30 inputs. Rule 90's nonperiodic
driven response from section 9 remains the control. No continuous
interpolation or independent-source assumption is used.

## 13. Current proof state C3 and panel provenance

**C3 / parent C2 — checkpoint superseded by C4 in section 17.**
Claim/scope sought: RP for every periodic drive and finite seed, using
compatible cancellation of the actual (C11) contribution terms.
Accepted premises: sections 7--10's proofs; the supplied note's audited
actual edge rays and dyadic packets; (C22)'s direct physical recurrence.
Map/transfer: retain the complete physical row, clock, source labels and
absolute-time generating coefficients. Removing a disjoint zero packet
preserves every observer value. A proved eventual periodic masked
aggregate would give RP and P1 by section 7.1; the restricted results
here give neither implication's missing hypothesis.
Proved delta: (C17), visible packets (C19)--(C20), the visible overlap
residue (C21), and the all-depth-quantified obstruction (C26).
First unresolved inference: compatible coverage and locally finite
composition at unbounded source depth, allowing seed-dependent periodic
visible regimes. Actual-mate availability and absence of repeated
occurrence use must both be proved; algebraic identities alone do not
supply them. Controls: original missing mate reproduced; packet union
has an actual nonperiodic visible residue; even the protected zero orbit
requires a nonperiodic deep source projection after every bounded strip.
Next executable obligation: construct a source-labeled packet selection
or exact parity-accounting rule reaching unbounded depths, prove its
composition is locally finite in physical observation time, and derive
a periodic **total masked** residue. Try to remove the finite-strip
restriction while retaining the correction in (C26), rather than counting
all firings or demanding periodicity of each projected component.

The panel transcript at
`/Users/davidcondrey/rule30-panels/2026-10-07/transcript.md` is source
material, not a closure certificate. Read for this branch: round 3
Lemma A/B (lines 564--608), round 5 Lemma J (1056--1078), and the final
scope statements. Its SHA-256 at intake is
`de14148df7fc43feb0c19a9bbf516ec1642f45707581f344acf8f8ff115a5b02`.
The left zero-wall update is T(a)_j=a_(j+1)+(a_j OR a_(j-1)), a_(-1)=0;
it is not the driven right update U_b. Triangularity
a_j(t)=a_(j+t)(0)+G_(j,t)(earlier cells) proves trace-prefix bijectivity.
Prescribing u=(phi_0,1,phi_1,1,...) therefore parametrizes the complete
survivor set, and T^2 acts there as the shift of phi. This verifies the
stated reformulation, not the absence of finite survivors or P1.
The panel's computations and unneeded fibre claims were not rerun here.
Its final summaries call w_0+2t_0+p the periodic-window length; Lemma B
itself gives endpoint w_0+2t_0+p-1 and length w_0+t_0+p. These should
not be conflated. No panel votes or check count is used as a premise.

Verification for this extension:

    uv run --offline --no-project python experiments/rule30/right-response-target/check_c2_source_packets.py

The receipt records independent full-row return annotations, walk-count
and series agreement, dyadic identities, the explicit zero-ray involution,
actual initial-edge matchings, and normal-form checks on physical rays.
The proofs establish the unrestricted statements; these finite checks
validate their implementations. One mistaken discovery assertion about
visibility of J_(4,1), and one omitted row-advance assignment in the first
checker draft, are explicitly recorded as corrected. RP, S3 and all
three prize statements remain open in this work. No catalog is modified,
and no commit, push or submission is made.

## 14. Actual endpoint lifetimes give disjoint source mates

All arithmetic in contribution identities is over F_2; walk-count identities
are over the integers. The physical row and drive continue to obey U_b.
Recall Q_j=x_j(1+x_(j+1)) and r=Q'+P Q. A Q endpoint is a one immediately
followed by a zero. If another one occurs to its right, let d>=2 be the
distance to the nearest such one. The following is an all-width, all-drive
lemma, not a fit to the two returns.

**Endpoint lifetime lemma.** If Q_j(t)=1 and d is finite, its advected
endpoint exists at j+m at time t+m for 0<=m<ell=floor(d/2), and disappears
at j+ell at time t+ell. At every intermediate time its nearest-one distance
is d-2m. An endpoint with no one to its right persists forever.

Proof: write the local gap as 1,0,...,0,1. For d>=4, the next row has a one
at j+1, zeros at j+2,...,j+d-2, and a one at j+d-1. The new gap is d-2.
These statements use only the cells in the displayed gap, so arbitrary
cells farther left, farther right, and the boundary cannot change them.
For d=3 the new cells j+1,j+2 are both one, so Q_(j+1)'=0. For d=2,
x_(j+1)'=1 XOR 1=0, again Q_(j+1)'=0. With an infinite zero gap, j+1
is one and every cell beyond it is zero. Iteration proves the assertion.

At site j in an update, compare (P Q)_j with Q_j'. The pairs (0,1), (1,0),
(1,1), (0,0) mean birth, death, persistence, absence respectively. Exactly
the first two have r_j=1. Label every initial endpoint, and label each new
birth by its actual occurrence (s,j). A birth occurs in Q at time s+1;
if its new gap is d, its unique actual death source is

    (s+ell,j+ell), ell=floor(d/2).                         (C27)

There is no intervening source on its characteristic. A death has a unique
preceding birth or initial token, not necessarily a later source. Distinct
labels cannot coalesce: their positions increase by one on persistence,
and a birth is allowed only where no old label persists. Thus these pairs
are disjoint on actual source occurrences, even across complete returns.
All interior births die. The sole exterior endpoint is either initial or
is born when a zero row first receives boundary bit one; it then persists.
An initial token at j with gap d dies at source (ell-1,j+ell).

This repairs the missing-mate diagnosis without inventing a firing.
In seed 56's return, death (2,4) belongs to birth (1,3), with gap 2 and
ell=1. Birth (9,11) belongs to death (10,12), also ell=1. In seed 8's
return, death (5,2) belongs to birth (4,1), and death (7,4) belongs to birth
(6,3). The original dyadic packets remain valid, but are not this canonical
partition. A packet may contain two deaths from different lifetimes.

**Exact map.** Augment the full finite word, explicit zero-exterior end
marker, drive clock and absolute time by these endpoint labels and their
initial gaps. Initialize labels at precisely the Q endpoints of the seed.
One augmented update performs U_b and the comparison above; it finishes
after finitely many endpoint operations, advances physical time by one,
and emits o_w=(1+w_j)(y mod 2). Forgetting labels and absolute time gives
pi into the original clocked domain, with

    pi(T(s))=D_w(pi(s)), O(s)=o_w(pi(s)).

This is a semiconjugacy on the reachable labelled domain. Keeping the row
makes reconstruction of the physical state immediate; there is no claimed
bijection or compressed predictor. A theorem about all labelled runs
transfers to the physical runs initialized this way.

### 14.1 A global path matching, with its exact residual

For j,ell>=1, set integer K(age,site)=0 at negative age. Partition the
positive-half-line walks from j+1 by their first left step. Walks beginning
with ell right steps correspond bijectively to walks from j+ell+1 with
ell fewer steps. Otherwise the first left step follows m<ell right steps;
deleting that prefix leaves a walk from j+m. Consequently

    K(A,j+1)=K(A-ell,j+ell+1)
                  + sum_(m=0)^(ell-1) K(A-m-1,j+m).       (C28)

Every inverse prepends the specified legal positive prefix. Applied to
(C27), this pairs every death path with a subset of the actual birth
paths. The unmatched paths give

    J_(s,j)+J_(s+ell,j+ell)
          = sum_(m=0)^(ell-1) v^(s+1+m) R^(j+m).          (C29)

These are precisely the emissions of the actual endpoint into the x
equation while it lives. Initial endpoints use the same identity with the
virtual time s=-1, representing the actual initial P Q term at j+1.
This initial term does not overlap an initial x term: Q_j=1 implies
x_(j+1)=0. An exterior token uses the infinite first-left-step identity.
The matching is globally disjoint by the token labels, and locally finite
at every observation time by the finite causal cone. It covers all actual
death paths, but it does not cancel the lifetime emissions. Reconstructing
those emissions is the exact reverse of Q advection, not a proof of RP.

### 14.2 Rank balance exposes regenerated credit

Define Phi(x)=sum floor(d/2) over interior endpoints, and I(x) to be their
number; both are zero for the zero row. Let C(x,b) be the sum of the
initial ranks of newly born interior endpoints in U_b(x). The gap lemma
gives the exact balance

    Phi(U_b(x))=Phi(x)-I(x)+C(x,b),
    0<=Phi(x)<=floor((width(x)-1)/2) for x nonzero.         (C30)

The gap intervals are disjoint inside the width, proving the upper bound.
Old positive ranks lose one on every step; dying rank-one tokens lose
one as well, and the new ranks are exactly C. There is no hidden credit.
For the protected zero-seed 0111 orbit of section 9, Phi at time 2 is zero.
Every phase-zero row from time 12 has at least two interior endpoints:
the certified core QA has endpoints at positions 2,4, and QB at 3,6,
strictly behind the physical right edge. Hence for N>=12,

    sum_(s=2)^(N-1) C(x(s),w(s)) >= 2 ceil((N-12)/4).      (C31)

This is an actual unbounded-credit witness in a run whose visible response
is identically zero. Neither raw endpoint rank nor a fixed initial-width
budget for these births proves termination. Harmless periodic response
must be allowed.

## 15. Every sufficiently late lifetime has a finite actual drive packet

This section specializes to drive 0111 with the stated phase origin.
Let u=v^2 and Z(u)=sum_(a>=0) u^(2^a), so Z^2+Z=u and Z(v^2)=vR(v).
Define polynomials over F_2[u] by

    A_0=1, B_0=0,
    A_(n+1)=u B_n, B_(n+1)=A_n+B_n.

Induction proves Z^n=A_n+B_n Z. For n>=1, A_n(0)=0 and B_n(0)=1;
for n>=2, the coefficient of u in A_n is one. Let an actual interior
birth (s,j) have lifetime ell. If s+j+1 is odd, both source contributions
have only odd output times and are masked. Otherwise assume s>=j-1,
put n=j+1 and h=(s-j+1)/2, and define

    D=(A_n+A_(n+ell))/u,
    E=(B_n+B_(n+ell))/u.

D,E are polynomials and D(0)=0. If Pi_2 keeps the even output times
and replaces v^(2r) by u^r, the exact pair identity is

    Pi_2(J_(s,j)+J_(s+ell,j+ell))=u^h(D+E Z).             (C32)

Proof: both source terms have common factor v^(s-n), so their sum is
u^(h-1)(Z^n+Z^(n+ell)). The stated constant and linear coefficients
permit division by u, including when h=0.

Every monomial u^r Z in u^h E Z equals Pi_2(B_(2r+1)), an actual odd
boundary occurrence (all odd bits of 0111 are one). The remaining
monomials u^r of u^h D are pulses at T=2r. Pulses at T=2 mod 4 are
masked. For T=0 mod 4, add actual boundary occurrence B_(T-1): its
first arrival is T, and every later arrival T+2^a-2 (a>=2) is 2 mod 4.
Thus its visible contribution is precisely that one pulse.

XOR repeated occurrences within this construction. It produces a finite
set beta(s,j,ell) of actual drive bits such that

    Pi_4(J_(s,j)+J_(s+ell,j+ell)
                          + sum_(t in beta) B_t)=0,       (C33)
    s-j+2 <= t <= s+ell, t odd, for every t in beta.       (C34)

Here Pi_4 keeps exactly the visible phase-zero times. The lower bound
uses h>=0 and D(0)=0. The upper bound follows from
deg A_n<=floor(n/2), deg B_n<=floor((n-1)/2). This is a finite schema
on actual births and their proved actual deaths, including arbitrarily
large gaps. It does not posit the death displacement to be dyadic.

**Single-drive repair.** Seed 63 at time zero under 0111 has U_0(63)=65,
giving wall birth (0,1) with gap 6 and actual death (3,4). Adding B_3
alone leaves visible ones exactly at T=4,8,16,..., an infinite nonperiodic
residue. Equation (C33) uses beta={1,3}, and cancels it. The full physical
seed-63 orbit enters the certified cap at time 24, row 1070962852; its
eventual visible response is zero. The isolated nonperiodic residue
therefore cannot be required to reflect the total physical response.

**Shared-drive accounting.** In the actual seed-16383 orbit, birth (0,1)
has gap 14, death (7,8), and beta={1,3,7}. Birth (6,1) has gap 2, death
(7,2), and beta={7}. Their source pairs are disjoint; their drive packet
must be {1,3} by XOR, since bit 7 is claimed twice. Counting it once
leaves a visible pulse at T=8. The physical rows at times 0,6,7 are
16383,980520,1184621, respectively.

**A genuine infinite composition obstruction and repair.** Seed 5,
with boundary prefix w(0)=0 and arbitrary continuation, has the actual
ray r_(s+1)(s)=1 for all s>=0. In the edge recurrence (C22), u_1=s mod 2,
u_2=1+(s mod 2), and u_3=s mod 2 from its entry at time 1; the site-1
boundary correction verifies s=0. These imply the stated ray. Its births
are (2m,2m+1), all with gap 2 and lifetime one. In (C32), n=2m+2 and
h=0. The coefficient of u in B_n is (n-2) mod 2 for n>=2, so E(0)=1.
Every such packet claims the same actual B_1. Infinite parity at that
occurrence is undefined. Finite packets alone do not prove infinite
composability.

The whole actual ray nevertheless has a compatible matching:

    sum_(s>=0) J_(s,s+1)=R^2/(1+vR)=R^3/v.               (C35)

This cancels the actual initial z_3=1 by the integer first-left-step
bijection. Sources and initial term occur in the same row history. This
repairs this ray without resampling a tail or reusing a drive occurrence.
Section 16 gives another, universal locally finite composition choice.

**Return to other drives.** The gap and path lemmas hold for all drives;
(C33) uses the actual odd ones and the phase-2 mask of 0111. Under drive
0011, seed 63 still has birth (0,1), gap 6 and death (3,4), but B_1 is
absent. Pair plus actual B_3 has the same unmasked lacunary residue as
above. This defeats transferring this packet by drive-independent masks,
not RP for 0011. Rotating the drive and the absolute-time indexing gives
the corresponding shifted theorem for rotations of 0111 only. Removing
the actual-drive restriction remains a separate transfer obligation.

## 16. A logarithmically growing front and locally finite deep composition

### 16.1 Polynomial support controls a growing front

Let f(n) be the number of monomials in B_n. Substituting Z and Z+1 in
the same normal form gives B_n=Z^n+(Z+1)^n. Frobenius and Z^2+Z=u give

    B_(2n)=B_n^2,
    B_(2n+1)=B_(n+1)^2+u B_n^2.

The second expression has disjoint even and odd powers, so
f(0)=0, f(1)=1, f(2n)=f(n), f(2n+1)=f(n)+f(n+1). The adjacent-pair
tree maps (a,b) to (a,a+b) and (a+b,b), starting at (0,1). At depth h,
the smaller coordinate is at most Fibonacci F_h and the larger at most
F_(h+1): each child has smaller coordinate at most the old larger one
and larger coordinate equal to the old sum. These pairs enumerate
(f(n),f(n+1)) for 0<=n<2^h, so max_(n<2^h) f(n)<=F_(h+1). Since
F_(h+1)<=phi^h and phi^4=3phi+2<8,

    f(n)<=2(n+1)^(3/4), |A_n|=f(n-1), n>=1.             (C36)

The same polynomials reduce q^n, q=vR, with u replaced by v^2.
Thus v^a q^n has at most 4(n+1)^(3/4) monomials in its Laurent normal
form A(v)+B(v)R. When n=O(N) and |a|=O(N), every shifted R has
O(log(N+2)) nonnegative coefficients up to N. This proves a uniform
O(N^(3/4) log(N+2)) bound for one such term, even when the two normal
form parts separately have negative powers. In particular it bounds any
single actual source whose first arrival is at most N: use n=j+1<=N
and a=s-j-1, |a|<=N.

For a nonzero initial seed of width M, let edge depth k>=1 correspond to
source j=M+s-k. Set T_k=2^(8k). This exceeds the physical-entry and
period-onset times in (C23). From T_k the actual source sequence rho
on this characteristic has period D_k=2^(k+1). Its entire tail has the
exact expression

    v^(-c-1-2D_k) sum_(a=0)^(D_k-1)
         rho(T_k+a) q^(T_k+c+1+a+D_k), c=M-k.             (C37)

This is (C24)'s geometric series, including elapsed time. Up to observation
N, only k<=floor(log2(N)/8) can contribute. Their total number of summands
is at most 4N^(1/8); their exponents are O_M(N). Equation (C36) therefore
bounds the aggregate support by O_M(N^(7/8) log(N+2)).

Now retain precisely the full birth-death pairs whose births on depth k
occur at s>=T_k. The actual r tail differs from these pairs by at most
one crossing death on each characteristic: the unique token born before
T_k and still alive there. A birth's gap is at most k+1, because its new
row's right edge is M+s+1; its lifetime is at most floor((k+1)/2).
Consequently any such crossing death is within O(k) of T_k. At most
O(log(N+2)) of them can reach observation N, and each has the single-source
bound above. Hence the retained **front-born pair** aggregate has

    O_M(N^(7/8) (log(N+2))^2)=o(N) support up to N.        (C38)

For the zero seed under 0111, the row is nonzero from time 2, with edge
s-1. Use M=-1 in the absolute-clock formulas and retain the finite
prelude separately. The same proof and estimate apply. This is a
controlled removal of the fixed-strip hypothesis in (C25); it remains
a density statement, not eventual periodicity. Contributions at depths
growing faster than this front are not omitted from the next theorem.

### 16.2 Universal deep-episode composition at this wall

For each finite seed under 0111 use M as above. Divide all interior
birth-death pairs into front births s>=T_k and deep births s<T_k, where
k=M+s-j>=1. A deep pair with k>=M-1 has s>=j-1 and admits (C33) if it
has even output parity; pairs of odd output parity are already masked.
The finitely many depths 1<=k<M-1 have finitely many deep births. Retain
these exceptions, the finite initial terms and initial-token deaths, and
the possible exterior birth separately.

Let alpha_y(t) be the parity of claims to actual boundary occurrence t
by all normalized deep pairs. This parity is defined by a **finite** set
for every t: (C34) implies k<=t+M-2, and at each such depth s<T_k.
In particular alpha_y(t)=0 whenever w(t)=0. Before any fixed observation
N, only finitely many of these finite packets have a boundary occurrence
at t<N. Packets without such a drive claim have zero visible contribution
before N by (C33). Thus the infinite packet sum can be composed without
an undefined infinite XOR, including cases such as (C35).

If K is the parity walk kernel of (C11), the following exact all-time
decomposition results:

    h_y^(0111)(T)
       =(1+w(T)) sum_(0<=t<T) (w(t)+alpha_y(t))
                                      K(T-t-1,1)
         + epsilon_y(T),
    #{0<=T<=N: epsilon_y(T)=1}
                       =O_y(N^(7/8) (log(N+2))^2).       (C39)

Proof: partition the actual source labels as above, replace every deep
pair by its actual drive packet using the now justified locally finite
sum, and use (C38) for the front pairs. Each of the finitely many remaining
initial/source terms is a Laurent polynomial plus a Laurent polynomial
times R, hence has O_y(log(N+2)) support. Masking cannot increase support.
This accounts for all physical contributions; w+alpha is the subset of
actual drive occurrences left by parity, not an independently sampled
drive. The definition of alpha uses actual gap-labelled births, not
the desired future response. It is finite but may be very expensive:
no algorithmic complexity or P3 conclusion is claimed.

The original seed-5 foldback counterexample is avoided by the finite
time bound at each depth, not by declaring its infinite old-drive parity.
The threshold 2^(8k) makes two proved properties coexist: front-pair
projection has zero density, and deep claims to each actual drive are
finite. It does not prove that epsilon is eventually zero or periodic.
Indeed the actual constant source rays already supply infinite sparse
nonperiodic contributions. Nor is alpha's eventual periodicity assumed.
The modified drive may need to cancel precisely that sparse residual.

### 16.3 A proved drive-family extension and its restoration test

The parameterized feature used in (C33) is

    w(4m+1)=w(4m+2)=w(4m+3)=1 for every m>=0;             (C40)

the bits w(4m) may be arbitrary. Odd boundary occurrences are available,
all times 2 mod 4 are masked, and zero phases are a subset of 4Z. Therefore
every packet constructed in section 15 still has zero visible projection
on the actual drive. No source-occurrence assumption is imported from
0111: source labels and gaps are recomputed from the new physical run.
All moving-edge and lifetime lemmas hold for arbitrary boundary drives.
For seed zero, if w(0)=1 the right edge is t from time 1 (effective M=0);
otherwise it is t-1 from time 2 (M=-1). Consequently the proof of (C39)
holds unchanged for every drive satisfying (C40), even if it is not
periodic, with its actual w, alpha and epsilon. The bound is uniform over
such drives for a fixed seed: every exception count is bounded by the
fixed finite seed width and the chosen depth thresholds.

This is a universal partial theorem on a larger domain, transferring
back to 0111. For periodic drives it includes all words formed from
blocks b111, b in {0,1}, not all words of period four. A rotation is handled
by retaining the finite prefix and restarting at the corresponding
zero-phase origin with its actual finite row. It still proves neither
RP on this family nor eventual zero, and does not cover a zero at an
additional phase, such as drive 0011.

**Actual restoration witness for the stronger zero target.** Starting
from zero, the drive whose phase-zero block bits are

    0,0,1,0,0,0,0 repeated

has complete macro rows through time 24

    0,6,100,1634,25614,420968,6609549.

At time 24 its boundary bit is zero and its first right cell is one.
Thus its visible response at that time is one. This refutes extending
the zero-seed identity h=0 from 0111 to (C40). It does not refute eventual
periodicity, whose transient is seed- and drive-dependent. The former
26-state cap is not invariant under both block choices: prefix 106 with
zero exterior goes to prefix 1706 under 1111, outside that cap.
Both failures retain one compatible complete physical history; no
independent exterior is inserted between blocks. The (C39) decomposition
remains valid and allows this actual visible pulse.

## 17. Current proof state C4 and verification

**C4 / parent C3 — live P1 frontier, partial compatible composition.**
Exact claim proved: for every finite right seed driven by phase-fixed
0111, (C27)--(C39) hold, including actual disjoint source mates, finite
actual drive packets, locally finite deep composition, and the stated
zero-density front bound; (C39) extends to the drives in (C40). Sought:
eventually periodic total h for this
word family, then a justified extension to arbitrary periodic drives.
Accepted premises: sections 7--12's physical identities and protected
cap; sections 14--16's written proofs. The supplied C2 note is preserved
separately; the new lifetime mechanism is derived from the original rule.
Map/transfer: labelled-state semiconjugacy of section 14, and exact linear
projection of labelled physical contributions. An eventual-periodicity
theorem for the total original visible response, for all periodic w,
would imply P1 by section 7.1; (C39) alone does not do so.
Proved delta: actual source coverage into unique lifetimes; finite
non-dyadic drive packet normalization; (C38)'s growing-front estimate;
(C39)'s finite parity rule at every actual boundary occurrence. Section
11.4 adds the actual visible three-source packet, exact individual
projection formulas and provenance controls; the absent dyadic mate
does not obstruct this wall's visible coverage.
First unresolved inference: control the **total** modified-boundary
projection plus epsilon in (C39) to an eventual periodic response. Sparse
errors can produce infinitely many period defects. A proof of periodicity
of a component alone would not close this inference.
Controls: (C31)'s regenerated credit; seed 63's failed single-drive mate;
seed 16383's shared actual drive; seed 5's infinite old-drive claims;
the absent B_1 under 0011; the actual nonzero response in (C40)'s periodic
zero-seed witness. No one of these refutes RP or a prize statement.
Next executable obligation: derive a compatible relation for the
gap-polynomial packet loads at increasing depths, including the front
residual, and prove eventual periodicity of their masked **sum**. A new
potential must allow the regenerated births in (C31); a new composition
must resolve (C35) rather than taking infinite parity at an occurrence.

**Selector control and the first rule-dependent step.** For both selectors
define r^lambda=Q'+P Q on the actual physical row. Directly expanding
z=x+P Q gives

    z'=A z+w e_1+(1+lambda)Q+P r^lambda.

At lambda=1 the extra Q term vanishes, giving (C11); at lambda=0 it
remains. The gap lifetime and path algebra may hold for Rule 90 too,
but replacing its observer by (C11) would drop that actual term. This
is the precise failed transfer, so none of (C39)'s claims establishes
Rule 90's false RP or P1 analogue.

**Opposite-conjecture test.** A finite-seed counterexample at this wall
would have to retain infinitely many period defects in the total (C39)
after the exact lifetime and drive cancellations. Trying to build one
from the unbounded all-one seed family starts with the genuine wall
birth: U_0(2^M-1)=2^M+1, gap M, lifetime floor(M/2). The seed-63 member
has a nonperiodic isolated source-plus-death-drive projection, but its
full orbit reaches the proved cap. The candidate construction fails
when it discards the actual B_1 contribution and other physical terms.
Likewise seed 5's infinite ray cancels an actual initial term by (C35).
Neither arbitrarily large gaps nor an infinite actual firing ray supplies
an infinite visible counterexample; no compactness over varying finite
seeds is invoked. The opposite construction remains open as well.

The suggested transfer note was found at
`/Volumes/A/posme-draft/analysis/research-transfer-2026.md` (the supplied
`popsme-draft` path is absent). Its reverse-transfer discussion motivates
checking regeneration, congruence and charged construction; it provides
no additional closing theorem. Its external cryptographic claims are not
premises here. The growth/rank balance (C30)--(C31) supplies the actual
regeneration test for this mechanism. No PoSME files were modified.

Verification:

    uv run --offline --no-project python experiments/rule30/right-response-target/check_c2_endpoint_lifetimes.py

The durable receipt is `c2_endpoint_lifetime_checks.json`. It independently
compares truth-table and packed physical updates, verifies local gap
lifetimes with arbitrary tested exteriors, tracks every source event in
the recorded histories, checks integer walk partitions and explicit path
bijections, and compares polynomial normalization with direct truncated
walk series. Stern support and selector identities are checked separately.
The periodic-tail normal forms and their crossing-token partition are
checked on physical rows at post-onset cutoffs; the extended-drive witness
retains every single-update row. The checksum in the receipt identifies
the checker actually executed.
Finite verification validates these implementations; the quantified
growing-front and composition statements rely on the written proofs,
not on a finite census. RP, S3 and all three prize statements remain open.

## 18. User-directed P3 regeneration frontier D1

The later user request explicitly targets the fixed-rate actual-orbit
decoder and charged regeneration. Continue D1 for that request while
retaining C4; there are two live nodes, not three new names for RP.
The canonical D1 proof and first unproved inference are in
`../../../docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md`,
sections 5--9 (path relative to this directory).

**D1 / parent regeneration transfer — live, partial.**
Claim sought: P_(2k)>P_k for the actual itinerary seed zero at every k,
an efficient decoder, and a uniform exact sublinear center-query algorithm
with all construction and reconstruction charged. Accepted premises:
the original period criterion, the itinerary conjugacy, and the supplied
Newton/OR support identities after reading their original derivations.
Map/transfer: full singleton row <-> time-indexed C row via its rightmost
one, then the isometric Phi coding; prefix decoder direction is fine
doubled-time data to coarse half-time data. The branch-indexed reverse
lift below is a separate paid construction.
Delta, refined 2026-10-08: the executable regeneration routine uses O(k) bits and
O(kP_(2k)) bit work, discovers P_(2k), tests its own rate condition, and
retains no period table. A lower-period gate test uses O(kP_k) work and
O(k) storage and returns the first nonfixed depth when the gate holds.
The arbitrary-seed rate extension is refuted by physical seed 2; low bits
00/11 repair the first doubling but fail later for finite seed 372, whose
four- and eight-digit periods both equal 32. This is a changed-source
failure, not a collision on the actual zero orbit.
Actual Newton pairs of degrees (63,63) have different next degrees,
refuting degree-only summary congruence on the same physical orbit.
An exact three-bit affine group summarizes one driven pair and gives
its precise period-extension factor; actual length-two intervals at
times 4 and 16 refute its transfer to a nested parent despite identical
four-bit entry states. Their full physical rows are in the D1 receipt.
An exact fourteen-bit four-column action separates that witness, composes
by substitution, and has a uniform O(mP_m)-work, O(m)-space actual-return
construction without a period table. It fails at the next nesting:
actual length-sixteen intervals at times 14 and 42 have the same action
and six-bit entry state but different third-pair outputs. All 34 complete
rows are independently checked against physical Rule 30.
Canonical section 8.4 now supplies a scalable three-letter trace congruence:
the physical driver letters (1,0) and (1,1) have the same pair action,
and equal quotient words preserve every nested pair trajectory. A shared
word grammar retains intermediate traces under exact four-state
transduction, separating the times-14/42 witness after regenerating its
period-eight actual source. It discovers actual prefix periods by the
successive zero-entry return factors, with at most 4g+3 new rules per
extension of a g-rule source. Its charged multitape construction costs
O(d^2 S B log(S+1)) work and O(SB) storage, where S includes all source
rule counts and B includes lengths and addresses; actual S is not proved
small. Existing-grammar selected physical-bit and center readout is exact
and charges directory access and the binary clock. Center construction
still requires ceil(n/2) spatial layers in this routine. Actual interval
grammars use O(H+log(L+1)) additional rules after source construction.
The fine-to-coarse decoder has exactly P_(2k)/(2P_k) fine prefixes per
coarse prefix when its rate condition holds. An explicit branch index
gives a uniform exact selected-digit lift in O(kP_(2k)) work and O(k)
storage; the actual k=1 fiber already has differing selected digits.
The branch can be read from a supplied clock after paid period discovery.
The later geometric/boundary/folding/wave/pruning suggestions are recorded
in canonical section 8.3 as exact encoding, congruence and readout tests.
An injective chart transports the same primitive prefix periods; a lossy
history representation must separate the actual nested witnesses. No
cryptographic-security or sequential-irreducibility premise is adopted.
Canonical section 8.5 performs the requested counterfactual completion:
even provisionally granting the all-k gate leaves the existing center
constructor's linear spatial-layer count. Removing the known onset and
completing the prefix output gives an exact four-state post-update
operator F_3 and the unconditional formula
bit_((n-1) mod 2)(f_(F_3^(ceil(n/2)-2)(v_(floor(n/2))))(3)), n>=3,
where v_L is the length-L alternating prefix 020202... . Initialization,
power calls, lengths, memo directories, storage access and readout are
charged. One-letter powers have a proved two-cycle shortcut; the actual
growing center window has no sublinear construction bound. Exact
half-time wiring reads one/two adjacent fine itinerary digits and still
requires linear precision. A diagonal-specific two-digit/modulus-8
observer fails at center clocks 55/87; its four-digit/modulus-16 repair
fails at 487/551, all compared with complete physical singleton rows.
The next closing construction is to power this growing alternating
window sublinearly or to find a richer diagonal lift closed under
recursive halving. The original all-k return gate remains separate and
unproved; this alternative center formula needs no provisional gate.
First unresolved inference: force the next power-time Newton coefficient
within the exact return-valuation bound at every depth. Efficient growing
summary construction and sublinear selected-center reconstruction remain
further gates; the exact lift does not improve its period-sized work.
Controls: all costs refer to this explicit-prefix algorithm, not a lower
bound on alternatives; Rule 90 has different root clocks and no OR product.
Next executable obligation: force a nonfixed actual return within depths
k,...,2k-1, now using the exact trace/action recurrence if useful. The
scalable grammar separates the third-pair witness and supplies paid
regeneration and selected readout, but no theorem bounds its actual
growing size or skips the spatial layers needed for a sublinear center
construction. Those remain separate obligations.
Reopen a failed summary only after changing it to separate its
recorded actual contexts.

Verification: `uv run --offline --no-project python experiments/rule30/p3-regeneration-transfer/check.py`.
Its independent physical/finite-difference receipt is
`../p3-regeneration-transfer/verification.json`. Six bounded decoder depths
are checked, together with 5456 four-column truth-table cases, six
regenerated two-depth return factors, six lower-period gate certificates,
and 128 selected-digit lift cases. The new trace implementation additionally
passes 21824 six-column truth-table cases, 1593 composition seams, 288
physical interval cases, 13050 selected pair phases, 141 directed binary
clocks, and centers through time 32. Independent scalar physical prefixes
certify its periods and gate witnesses through k=16; no all-depth
inequality is inferred. Through depth 16 it retains 2004 grammar rules
and 2616 transductions; these are bounded counts, not an asymptotic claim.
The wider legacy valuation measurement was read and was not rerun.
No prize, source catalog, commit, push or submission is claimed.
