# Return groups over arbitrary characteristic-periodic tails

## 1. Claim card and scope

**Exact statement.** Let \((Gz)_i=z_i\oplus(z_{i+1}\lor z_{i+2})\), let
\(z\in\{0,1\}^{\mathbb N}\) be periodic under \(G\), and let \(p\ge1\).
The least \(G^p\)-return actions on the past of all finite left extensions
of \(z\), including the empty extension, jointly act transitively on
every finite binary level. At most \(n\) extensions suffice for a given
level \(n\). The same conclusion holds using only extensions
\(0^k w z\), \(k\ge N\), for any fixed nonzero finite word \(w\) and any
cutoff \(N\ge0\).

**Domain and retained information.** The boundary tail has a genuine
temporal period, its chronological boundary pairs determine a positive
word in the three past automorphisms, and each extension is charged its
least return time. Spatial periodicity of \(z\) is not assumed. Extension
families are unrestricted by a sofic presentation or another support.

**Closest results and difference.** The
[all-iterate finite-tail report](RESULTS-ALL-ITERATE-RETURNS.md#6-every-nonzero-island-supplies-transitivity-after-any-padding-cutoff)
proves the arbitrary-island cutoff theorem with a zero exterior. Its
fixed-section lemma uses a self-replicating zero section. The argument
below instead applies to the least-return sections of any infinite-order
binary tree automorphism. The whole-catalog comparison for orbit
signalizers, least-return sections, and periodic-tail returns located
those results and the
[common-vertex transport theorem](RESULTS.md#62-different-islands-can-preserve-one-common-conditional-law),
not the general statement proved here.

**Resolved uncertainty and remaining gate.** Neither a zero exterior nor
a self-replicating section is needed for unrestricted return transitivity.
Admissibility of the chosen extensions and preservation of one common
conditional past law in a specified invariant support remain separate
requirements. No single finite generating family working at every level,
polynomial connecting-word bound, or prize conclusion is asserted.

**Decisive controls.** Literal numbered Rule 30 evolution is compared with
Mealy returns over a period-five background, an alternating background,
and the zero background. A finite-order automorphism and alternating-bit
odometers test the order hypothesis and the forbidden restriction to one
padding parity. The all-level conclusions come from the written proofs;
the finite controls check their correspondence and witnesses.

## 2. Least-return sections of a binary automorphism

Write \(g|_u\) for the section of a rooted binary tree automorphism:
\[
g(uv)=g(u)(g|_u)(v).
\tag{1}
\]
For a finite vertex \(u\), let \(P_u\) be its least orbit length under
\(g\), with \(P_\varnothing=1\). Define
\[
\operatorname{OS}(g)=
 \{(g^{P_u})|_u:u\in\{0,1\}^{*}\},
\qquad J(g)=\langle\operatorname{OS}(g)\rangle.
\tag{2}
\]
The empty vertex is included. No self-similarity of \(J(g)\) is assumed.

**Return-section transitivity lemma.** If
\(g^{2^{n-1}}\ne\mathrm{id}\), then \(J(g)\) is transitive on level
\(n\). In particular, infinite order of \(g\) implies transitivity at
every level. At most \(n\) members of \(\operatorname{OS}(g)\) suffice
for the level-\(n\) conclusion.

**Proof.** Every binary tree automorphism has order dividing \(2^r\)
on the tree of depth \(r\). Induct on \(r\): squaring fixes the first
level, and its two sections have exponent dividing \(2^{r-1}\) at the
remaining depth.

Put \(M=2^{n-1}\) and \(h=g^M\). The nonidentity automorphism \(h\)
fixes level \(n-1\). Choose a vertex \(v\) of length \(d\ge n-1\)
which \(h\) fixes and whose two children it exchanges; for example,
take the parent of a first moved vertex. For each \(0\le j<n\), write
\(v=u_j b_j\) with \(|b_j|=j\). Then \(h|_{u_j}\) fixes \(b_j\)
and exchanges its children. Since \(g^M(u_j)=u_j\), the least orbit
length \(P_{u_j}\) divides \(M\), and
\[
h|_{u_j}=
 \bigl((g^{P_{u_j}})|_{u_j}\bigr)^{M/P_{u_j}}
 \in J(g).
\tag{3}
\]

A group transitive on level \(j\) becomes transitive on level \(j+1\)
if it contains an element fixing one level-\(j\) vertex and exchanging
its children. Conjugation transports that exchange to every parent, and
parent transitivity joins the resulting child orbits. Starting at level
zero, the \(n\) witnesses in (3) prove the claim. Only their \(n\)
underlying least-return sections are required. \(\square\)

This is a sufficient order condition, not a characterization. For a
negative control, let \(t\) exchange the first bit and fix every later
bit. Then \(t^2=\mathrm{id}\), its nonempty-vertex return sections are
identities, and \(J(t)=\langle t\rangle\) is not transitive on level two.
Other finite-order automorphisms can have larger return groups.

## 3. Exact Rule 30 correspondence and finite construction

Past bits are read nearest the right tail first. The first two current
tail bits select the following elementary automorphism:
\[
00:A=(A,C),\qquad 01:B=\mathrm{swap}(A,C),\qquad
10,11:C=\mathrm{swap}(B,C).
\tag{4}
\]
Here a displayed pair lists the sections at input bits zero and one.
The root permutation follows from the numbered Rule 30 gate; after
reading a past bit \(b\), the next boundary pair is \((b,z_0)\).

Let \(Q\) be the least positive period of \(z\) under \(G^p\), and
put \(L=pQ\). The \(L\) chronological boundary pairs give a return
automorphism \(g\), a positive word of length \(L\) in \(A,B,C\).
For a physical finite extension \(wz\), its tree vertex is the reversed
word \(u=\operatorname{rev}(w)\). A return of the whole tail must first
return its suffix \(z\). At successive \(Q\)-step returns under
\(G^p\), its finite prefix is acted on by \(g\). Therefore
\[
\operatorname{per}_{G^p}(wz)=Q P_u,
\qquad \text{past return of }wz=(g^{P_u})|_u.
\tag{5}
\]
These are least periods, not merely valid return times.

On nonnegative integers, encoded with the nearest past bit in bit zero,
\[
A(x)=x\oplus((x\ll1)\lor(x\ll2)),\quad
B(x)=A(x)\oplus1,\quad
C(x)=A(x)\oplus1\oplus2(1-(x\bmod2)).
\tag{6}
\]
Each map sends a nonzero integer with highest occupied bit \(b\) to
one with highest occupied bit \(b+2\). The new highest bit comes from
the second shift in \(A\); the changes defining \(B,C\) affect only
bits zero and one. Thus
\[
\operatorname{highestbit}(g^m(x))
 =\operatorname{highestbit}(x)+2Lm
 \quad(x\ge1,m\ge1).
\tag{7}
\]
In particular \(g\) has infinite order.

**Periodic-tail return theorem.** For every \(G\)-periodic one-sided
tail \(z\) and every \(p\ge1\), the least \(G^p\)-return actions of
its finite left extensions generate a level-transitive group. For level
\(n\ge1\), at most \(n\) extensions suffice, each of length at most
\(2L2^{n-1}\) and least \(G^p\) period at most \(Q2^{n-1}\).

**Proof.** Equations (5) and (7) identify the group with \(J(g)\) and
allow the preceding lemma. For the bounds, set \(M=2^{n-1}\) and take
the first changed bit of \(g^M\) on the finite integer \(1\):
\[
d=v_2(g^M(1)\oplus1),\qquad n-1\le d\le2LM.
\tag{8}
\]
Here \(v_2\) of a nonzero bit string is its least occupied bit index.
The prefix \(v\) of length \(d\) of the ray \(10^\infty\) is fixed,
and its children are exchanged. Use the \(n\) prefixes of \(v\) of
lengths \(d,d-1,\ldots,d-n+1\) in (3). Their orbit lengths divide
\(M\), proving both bounds. A nonempty chosen prefix of length \(k\)
corresponds to the extension \(0^{k-1}1z\); an empty one corresponds
to \(z\) itself. A ray-specific first change suffices: the induction
needs a fixed parent at each depth, not fixation of its entire level.
\(\square\)

## 4. Any nonzero island, after any padding cutoff

**Periodic-exterior island theorem.** Fix a nonzero finite binary word
\(w\) of length \(\ell\ge1\), a cutoff \(N\ge0\), and a
\(G\)-periodic tail \(z\). For any \(p\ge1\), the least return
actions of \(0^k w z\), \(k\ge N\), under \(G^p\) jointly act
transitively on every finite binary level. For a target level \(n\),
at most \(n\) such tails suffice.

**Proof with explicit bounds.** Let \(x\ge1\) encode
\(\operatorname{rev}(w)\) in root-first order, and use \(Q,L,g\) from
section 3. Set
\[
M=2^{n+N+\ell-1},\qquad
d=v_2(g^M(x)\oplus x).
\tag{9}
\]
The change exists by (7). The binary exponent bound and (7) give
\[
n+N+\ell-1\le d\le \ell-1+2LM.
\tag{10}
\]
The first \(d\) bits of the ray
\(\operatorname{rev}(w)0^\infty\) form a fixed parent whose children
are exchanged by \(g^M\). Chopping its last \(j\) bits,
\(0\le j<n\), leaves a prefix of length at least \(N+\ell\).
Its physical extension is therefore \(0^{k_j}wz\) with \(k_j\ge N\).
Equation (3) supplies a child-exchange witness at each depth below \(n\).
The induction proves transitivity. The selected extension lengths are
at most \(\ell-1+2LM\), and their least \(G^p\) periods are at most
\(QM\). \(\square\)

The finite selection can depend on the target level. The bounds above
are exponential construction bounds, not computational shortcuts for
the singleton center. The nonzero condition on \(w\) is used in (7);
the zero ray, for example, is fixed by every power of \(A\).

## 5. Why a prescribed phase remains a separate problem

An elementary automorphism control prevents replacing unrestricted
extensions by one padding parity. Let \(E\) add one to the binary
number formed by the even-index bits \(0,2,4,\ldots\), leaving odd
bits unchanged; let \(O\) do the same on odd-index bits. Their wreath
recursions are
\[
E=\mathrm{swap}(\mathrm{id},O),\qquad O=(E,E).
\tag{11}
\]
Both have infinite order. Every vertex \(u\) of length \(k\) has least
\(E\)-orbit length \(2^{\lceil k/2\rceil}\), and its return section is
\[
(E^{2^{\lceil k/2\rceil}})|_u
 =\begin{cases}E,&k\text{ even},\\O,&k\text{ odd}.\end{cases}
\tag{12}
\]
Adding \(2^{\lceil k/2\rceil}\) to the selected-coordinate integer
preserves its lower selected bits and adds one at the next selected
coordinate, independently of their values. This proves the order and
section assertions for every \(u\). Pooling both parities generates a group transitive on
every level. Either parity alone has zero-orbit size respectively
\(2^{\lceil r/2\rceil}\) or \(2^{\lfloor r/2\rfloor}\) at level
\(r\), hence only half the full exponential rate.

This is an abstract automorphism control, not a Rule 30 counterexample.
It shows why infinite order and the unrestricted return theorem do not
automatically supply a group in one admissible hidden-vertex class.
In a specified invariant support, the extensions used above may be
absent or may preserve different conditional past laws. Establishing
their admissibility and compatible transport remains necessary before
applying a return-group rigidity argument. No P1, P2, or P3 is closed.

## 6. Reproducible verification

Run `uv run --no-project python verify_periodic_tail_returns.py` from this
directory. The default checks without writing; `--write` refreshes
`periodic_tail_returns_verification.json`, including source and checker
fingerprints. The checker independently evolves finite dependence cones
with the numbered Rule 30 table and compares their return actions with
the Mealy maps. It verifies least periods, the explicit fixed-parent
witnesses, and transitivity for the listed finite target levels. The
period-five background is \((00111)^\infty\), whose least \(G\) period
is five. Finite-order and alternating-coordinate odometer controls are
checked separately. These controls do not replace the uniform proofs or
certify admissibility in a constrained support.
