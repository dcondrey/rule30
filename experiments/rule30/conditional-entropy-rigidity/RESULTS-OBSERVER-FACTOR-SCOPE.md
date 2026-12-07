# Observer clocks and the scope of characteristic rigidity

**Evidence: written scope proofs and exact symbolic controls. P1, P2, and
P3 remain open.**

The [continuous-invariant theorem](RESULTS-CONTINUOUS-INVARIANTS.md)
does not turn an assumed periodic singleton center into a contradiction
without a further bridge. Its characteristic map moves the observer.
The natural clock on the temporal orbit closure cannot be transported
unchanged across spatial translates. A separate exact ambiguity family
also prevents applying the reciprocal-generation hypothesis in Tal's
RLP theorem to the full characteristic spacetime.

## 1. Claim card and closest retained controls

The tested implication is: an eventually periodic center supplies a
nontrivial continuous characteristic invariant or clock on a domain
covered by the new rigidity theorem. The test retains arbitrary onset,
the actual singleton orbit, and the physical observation site.

The entire catalog was searched for phase clocks, trace fibers,
continuous factors, spatial hulls, marked observers, reciprocal or
almost-generating spacetime axes, Tal, RLP, and the paper identifier.
The closest retained results are the
[marked-recurrence obstruction](../invariant-sofic-zero-rigidity/RESULTS-MARKED-RECURRENCE.md),
the [inverse-trace reconstruction](../../../docs/rule30/RESULTS-other/RESULTS-inverse-trace.md),
and the [Cantor inverse-ambiguity family](../../../docs/rule30/RESULTS-r1/RESULTS-r1-inverse-ambiguity.md#2-aperiodic-ambiguity-exists-explicitly).
The existing [entropy report](RESULTS.md#2-what-directional-ergodicity-proves)
uses Tal's commuting-map lemma and expressly does not assume reciprocity.
The conclusions below audit these particular imports; the ambiguity
construction and the general distinction between marked and unmarked
systems are retained ingredients, not newly claimed CA principles.
The marked-recurrence theorem excludes recurrent sofic and finite-type
supports carrying persistent periodic observers. The clock obstruction
below instead concerns extending a continuous observable from the
unmarked temporal orbit closure to its spatial hull; it assumes no
finite-state presentation and does not replace that retained theorem.

The smallest controls are a Rule 30 fixed alternating row and the two
period-six tails in Section 4. The proofs cover every clock period,
every observation width, and uncountably many ambiguity pairs, so a
longer simulation is unnecessary.

## 2. The actual temporal clock and its missing transport

Let `delta` be the singleton at zero, let
`(sigma x)_i=x_(i+1)`, and write

\[
 \tau_j(x)=((F^t x)_j)_{t\ge0},\qquad G=\sigma F.
\tag{1}
\]

On one-sided tails the last map is
`(Gz)_i=z_i XOR(z_(i+1) OR z_(i+2))`. Formula (1) on full rows and
this one-sided map agree on the nonnegative coordinates.

**Conditional temporal-clock construction.** Suppose the actual center
is periodic from time `T>=0`, with least tail period `p>=1`. Define

\[
 Y_r=\overline{\{F^{T+r+kp}\delta:k\ge0\}},\qquad
 Y=\bigcup_{r=0}^{p-1}Y_r.
\tag{2}
\]

The first p center-trace bits of every point of `Y_r` are the rth
cyclic phase of the assumed periodic word. This follows by continuity
of the finite trace map. Its p phases are distinct by minimality of p.
Consequently the compact sets `Y_r` are disjoint, and

\[
 \phi:Y\longrightarrow\mathbb Z/p\mathbb Z,\qquad
 \phi|_{Y_r}=r
\tag{3}
\]

is continuous. Forward invariance gives `F(Y_r) subseteq Y_(r+1)`
with indices modulo p, so `phi(Fx)=phi(x)+1`. This construction is
valid under the periodicity hypothesis; it does not itself contradict
any retained theorem.

**Observer-transport identity.** Commutation of F with sigma gives

\[
 \tau_j(G^p x)=\operatorname{shift}^p\tau_{j+p}(x).
\tag{4}
\]

Thus the fiber prescribing a p-periodic trace at site zero is
`F^p`-invariant, whereas `G^p` moves its prescribed observer to site
`-p`. Recentring that observer changes the update back to `F^p`.
Neither (2) nor center periodicity makes the fixed-observer fiber
`G^p`-invariant. In particular the continuous-invariant theorem on the
full one-sided shift cannot be applied to (3).

For an exact Rule 30 control, the alternating full row is F-fixed:
the local neighborhoods `101` and `010` retain their center bits.
G shifts that row by one site and changes the observed bit. Its center
trace is constant, yet its center-value observable is not G-invariant.
This control has infinite spatial ancestry and does not refute any
actual-singleton claim.

## 3. Spatial closure does not preserve the nontrivial clock

Put

\[
 Z=\overline{\{\sigma^j x:x\in Y,\ j\in\mathbb Z\}}.
\tag{5}
\]

**Spatial-clock obstruction.** If `p>1`, there is no continuous map
`psi:Z -> Z/pZ` satisfying

\[
 \psi(\sigma^j x)=\phi(x)
 \quad(x\in Y,\ j\in\mathbb Z).
\tag{6}
\]

Indeed `y_r=F^(T+r)delta` belongs to `Y_r` and has finite support.
Its spatial translates tend to the zero row as `j->+infinity`.
For every r, (6) and continuity would give `psi(0^Z)=r`, which is
impossible when `p>1`.

There is also no clock on all of Z satisfying either
`psi(Fx)=psi(x)+1` or `psi(Gx)=psi(x)+1`: the zero row belongs to Z
and is fixed by both maps. This second obstruction does not even
require continuity. These facts do
not preclude an arbitrary continuous extension of (3) after dropping
the required dynamics or spatial compatibility. Nor do they classify
all continuous `G^p`-invariant functions on an arbitrary proper
support. The full-shift theorem has that specific full-shift domain.

The constant-clock case `p=1` supplies no distinction to contradict;
constant actual singleton tails are already excluded separately.
For nonconstant periods the missing bridge is a justified relation
between migrated observers, or a different invariant whose domain and
continuity can actually be proved. Adding a formal phase label does
not establish that relation.

## 4. An exact obstruction to reciprocal generation

The primary source is
[Tal, version 8, Section 7.1, Definitions 7.1, 7.5 and 7.7, and Theorem 7.8](https://arxiv.org/html/2604.10124v8#S7.SS1).
Its RLP setting requires each coordinate axis to almost-generate the
two-dimensional shift: after excluding a countable set of points,
each axis determines the entire point. Reciprocity includes further
conditions, and Theorem 7.8 concerns atomless invariant measures.
The first almost-generation requirement in the temporal direction
already fails for the full G spacetime, including fixed-width spatial
block recodings.

Let `e=(e_n)_(n>=0)` be arbitrary. For either choice `a_0 in {0,1}`
define

\[
 a_{n+1}=1\oplus a_n\oplus e_n,\qquad
 x^a=(a_0,1-a_0,0)(a_1,1-a_1,0)\cdots.
\tag{7}
\]

The two first blocks are `010` and `100`. Their full G-images agree:

\[
 Gx^a=(1,e_0,1)(1,e_1,1)\cdots.
\tag{8}
\]

To check all coordinates, the three outputs of the nth block are
`a_n XOR(1-a_n)=1`,
`(1-a_n) XOR a_(n+1)=e_n`, and
`a_(n+1) OR(1-a_(n+1))=1`.

**Arbitrary-width shared-trace control.** For every `K>=1` put
`z^a=1^K x^a`. Then

\[
 Gz^a=0^K(1,e_0,1)(1,e_1,1)\cdots.
\tag{9}
\]

Inside the common one prefix every gate is one. At its last site the
gate is `a_0 OR(1-a_0)=1`; at the preceding site, when present, it is
`1 OR a_0=1`. Thus the entire prefix becomes zero and (8) gives the
rest. Both initial rows have the same first K bits; after one update
their whole rows coincide. Therefore

\[
 ((G^t z^0)_{[0,K-1]})_{t\ge0}
 =((G^t z^1)_{[0,K-1]})_{t\ge0}.
\tag{10}
\]

Different sequences e give different common images in (9), so the
resulting pairs are disjoint. There are uncountably many of them.
Deleting countably many spacetime points leaves both members of some
pair, and hence cannot make the observed temporal column determine
the initial row. Taking K equal to the block width proves the same
failure after any fixed-width spatial block recoding. More generally,
a fixed finite-prefix observation cannot distinguish these pairs.
This assertion does not cover arbitrary changes of spacetime axes or
an independently restricted invariant support.
It also applies to a fixed finite forward spacetime observation:
choose K covering its spatial coordinates; the two rows agree there
at time zero and agree everywhere at every positive time. No claim
about nonlocal factors or two-sided-time recodings follows.
All these predecessor tails have infinite support. No ambiguity of
finite right-zero rows is asserted: G restricts to a triangular
permutation on each fixed finite right-zero state space.

For the concrete choice `e=0^infinity`, (7) gives
`x^0=(010100)^infinity` and `x^1=(100010)^infinity`; both map to
`(101)^infinity`. Prefixing K ones gives exactly (9), with no
finite-horizon extrapolation.

The quadrant considered here is
`W_G={( (G^t z)_i )_(i,t>=0):z in {0,1}^N}`. Its spatial initial
axis determines the diagram, but its temporal axis does not almost-
generate it. The ordinary physical center is a different observer:
`(G^t z)_0=(F^t x)_t` for any full-row extension x of z. Thus (10)
concerns characteristic observations, not the actual singleton
center. The commuting-map lemma already used in the entropy report
remains applicable under its checked hypotheses; the RLP theorem's
extra reciprocal-generation hypothesis is the import excluded here.

## 5. Consequence for the research route

The actual periodicity assumption yields an F-clock, while the new
rigidity theorem concerns G on the full tail shift. Equations
(4)--(6) identify the observer transport and extension information
missing between them. Equations (7)--(10) exclude a proposed way to
replace that information with Tal's full characteristic-spacetime
RLP hypothesis. A restricted actual-support factor would need its
own proof of reciprocity and all invariant-measure assumptions.
Neither failure settles P1, excludes every possible factor, or weakens
the verified continuous-invariant theorem.
