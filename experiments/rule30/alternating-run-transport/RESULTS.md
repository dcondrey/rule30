# Exact transport of alternating-run heights

Date: 2026-09-28. **Written identities and independent finite controls.**
The unbounded singleton-center height assertion below is open. This report
does not prove P1 or P2.

## 1. Claim card and domain

Write

\[
(Fx)_i=x_{i-1}\mathbin\oplus(x_i\mathbin\lor x_{i+1}).
\]

A row is *left-finite* if it is zero at every sufficiently negative
coordinate; its right tail may be arbitrary. Put \(h_i(x)=0\) when
\(x_i=0\). When \(x_i=1\), let \(h_i(x)\) be the length of the longest
alternating spatial suffix ending at \(i\):

\[
h_i(x)=\max\{L\ge1:x_{i-L+1}\cdots x_i
                  \text{ alternates and ends in }1\}.             \tag{1}
\]

Every height is finite because the row has a zero left tail. Forward
updates preserve left-finiteness.

| Item | Exact scope |
|---|---|
| Target | Prove that the singleton heights \(h_0(F^t\delta_0)\) are unbounded. This would imply P1; it is not established here. |
| Proved representation | Height equals the future temporal one-run length, yet is initialized entirely from the current spatial row. An exact radius-four integer update transports its alternating intervals. |
| Retained information | All Rule 30 updates and the actual neighboring heights; no independent replacement of the right tail or transport gates. |
| Closest results | The [one-run wedge and all-one trace fiber](../../../docs/rule30/RESULTS-other/RESULTS-eventual-period.md), the [global defect/run count](../../../docs/rule30/RESULTS-other/RESULTS-defect-frequency-polytope.md#3-retaining-the-time-change-gives-a-seed-specific-count-bound), and [constant-wall capture](../one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md#2-uniform-capture-by-a-constant-one-wall). |
| Distinction | The update includes newborn heights and their exact parent intervals; the conserved label does not imply that an interval survives or reaches the center. |
| Decisive controls | Every nine-bit finite row for one height update; direct temporal-run checks; singleton tags 4 and 6 through time three. No horizon-growth survey. |

The entire catalog and relevant sources were searched for run heights,
alternating suffixes, countdowns, motif counts, erosion, and tag transport.
No equivalent height update was located. The global temporal-\(111\)
count is already the spatial \(101\) count, so that count alone is not
claimed as a new production estimate.

## 2. Spatial height equals temporal one-run length

**Run-height identity.** For every left-finite row, integer site \(i\),
and \(L\ge1\),

\[
(F^t x)_i=1\ (0\le t<L)
\quad\Longleftrightarrow\quad h_i(x)\ge L.                         \tag{2}
\]

Thus if \(h_i(x)=H>0\), the column is one at times \(0,\ldots,H-1\)
and zero at time \(H\). No future evolution is needed to initialize (1).

**Proof.** The assertion for \(L=1\) is immediate. A one at site \(i\)
has next value \(1-x_{i-1}\), independently of the right neighbor.
Consequently a run of \(L\) ones at \(i\) forces \(L-1\) zeros at
\(i-1\). With its right neighbor one, each of those zeros updates as
\(1-x_{i-2}\); hence there are \(L-2\) ones at \(i-2\). Continue
leftward to obtain the alternating initial suffix of length \(L\).
Conversely, this alternating initial suffix evolves through the same
triangular array of constant columns: a current one ignores its right
neighbor, and a zero whose right neighbor is one does so as well. This
gives the stated run of \(L\) ones. Applying the equivalence at \(H+1\)
shows that the next bit is zero. \(\square\)

In particular temporal \(111\) at \(i\) is exactly spatial \(101\)
ending at \(i\). For the singleton, unbounded \(h_0(F^t\delta_0)\)
would exclude every nonconstant eventual period, since such a period
has bounded one-runs. Eventual constant tails are already excluded by
the retained finite-origin results; (2) itself excludes an eventual
all-one column for every left-finite row. This is a sufficient target,
not an equivalent reformulation of P1.

## 3. A causal local update, including births

Write \(h_i=h_i(x)\) and \(h'_i=h_i(Fx)\). Tests such as \(h_j>0\)
mean exactly \(x_j=1\).

**Height-update theorem.** On every left-finite row,

\[
h'_i=\begin{cases}
h_i-1,&h_i>0,\\
1+h_{i-2},&h_i=0,\ h_{i-1}>0,\ h_{i+1}=0,\\
1,&h_i=h_{i-1}=0,\ h_{i+1}>0,\ h_{i-2}>0,\\
2,&h_i=h_{i-1}=h_{i-2}=h_{i-3}=0,\ h_{i+1}>0,\\
3+h_{i-4},&h_i=h_{i-1}=h_{i-2}=0,\ h_{i+1}>0,\ h_{i-3}>0,\\
0,&\text{otherwise}.
\end{cases}                                                       \tag{3}
\]

This uses only heights at sites \(i-4,\ldots,i+1\). On height fields
initialized by (1), its Boolean projection is exactly Rule 30; arbitrary
nonnegative fields are not asserted to be compatible. The integer values
retain additional information already present in the current row.

**Proof.** Existing positive heights count down by (2). A new one at
a formerly zero site has input triple \(100\) or \(001\).

For \(100\), if \(x_{i-2}=0\), the new left neighbor is one, giving
height one. If \(x_{i-2}=1\), the new left neighbor is zero. The
alternating suffix then extends the countdown suffix at \(i-2\) by
two cells, or has length two when that old height was one. Both cases
give \(1+h_{i-2}\).

For \(001\), if \(x_{i-2}=1\), the new left neighbor is one, giving
height one. Otherwise the new left neighbor is zero, and the output at
\(i-2\) is \(x_{i-3}\). If that bit is zero the height is two. If it
is one, the output at \(i-3\) is \(1-x_{i-4}\). When \(x_{i-4}=0\)
this gives height three. When \(x_{i-4}=1\), extend its countdown
suffix by four cells; if its old height was one, the new suffix instead
has length four. Both cases give \(3+h_{i-4}\). These exhaust the two
birth triples and prove (3). \(\square\)

## 4. Conserved tags, interval transport, and consumed neighbors

At time \(t\), assign each positive height the tag

\[
\tau=t+h_i-i.                                                    \tag{4}
\]

If the maximal alternating interval containing that one starts at
\(L\), then \(h_i=i-L+1\), so \(\tau=t-L+1\). All its ones have
one tag. They form consecutive positions at spacing two. The interval
can be right-infinite; the assertions involving a rightmost one below
concern finite tags, in particular every tag in a finite-support row.

**Tag-transport theorem.** A surviving old tag remains one alternating
interval, with left endpoint \(L+1\). It neither splits nor merges
with another old tag. If its rightmost one was at \(j\), put

\[
d=\begin{cases}
4,&x_j\cdots x_{j+5}=110001,\\
2,&x_j\cdots x_{j+3}=1100\text{ but not the preceding six-bit case},\\
0,&\text{otherwise}.
\end{cases}                                                       \tag{5}
\]

The tag survives exactly when \(h_j+d-1>0\). When it survives, its
rightmost one is \(j+d\) and its maximum height is \(h_j+d-1\).
Every genuinely new tag has maximum height at most three at birth, and
its numerical value is absent from the immediately preceding row.

Whenever \(d>0\), the adjacent one at \(j+1\) is the only one of a
height-one tag, and that neighboring tag disappears in the same update.

**Proof.** Countdown and a nonzero inherited birth in (3) have the forms

\[
h'_i=h_i-1,
\qquad h'_{j+d}=h_j+d-1\quad(d=2\text{ or }4).
\]

Substitution in (4) preserves the tag. Countdown retains a consecutive
spacing-two set, removing only its first one if that height was one.
An inherited birth needs \(x_j=x_{j+1}=1\), so its parent is the
rightmost one of its old alternating interval. The two-site gate is
exactly \(1100\); the four-site gate is exactly \(110001\). The latter
also satisfies the former, so the intervening one at \(j+2\) is
present. These are all old-tag descendants in (3), proving the endpoint
and maximum-height formulas and excluding splitting. Distinct preserved
tags have distinct left endpoints, so they cannot merge.

On \(1100\), the one at \(j+1\) has height one because its left
neighbor is one. The following two zeros show that its alternating
interval contains no other one. Its countdown is zero, while both
inheritance gates from that site fail because \(x_{j+2}=0\). Its tag
therefore dies, even in the four-site extension case.

The cases of (3) without a positive-height parent have heights one,
two, or three. For noncollision, let an old interval start at \(a\).
A newborn of height \(r\le3\) with its numerical tag would have to
occur at \(i=a+r\). If \(x_a=1\), maximality gives
\(h_a=1\) and \(x_{a-1}=1\). A height-one birth at \(a+1\) would
inherit from \(a-1\); a fresh height-two birth at \(a+2\) requires
\(x_a=0\); and a fresh height-three birth at \(a+3\) requires
\(x_{a-1}=0\). Each is impossible. If \(x_a=0\), the old interval's
first one is at \(a+1\). That site cannot be a birth; a fresh height-two
birth at \(a+2\) requires \(x_{a+1}=0\); and a fresh height-three
birth at \(a+3\) requires \(x_a=1\). This also excludes all three
possibilities, including collision with an old tag that dies in this
update. Moreover a height-three
fresh birth at \(i\) has the accompanying height-one fresh birth at
\(i-2\), with the same tag. Thus new carriers also form one interval
and their maximum birth height is at most three. A right-infinite old
interval simply retains its infinite alternating interior, with left
endpoint advanced by one. \(\square\)

## 5. A boundary tag can die before reaching the center

**Exact singleton control.** The first four singleton supports are

\[
\{0\},\quad\{-1,0,1\},\quad\{-2,-1,2\},\quad
\{-3,-2,0,1,2,3\}.                                               \tag{6}
\]

Tag \(4\) is born at time one at site \(-1\), with height two.
At time two its only carrier is still \(-1\), now of height one.
There is no extension gate, so it disappears at time three without
reaching the center. Tag \(6\), born at \((t,i)=(2,-2)\) with height
two, has the \(1100\) gate and extends to site zero with height three
at time three. Its other surviving carrier is site \(-2\), of height
one. The adjacent tag \(4\) is precisely the tag consumed by this
extension.

These facts rule out the assertion that every tag born at the moving
left edge survives to the center. They do not bound the heights of tags
that do reach the center. The remaining quantitative task is to force
arbitrarily large center-crossing heights, rather than merely production
of increasingly numbered tags at the expanding left boundary. No such
growth-versus-extinction estimate is proved here.

**Numerical labels are reusable.** In the same control, numerical tag
\(1\) occurs at \((t,i,h)=(1,1,1)\), is absent at time two, and is
born again at \((3,3,1)\). Thus a particle lifetime means a maximal
continuous chain of inherited carriers, not every occurrence of one
integer \(\tau\) over all time. Noncollision rules out immediate reuse
of an active label; it does not supply a globally unique label or a
finite resource of possible births.

## 6. Verification

The independent [checker](verify.py) evolves finite occupied-site sets
using the numbered Rule 30 truth table. It computes heights directly
from spatial suffixes, compares (3) on all 512 nine-bit finite rows,
checks the corresponding actual temporal runs, and audits tag endpoints,
new births, no splitting, and consumed neighbors. It separately checks
(6) and the label reuse through time three. There is no center-height
horizon sweep.

```sh
uv run --offline --no-project python experiments/rule30/alternating-run-transport/verify.py
```

The [receipt](verification.json) records the exact finite checks and
source hashes. Use `--write` to regenerate it. The arbitrary-height and
arbitrary-left-finite assertions are the proofs above, not extrapolations
from these finite controls.

## 7. The singleton has exactly one immortal inherited lineage

**Singleton lifetime classification.** Numerical tag \(2\) has one
continuous inherited lineage extending from time zero forever. Every
lineage with tag \(\tau\ne2\) occupies at most \(2^\tau-1\)
consecutive time rows. This bound applies to every later birth of the
same numerical label, not just its first occurrence.

**Proof.** Every singleton carrier has \(i\le t\), so its tag
\(\tau=t+h_i-i\) is a positive integer. In right-front coordinates put
\(u_k(t)=s(t,t-k)\), with \(u_{-1}=u_{-2}=0\). The
[retained finite-prefix theorem](../quarter-wave-global-energy/RESULTS.md#2-right-front-dynamics-and-completion-of-time)
gives

\[
u_k(t+1)=u_k(t)\mathbin\oplus
                    (u_{k-1}(t)\lor u_{k-2}(t)),
\qquad u(0)=10^\infty.                                         \tag{7}
\]

Every prefix through depth \(k\) is purely periodic, with a period
dividing \(2^k\). This is finite triangular bijectivity, not an
eventual-periodicity assertion about the center diagonal.

Let \(I_\tau(t)\) indicate that tag \(\tau\) is present. Its
alternating interval must start at \(L=t+1-\tau\). An interval starts
there exactly when the bits at \(L-1,L\) agree; it contains a one
exactly when the bit at \(L\) or \(L+1\) is one. Therefore

\[
I_\tau(t)=\mathbf1_{\{u_\tau(t)=u_{\tau-1}(t)\}}
                   (u_{\tau-1}(t)\lor u_{\tau-2}(t)).            \tag{8}
\]

The convention \(u_{-1}=0\) includes \(\tau=1\). Thus
\(I_\tau\) has a period \(P_\tau\mid2^\tau\). Initially only tag
\(2\) is present. For every \(\tau\ne2\), each multiple of
\(P_\tau\) is consequently an absent row. By the newborn noncollision
theorem, a maximal consecutive run of present rows is exactly one
inherited lineage. Such a run has at most \(P_\tau-1\) rows.

Finally \(u_0(t)=1\) and \(u_1(t)=u_2(t)=t\bmod2\). Tag \(2\)
has the sole carrier

\[
(i,h_i)=\begin{cases}(t,2),&t\text{ even},\\
                     (t-1,1),&t\text{ odd}.
       \end{cases}                                             \tag{9}
\]

It is always present, proving the classification. \(\square\)

**Exact refill loop.** At each even time the rightmost tag \(2\)
counts down and a fresh tag \(1\) is born at the next rightmost site.
At each odd time tag \(2\) has the \(1100\) gate, extends by two,
and consumes that tag \(1\). Its heights remain two and one forever.
Thus an actual immortal lineage can consume infinitely many neighboring
lineages while keeping bounded height. All other singleton lineages
eventually die, including those that cross the center. Neither survival
nor cumulative consumption alone forces a large center height.

## 8. The complete ordered-interval event process

For a nonempty finite row, list its occupied sites
\(a_1<\cdots<a_n\). Join consecutive sites at distance two into one
tag. A tag with first one \(a\) and rightmost one \(j\) has

\[
H=j-a+e,\qquad L=a-e+1,\qquad
e=\begin{cases}1,&a-1\text{ is occupied},\\2,&\text{otherwise}.
\end{cases}                                                     \tag{10}
\]

Thus the ordered tags, their maximum heights, and the intervening gaps
determine the full row. Inter-tag gaps are one or at least three.
There is no claim that this representation reduces construction cost.

**Complete event rule.** An old one survives precisely when its left
neighbor is zero. Each gap \(\delta=a_{j+1}-a_j\ge3\) contributes
new ones at \(a_j+1\) and \(a_{j+1}-1\); gaps one and two contribute
none. The two exterior births are \(a_1-1\) and \(a_n+1\).
These sets are disjoint. This follows directly from the numbered Rule 30
gate: an old one updates to the complement of its left neighbor, while
an old zero updates to the XOR of its two neighbors.

For an old tag ending at \(j\), extension occurs exactly when its
next tag is the single height-one site \(j+1\) and the next occupied
site after that, if any, is \(q\ge j+4\). The extension is four if
\(q=j+5\), and two otherwise, including when no \(q\) exists.
All remaining old tags have extension zero. Apply (5) to update their
endpoints and heights, discarding precisely those with \(H+d-1=0\).

The following table completes the process by specifying all fresh tags.
Here \(j<q\) are consecutive old occupied sites, \(\delta=q-j\ge3\),
and \(H=h_j\). A listed height is the maximum height of a new tag.

| Gap | Fresh tags in this gap |
|---|---|
| \(\delta=3\) | Height one at \(q-1\); also height one at \(j+1\) if \(H\ge2\). |
| \(\delta=4\) | If \(H\ge2\), one height-three tag with carriers \(j+1,j+3\), of heights one and three. Otherwise none. |
| \(\delta\ge5\) | Height two at \(q-1\); also height one at \(j+1\) if \(H\ge2\). |

The leading exterior contributes a fresh height-two tag at \(a_1-1\).
The trailing exterior contributes a fresh height-one tag at \(a_n+1\)
exactly when \(h_{a_n}\ge2\). If \(H=1\) at a gap's left end,
its new carrier at \(j+1\) instead inherits from the old one at
\(j-1\); when \(\delta=4\), the carrier at \(q-1\) inherits from
that same old tag. These statements follow by substituting the two gap
endpoints into (3). Together with the old-tag update they give every
new carrier exactly once, including the two carriers of a newborn
height-three tag. The empty row remains empty.

**What the crossing estimate still requires.** Along a continuous
lineage born at time \(b\), let \(E_2,E_4\) count its extensions
through time \(a\). Then

\[
H(a)=H(b)-(a-b)+2E_2+4E_4,\qquad
j(a)=j(b)+2E_2+4E_4.                                           \tag{11}
\]

Every carrier of a lineage has the same spatial parity. If \(a\) is
its first time carrying a one at the center, its rightmost one satisfies
\(j(a)\in\{0,2\}\): an inherited first crossing advances an even
rightmost one from a negative site by at most four; a fresh tag has
maximum height at most three. At that time

\[
h_0(a)=H(a)-j(a)=\tau-a.                                      \tag{12}
\]

Zeros inside an alternating interval do not have positive height and
are not center crossings. An unbounded crossing estimate must force an
unbounded surplus of extension distance over elapsed time before these
actual one-carrier crossings. The refill loop has \(E_4=0\) and
\(2E_2\) tracking elapsed time with bounded error, so consumption counts
alone do not provide such a surplus. The finite lifetime bound in Section 7
also does not supply it. Unbounded singleton center heights and P1 remain open.

The checker reuses the same 512 finite rows to audit the complete event
rule and the fresh-tag table. Small exact prefix cycles at depths
\(1,2,4,6\) independently check (7)--(9) against numbered Rule 30;
the all-label lifetime theorem is the written argument, not a horizon
extrapolation.
