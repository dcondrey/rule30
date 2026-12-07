# Two finiteness relaxations for center drive 0011

The rank-template work, including the nine-coordinate proposal, is paused.
Existing certificates and the earlier report are unchanged. This separate
report proves an infinite configuration for Experiment B, excludes every
right environment for the fixed left row chosen in Experiment A, and proves
a necessary condition for any other finite-left construction. It does not
settle Experiment A simultaneously for all finite left rows.

## Exact equations, including the boundary terms

Write (c_t=(0,0,1,1)_{t\bmod4}), (l_t=x_{-1}(t)), and (r_t=x_1(t)).
Rule 30 is

\[
x_j(t+1)=x_{j-1}(t)\mathbin\oplus(x_j(t)\lor x_{j+1}(t)).
\]

Encode the complete left row with bit (j-1) at site (-j). Its exact
update under the prescribed center is

\[
L_{t+1}=H_{c_t}(L_t)
=(L_t\gg1)\oplus(L_t\lor(L_t\ll1))
 \oplus c_t(1-(L_t\mathbin\&1)).                 \tag{1}
\]

The last term changes the lowest-bit OR from (l_t\lor0) to
(l_t\lor c_t); it is essential. For right bits (j-1) at site (j),

\[
R_{t+1}=G_{c_t}(R_t)
=((R_t\ll1)\lor c_t)\oplus(R_t\lor(R_t\gg1)). \tag{2}
\]

For infinite rows these identities mean coordinatewise Boolean equations,
not ordinary finite-integer arithmetic. Each coordinate has a finite cone.
The remaining equation, at the center, is exactly

\[
c_{t+1}=l_t\oplus(c_t\lor r_t).                 \tag{3}
\]

Consequently the necessary and sufficient boundary conditions are:

| Phase of (t) | Left condition | Right condition |
|---|---|---|
| 0 | unrestricted | (r_t=l_t) |
| 1 | unrestricted | (r_t=1\oplus l_t) |
| 2 | (l_t=0) | unrestricted |
| 3 | (l_t=1) | unrestricted |

Sufficiency here requires that the two half-rows actually follow (1) and
(2); choosing a sequence of right heads independently is not sufficient.

For completeness, the unconditional one-block left guard depends on exactly
the lowest four initial left bits. Exhausting those four bits in (1) gives:

| (L\bmod16) | ((l_0,l_1,l_2,l_3)) | Required ((r_0,r_1)) |
|---|---|---|
| 0 | 0001 | 01 |
| 2 | 0101 | 00 |
| 9 | 1101 | 10 |
| 15 | 1001 | 11 |

Every other nibble violates a phase-two or phase-three guard. Higher bits
cannot affect these four heads, by the radius-one cone. Thus indefinite
guard survival is exactly the condition that every four-step iterate of
(1) has low nibble in ({0,2,9,15}). This is an exact reformulation,
not a proof of survival or mortality. Restricting to ({0,15}) would
add the phase-one pin supplied by a special right response; that stronger
restriction is not imposed in Experiment A.

## Experiment A: fixed finite left, arbitrary infinite right

Fix (L_0=15): exactly sites (-1,-2,-3,-4) are initially one on the
left. This row remains fixed as the horizon increases. Direct application
of (1), without any assumption about the right environment, gives:

| (t) | (c_t) | (L_t) | (l_t) | Center requirement |
|---|---|---|---|---|
| 0 | 0 | 15 | 1 | (r_0=1) |
| 1 | 0 | 24 | 0 | (r_1=1) |
| 2 | 1 | 52 | 0 | left guard holds |
| 3 | 1 | 103 | 1 | left guard holds |
| 4 | 0 | 220 | 0 | (r_4=0) |
| 5 | 0 | 402 | 0 | (r_5=1) |
| 6 | 1 | 895 | 1 | left guard fails |

At time 6, (3) gives (c_7=1\oplus(1\lor r_6)=0) for **every**
(r_6), whereas the requested value is 1. Thus no infinite right
environment works for this fixed nonzero finite (L). This is an exact
seven-update obstruction, independent of all unobserved right bits.

The preceding six updates are realizable, not merely guard-consistent.
For the complete finite right row (R_0=9), (2) gives rows

\[
9, 31, 33, 114, 158, 483
\]

at times 0 through 5, with heads (1,1,1,0,0,1). They satisfy every
required right condition in the table. Consequently the single initial
configuration (L=15,c_0=0,R=9) has the requested center through time 6
and fails at time 7. Arbitrary right bits beyond site 6 preserve those
first six updates. This distinguishes a lawful finite-horizon response
from an independently assigned response sequence.

### Exact nested extension sets

For any fixed complete finite (L), let (L_t) be its trajectory (1).
Let (W_N(L)\subseteq\{0,1\}^N) be the right prefixes for which the
driven right evolution satisfies (3) for (0\le t<N). These equations
depend only on those (N) bits: (r_t) depends on initial sites
(1,\ldots,t+1). Hence the definition is independent of the continuation
used to evaluate the cone. Put

\[
E_N(L)=\bigcup_{w\in W_N(L)}[w]\subseteq\{0,1\}^{\mathbb N}.
\]

Each (E_N) is a finite union of cylinder sets, hence closed and compact;
(E_{N+1}\subseteq E_N). Every admissible prefix of length (N+1)
projects to one in (W_N); the converse need not hold. A single infinite
right row works exactly when it lies in (igcap_NE_N(L)). The forward
direction is restriction to finite cones. In the reverse direction every
center update is verified in some (E_N), so induction in time joins the
two half-row evolutions into the original Rule 30 evolution.

Compactness proves existence **if and only if all (E_N(L)) are nonempty**.
No such all-horizon nonemptiness claim is made here. For (L=15), the
explicit prefix from (R=9) proves nonemptiness through (N=6), while
the left guard proves (E_7(15)=\varnothing).

### An obstruction applying to every nonzero finite left row

**Periodic-response obstruction.** If the complete initial left row is
finite and nonzero, no infinite realization of 0011 can have eventually
periodic masked right response

\[
h_t=(1-c_t)r_t.                                 \tag{4}
\]

This includes eventually periodic right heads, but assumes no finiteness
of the right initial row.

**Proof.** Suppose (h) is periodic from time (T). Choose a positive
period (Q) divisible by four, enlarging its period if necessary. Define
(u_j(t)=x_{-j}(t)), with (u_0=c). Equation (3) forces

\[
u_1(t)=c_{t+1}\oplus c_t\oplus h_t.
\]

For (j\ge1), left permutivity gives the exact inverse recurrence

\[
u_{j+1}(t)=u_j(t+1)\oplus(u_j(t)\lor u_{j-1}(t)). \tag{5}
\]

Induction on (j) proves every left column is (Q)-periodic from the
same time (T). Let the initial leftmost one be at site (-m), (m\ge1).
The leftmost one at time (t) is exactly at (-m-t): sites farther left
remain zero by their light cones, and the next edge value is
(f(0,0,1)=1). This argument allows an arbitrary infinite right half.
Take (j=m+T+Q). At time (T), site (-j) is zero; at time (T+Q),
it is the leftmost one. This contradicts the proved column periodicity.
\(\square\)

Thus a successful finite-left construction would require both indefinite
guard survival and a lawful right environment with non-eventually-periodic
masked response. Neither existence condition is established for some other
finite (L). The fixed-(L=15) result does not imply universal finite-left
mortality, and guard survival alone would not prove right realizability.

## Experiment B: infinite left, fixed finite right

There is an explicit full configuration. At time zero set

\[
x_j(0)=
\begin{cases}
1,&j<0\text{ and }-j\equiv5\pmod7,\\
1,&j\in\{2,4,10\},\\
0,&\text{otherwise}.
\end{cases}                                    \tag{6}
\]

The right initial row is the fixed finite integer (R=522=2+8+512).
The left initial row, read from site (-1) outward, is
((0000100)^\infty). The center starts at zero.

### Right response: an inductive certificate with arbitrary exterior

Use the existing cap X without modifying it. Its 14-bit state set is

\[
S=\{522,674,1546,1698,2570,4618,4770,6666,8866,
9738,9890,10762,12962,13986,14858\}.
\]

For every (s\in S), take each of the sixteen exterior nibbles
(e\in\{0,\ldots,15\}), start (2) at (s+2^{14}e), and apply 0011.
The head trace is always 0110. The complete sets of resulting low-14-bit
states are:

| (s) | Successor set |
|---|---|
| 522 | 674, 4770, 8866, 12962 |
| 674 | 2570, 6666, 10762, 14858 |
| 1546 | 4770, 8866, 12962 |
| 1698 | 6666, 10762, 14858 |
| 2570 | 674, 8866 |
| 4618 | 1698, 9890, 13986 |
| 4770 | 2570, 10762, 14858 |
| 6666 | 4770, 8866 |
| 8866 | 522 |
| 9738 | 674, 8866 |
| 9890 | 2570, 10762 |
| 10762 | 8866 |
| 12962 | 4618, 14858 |
| 13986 | 1546, 9738 |
| 14858 | 4770, 8866, 12962 |

This is a finite Boolean identity table, independently recomputed by
`constraint_relaxations.py` using the local Rule 30 truth function as well
as (2). It is not a census of long trajectories. Four updates at sites
1 through 14 depend only on initial sites 1 through 18 and the prescribed
center bits. Thus the sixteen exterior nibbles cover **every** possible
right continuation, including those produced at later times. All listed
successors belong to (S). Starting at 522, induction over blocks proves

\[
r_t=(0,1,1,0)_{t\bmod4}\quad\text{for all }t\ge0. \tag{7}
\]

No periodicity of the entire right half is claimed. Its finite initial
support can grow with time. No new cap or observer depth was introduced.

### Inverse construction, spatial closure, and proof for the full system

More generally, any right initial row driven by any prescribed center
sequence determines (r_t). Set (u_{-1}(t)=r_t), (u_0(t)=c_t), and
use (5) starting at (j=0) to define all (u_j(t)), (j\ge1,t\ge0).
This is well-defined by induction in (j); every value uses finitely many
previously defined values. The initial values (u_j(0)) form one infinite
left row. Rearranging (5) is exactly Rule 30 at site (-j), including
the center when (j=0). Equation (2) supplies Rule 30 at every positive
site. Thus these columns and the right evolution form one full solution,
not different configurations chosen for different horizons. Determinism
identifies it with the evolution of the constructed initial row.
Conversely, every solution with that right row and center trace must have
these columns by (5), so the reconstructed left row is unique.

For (7), each inverse column is four-periodic. Write its four values as
(C_j). The complete orbit of the pair recurrence is:

| (j\bmod7) | (C_j=(u_j(0),u_j(1),u_j(2),u_j(3))) |
|---|---|
| 0 | 0011 |
| 1 | 0001 |
| 2 | 0001 |
| 3 | 0011 |
| 4 | 0101 |
| 5 | 1101 |
| 6 | 0110 |

The starting pair is ((C_{-1},C_0)=(0110,0011)). For each row the
four component identities

\[
C_{j+1}(t)=C_j(t+1\bmod4)\oplus(C_j(t)\lor C_{j-1}(t))
\]

hold, with indices modulo seven. In particular (C_6=C_{-1}) and
(C_7=C_0): the **pair**, not just one repeated column, returns.
Induction proves this table for every distance (j\ge0). Its time-zero
entries give exactly the left tail in (6). Together with the right cap
induction, the inverse-construction lemma proves that (6) follows original
Rule 30 and sustains center 0011 forever.

### Why the left tail cannot be made finite

For this same right row, uniqueness of (5) forces ones at every left
distance (5+7k), (k\ge0). Every finite replacement omits one of them
and therefore cannot sustain the same center trace. This is an exact
spatial recurrence obstruction, not a failure of a fitted rank.
Independently, the periodic-response obstruction applies because (7) is
periodic from time zero. The obstruction also rules out pairing **any**
nonzero finite left row with **any** right row having this response.

There is also an exact failure time for truncation. Keep the first (M)
left cells of (6) and set all more distant left cells to zero. Let (J)
be the least integer greater than (M) with (J\equiv5\pmod7).
The center first differs from 0011 at time (J). Indeed, the rightmost
initial difference between the original and truncated configurations is
at site (-J). If the rightmost difference is at site (p) at one time,
then at the next time the cells at (p+1) differ: their center and right
inputs agree, while their left inputs differ, and Rule 30 is XOR in its
left input. All sites beyond (p+1) still agree by locality. Induction
moves that rightmost difference to (-J+t), proving both the claimed
agreement before (J) and disagreement at (J). Thus increasingly long
finite truncations can mimic the example for increasingly long horizons,
while no fixed truncation works forever.

## Consequences and verification scope

Finiteness of the left half is an essential hypothesis for excluding
0011: dropping it gives the explicit counterexample (6) even with finite
right initial support. This does not prove that finiteness of the right
half is dispensable. For Experiment A, (L=15) is conclusively excluded;
existence for some other finite (L) with an arbitrary infinite right
environment remains unresolved here. Any such example must escape the
proved eventual-periodic-response obstruction.

The example cannot be a singleton-origin state at any finite time, because
its left support is infinite. The obstruction does transfer to singleton
origins: at an onset time (T_0), the singleton's leftmost edge is
(-T_0-t) after another (t) updates. If a hypothesized 0011 continuation
had eventually periodic masked right response, (5) would make every left
column periodic from a common time, contradicting that moving edge by the
same two-time comparison. The finite-left example (L=15) by itself
supplies no singleton-onset exclusion unless that complete left row is
proved to occur at the onset. No universal singleton exclusion follows
from either experiment.

Reproduce the local verification from the repository root with:

```
uv run --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/constraint_relaxations.py
```

The new JSON artifact records the exact guard table, A's trajectory,
all cap successor sets, the inverse-column cycle, and source hashes.
The checker verifies 512 left-update cases, 240 arbitrary-exterior cap
cases, all 28 inverse-column identities, and a separate 24-step original
Rule 30 light-cone check of (6). The all-time conclusions follow from the
proved induction and inverse recurrence, not from the 24-step check.
