# Stronger structural reduction of the two finiteness experiments

This addendum strengthens [the first report](constraint_relaxations.md)
without changing its certificates or resuming rank fitting. The new results
apply to arbitrary widths, not just the example (L=15): an exact coupled
guard, an exact guard-entry time, exact response-change times, and infinite
families of finite left rows that no right environment can repair.
Experiment A for **all** finite left rows remains open here. Experiment B
extends to every prescribed center trace and every fixed right initial row.

**Autonomous branch archived and stopped:** finite-word realization
(Section 6.2) excludes a proof based on a fixed forbidden response word.
The direct zero-exterior attack (Section 6.4) leaves an exact causal
compatibility condition but no reduced mortality lemma. This does not
make autonomous mortality a prerequisite for singleton exclusion.

## 1. Boundary equations and an exact coupled guard

Use the original encodings and (c_t=(0011)_{t\bmod4}). For arbitrary
left and right rows, coordinatewise,

\[
H_c(L)=(L\gg1)\oplus(L\lor(L\ll1))
       \oplus c(1-(L\mathbin\&1)),
\]
\[
G_c(R)=((R\ll1)\lor c)\oplus(R\lor(R\gg1)),
\]
\[
c_{t+1}=(L_t\mathbin\&1)\oplus(c_t\lor(R_t\mathbin\&1)). \tag{1}
\]

Let (M=H_1H_1H_0H_0) and (G=G_1G_1G_0G_0), with the rightmost
map applied first. One complete 0011 block, including its outgoing center
value zero, is compatible **if and only if**

\[
(L\bmod16,R\bmod4)
\in\{(0,2),(2,0),(15,1),(15,3)\}.                 \tag{2}
\]

**Proof.** The phase-two and phase-three left guards in the first report
leave exactly the four left nibbles (0,2,9,15), requiring right heads
((r_0,r_1)=01,00,10,11), respectively. During the first zero-center
update, the right equation gives (r_1=r_0\lor x_2(0)). Thus 10 is
impossible, and the other three possibilities impose exactly the low-two-
bit values in (2). At the remaining two phases the center equation is
independent of the right head. These facts prove necessity and sufficiency;
the four-step cones exclude all dependence on more distant initial bits.
\(\square\)

In particular, **every** left row congruent to 9 modulo 16 is excluded,
regardless of its higher bits or its right environment. Its left guards
hold for the first block, but its required right response is illegal.
This gives a concrete distinction missing from the earlier (L=15)
example, which eventually failed a left guard.

The exact possible low-two-bit successors under (G) are:

| (p=R\bmod4) | Possible (G(R)\bmod4) | Heads during the block |
|---|---|---|
| 0 | 0, 1, 2, 3 | first two heads 00 |
| 1 | 2, 3 | 1110 |
| 2 | 2, 3 | 0110 |
| 3 | 1, 3 | 1110 |

This table is the evaluation of (1)'s right update on six initial right
bits; four steps at sites 1 and 2 cannot see beyond site 6. The checker
verifies all 64 cases. Thus it covers arbitrary infinite right tails.
It follows that (A_0=\{p\ne0\}) is closed.

For any putative infinite full solution, the left macro-nibble sequence
must therefore have the form

\[
2^K\{0,15\}^{\mathbb N},
\]

or consist entirely of 2s. After entry into (A_0), put (e_k=r_{4k}).
Then (e_k=L_{4k}\mathbin\&1), the complete right head block is
((e_k,1,1,0)), and the masked response block is ((e_k,1,0,0)).
The successor table also excludes the macro-word 010: a 0-to-1 change
must go from state 2 to state 3, whose next successor still has head 1.
These are necessary projected constraints. The table does **not** assert
that arbitrary paths through its state graph lift to one right environment.

## 2. Exact boundary coding and its first-difference lemma

For a fixed center sequence (c), drive a left initial row (L) by (H)
and define its forced response

\[
g^L_t=c_{t+1}\oplus c_t\oplus(H_{c_{t-1}}\cdots H_{c_0}(L)\mathbin\&1).
                                                               \tag{3}
\]

The empty composition at (t=0) means (L). This is a formal binary
sequence. In a legal full solution it must equal the masked right response
(h_t=(1-c_t)r_t); otherwise it need not be a legal masked response.
In particular, the unconditional left guards are exactly (g^L_t=0)
at phases two and three.

**Boundary coding lemma.** For fixed (c), the map (L\mapsto g^L)
is a bijection between infinite binary left rows and binary sequences.
If two left rows first differ at distance (d\ge1) from the center,
their forced responses first differ at time (d-1).

**Proof of existence and uniqueness.** Given any sequence (g), set
(u_0(t)=c_t), (u_1(t)=c_{t+1}\oplus c_t\oplus g_t), and recursively
define, for (j\ge1),

\[
u_{j+1}(t)=u_j(t+1)\oplus(u_j(t)\lor u_{j-1}(t)). \tag{4}
\]

Every value is defined using already constructed columns. Rearrangement
of (4) gives original Rule 30 at every negative site, with center boundary
(c). Hence (L_j=u_j(0)) evolves by (H), and (3) recovers the specified
(g). Conversely, (4) forces every column of any left solution with this
boundary and response, so the initial row is unique.

**Proof of first-difference timing.** Initially the rightmost difference
between the two left rows is at site (-d). Until it reaches (-1), its
rightmost position advances one site per step: the site immediately to
its right has equal center and right inputs in both evolutions, but
different left inputs. Rule 30 is XOR in the left input, so the two outputs
differ there; locality preserves agreement farther right. Therefore the
first different left head occurs at time (d-1). Equation (3), with the
same (c), gives exactly the same first-difference time for (g).
\(\square\)

This is also an exact finite-horizon statement: equal first (N) left
bits are equivalent to equal first (N) forced-response samples. It does
not imply that the response can be realized by a right row.

## 3. Three periodic templates and exact event times

For center 0011, consider the three periodic forced responses

\[
g^{\rm pre}=(0000)^\infty,
\qquad g^0=(0100)^\infty,
\qquad g^1=(1100)^\infty.
\]

Their inverse left columns under (4), each written in time order 0,1,2,3,
are as follows. The index (j) is distance leftward, with (j=0) the
center:

| (j\bmod7) | pre | 0 | 1 |
|---|---|---|---|
| 0 | 0011 | 0011 | 0011 |
| 1 | 0101 | 0001 | 1001 |
| 2 | 1101 | 0001 | 1000 |
| 3 | 0110 | 0011 | 1000 |
| 4 | 0011 | 0101 | 1001 |
| 5 | 0001 | 1101 | 1010 |
| 6 | 0001 | 0110 | 1110 |

The first column (u_1) is obtained from (3), and direct substitution
checks (4) at (j=1,\ldots,7). In each case the pair at (j=7,8)
equals the starting pair at (j=0,1); induction proves all further columns.
The corresponding initial left rows, read outward from the center, are

\[
P_{\rm pre}=(0100000)^\infty,
\qquad P_0=(0000100)^\infty,
\qquad P_1=(1111110)^\infty.                      \tag{5}
\]

For a finite left row (A), define (d_s(A)) to be its first differing
distance from (P_s), including its entire zero exterior. These distances
are always finite. If (w) is its bit length, then

\[
d_{\rm pre}(A),d_0(A)\le w+7,
\qquad d_1(A)\le w+2.                            \tag{6}
\]

Indeed, beyond distance (w), each of the first two templates has a one
within seven positions; (P_1) has a one within two. By the coding lemma,
(g^A) agrees with (g^s) exactly up to, but not including, time
(d_s(A)-1).

### Exact entry theorem for every finite left row

Suppose a fixed finite nonzero (L) admits an infinite full solution.
Then its right trajectory enters (A_0) at a finite block (K), and

\[
\begin{array}{ll}
d_{\rm pre}(L)=4K+1,&\text{entry head }e_K=1,\\
d_{\rm pre}(L)=4K+2,&\text{entry head }e_K=0.
\end{array}                                     \tag{7}
\]

In particular, (d_{\rm pre}(L)\equiv0\) or (3\pmod4) excludes **every**
right environment. Otherwise the only possible entry block is
(K=\lfloor(d_{\rm pre}(L)-1)/4\rfloor\), bounded by
(\lfloor(\operatorname{bitlength}(L)+6)/4\rfloor\).

**Proof.** The first nonzero forced response occurs at
(\tau=d_{\rm pre}(L)-1). Before (A_0) entry each masked block is zero.
At entry its first nonzero masked sample is at phase zero for entry head
1, and at phase one for entry head 0. If entry never occurred, the forced
response would remain zero forever, contradicting finite (d_{\rm pre}).
Equating these first-nonzero times proves (7). If the first nonzero sample
instead falls at phase two or three, a left guard fails at that time.
\(\square\)

Thus an infinite right environment cannot indefinitely postpone the
strengthened guard for a fixed finite left row. This is stronger than an
eventual-periodicity obstruction without a quantified entry time.

### Exact response-change theorem after entry

At any block (k\ge K), let (A=L_{4k}) and (e=e_k). In an infinite
full solution the next change of (e) must occur, and its delay in blocks
is exactly

\[
B=\frac{d_e(A)-1}{4}.                            \tag{8}
\]

Consequently (d_e(A)\equiv1\pmod4), (d_e(A)\ge5), and

\[
B\le
\begin{cases}
\lfloor(w+6)/4\rfloor,&e=0,\\
\lfloor(w+1)/4\rfloor,&e=1,
\end{cases}
\quad w=\operatorname{bitlength}(A).             \tag{9}
\]

**Proof.** While (e) remains fixed, the masked response equals (g^e).
Inside (A_0) only its phase-zero samples can change. The coding lemma
places its first difference from (g^e) exactly at time (d_e(A)-1).
That time must therefore equal (4B). Finiteness of (A) ensures it is
finite; the current block agrees with (g^e), so (B\ge1). Equation (6)
gives (9). \(\square\)

If a run of ones follows a zero-to-one change, the two-bit successor table
additionally forces (B\ge2), equivalently (d_1(A)\ge9) at the start
of that run. This is a proved right-realizability restriction, not a
consequence of the left guards alone.

These formulas give a necessary event reduction on the complete finite
left row: compute (d_e(A)), reject illegal residues, otherwise advance
exactly (B) macros to (M^B(A)) and change the response symbol. Every
infinite admissible full solution projects to such events. The converse
has not been proved: passing these tests does not supply a single right
initial row realizing all the projected events.

### An infinite family excluded in Experiment A

Take the finite truncations of the constructed (P_0) tail,

\[
L^{(n)}=\sum_{i=0}^{n-1}2^{4+7i},\qquad n\ge1.
\]

They have low nibble zero, so (2) requires (A_0) entry immediately with
(e_0=0). Their first difference from (P_0) is at distance
(d_0(L^{(n)})=5+7n). Equation (8) requires this to be 1 modulo 4.
Therefore

\[
\boxed{n\not\equiv0\pmod4
\ \Longrightarrow\ \text{no right environment sustains 0011 for }L^{(n)}.}
\]

This excludes arbitrarily large fixed finite left rows without searching
words or fitting coefficients. For (n\equiv0\pmod4), the test merely
allows a first change at block (1+7n/4); it supplies no existence claim.
For example (L^{(1)}=16) forces its first departure from (g^0) at time
11, a phase-three left-guard failure. No choice of right row repairs it.

## 4. Experiment B is a general boundary-realization theorem

**Fixed-right realization theorem.** Fix any initial right row (R),
finite or infinite, and a center initial bit (c_0). Every binary future
center trace (c_1,c_2,\ldots) is realized by exactly one infinite left
initial row. If two left rows first differ at distance (d), their center
traces first differ at time (d). Equivalently, for fixed (R,c_0), the
map from the first (N) left bits to the next (N) center bits is a
bijection for every (N).

**Proof.** Drive the right row using the prescribed center sequence to
obtain its actual head (r_t). Set
(u_1(t)=c_{t+1}\oplus(c_t\lor r_t)), (u_0=c), and use (4).
Every negative site then satisfies original Rule 30 by rearrangement,
the center does by the definition of (u_1), and the positive sites do
by the driven right evolution. These columns define a single full solution
and hence a single left initial row. The same recurrence forces uniqueness.
For the timing statement, start with two full configurations agreeing at
and right of the center and first differing at (-d). Their rightmost
difference advances exactly one site per update by XOR in the left input,
first reaching the center at time (d). Surjectivity and this timing
statement give the claimed finite-prefix bijections. \(\square\)

This proof uses no compactness and no limit of configurations chosen
separately at successive horizons. For the particular center 0011 and
right (R=522), the unique left row is (P_0), as proved in the first
report. Thus the exact first failure time for **any** finite replacement
(L), not just a truncation, is

\[
t_{\rm fail}=d_0(L)\le\operatorname{bitlength}(L)+7. \tag{10}
\]

The same conclusion holds for every right row whose initial low 14 bits
lie in the existing cap X: its proved head response is identical, so its
inverse left row is again (P_0).

There is a second explicit finite-right example with no new cap. Translate
the first configuration so that the old site (-3) is the new center.
The column table gives (C_3=0011); the three newly included right initial
bits, formerly sites (-2,-1,0), are all zero. Hence the new right row is
(R'=8\cdot522=4176), and the new left row is (P_{\rm pre}). Its right
head, formerly column (C_2), is ((0001)^\infty), with masked response
identically zero. It never enters (A_0). This illustrates exactly why
the finite-left hypothesis in the entry theorem is necessary. For any
finite replacement of this left row, the exact center failure time is
(d_{\rm pre}(L)).

For any fixed (R) and any horizon (N), the realization theorem also
supplies a finite left row of width at most (N) matching **any** desired
center trace through (N): truncate its inverse row after (N) bits.
Nevertheless, with (R=522), no fixed finite left row realizes 0011
forever. This is an explicit separation of “a finite left row for every
horizon” from “one fixed finite left row for every horizon.”

## 5. What is reduced, and what remains unbounded

For Experiment A, the forced response of a fixed complete left row is
unique. Its left guards, entry block, and every subsequent constant-run
length have the exact tests above. Every universal counterexample would
have to pass them and the legal right-response constraints, including the
forbidden word 010. By the periodic-response obstruction in the first
report, its response must moreover be non-eventually-periodic; merely
having infinitely many changes is insufficient.

The remaining state has not become finite. If the initial nonzero left
row has width (m), its width at block (k) is exactly (m+4k), because
the leftmost one moves left one cell per update. Equations (8)–(9) bound
each response run using this growing width; they do not bound the number
of events or prove termination. On the right, the finite two-bit graph
forgets the actual overlapping cones supplying successive transitions.
There is no proved converse lift from an infinite event sequence or graph
path to a right environment.

For each fixed (L), the nested sets (E_N(L)) from the first report
remain the exact right-extension problem. Nothing here establishes their
nonemptiness for every (N) for an eligible finite (L), nor proves that
one must be empty for every such (L). Those are the precise unresolved
alternatives. The new residue obstructions do prove emptiness at a finite
horizon for the entire excluded families, rather than relying on a tested
cutoff.

The finiteness conclusion is sharper: even a zero right row permits every
center trace if the left row may be infinite, so right finiteness alone
cannot exclude 0011. Whether finite left support alone excludes it remains
unsettled here. The new necessary conditions apply at every singleton
onset with the actual complete left row and the appropriate center phase;
the infinite-tail examples cannot themselves be singleton-origin states.
No all-onset singleton exclusion is claimed.

## 6. Autonomous 0011 finite-left attack: exact legal switches, but no termination proof

This section concerns **only**

\[
A_{k+1}=M(A_k),\qquad A_k\bmod16\in\{0,15\},\qquad
A_0\in\mathbb Z_{>0}.
\]

It makes no use of the separate 01 problem. In particular, the right-side
forbidden word 010 is **not** an autonomous guard. Neither universal
mortality nor a finite indefinitely guarded example is proved below.
The new result is an exact test for a *legal* template departure, followed
by two proof attempts and their precise unresolved step. The fixed-right
realization theorem requires no additional infinite-left examples.

### 6.1 Arithmetic timing and the complete switch condition

Write \(a_0=16\), \(a_1=63\). The two post-entry templates in (5),
interpreted only to compute their finite prefixes, are

\[
P_e=-a_e/127\quad\text{in }\mathbb Z_2.
\]

Since 127 is odd, exact first-difference timing becomes

\[
d_e(A)-1=v_2(127A+a_e).                         \tag{11}
\]

The pre-entry template similarly gives \(d_{\rm pre}(A)-1=v_2(127A+2)\).
It is not part of the autonomous guard after entry. For a currently
guarded row set \(e=(A\bmod16)/15\). If the valuation in (11) is not
divisible by four, the first departure changes a phase-one, phase-two,
or phase-three response bit, and the corresponding macro is outside
\(\{0,15\}\). If it is \(4B\), then \(B\ge1\), but this alone does
**not** prove that macro \(B\) is guarded.

Here is the additional necessary and sufficient test. Let

\[
p_e(s)=(-a_e\,127^{-1})\bmod2^s.
\]

For \(B\ge1\), the exact cylinder for a run of \(B\) symbols \(e\)
followed by a guarded symbol \(1-e\) is

\[
\boxed{
A\bmod2^{4B+4}
=p_e(4B+4)\mathbin\oplus\bigl(D_e(B)\,2^{4B}\bigr).
}                                                        \tag{12}
\]

Here \(D_e(B)\) is an odd nibble, periodic in \(B\) with period 28:

| \(B\bmod28\) | \(D_0\) | \(D_1\) |
|---:|---:|---:|
| 0 | 15 | 15 |
| 1 | 13 | 7 |
| 2 | 1 | 11 |
| 3 | 9 | 5 |
| 4 | 11 | 1 |
| 5 | 7 | 3 |
| 6 | 1 | 7 |
| 7 | 9 | 9 |
| 8 | 11 | 13 |
| 9 | 3 | 9 |
| 10 | 3 | 11 |
| 11 | 5 | 7 |
| 12 | 1 | 9 |
| 13 | 3 | 5 |
| 14 | 3 | 11 |
| 15 | 1 | 3 |
| 16 | 13 | 15 |
| 17 | 5 | 1 |
| 18 | 7 | 5 |
| 19 | 11 | 15 |
| 20 | 13 | 11 |
| 21 | 13 | 13 |
| 22 | 15 | 9 |
| 23 | 7 | 13 |
| 24 | 7 | 15 |
| 25 | 1 | 3 |
| 26 | 5 | 5 |
| 27 | 7 | 9 |

**Proof of the switch cylinder and its period.** Compare the row with
the existing template \(P_e\), using its column table in Section 3.
Put \(n=4B\). The rightmost difference begins at distance \(n+1\)
and at time \(t\le n\) is at distance \(f=n+1-t\). Track just the
four differences at distances \(f,f+1,f+2,f+3\), encoded as an odd
nibble \(\delta\). Write \(p_j(t)\) for the template's bit at
distance \(j\). In the next moving frame,

\[
\begin{split}
\delta'_0&=1,\\
\delta'_q&=\delta_q\oplus
 \left[(p_{f+q-1}(t)\oplus\delta_{q-1})
       \lor(p_{f+q-2}(t)\oplus\delta_{q-2})\right]
 \oplus[p_{f+q-1}(t)\lor p_{f+q-2}(t)],\quad 1\le q\le3,
\end{split}                                                \tag{13}
\]

where \(\delta_{-1}=0\). This follows by subtracting the two Rule 30
updates over \(\mathbb F_2\). No untracked difference enters (13):
the input farther left supplies \(\delta_q\), not \(\delta_{q+1}\),
because the frame moves one site right per step. The map is triangular
and is a permutation of the eight odd nibbles.

At time \(n\), the background low nibble is \(15e\); a legal switch
therefore requires exactly \(\delta=15\). Inverting the permutation
over \(n\) steps gives the unique initial nibble \(D_e(B)\). Earlier
macros agree with the template by first-difference timing, so this proves
both directions of (12), for arbitrary bits beyond its modulus.

The coefficients of (13) repeat every 28 steps because the template has
spatial period seven and temporal period four. The finite certificate
`autonomous_0011_events.py` checks that 112 steps act as the identity for
both templates, all seven initial spatial phases, and all eight odd
nibbles. Thus replacing \(n\) by \(n+112\) prepends an identity
permutation with the same spatial and temporal phase. Consequently
\(D_e(B+28)=D_e(B)\) for every \(B\), not just the tabulated range.
Inverting the first 28 cases gives the displayed table. This is a finite
local permutation certificate, not a survival census. \(\square\)

For example, \(A=192\) has a legal switch:
\(M(192)=3215\), changing the low nibble from 0 to 15. Both valuations
are four, but the second switch test fails and \(M^2(192)=51428\)
has low nibble 4. Thus even a correctly timed departure need not be a
legal next block. Conversely, passing (12) really does permit the change;
departure itself is never used as rejection.

### 6.2 Archived result: finite-word realization and the forbidden-word obstruction

Equations (11)–(12) define an exact partial event map on finite integers:
compute \(B=v_2(127A+a_e)/4\), reject a noninteger \(B\) or a failed
(12), and otherwise take \(A'=M^B(A)\), \(e'=1-e\).
Every infinite autonomous guarded orbit has infinitely many such events,
because no finite row equals either template. Conversely, an infinite
orbit of this partial event map covers every intervening guarded macro.
There is no right-realizability assumption in either direction.

A natural proposed descent quantity is the remaining odd charge

\[
Q(A,e)=(127A+a_e)/2^{4B}.
\]

It does not decrease, even across consecutive legal switches. The exact
finite orbit beginning at 25792 has

| macro | complete row | symbol | \(B\) | \(Q\) |
|---:|---:|---:|---:|---:|
| 0 | 25792 | 0 | 1 | 204725 |
| 1 | 410831 | 1 | 1 | 3260975 |
| 2 | 6582976 | 0 | 1 | 52252373 |
| 3 | 105332015 | 1 | 1 | 836072873 |

The first three transitions are legal events. Width also increases by
\(4B\). The existing timing bound gives only
\(B\le\lfloor(w+6)/4\rfloor\) or
\(B\le\lfloor(w+1)/4\rfloor\), with this *increasing* width.
Neither quantity proves that events terminate.

There is a stronger obstruction to a proof based solely on forbidden
finite event patterns:

**Finite-word realization.** For every binary word
\(e_0\ldots e_{N-1}\), there is exactly one residue \(C_N\) modulo
\(2^{4N}\) whose first \(N\) macros are guarded with these symbols.
Choosing \(0\le C_N<2^{4N}\) gives a finite initial row.

**Proof.** Prescribe the \(4N\) response bits obtained by concatenating
\((e_k,1,0,0)\). The finite-horizon boundary coding lemma gives a
unique initial prefix of length \(4N\). Inverting one block by (4)
gives its four initial left bits all equal to \(e_k\), hence the
required macro nibble. Its zero extension is finite and has the same
response through this horizon. \(\square\)

In particular, finite left rows can have arbitrarily many consecutive
legal changes. Any finite word in the autonomous symbol sequence is
possible. A bound depending on initial width, or a well-founded measure
retaining information about the complete finite row, is still possible;
the theorem does not rule either out. It does rule out treating any
fixed forbidden response word, including 010, as an autonomous mortality
lemma. For example,

\[
1216\longmapsto26319\longmapsto409952
\]

has guarded symbols 010. This particular finite prefix cannot lift to a
right row, by Section 1, despite passing the autonomous guards.

### 6.3 Zero-tail exclusion is equivalent to mortality, not a reduced lemma

The finite-word construction supplies compatible integers

\[
C_{N+1}=C_N+2^{4N}b_N,\qquad b_N\in\{0,\ldots,15\}.       \tag{14}
\]

For any proposed infinite symbol sequence, \(C_N\) is its unique
inverse prefix and the digits \(b_N\) are forced, not independent
choices. This would construct a *single finite* indefinitely guarded
row precisely if these integers eventually stabilize, equivalently if
\(b_N=0\) for all sufficiently large \(N\). Arbitrarily long finite
realizations alone do not establish that stabilization.

Periodic or eventually periodic run schedules cannot supply it. This
obstruction is already autonomous: if the response is eventually
periodic, (4) makes every left column periodic from the same time with
the same period (enlarge it to a multiple of four). A nonzero finite
row's leftmost one moves left every step, contradicting that simultaneous
column periodicity. No actual right row is needed. The zero row is no
exception: \(M(0)=3\), so it fails immediately. Thus a successful
construction must use a non-eventually-periodic response; that possibility
has not been excluded.

The following is an equivalent reformulation of the remaining mortality
problem, after the periodic case has been excluded. It is **not** a new
intermediate lemma or a new proof route:

> **Aperiodic zero-tail exclusion (unproved).** For every
> non-eventually-periodic binary sequence \(e\), the inverse prefixes
> computed from response blocks \((e_k,1,0,0)\) by (4) have
> \(C_{N+1}>C_N\) for infinitely many \(N\).

Together with the proved periodic-response obstruction, this statement would
prove universal autonomous mortality. Its negation would give a finite
integer \(L=\lim C_N\) with an indefinitely guarded orbit, without
assuming a periodic response. In event coordinates, the identical open
step is whether a positive integer can pass (12) on every iteration of
the partial event map. The 28-periodic *local* switch table does not
make the complete-row event state finite and does not prove escape.
This reformulation supplies no reduction in difficulty and no termination proof.

There is no indefinitely guarded finite candidate established here, so
there is no candidate-specific right-realizability conclusion. If one
is constructed, realizability still requires nonempty compatible right
prefix sets at every horizon, and then compactness gives one right row;
neither periodicity nor the two-bit graph alone may replace that test.

The certificate for this section is run with:

```
uv run --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/autonomous_0011_events.py
```

It verifies all 112 phase/defect identity cases, all 56 switch-table
entries, 384 targeted cylinder checks against direct evolution, and four
finite inverse constructions. It also checks (15) at 175 time slices
of seven fixed rows, including the last nonzero bit and the zero-tail
boundary, and (18)–(20) at the applicable times in 150 nonzero-row slices.
These checks use forward evolution, without a guard-survival search.
Its output is `autonomous_0011_events.json`.
The arbitrary-length claims use the permutation-period proof and the
boundary coding lemma, rather than extrapolation from these examples.

### 6.4 Direct attack on the eventual zero exterior: causal equations, no closure

The key archived result of this autonomous attempt is finite-word
realization in Section 6.2. It rules out every fixed forbidden response
word as an autonomous obstruction. The following attack uses the original
inverse recurrence (4), without enlarging the switch table or searching
for longer survivors.

For response blocks \((e_k,1,0,0)\), the first two columns are

\[
u_0(t)=(0011)_{t\bmod4},\qquad
(u_1(4k),u_1(4k+1),u_1(4k+2),u_1(4k+3))=(e_k,0,0,1).
\]

Unrolling (4) along a diagonal gives the exact identity

\[
u_{t+1}(0)=u_1(t)\oplus
 \bigoplus_{j=1}^{t}
 \bigl(u_j(t-j)\lor u_{j-1}(t-j)\bigr).                 \tag{15}
\]

For \(t=0\) the XOR is empty. For general \(t\), substitute (4)
successively for \(u_{t+1}(0),u_t(1),\ldots,u_2(t-1)\);
the displayed OR terms are exactly the terms left after substitution.
Every term on the right except \(u_1(t)\) depends only on the center
and first-column samples at times at most \(t-1\). Indeed,
\(u_j(s)\) uses first-column samples only through \(s+j-1\),
by induction in (4).

Consequently, \(b_N=0\) for every \(N\ge N_0\) imposes the following
explicit causal restrictions on the response, for every such \(N\):

\[
\boxed{
\begin{aligned}
e_N&=\bigoplus_{j=1}^{4N}
       \bigl(u_j(4N-j)\lor u_{j-1}(4N-j)\bigr),\\
0&=\bigoplus_{j=1}^{4N+r}
       \bigl(u_j(4N+r-j)\lor u_{j-1}(4N+r-j)\bigr),
       &&r=1,2,\\
1&=\bigoplus_{j=1}^{4N+3}
       \bigl(u_j(4N+3-j)\lor u_{j-1}(4N+3-j)\bigr).
\end{aligned}}                                                   \tag{16}
\]

These are obtained from the four individual zero bits of \(b_N\),
not from an assumption about temporal periodicity. The first equation
forces \(e_N\) from \(e_0,\ldots,e_{N-1}\); the next three are
compatibility tests after that choice, with no further response bit
available to repair them. Thus a fixed response prefix has **at most
one** infinite continuation with this zero-digit cutoff. It may instead
fail one of the three tests. The tests at phases one, two and three
are precisely what the zero-exterior continuation must satisfy to retain
the autonomous nibble guard; they are not right-realizability tests.

This gives a deterministic continuation procedure, but not a finite-memory
one: the displayed diagonals have length \(4N+r\). No cancellation
reducing them to a uniformly bounded response window or a decreasing
quantity has been established. In particular, uniqueness of continuation
does not imply eventual periodicity. Formula (16) is an unrolling of the
existing recurrence and is recorded as the exact unresolved compatibility
condition, **not** promoted as another reduction of mortality.

The other direct consequence of the zero exterior is useful for locating
the failed periodicity argument. Suppose the resulting finite row is
nonzero, with last one at distance \(m\). Rearranging (4) gives

\[
u_j(t+1)=u_{j+1}(t)\oplus(u_j(t)\lor u_{j-1}(t)).       \tag{17}
\]

Starting with the zero exterior, induction in (17) yields

\[
u_j(t)=0\ (j>m+t),\qquad u_{m+t}(t)=1,
\]
\[
u_{m+t-1}(t)=1\ (t\ge1),\qquad
u_{m+t-2}(t)=0\ (t\ge2),                              \tag{18}
\]
and the next diagonal alternates:

\[
u_{m+t-2}(t+1)=1\oplus u_{m+t-3}(t)\qquad(t\ge3).    \tag{19}
\]

More generally, at depth \(q\) behind the moving edge the exact update is

\[
\begin{split}
u_{m+t+1-q}(t+1)
={}&u_{m+t-(q-2)}(t)\\
 &\oplus\bigl(u_{m+t-(q-1)}(t)\lor u_{m+t-q}(t)\bigr).
\end{split}                                                    \tag{20}
\]

Terms beyond the edge are zero. For each **fixed** depth bound \(q\),
once all these sites are strictly left of the center, the first \(q+1\)
edge bits evolve as a closed finite deterministic system by (20), so
that strip is eventually periodic. This does not make the boundary
response eventually periodic: \(e_k=u_1(4k)\) lies at depth
\(m+4k-1\), which increases without bound. Neither a uniform bound
on the relevant strip depth nor a common eventual period follows.
Thus (18)–(20) supply concrete consequences of the zero digits but do
not close any of the three compatibility tests in (16).

**Branch stopped.** This attack establishes neither eventual periodicity
of \(e\), an unavoidable violated guard, another contradiction, nor
a genuine finite survivor. It produces no strictly more tractable
intermediate mortality lemma. The precise unresolved condition is whether
some finite prefix and cutoff \(N_0\) allow the forced first equation
of (16) to pass all three remaining equations for every \(N\ge N_0\).
Any such infinite continuation must be non-eventually-periodic by the
existing edge argument; proving that it cannot exist is still the original
autonomous mortality problem. No switch-table expansion, equivalent new
state encoding, or longer-survivor collection is warranted by this result.

This stopping decision concerns the stronger autonomous problem only.
Singleton exclusion retains its actual-origin and right-evolution
constraints and does **not** require universal autonomous mortality.
Failure of this branch proves no necessity of solving that stronger
problem for the singleton case.

## 7. Birth-budget attempt: exterior defect flux and replenishment

**Archived as failed arguments.** Neither count is an active descent
candidate. Section 8 completes their balances and audits an actual-origin
property; it does not add offsets, weights, or features to either count.

2026-10-12. This is an unsuccessful proof attempt for **all-onset singleton
0011 exclusion**, with explicit failures of two proposed quantities. It
does not assert an intermediate singleton progress lemma.

**Conditional proof.** Fix an arbitrary onset r and assume infinite 0011
compatibility. Sections 7 and 10 of `RESULTS.md` give entry J and infinitely
many lawful births. If a finite-valued V on the complete coupled states
satisfies V(S_k)>=L_r and V(S_(k+1))<=V(S_k)-birth_k for k>=J, then

    sum_(k=J)^(N-1) birth_k <= V(S_J)-V(S_N) <= V(S_J)-L_r.

This contradicts infinitely many births. The bound may depend on r.
The deadline theorem follows from the finite bridge and the exact
singleton edge X_t(-t)=1, X_t(j)=0 for j<-t; a last head change would
violate its next-change deadline. Infinite changes in a binary sequence
give infinite births. No uniform-onset estimate or other center word is
used in this conditional proof.

The domain for applying such a proof remains the actual complete H_r,
the complete left and right rows, the origin equations, and absolute
time. Under the compatibility hypothesis, deterministic Rule 30 extends
H by four rows and preserves all these facts. The left guard, its branch
agreement with the right head, and A0 closure are the established
necessary conditions. The finite examples below are **not** substituted
for this domain.

### 7.1 Trying to spend template discrepancies

Use zero-based outward left indices j, so bit j is cell -(j+1). At a
block boundary the two templates are

    P0(j)=[j mod7=4],       P1(j)=[j mod7<6].

Let A be the complete finite left row of width w and let e be its lawful
head. The count of discrepancies on the entire half-line is infinite:
outside A it equals P_e. The natural nonnegative finite replacement is

    N_e(A)=sum_(0<=j<w) (A_j XOR P_e(j)).

For a nonzero finite row, each physical update increases w by one: at
the new outer site the original rule is f(0,0,1)=1, and farther sites
remain zero. Hence the next macro B=M(A) has width w+4. For a singleton
state at absolute time t>=1, w=t exactly. This is where the actual
moving exterior enters, and it supplies expansion rather than a fixed
set of discrepancy sites.

There is an exact balance law. Put d_j=B_j XOR P_e(j), and let f be the
next head. Then

    N_f(B)-N_e(A)
      = sum_(j<w) [(B_j XOR P_e(j))-(A_j XOR P_e(j))]
        + sum_(w<=j<w+4) d_j
        + sum_(j<w+4) (P_e(j) XOR P_f(j))*(1-2*d_j).       (21)

The first term is physical evolution in the old interval, the second
is its newly included exterior, and the third changes the template.
To prove (21), first compare both rows to P_e, split the interval at w,
and use (d XOR b)-d=b*(1-2d). No sign has been assigned to any term.
At a birth the reference changes at residues 0,1,2,3,5 modulo seven.
Thus even though the right row resets to 111 locally, the proposed
left discrepancy count changes reference throughout its growing width.

**An unbounded gain at one lawful birth.** For every n>=3 put m=7n and

    A_n=4032+2^m,       Y=14,       center=0.

These are complete finite nonsingleton configurations with zero exterior.
They satisfy center 0011 through inclusive time 12, and their first
three right heads are 011. Direct four-step local evaluation gives

    M(4032)=56511,
    M(A_n)=56511+401*2^(m-4).                            (22)

Here 4032 occupies indices 6,...,11. An isolated bit, four cells away
from any boundary, has four-step descendants with relative pattern
401=2^8+2^7+2^4+1. Radius-four cones cannot meet both this low component
and the bit at m>=21; their initial separation exceeds eight. Therefore
the two descendant patterns are disjoint and (22) holds for every n,
not merely the checked instances. The driven center only affects the
low component. Full local evolution from (4032,0,14) gives block rows

    left:   4032, 56511, 910159;
    right:    14,   239,   3623.

Their guards are 0,15,15 with matching heads 0,1,1. The enclosing
original center equations give the twelve updates. The additional
initial bit at distance m+1>12 cannot change that center cone.

The initial width is 7n+1. Its template P0 has n ones; the low component
has six ones, exactly one on a P0 one, and the outer bit lies on a P0
zero. Thus N_0(A_n)=n+5. The successor has width 7n+5; P1 has 6n+5 ones.
All twelve ones of 56511 and all four isolated-bit descendants lie on
P1 ones. Hence

    N_1(M(A_n))=6n-11,
    N_1(M(A_n))-N_0(A_n)=5n-16.                         (23)

For n>=4 this is positive and unbounded with n. These examples refute
birth consumption by this quantity on the finite coupled domain, even
with three lawful guarded blocks. They do not refute it on singleton
states: the rows have unequal left and right support widths and cannot
be any H_t row. No exclusion of these examples proves singleton coverage.

### 7.2 Subtracting the exterior does not establish a budget

One can remove the template's exterior baseline exactly:

    D_e(A)=sum_(j>=0) [(A_j XOR P_e(j))-P_e(j)]
          =sum_(j<w) A_j*(1-2P_e(j)).                   (24)

This sum is finite and independent of padding by zeros. It accounts
for the complete zero exterior without a truncation error. In (23),
the signed counts are 5 and -16, so the unbounded positive gain there
disappears. The cost is that neither nonincrease nor the required
time-independent lower bound has been proved.

Nonincrease already fails on a complete legal finite evolution. Start
with left 233408, center 0, right 94. Original-rule evolution matches
0011 through inclusive time 20, with the following exact block rows:

| k | Complete left | Complete right | e | N_e | D_e |
|---|---:|---:|---:|---:|---:|
| 0 | 233408 | 94 | 0 | 9 | 7 |
| 1 | 3650751 | 1479 | 1 | 7 | -12 |
| 2 | 58402767 | 24241 | 1 | 11 | -12 |
| 3 | 934521872 | 379746 | 0 | 13 | 9 |
| 4 | 14952201168 | 6183114 | 0 | 17 | 12 |

The birth reduces D by 19, but the death replenishes 21 and the next
quiet step adds 3. In particular the count ends five units above its
initial value despite one birth. All displayed blocks pass the left
guard and match the legal right head. This is a nonsingleton
counterexample to this candidate on the necessary finite coupled domain,
not a singleton counterexample.

For singleton states the elementary bound is only D_e(A)>=-w=-t.
The finer template-density bound also decreases without bound with t.
Neither bound can telescope to a finite birth budget. Rows consisting
of successively longer P1 prefixes make (24) arbitrarily negative on
the larger finite-row domain, but that observation does not disprove
an r-dependent lower bound along a fixed hypothetical singleton orbit.
Establishing such a bound would require additional origin information;
none follows from removing the infinite exterior baseline.

### 7.3 Trying the response-window endpoint after a reset

At a birth arriving at block b, the reset proves e_b=e_(b+1)=1. The
legal seed 94 above has heads 01100: equality can already end at b+2.
Thus even complete legal right evolution and several coupled left
guards do not make this reset interval longer than two blocks.

Apply the exact bridge with response start t0=r+4b, Q=4. Its head
comparisons require a constant word through block 2b+C, where
C=floor((r+7)/4). That is b+C+1 heads, whereas the reset supplies two.
Since b>=1 and C>=1, the guaranteed interval is too short. In the
displayed legal example b=1 and e_3=0, so the extra comparison fails.
The arithmetic applies to an actual onset r; the example only tests
what the local reset can imply without singleton origin.

Allowing Q=4q and a phase offset rho does not repair this deduction.
The exact comparisons, from Section 9 of `RESULTS.md`, are

    e_k=e_(k+q),
    b+[rho>0] <= k <= 2b+q+floor((r+2rho-1)/4).          (25)

For q>1 the reset supplies no such full repeated word. No failure of
all possible windows is inferred from this short example. The attempted
coverage argument lacks control of the required repetitions up to the
right endpoint in (25).

The precise unproved inference in the budget attack is that actual
singleton origin prevents indefinite replenishment of the finite
discrepancies while the complete legal right orbit keeps producing
births. Equations (21)-(24) expose the terms that must be controlled;
the moving zero exterior alone provides neither their sign nor a
bounded total. A successful origin-specific argument must prove that
control on the retained coupled domain. The alternative attempt lacks
the endpoint coverage (25). Neither gap has been filled here.

Reproduce the exact targeted checks with:

    uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/check_defect_budget.py

The checker reuses the existing independent numbered Rule 30 truth table
and full zero-exterior row evolution, rather than the bitwise macro
producer. It records all 73 complete physical rows of the four selected
family controls and the signed-count control in `defect_budget_checks.json`.
The all-n proof is the disjoint-cone and bit-count argument above.

## 8. Complete balances and the singleton edge: no finishing mechanism

For a lawful macro write A'=M(A), w=bitlength(A)>0, w'=w+4,
e=e_k, f=e_(k+1), p_j=P_e(j), and h_j=P_f(j)-P_e(j).
The exact balances, including the newly occupied exterior, are

    Delta N = I_e + X_e + S_ef,
    I_e = sum_(j<w) (A'_j-A_j)(1-2p_j),
    X_e = sum_(w<=j<w+4) (A'_j XOR p_j),
    S_ef = sum_(j<w+4) h_j(1-2A'_j);

    Delta D = I_e + E_e + T_ef,
    E_e = sum_(w<=j<w+4) A'_j(1-2p_j),
    T_ef = -2 sum_(j<w+4) A'_j h_j.                 (26)

The origin property examined here is the **exact singleton moving-left-edge
strip at the absolute clock**, together with support endpoints -t and t.
It is proved below from the initial condition and preserved by the actual
rule. It excludes both archived initial seeds, but does not bound the
troublesome gains. No stronger interior origin invariant is established.

### 8.1 Birth, death, quiet, and exterior terms

Put Z={j: j mod7 is 0,1,2,3,5}. On Z, P1-P0=1; off Z it is zero.
Thus (26) gives the complete event table:

| Event | Delta N | Delta D |
|---|---|---|
| birth 0->1 | I_0+X_0+sum_(j<w+4,j in Z)(1-2A'_j) | I_0+E_0-2 sum_(j<w+4,j in Z) A'_j |
| death 1->0 | I_1+X_1-sum_(j<w+4,j in Z)(1-2A'_j) | I_1+E_1+2 sum_(j<w+4,j in Z) A'_j |
| quiet e->e | I_e+X_e | I_e+E_e |

Proof: for bits a,p, (a XOR p)=p+a(1-2p). Subtract on the old
interval, add the four new sites, and change p to P_f. This proves
both laws without a sign assumption. It also proves

    Delta N - Delta D
      = sum_(w<=j<w+4) P_e(j) + sum_(j<w+4) h_j.    (27)

There are no omitted sites beyond w+4: their contribution to D is zero.
For N they are excluded by definition. Equation (27) is their exact
baseline accounting, not a proposed repair. The exterior term satisfies
0<=X_e<=4 and -4<=E_e<=4; a per-step bound is not a bound on its sum
over infinitely many steps.

For the archived signed-count control, the components are:

| Event | I_e | X_e | S_ef | E_e | T_ef | Delta N | Delta D |
|---|---:|---:|---:|---:|---:|---:|---:|
| birth | 4 | 2 | -8 | 1 | -24 | -2 | -19 |
| quiet 1 | 3 | 1 | 0 | -3 | 0 | 4 | 0 |
| death | 4 | 0 | -2 | -3 | 20 | 2 | 21 |
| quiet 0 | 2 | 2 | 0 | 1 | 0 | 4 | 3 |

For N, the birth reference-switch sum contains about 5w/7 sites and
has no negative sign guarantee; (23) gives its unbounded net gain.
I_e can also replenish on quiet steps, and the nonnegative exterior
increments have no established summable bound. For D the birth switch
term is nonpositive, but I_0+E_0 need not be dominated by it; deaths
explicitly add twice the occupied Z sites. Quiet-step I_e+E_e can be
positive. In addition D has no proved time-independent lower bound
along a hypothetical compatible singleton orbit. Removing the baseline
therefore establishes neither birth expenditure nor a finite budget.

For clarity, the exact telescoping identity for either V=N or D is

    V_N-V_J = sum_birth Delta V + sum_death Delta V
                              + sum_quiet Delta V.       (28)

If beta_k is the birth indicator, set g_k=max(0,Delta V_k+beta_k).
Then, without assuming local nonincrease,

    sum_(J<=k<N) beta_k <= V_J-V_N + sum_(J<=k<N) g_k. (29)

A lower bound V_N>=L_r and a finite total sum g_k<=G_r would close
the budget. Neither needed pair of bounds is proved. This formula is
only a sufficient test for the original counts, not a new fitted count.

### 8.2 An actual origin property, and exactly what it controls

Let X_0(i)=[i=0], and define z_t(d)=X_t(-t+d), d>=0. Set z_t(d)=0
for d<0. Radius one and f(0,0,1)=f(1,0,0)=1 prove by induction

    X_t(i)=0 for |i|>t,     X_t(-t)=X_t(t)=1.

Applying the original rule at site -(t+1)+d proves

    z_(t+1)(d)=f(z_t(d-2),z_t(d-1),z_t(d)),
    z_0(d)=[d=0].                                      (30)

For every fixed q the first q entries are a closed triangular system:
no entry at depth >=q is read. Consequently the predicate

    F_q(t): support endpoints are -t,t and
            (X_t(-t+d))_(0<=d<q)=Pi_q^t(1,0,...,0)

holds from the singleton initial condition, and actual evolution
preserves it with clock t+1. This is an induction for every t, not
a comparison with one saved row. For t>=2 the first three entries are
110: the zeroth stays 1, the first becomes 1 at t=1 and stays 1,
and the second becomes 0 at t=2 and stays 0 by (30).

The archived A_n has outer prefix 100 and the seed 233408 has prefix
111. At their widths both violate this theorem; they also have unequal
left/right support widths. This identifies a real structural mismatch.
It supplies no replenishment inequality by itself.

Here is its exact limitation, valid for every fixed q>=3, rather than
only for the three-bit prefix. At time t=w>q the strip is wholly left
of the center. Prescribing its top q left bits fixes only those q bits.
After four steps its direct effect is confined to the top q+8 left
positions. Contributions of such a component to Delta D have absolute
value at most 2q+8. The remaining old-interval terms in (26) are not
fixed by F_q. The following constructions prove that they really can
have unbounded positive gains while this origin predicate is preserved.

**Fixed-strip insufficiency lemma.** On complete finite configurations
with F_q(w), exact symmetric support, and lawful coupled evolution,
N has unbounded single-birth gains and D has unbounded single-quiet-step
gains. Here "lawful" means the finite indicated interval, not infinite
compatibility or singleton reachability.

Proof for N: retain the low left component 4032 and low right component
14 from Section 7.1. At the top of a left interval of width w place
the q bits Pi_q^w(1,0,...,0), with zeros between this component and
4032; choose w>q+40. Add a right one at index w-1, leaving a gap
above 14. The support endpoints are exactly +/-w. The altered sites
are outside the center's twelve-step cone, so the existing legal birth
is unchanged. F_q persists by (30) throughout actual evolution.
Both the initial and successor left populations are O(q+1): the two
separated components expand by at most four sites on each side in one
macro. For any finite A,

    N_e(A)=sum_(j<w) P_e(j)+D_e(A),  |D_e(A)|<=popcount(A).

The template populations are w/7+O(1) and 6(w+4)/7+O(1).
It follows that Delta N=5w/7+O(q+1), unbounded as w grows.
The constants in O(q+1) are independent of w. Matching a fixed
singleton strip and both endpoints has not removed the bulk switch term.

Proof for D: retain low left A=934521872 and right R=379746, the
archived quiet 0->0 step, whose Delta D is 3. Insert m isolated left
ones at indices a_i=44+14i, 0<=i<m. Put the same q-bit singleton
strip at the top, choosing w-q>max(a_i)+9, and add the far right
endpoint as above. The low component ends at index 29, all isolated
cones are separated by more than eight, and the top component is also
separated. No changed site affects the four-step center/guard cone.
The four-step descendants of an isolated one at a are at
a-4,a,a+3,a+4, as established in (22). For a mod7=2 these sites
have residues 5,2,5,6, all of P0-value zero. Its D0 contribution
therefore changes from 1 to 4, a gain of 3. Disjoint cones and the
quiescent zero background make these contributions additive. The top
component has at most q initial and q+8 final occupied sites, so

    Delta D_0 >= 3+3m-(2q+8).

This is unbounded with m while F_q and the symmetric endpoints persist.
No new response-reset examples are used for the window argument.
These constructions concern the balance terms only. QED.

This lemma does not refute an estimate on the actual singleton orbit.
The constructed states have not been proved to have singleton prehistory.
The unbounded gains occur across increasing widths; they do not disprove
an onset-dependent finite total along any one orbit. No claim about such
a total follows from these finite controls.
It proves the narrower negative statement that the specific preserved
origin facts F_q and symmetric support cannot imply either proposed
local nonincrease or a uniform one-step gain bound. Taking all depths
simultaneously recovers the whole row;
that tautological strengthening supplies no bound on (26). No estimate
using that full interior history is obtained in this attempt.

### 8.3 Accepted obstruction: compatibility forbids reset amplification

At a birth arriving at b, put C=floor((r+7)/4). For q=1 the existing
bridge needs e_b,...,e_(2b+C) all equal to 1, a length
L=b+C+1. The reset proves only e_b=e_(b+1)=1.

Boundary coding from Section 2 gives a concrete exact distinction.
Under coupled compatibility, L such head blocks have forced response
(1100)^L. They are equivalent to agreement of the complete left row
A_b with P1 on its first 4L bits (including its zero exterior).
Equivalently d_1(A_b)>=4L+1. The reset guarantees only agreement on
the first eight bits, d_1(A_b)>=9. Thus the missing amplification is

    d_1(A_b)>=9  ==>  d_1(A_b)>=4(b+C+1)+1,          (31)

on actual compatible singleton states, not on arbitrary legal rows.
Its conclusion would already contradict the finite-left bound
d_1(A_b)<=w_b+2, w_b=r+4b: writing r=4a+s, 0<=s<4,

    4(b+C+1)-w_b = 4 floor((s+7)/4)+4-s
                 = 8,11,10,9 for s=0,1,2,3.

**Precise hypotheses and conclusion.** Let r>=0 be an integer onset,
H_r the complete singleton derivation, and b>=1 a birth block after A0
entry. Drive by 0011 starting at r. Assume coupled compatibility at every
integer time from r through r+4(2b+C+1), inclusive; this includes every
full block b,...,2b+C and its outgoing center value. Infinite compatibility, as in the exclusion argument, is
more than sufficient. Let A_b be the actual complete left row at
absolute time r+4b, with zero exterior; its width is w=r+4b.
If all L=b+C+1 heads in this interval were 1, their masked response
would be (1100)^L. Boundary coding would give d_1(A_b)>=4L+1.
But P1=(1111110)^infinity has a 1 at distance w+1 or w+2, where A_b
is zero, so d_1(A_b)<=w+2. For r=4a+s the gap between these lower
and upper bounds is

    (4L+1)-(w+2) = 7,10,9,8 for s=0,1,2,3.

Every gap is positive. Thus this window is impossible under the stated
compatibility hypothesis. Birth is used to identify the proposed
all-one reset window; the incompatibility of the two bounds needs only
the width and the specified response. Left-reset amplification cannot
supply the window while preserving compatibility. Equation (31) is
retired as an amplification target, not left open for further repair.

This does not invalidate the bridge. An independently proved right-side
constraint forcing this window from the complete singleton-derived
right row would contradict compatibility, which is exactly the desired
use of the bridge. The same distinction applies to general periodic
windows via the finite bridge. Section 9 investigates the right direction
without using left compatibility to generate a response.

**Outcome C accepted and archived (2026-10-12).** Both defect-count arguments are archived. This attempt
supplies no finishing mechanism. The failed budget inference is that
singleton endpoint/front constraints bound the bulk evolution and
template-switch gains (or their cumulative totals); the fixed-strip
lemma proves those constraints insufficient. The failed window inference
is (31): under compatibility the onset-dependent interval is forbidden,
not merely unsupported by the two-head reset.
No assumption is made that the full singleton origin permits or forbids
the observed replenishment. That interior origin implication is unresolved.
N and D are retired; the fixed moving-edge strip will not be enlarged.

Reproduction: `uv run --offline --no-project python
experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/check_origin_balance.py`.
Its JSON records independent physical-rule checks of (26), the archived
component table, singleton strip preservation, and separated-component
identities. The arbitrary-width conclusions use the proofs above.

## 9. Independent complete-right investigation: no all-onset implication obtained

The right trajectory in this investigation is defined without a left
guard or a compatibility filter. For each integer r>=0, construct the
entire H_r=(X_0,...,X_r) by original Rule 30 from delta_0. Set
R_0=(X_r(1),X_r(2),...) with its complete zero exterior, and evolve

    R_(s+1) = ((R_s << 1) OR c_s) XOR (R_s OR (R_s >> 1)),
    c_s = (0011)_(s mod4),    h_s=(1-c_s)*(R_s AND 1).

Here s counts physical steps after onset; e_k=R_(4k) AND 1 and
G=G_1 G_1 G_0 G_0. Every bit of the growing right row is retained.
The complete origin is the actual singleton history up to r; the driven
future is an independently defined legal right half-plane. It is not
asserted to be the actual singleton future after the center ceases to
match 0011. This distinction permits a right theorem to be proved
without assuming the compatibility it is meant to contradict.

### 9.1 Constant and general periodic windows

After A0 entry J, the existing right calculation gives h_(4k+i)=
(e_k,1,0,0)_i. For a>=J, phase offset 0<=rho<4 and q>=1, test the
existing exact endpoints

    t0=r+4a+rho,  Q=4q,  U=2t0+2Q,
    A=a+[rho>0],  B=2a+q+floor((r+2rho-1)/4).

The comparison is e_k=e_(k+q) for every A<=k<=B, including the last
required head e_(B+q). This is a certificate test from Section 9 of
RESULTS.md, not a new dynamical implication or renamed coverage lemma.
q=1 tests constant heads; q>1 is also tested with genuinely nonconstant
words. Before A0 entry the masked blocks are zero; a trajectory that
never enters has constant masked response. The bounded experiment below
only searches starts after observed entry and makes no universal entry
assumption.

`check_right_windows.py` constructs and retains the full singleton rows
H_64, so each H_r for 0<=r<=64 is an exact prefix, not a moving-edge
approximation. It evolves each complete right row for 257 blocks and
searches J<=a<=96, 1<=q<=32 and all four phase offsets, retaining only
windows whose full endpoint is present. It independently replays the
selected windows by the original eight-entry Rule 30 truth table,
including all newly occupied right cells and the zero exterior. The
original full singleton future is consulted only afterward to record
the first actual center mismatch; it is not a search condition.

All 65 origins have a finite constant-head certificate in this bounded
search. Four also have a nonconstant certificate: r=3,16,26,56. This is
finite evidence, not a claim about eventual response settling. Selected
certificates, minimizing U within each searched kind, are:

| r | Kind | a | rho | q | t0 | U | Actual first center mismatch |
|---:|---|---:|---:|---:|---:|---:|---:|
| 6 | constant | 4 | 1 | 1 | 23 | 54 | 12 |
| 20 | constant | 2 | 1 | 1 | 29 | 66 | 24 |
| 56 | nonconstant | 0 | 0 | 7 | 56 | 168 | 56 |
| 56 | constant | 93 | 1 | 1 | 429 | 866 | 56 |

The r=56 example shows why retaining general periods matters to finite
certification: the nonconstant window has a much earlier bridge endpoint.
Its actual center already disagrees at onset, so it is not a surviving
compatible candidate. The r=6 and r=20 rows do match initially, but
already fail before their certified endpoints. No contradiction between
these certificates and Section 8.3 arises: the required compatibility is
absent. The search does not prove that the listed periods are eventual
periods or that these windows persist forever.

### 9.2 What the complete right dynamics does not yet prove

The origin construction selects a specific right row for every r, but
does not give an induction of response windows from r to r+1. The
actual one-step update uses X_r(0), whereas the newly imposed drive
restarts at phase zero for each onset. Likewise identifying G(Y_r) with
Y_(r+4) by determinism is justified when the actual intervening center
drive matches the four imposed bits; this does not establish an
unconditional closure law for onset rows.
The complete right support grows under the imposed drive, so finiteness
of R_0 does not make its forward orbit a finite-state system.

The exact rewrite in RESULTS.md Section 2 retains an unbounded evolving
tail with a prefix-dependent correction. It supplies neither a decreasing
tail quantity nor a bound on successive response changes. The existing
closed caps prove constant response after capture, but no induction from
the complete H_r proves capture for every r. Finite-word realization and
the projected head constraints do not resolve this: the synthetic
no-window stream of RESULTS.md Section 9 is not a certified legal right
orbit, and cannot serve as a counterexample to the right direction.

**Deliverable: no new all-onset right-dynamical implication forcing an
adequate response window has been obtained.** No proof of settling for
every finite right row, or even for every singleton-derived onset row,
is asserted. No legal singleton-derived counterexample to the independent
right direction is established either. The finite certificates above
are verified instances of the existing bridge test, not a replacement
lemma. Outcome C remains accepted; N, D and fixed-strip enlargement
remain stopped.

Reproduction:

```
uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/check_right_windows.py
```

`right_windows_checks.json` contains the complete origin rows, seeds,
head traces, search bounds and certificate endpoints. The checker verifies
64 original full-row transitions, 7,942 scalar right updates, the four
residue gaps in Section 8.3, and rejection of 48 last-head omissions
across all onset residues and phase offsets. The residue formula and
boundary-coding proof establish the left obstruction for all r and b;
the right computations remain explicitly bounded.

## Reproducible checks and preservation

Run:

```
uv run --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/constraint_relaxations_strengthening.py
```

The checker independently evolves original full configurations for the
coupled guard and finite inverse tests, checks the complete six-bit right
transition table, checks the three exact inverse-column cycles, and checks
first-difference timing on finite examples. Its new JSON records the tables,
results, and hashes of the unchanged original report and certificates.
All arbitrary-length conclusions come from the displayed preservation,
inverse, and first-difference lemmas. No support expansion, observer-depth
expansion, coefficient refinement, or longer-word search is used.
