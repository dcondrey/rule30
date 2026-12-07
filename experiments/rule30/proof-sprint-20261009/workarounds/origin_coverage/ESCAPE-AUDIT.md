# Escape audit: recurrent long birth gaps are necessary

2026-10-12. Outcome C. Every hypothetical singleton trajectory with center
0011 forever must have infinitely many successive response-birth gaps of
at least nine blocks. A complete finite certificate proves the stronger
conditional statement for arbitrary right half-lines: infinitely many
births with eventually all gaps at most eight force eventual head period
seven or eight. The remaining bounded and unbounded gap classes are
specified below, with attempted constructions in each.

## 1. Construction attempt, before exclusion

Try a growing-delay pulse generator with

    b_n=9*2^n-8, n>=0,
    e_k=1 iff k=b_n or k=b_n+1 for some n.

Births are at 1,10,28,64,... . Infinitely many two-block pulses separated
by unbounded zero-runs make this sequence aperiodic. Realizing its clock
inside Rule 30, rather than feeding its bits into Rule 30, requires the
complete birth rows S_n to satisfy the first return equation

    S_(n+1)=G^(9*2^n)(S_n),
    head(G^j(S_n))=1 for j=0,1 and 0 for 2<=j<9*2^n,
    head(S_(n+1))=1.

One initial S_0 must determine every later row. This is a concrete
construction specification, not an assertion that such S_0 exists. The
search below implements its finite prefixes using one initial row and
all intervening updates, with no later tail choices.

## 2. Independently established semantics

The rule and complete right-half update are

    F(x)(j)=x(j-1) XOR (x(j) OR x(j+1)),
    B_c(R)=((R<<1) OR c) XOR (R OR (R>>1)),
    G=B_1 o B_1 o B_0 o B_0.

Bit j-1 of R is cell j. Integer updates preserve the entire growing row
with zero exterior. For an arbitrary singleton onset r, the only allowed
initial right row is

    W_0=1,
    W_(t+1)=(W_t<<2) XOR ((W_t<<1) OR W_t),
    Y_r=W_r>>(r+1),     R_k=G^k(Y_r).

Bit i of W_t is physical cell i-t. Its center bit must equal c(0)=0,
where c(s)=0011[s mod 4]. The imposed center is not assumed to be the
actual center merely because the right seed is correct.

Let rho(s) be the legally driven first right column. The unique inverse
left columns, at distances j from the center, obey

    z_0(s)=c(s),
    z_1(s)=c(s+1) XOR (c(s) OR rho(s)),
    z_j(s)=z_(j-1)(s+1) XOR (z_(j-1)(s) OR z_(j-2)(s)), j>=2.

Exact origin requires z_j(0)=X_r(-j) for every j>=1, including zero for
j>r, as well as R_0=Y_r and the correct center. These conditions are also
sufficient: on every finite dependency cone the reconstructed array
obeys F and agrees with the singleton onset row. Forward uniqueness
identifies that cone with the actual orbit. Both halves and every
inverse-origin equation refer to the same W_r.

A0={R:R mod 4 !=0} is invariant under G. The exhaustive local calculation
in section 3 verifies invariance for every exterior. Inside A0, the first
column in one block is (e,1,1,0), so the masked response is (e,1,0,0).
Indeed the first zero-driven update gives x1'=x1 OR x2=1, the next gives
x1''=1, and the first one-driven update gives x1'''=0. A birth is
e_(b-1)=0,e_b=1; every birth row has low three bits 111, also independently
verified by the complete local calculation.

For reference, the origin clock is C=floor((r+7)/4). A constant head on
[a,2a+C] supplies the period-four bridge below. Hence a compatible future
must change its head by 2a+C. It must enter A0 by J<=C: otherwise its
masked response is zero on enough initial blocks for the same bridge.
After entry it must have infinitely many changes, hence infinitely many
births. The first birth is at most 7C; successive births satisfy
b_(n+1)<=4*b_n+3C by applying the change deadline first to the death and
then to the next birth.

The growing-delay proposal passes these change deadlines for C>=4:
the death after b is b+2, and the next birth is 2b+8, at most
2(b+2)+C. This calculation does not establish lawful infinite realization
or avoidance of every nonconstant bridge window.

## 3. New universal obstruction

Retain the first eleven cells at block boundaries. For every A0 prefix p
and every v in {0,...,15}, include the edge

    p -> G(p+2048*v) mod 2048.

Four updates have radius four. Thus these are all possible projected
edges for arbitrary exterior tails. Every complete trajectory projects
to a path. The converse is not assumed: successive free extensions can
create projected paths that do not lift to a complete trajectory.

Let B be the entire eleven-cell image of birth edges, not merely all
prefixes ending in 111. There are 105 prefixes in B. Define a return edge
p --(g,d)--> q when the projected graph has a g-step path, 2<=g<=8,
whose heads are 1 at times 0,...,d-1, zero at d,...,g-1, and 1 at g.
This is a first return to a birth, with one intervening death at d.
Every actual next-birth return of length at most eight is included.

The complete return graph has 785 labelled edges. The accompanying
[certificate](escape_audit_certificate.json) partitions its 105 vertices
into 101 components, with nonnegative component ranks at most five.
Every edge between components strictly decreases rank. The only
components having internal edges are:

| Prefix integers | Label of every internal edge |
| --- | --- |
| 455, 967, 1479, 1991 | (7,2) |
| 1463, 1975 | (8,7) |
| 1623 | (8,7) |

Every infinite path eventually stays in one of these components, since
it can change components at most five times. Its emitted head words
are thereafter all 1100000 or all 11111110. Therefore:

**Bounded-gap theorem.** For any finite or infinite initial right row,
under the imposed 0011 drive, infinitely many births with eventually
all successive gaps <=8 imply an eventually periodic head, with period
seven or eight.

This does not assert that a strip controls the growing interior. The
strip overapproximates observations, and even that larger observation
class becomes periodic under the stated gap hypothesis. No finiteness
assumption on the right row is used.

[escape_audit.py](escape_audit.py) produces the graph using packed updates.
Its verifier independently evaluates all 32,768 fifteen-bit assignments
with shrinking scalar light cones, including all 24,576 A0 assignments.
It reconstructs returns separately by prescribing every word
1^d 0^(g-d) 1 and computing its reachable endpoints. It checks the entire
birth-image set, every edge, every component rank, and every internal
label. This is a universal finite certificate, not an onset census or
an unverified solver result.

The same certificate proves further local restrictions:

- Gaps below seven can only be four or six.
- Two consecutive gaps below seven must both be six.
- Three consecutive gaps below seven are impossible.

There are 289 short-return edges and 13 composable pairs. Every pair
has gap labels (6,6), and none has a short-return successor. The use of
the actual birth-image set B matters; the condition R mod 8=7 alone
does not give all these restrictions.

## 4. Singleton contradiction for the covered class

Here is a derivation of the bridge, rather than an invocation of its
reported statement. If the masked response h is Q-periodic from absolute
time t0, with 4 dividing Q, then c and all inverse left columns are
Q-periodic on their valid cones. Put m=t0+Q and U=2m. If the actual
singleton center agrees through U, inverse uniqueness identifies the
values at cell -m and times t0,m. Periodicity makes them equal.

But the singleton's left edge is exactly -t at time t: induction uses
the zero exterior and F(0,0,1)=1. The two compared values are consequently
0 and 1. This is a contradiction.

Only the finite response equalities

    h(t+Q)=h(t),     t0<=t<=2*t0+Q-1

are needed. Induction down the inverse cone then compares z_m(t0) with
z_m(t0+Q). Thus this also proves the adequate finite-window form without
assuming an infinite periodic response suffix.

No A0 entry makes h identically zero. Finitely many births after entry
make e eventually constant: infinitely many changes of a binary sequence
would require infinitely many births. Both supply the bridge. Infinitely
many births with eventual gap bound eight supply Q=28 or Q=32 by the
new theorem and again contradict the singleton edge.

The new necessity has the explicit quantifiers

    for every r>=0 and every complete singleton-compatible 0011 future,
    for every N there is a birth b_n>=N with b_(n+1)-b_n>=9.

It excludes every possible escape satisfying eventual gap bound eight.
It does not show that every hypothetical escape satisfies that bound.
An escape must instead violate it infinitely often.

## 5. Construction inside each surviving class

The bounded-delay alternative uses b_0=1 and

    b_(n+1)=b_n+7+2*tau(n),
    tau(0)=0, tau(2n)=tau(n), tau(2n+1)=1-tau(n),
    e_k=1 iff k=b_n or k=b_n+1.

This is one fixed Thue--Morse clock, with gaps seven/nine and two-block
pulses. It avoids the new obstruction's hypothesis. Its gap word is
aperiodic: any eventual even period of tau halves; an eventual odd period
2m+1 would imply both tau(n+m)=1-tau(n) and tau(n+m+1)=1-tau(n), forcing
eventual constancy contrary to the recursion. An eventually periodic
pulse train would have an eventually periodic birth-gap word.

The growing-delay clock from section 1 targets the unbounded-gap class.
Both specifications still require one initial Rule 30 row, with exact
singleton origin, to generate the entire clock.

[escape_lift.py](escape_lift.py) solved finite prefixes using a single
Boolean initial row and its complete shrinking forward cone. It found
these two coherent finite right rows:

| Schedule | Initial right integer | Prescribed head prefix verified | First later schedule mismatch |
| --- | --- | --- | --- |
| seven/nine | 1399896461461388578140044890459649207832670 | through block 35; births 1,8,17,26,33 | block 44: actual 1, required 0 |
| doubling | 645653798542786958840754948290426974 | through block 30; births 1,10,28 | block 37: actual 1, required 0 |

The prefixes were independently replayed on complete, growing,
zero-exterior rows. No witnesses from different rows are spliced, and
neither finite prefix is claimed to establish an infinite realization.

Their earliest failure as singleton candidates is at the initial row.
The singleton right edge is +r with value one, so any nonzero right seed
has exactly one possible onset: r equals its bit length. The two widths
are 141 and 119. Exact singleton evolution to those times shows both
seeds disagree already at right cell 1. At r=141 the center also equals
1 instead of 0. Thus these examples fail exact origin at every onset.
The later head mismatches separately refute their infinite clock claims.

These are failures of the chosen examples, not of the whole seven/nine
or doubling mechanisms, and certainly not of every possible escape.
Their full replay data is in [escape_lift.json](escape_lift.json).

## 6. Finite audit and exhaustive partition

| Obstruction | Exact hypothesis | Contradiction | Coverage | How an escape avoids it |
| --- | --- | --- | --- | --- |
| Origin mismatch | R differs from Y_r, center differs, or an inverse onset equation fails | Forward uniqueness prevents singleton identity | Both concrete seed examples; no valid escape | Retain the same complete singleton history and every onset equation |
| No recurrent births | No A0 entry or finitely many births after entry | Constant response gives unequal edge bits forced equal | This entire response class | A0 entry and infinitely many lawful births |
| Adequate bridge window | The finite Q-periodic window in section 4, with 4 dividing Q | Singleton-edge values 0 and 1 forced equal | Every trajectory exhibiting such a window | Avoid every adequate window, not just constant windows |
| Local short-gap obstruction | Gap 3 or 5, short pair other than (6,6), or three consecutive short gaps | No corresponding projected return path | Every actual birth sequence must obey the complementary restrictions | Use the permitted gap grammar |
| New bounded-gap obstruction | Infinitely many births, eventually all gaps <=8 | Component ranks force periodic response; singleton bridge gives 0=1 | Every escape satisfying this precise hypothesis | Infinitely many gaps >=9 |

The exhaustive partition is: no recurrent births; recurrent births with
eventual gap bound eight; or infinitely many gaps at least nine. The
first two classes are excluded. The third splits exhaustively into:

1. Bounded gap sequences with some bound >=9 and infinitely many gaps >=9.
   The explicit seven/nine clock targets this class.
2. Unbounded gap sequences. The explicit doubling clock targets this class.

Both surviving classes must additionally retain exact R_0=Y_r and all
inverse equations, complete G evolution, A0 entry, the proved local gap
grammar, all change deadlines and b_(n+1)<=4*b_n+3C, and avoidance of every
adequate finite response window. No assumption has been proved that
forces either surviving class back into the bounded-gap theorem. No
exact singleton construction has been obtained in either class.

The new obstruction is the proved necessity of recurrent gaps >=9,
not a renamed missing coverage assertion. The proof covers a structural
class for every onset and every complete right tail. The two surviving
classes and concrete construction failures are explicit.

## 7. Reproduction

Proof verification and seed replay require only the Python standard library:

    uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/escape_audit.py --verify
    uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/escape_lift.py --verify

To regenerate finite models (models need not be identical):

    uv run --offline --no-project --with z3-solver==5.1.0 python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/escape_lift.py
