# Mask coordinates: exact coding and two-sided finite-origin compatibility

Date: 2026-09-25. **LE, R1, BWH+ / PSI, and P1 remain open.**

The mask Z=(1+C)R is sufficient boundary information for the left half.
For fixed C it also bijectively encodes the entire initial left half,
with one new mask bit per initial-left bit. Finite-origin admissibility
requires that this code come from finite seeds on both sides of the
prescribed center. The construction below states those two requirements
separately and gives an exact gluing criterion.

The proofs are elementary consequences of left permutivity. Their
purpose is to delimit a proposed induction, not to claim discovery of
triangular reconstruction. The [inverse-trace report](../../../docs/rule30/RESULTS-other/RESULTS-inverse-trace.md),
[boundary coding theorem](../../../docs/rule30/RESULTS-other/RESULTS-boundary-ensemble-transfer-obstruction.md),
and [period-two halving theorem](../p1-period2-invariant/RESULTS-FORWARD-HALVING-LEMMA.md)
already establish closely related codings. No retained experiment is rerun.

## 1. A triangular bijection between masks and initial left rows

Fix an arbitrary binary sequence C indexed by t>=0. Initially allow Z
to be any binary sequence, without imposing C_t Z_t=0. All additions
below are XOR, and products are Boolean AND. Define

    A_0=C,                         A_1=sigma C+C+Z,
    A_k=sigma A_{k-1}+A_{k-1}+A_{k-2}+A_{k-1}A_{k-2}, k>=2.

Put B_k=A_k(0), k>=1, and write Theta_C(Z)=B.

**Mask coding theorem.** For every k>=1 and t>=0 there is a Boolean
function P_k such that

    A_k(t)=Z_{t+k-1}
           +P_k(C_t,...,C_{t+k}; Z_t,...,Z_{t+k-2}).           (1)

The Z-list after the semicolon is empty for k=1. Consequently
Theta_C is a bijection between all binary mask sequences and all
binary initial-left sequences. At every n, it induces a bijection

    (Z_0,...,Z_{n-1}) <-> (B_1,...,B_n).                      (2)

**Proof.** For k=1, P_1=C_t+C_{t+1}. For k=2, the only occurrence
of Z_{t+1} is in A_1(t+1), with coefficient one; A_1(t) and A_0(t)
use no such bit. For the general induction step, only A_{k-1}(t+1)
contains the newest bit Z_{t+k-1}, again with coefficient one. All
other terms stop at Z_{t+k-2}. Thus (1) holds. Given B_1,...,B_n,
solve successively for Z_0,...,Z_{n-1}. These unique finite inverses
are compatible as n grows, proving the infinite bijection. QED.

In particular, if Z and Z' first differ at time tau, their initial
left rows first differ at depth tau+1. Conversely, a nearest initial
left discrepancy at depth k forces the first mask discrepancy at
time k-1. Thus this coding preserves common-prefix length after the
index shift. It does not contract discrepancies. The older inverse
report's earliest-defect argument is the same mechanism in columns.

Now impose the necessary mask condition C_t Z_t=0. For a fixed
center prefix C_0,...,C_n, the number of length-n initial-left
prefixes whose forced masks obey this condition at 0<=t<n is exactly

    2^{#{0<=t<n : C_t=0}}.                                   (3)

Indeed, each center-one phase forces Z_t=0, and each zero phase
allows either bit; apply (2). This is a count of prefix compatibility,
not of finite rows realizing the complete center trace. It supplies
neither a finite zero-tail completion nor a compatible right seed.
For alternating C it recovers the controllable-phase freedom behind
the existing forward halving lemma; the free phase remains unbounded
by this argument.

## 2. Finite-origin masks are an intersection of two driven images

Let Fin denote the eventually-zero one-sided binary sequences. For
B in Fin, evolve the negative half-line from x_{-k}(0)=B_k, k>=1,
using the prescribed C_t at site zero as its right boundary. Denote
its boundary-adjacent output by ell_B^C(t)=x_{-1}(t), and define

    alpha_C(B)_t=C_{t+1}+C_t+ell_B^C(t).                      (4)

Likewise, for P in Fin, evolve the positive half-line from x_i(0)=P_i,
i>=1, using C_t as its left boundary. Let r_P^C(t)=x_1(t), and put

    beta_C(P)_t=(1+C_t)r_P^C(t).                              (5)

Both driven evolutions are well-defined, whether or not the prescribed
center C can be realized in a full diagram.

**Two-sided compatibility theorem.** The finite row with left seed B,
center C_0, and right seed P has full center trace C if and only if

    alpha_C(B)=beta_C(P).                                    (6)

**Proof.** The negative and positive halves already satisfy their
respective Rule 30 updates. The only unchecked cell is zero. Its
update is correct at every time precisely when

    C_{t+1}=ell_B^C(t)+C_t+(1+C_t)r_P^C(t),

which is exactly (6). Gluing the two driven diagrams then gives a
full Rule 30 diagram; deterministic forward uniqueness identifies it
with the stated finite row. Necessity follows by restricting that
diagram to its two halves. QED.

Moreover alpha_C is the inverse of Theta_C on all binary left rows,
not just finite ones. Indeed the reconstructed columns satisfy

    A_k(t+1)=A_{k+1}(t)+(A_k(t) OR A_{k-1}(t)), k>=1,

and have initial row B and boundary C. They are therefore the unique
driven negative-half evolution from B. This also proves directly that
two admissible masks agree exactly when their initial negative halves
agree, for fixed C.

For C_0=1 the complete finite-origin mask set is consequently

    M_C=alpha_C(Fin) intersect beta_C(Fin).                   (7)

Nonzeroness of the glued row is then automatic. In general C_0 may
be zero and the all-zero glued row must be excluded. The map alpha
is injective; beta need not be, as the retained exact right-tail
trace collisions demonstrate. These are ordinary images of driven
systems, not assertions that either image is regular or decidable.

**Control: left reconstruction and the mask condition do not suffice.**
Take C=0 forever. For the finite left seed with its sole one at -1,
the driven left-neighbor prefix is 110; for its sole one at -2, that
prefix is 010. Thus their alpha masks have those respective prefixes.
Both satisfy C Z=0 at every time, both reconstruct finite initial
left rows, and their initial left edges differ.

Neither mask lies in beta_C(Fin), or even in beta_C of arbitrary
right rows: with a zero center, the right neighbor satisfies

    r(t+1)=r(t) OR x_2(t),

so it cannot decrease from one to zero. Both displayed masks do.
This is an exact two-step local calculation, not an LE counterexample
or an experiment on longer center prefixes. It proves that an induction
using only the reconstructed left columns, finite left support, and
C Z=0 has discarded an essential admissibility condition.

## 3. The edge functional and the remaining separation statement

For an admissible pair (C,Z), include B_0=C_0 in the initial-left list.
If S={k>=0:B_k=1} is nonempty, its initial left edge is

    L(C,Z)=-max S.                                           (8)

This is the farthest one to the left, or the largest nonzero depth k.
If S is empty, the entire nonzero finite row initially lies right of
zero, and instead

    L(C,Z)=min{t>=1:C_t=1}.                                  (9)

The left edge advances one cell left per step, so it first reaches
zero exactly at that time. Formula (8) alone misses this case.

For C_0=1, partition Fin by the edge depth: E_0 contains just the
zero left seed; for m>=1, E_m consists of B with B_m=1 and B_k=0
for all k>m. Set

    M_{C,m}=alpha_C(E_m) intersect beta_C(Fin).               (10)

Then LE for such C is exactly the statement that at most one m has
M_{C,m} nonempty. Equivalently, the two driven images may meet in
many masks, but only at one initial-left support depth.

Restricting the full LE test to C_0=1 loses no counterexample. Every
nonzero finite row has infinitely many center ones: if its center
were eventually zero, its right neighbor would be eventually
constant by the monotonicity above, and left reconstruction would
give two adjacent eventually constant columns, contradicting the
established moving-left-edge obstruction. For any hypothetical
equal-trace pair with unequal edges, shift both rows to a common
center-one time. Their unequal edges remain unequal under that
time shift, so they would violate (10).

Equation (10) makes the admissibility requirement constructive, but
is still LE, not a weaker new induction target. Induction proving
(1) or (2) does not prove (10): both sides' all-time finite-origin
requirements remain in the intersection.

## 4. A closed conditional case and the existing obstruction beyond it

**Tail-agreement corollary.** If two nonzero finite rows have the same
center trace and their masks eventually agree, their initial left
edges are equal.

**Proof.** If Z_t=Z'_t for t>=T, then A_0 and A_1 agree for t>=T.
Induction on depth in the column recurrence gives A_k(t)=A'_k(t)
for every k and every t>=T, with the same onset T at every depth.
Choose a later time when both advancing left edges lie at or left
of zero. Equality of the negative halves and center gives equality
of their edges then. Both edges have moved by the same amount from
their initial positions. QED.

This corollary is already implicit in the stronger
[marked-pair mismatch bound](../p1-period2-invariant/RESULTS-PAIRED-TRACE-RANK-DOMAIN.md).
Specifically, if an equal-trace pair had unequal edges and
a=min(L_x,L_z), its E=Z+Z' would satisfy

    sum_{T<=t<2T-a} E_t >= 1,  T>=max(0,a+1).                 (11)

That bound and its logarithmic count are retained, not rederived as
new progress. The unresolved LE case has infinitely many mask
differences consistent with (11); no incompatible upper bound is known.

For R1, the masked statement is exactly

    C eventually periodic => Z eventually periodic

on the specified finite-origin class. If both were periodic, A_1
would be periodic, contradicting the adjacent-column theorem. Thus
this implication can hold only by excluding the periodic-C premise;
it is the existing P1-equivalent obligation. It has not become easier
merely because R has been replaced by Z. The remaining finite-origin
intersection in (7) is the constraint a successful argument must use.

No open reduction-ladder node closes here. The new entries record the
mask version of triangular coding and the exact gluing criterion,
with their scope controls, as supporting results only.

The [local control checker](mask_fiber_controls.py) verifies only the
two two-step zero-drive calculations in section 2. The all-length
coding, gluing theorem, and conditional edge equality are written
proofs, not conclusions extrapolated from these controls.
