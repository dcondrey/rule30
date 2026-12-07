# Exact distant-time queries on fixed strips of the actual Newton iterates

Date: 2026-09-14. **Proved:** for each fixed positive Newton round, a finite
spatial strip of the actual initialized approximation is purely periodic in
time, with a period polynomial in strip width. Its distant-time value can
be obtained by constructing and powering a finite matrix. Construction is
included in the algorithm and cost. **This does not solve P3:** the center
query has spatial index equal to its time, and the proved sufficient number
of Newton rounds grows with that index.

Verifier: [p3_newton_strip_floquet.py](../../../experiments/rule30/p3_newton_strip_floquet.py).
Artifact: [p3-newton-strip-floquet.json](../../../experiments/rule30/p3-newton-strip-floquet.json).

## 1. Actual initialization and a triangular matrix

Use the moving index j and initialized Newton sequence of the
[error-wedge theorem](RESULTS-p3-newton-error-wedge.md). Write a^(k)_t for
round k at time t; every round starts from the singleton polynomial 1.
Round zero is zero at positive times. Consequently

\[
a^{(1)}_t=(1+X+X^2)^t.
\]

For a positive-round reference a and its next Newton row v, the update is

\[
v'_i=v_i+(1+a_{i-2})v_{i-1}+(1+a_{i-1})v_{i-2}
                 +a_{i-1}a_{i-2}.                 \tag{1}
\]

Negative indices are zero. Every positive round has coefficient v_0=1
at every time. On the vector (v_0,...,v_j), replace the last term in (1)
by a_(i-1)a_(i-2) v_0. This defines a matrix M_j(a) over F2 which agrees
with the update on the invariant set v_0=1. It is lower triangular with
all diagonal entries 1. The only reference coefficients it needs are
a_0,...,a_(j-1); the reference coefficient at j is unnecessary.

For example, when i=2 the coefficient of v_0 is the XOR of both applicable
contributions, not two separate matrix columns. Since a_0=1, equation (1)
then reduces to v'_2=v_2+1. The verifier checks such overlaps explicitly.
At j=0 the entire answer is the constant 1.

## 2. An all-round period theorem

Define

\[
Q(j)=2^{\lceil\log_2(j+1)\rceil},\qquad P_k(0)=1,
\]
\[
P_1(j)=Q(j),\qquad
P_k(j)=Q(j)P_{k-1}(j-1)\quad(k\ge2,\ j\ge1).       \tag{2}
\]

For every k>=1 and j>=0, the prefix a^(k)_t modulo X^(j+1) is purely
periodic from time zero, with period dividing P_k(j). These are sufficient
periods, not claimed minimal periods. For j>=1,

\[
P_k(j)=\prod_{h=\max(1,j-k+1)}^j Q(h)
       \le [2(j+1)]^{\min(k,j)}.                   \tag{3}
\]

**Proof.** For k=1, Frobenius gives

\[
(1+X+X^2)^{Q(j)}=1+X^{Q(j)}+X^{2Q(j)}
                         \equiv1\pmod {X^{j+1}}.
\]

For k>=2, the needed reference strip has period
P=P_(k-1)(j-1) by induction. Thus the sequence of matrices in (1) has
period P. Its chronological product over one period is

\[
U=M_{P-1}\cdots M_1M_0.
\]

This product is lower unitriangular. Set K=U-I. A product of j+1 strictly
lower triangular steps has no possible matrix entry, so K^(j+1)=0.
Since Q(j) is a power of two and Q(j)>=j+1,

\[
U^{Q(j)}=(I+K)^{Q(j)}=I+K^{Q(j)}=I.
\]

After PQ(j) updates both the reference phase and the new row have returned
to their initial values. Determinism therefore gives pure periodicity of
the new strip, proving (2). Expanding the recurrence gives (3).
The argument is over arbitrary width and round count; the finite tests
below are checks of its implementation, not its induction hypothesis.

## 3. A query algorithm that constructs its reference

For k>=2, write t=qP+r with 0<=r<P. During a single pass of P steps, start
all k-1 lower Newton layers at the singleton and evolve them together,
always using the preceding layer's **old** row. This constructs every
needed M_s, the monodromy U and the prefix product V_r=M_(r-1)...M_0.
No later reference row or supplied period table is assumed. Then

\[
a^{(k)}_t\bmod X^{j+1}=V_r U^{q\bmod Q(j)}(1,0,\ldots,0)^T. \tag{4}
\]

The order matters: first apply complete periods, then the remainder phase.
The executable uses repeated squaring on U. Round one is evaluated
directly by Frobenius multiplication at the set bits of t modulo Q(j).

Using explicit binary matrices, building U takes O(P j^2) bit additions:
each local matrix row has at most four entries, while each accumulated row
has j+1 bits. Constructing the reference simultaneously takes O(k P j)
local bit operations. Powering costs O(j^3 log(j+1)) bit operations with
ordinary matrix multiplication. Counters, allocation and binary input
arithmetic add polynomial logarithmic overhead; storage is
O(j^2+kj+log(t+1)) bits, with ordinary indices charged as well.

For each **fixed k**, this is polynomial total bit work in j and in
log(t+1). In particular, arbitrarily distant time does not require a
trajectory of that length. Unlike a supplied-period shortcut, the bound
includes producing the complete reference period P. The implemented
routine has no width, time or round cap; only the verifier uses small
specified controls.

This is useful fixed-strip evaluation, not a sublinear center algorithm.
At the desired center j=t=n, polynomial dependence on j is already too
expensive. The sufficient exact-center schedule k=floor(n/2)+1 from the
error wedge also makes the construction bound in (3) much larger. No
argument here substitutes a fixed k for that growing schedule, and no
minimal-period or necessary-round lower bound follows.

## 4. Relation to algebraic prediction results

Each fixed Newton stack is a triangular system: a layer is affine over F2,
with coefficients determined by the previous layer. This meets the
quasidirect construction of Moore and Pnin, Theorem 1 and Lemma 1, which
provides efficient parallel prediction for fixed stacks. Their proof
constructs coefficients throughout the cone; parallel depth does not give
sublinear total work. The finite-strip argument above instead exploits
the one-sided triangular spatial matrix and explicitly periodic reference.
[Primary paper](https://arxiv.org/pdf/patt-sol/9701008).

Neither polynomial strip periods nor efficient fixed-width evaluation
implies a finite digit automaton for the full two-dimensional array. A
uniform algebraic-series certificate for the second actual Newton round
remains open in this investigation. The separate
[prescribed-reference counterexample](RESULTS-p3-automatic-reference-newton.md)
does not refute such a certificate for the particular reference (1+X+X^2)^t.

## 5. Independent exact controls

The verifier checks all 64 local reference/current triples against literal
Rule 30 truth-table derivatives. It checks every matrix action for the
specified small widths and legal constant coordinates, including the
overlapping source column. A separate list-of-bits Newton implementation
evolves three fixed strips, at indices 1, 3 and 5, for three rounds. It
checks their certified returns and queries at phase boundaries, plus
timestamps shifted by an 81-digit multiple of the certified period.

The proof of the general period is the triangular nilpotence argument,
not finite returns. No true singleton center census, old frontier audit,
GPU computation or paid compute is run. The previous reports and artifacts
are preserved. Run:

```
uv run --offline --no-project python experiments/rule30/p3_newton_strip_floquet.py
```

## 6. Exact time-space halving for the second initialized round

This section concerns the specific reference
\(a_t(X)=(1+X+X^2)^t\), and its initialized Newton solution v in (1).
It uses the right-edge coordinate \(j=t-i\), as in the error-wedge report;
the numbered Rule 30 gate receives moving inputs in the order
\((j,j-1,j-2)\). Negative indices are zero. Define
\[
A_{n,j}=[X^j](1+X+X^2)^n,\qquad
E_{n,j}=v_{2n,2j},\qquad O_{n,j}=v_{2n,2j+1}.
\]
The exact initialization is \(A_{0,j}=E_{0,j}=1_{j=0}\), \(O_{0,j}=0\).
The driver obeys \(A_{n+1,j}=A_{n,j}+A_{n,j-1}+A_{n,j-2}\).

**Two-channel halving identity.** Suppress n on the right and write
\(a=A_{n,j}, b=A_{n,j-1}, c=A_{n,j-2}\). Then
\[
\begin{aligned}
E_{n+1,j}={}&E_{n,j}+(1+c)E_{n,j-1}+(1+b)E_{n,j-2}
              +cO_{n,j-1}+b(1+c),\\
O_{n+1,j}={}&O_{n,j}+O_{n,j-1}+(1+a)(1+b)O_{n,j-2}
              +bE_{n,j}+aE_{n,j-1}+b(1+a).
\end{aligned}                                                   \tag{5}
\]
These are exact identities for every n and j, including the zero boundary.
The unsampled odd times are recovered by
\[
\begin{aligned}
v_{2n+1,2j}&=E_{n,j}+E_{n,j-1}+(1+b)O_{n,j-1},\\
v_{2n+1,2j+1}&=O_{n,j}+E_{n,j}+(1+a)O_{n,j-1}.
\end{aligned}                                                   \tag{6}
\]

**Proof.** Frobenius gives
\(a_{2n}(X)=A_n(X^2)\), so the even reference coefficients are A_n and
the odd coefficients vanish. Multiplication by \(1+X+X^2\) then gives
\(a_{2n+1,2j}=A_{n,j}+A_{n,j-1}\) and
\(a_{2n+1,2j+1}=A_{n,j}\). Substituting the even-time coefficients into
(1) gives (6). Substitute these two intermediate channels and the displayed
odd-time reference into (1) once more. Collecting terms over F2, using
\(a^2=a,b^2=b,c^2=c\), gives (5); the coefficient of O_(n,j-2) in the
first equation cancels. The reference identities are all-time algebraic
identities, and two literal local substitutions prove the update at every
index. The stated initialization therefore identifies its unique solution
with the even-time sections of the actual second Newton iterate.

This retains a coupled field at half the time and spatial scale. It does
not yet give a closed family under repeated halving, a sufficient compressed
summary, or a sublinear query. In particular the second Newton iterate is
not asserted to equal the true center at arbitrary time. The construction,
number of subsequent channels, recursion calls, operand sizes and readout
would all have to be bounded before obtaining a P3 algorithm.

### 6.1 No nonzero driver-bit linear projection closes the universal operator

For each driver bit d, choose a nonzero row
\(r(d)\in\mathbb F_2^2\), and observe
\(P_j=r(A_j)(E_j,O_j)^T\). There are nine choices of \((r(0),r(1))\).
No such choice permits the entire next P field in (5) to be determined
from the current entire driver A and observed field P for arbitrary channel
inputs. This excludes even a nonlinear or nonlocal update of that projected
field, within this precisely specified projection class.

It suffices to use the singleton driver at n=0. Write
\(r(1)=(s,t)\), \(r(0)=(u,v)\). The updated driver has value one at
sites one and two. Varying only the input pair at site one while leaving
its projected bit unchanged forces
\[
(u,v)=(s+t,t),
\]
because its contribution to the output projection at site one has row
\((s+t,t)\), which is nonzero. The same argument at site two forces
\((u,v)=(s,t)\). A nonzero row on a binary two-dimensional space is the
unique nonzero linear functional annihilating its one-dimensional kernel.
The two conditions therefore give t=0 and
\(r(0)=r(1)=(1,0)\). But then toggling only O_1 leaves the entire P
field unchanged and toggles the next E_2 through the term cO_1 in (5).
This is a contradiction. All input fields in these comparisons may be
chosen finitely supported with E_0=1.

The channel variations at n=0 use sites one or two beyond the actual
initialized support. They are valid for an arbitrary-channel operator
closure, not for a closure restricted to initialized reachable states or
finite-cone legal histories. The driver is the actual singleton driver,
but the varied channel states are not the actual Newton solution. No
actual-orbit gauge exclusion follows from this universal obstruction.

### 6.2 An actual initialized collision for pointwise channel elimination

The initialized solution itself has the following exact coarse rows,
writing binary polynomials as integers with coefficient j at bit j:
\[
(A_1,E_1,O_1)=(7,5,2),\qquad
(A_2,E_2,O_2)=(21,17,8).
\]
Consequently
\[
(A_{1,1},E_{1,1},O_{1,1})=(1,0,1),\qquad
(A_{2,2},E_{2,2},O_{2,2})=(1,0,0).
\]
Both cells lie within the actual initialized cone. They refute exactly a
pointwise formula \(O_{n,j}=f(A_{n,j},E_{n,j})\), even for arbitrary
Boolean f, with no time or site annotation. This does not exclude a
larger neighborhood, history, a state depending on scale, an annotated
decoder, a nonlocal summary, or automaticity of this particular Newton
solution. It is not a lower bound on computing the singleton center.

### 6.3 Comparison and reproducible controls

The full-catalog comparison includes the actual Newton error wedge and
strip powering, the prescribed automatic-reference counterexample, and
the itinerary two-channel halving results. The prescribed-reference
counterexample does not apply to this exact reference \((1+X+X^2)^t\).
The new result supplies explicit blocked equations for that reference
and distinguishes an arbitrary-channel projection obstruction from the
separate collision on its initialized solution. No scalar closure is
assumed from the automaticity of the reference.

The focused
[checker](../../../experiments/rule30/newton-round2-halving/verify.py)
uses numbered Rule 30 Boolean derivatives to compose the two fine updates
and checks all 512 assignments of the three driver bits and six channel
bits in (5). It checks all nine nonzero projection choices and independently
replays the initialized fine solution only through time four to verify
the actual collision. Its
[receipt](../../../experiments/rule30/newton-round2-halving/verification.json)
fingerprints the amended report and new checker. The complete proof of
arbitrary time and index is the two-substitution identity above; no finite
trajectory census establishes an asymptotic complexity claim.

The original sections 1–5 and their old verification counts are unchanged.
Their saved receipt records this preserved prefix separately; appending
this section does not constitute a new replay of the older strip-period
or distant-time algorithms.

```
uv run --no-project python experiments/rule30/newton-round2-halving/verify.py
```
