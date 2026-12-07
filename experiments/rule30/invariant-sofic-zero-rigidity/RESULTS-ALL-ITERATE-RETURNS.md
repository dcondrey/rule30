# Finite-tail return groups are transitive for every Rule 30 iterate

## 1. Statement and scope

**All-iterate return theorem.** Put `G=sigma F`, where F is ordinary
Rule 30 and `(Gx)_i=x_i XOR(x_(i+1) OR x_(i+2))`. For every integer
`p>=1`, finitely many right tails fixed by `G^p` have return actions on
their preceding bits which together generate a group transitive on every
finite binary level. One may take the zero tail and the single-one tails

\[
 z_k=0^k1\,0^\infty,\qquad 0\le k<d,
 \quad d=v_2(A^p(1)-1),\quad 1\le d\le2p,
\tag{1}
\]

where `A(x)=x XOR((x<<1) OR (x<<2))` on nonnegative integers. Every
listed tail returns after one application of `G^p`. Thus at most `2p+1`
return generators, each induced by exactly p elementary updates, suffice
simultaneously for all block lengths.

Section 5 strengthens this to a finite family containing only nonzero
tails, all with the same least `G^p` period in `{1,2}`. The size of this
second family is at most `4p-1`.

The setting is the unrestricted binary shift. The theorem does not
assert that these tails have synchronizing cylinders forcing the same
hidden vertex in a specified sofic support. That support-dependent
compatibility remains the missing premise in the
[common-vertex return theorem](RESULTS.md#62-different-islands-can-preserve-one-common-conditional-law).
No finite-index containment or polynomial word-length bound is claimed.

The [two-tail control for G itself](RESULTS.md#63-two-nonzero-finite-tail-returns-generate-a-transitive-group)
does not extend merely by taking its two least-return actions for `G^p`:
when `4` divides p, both chosen actions fix the first past bit. The theorem
above chooses a finite tail family depending on p and proves full level
transitivity for every p, including these even iterates. It is stronger
in this unrestricted domain than the orbit-growth condition of
[Section 10](RESULTS.md#10-full-exponential-return-growth-replaces-exact-transitivity).
It supplies no actual singleton P1/P2 conclusion or P3 work bound.

## 2. A fixed section supplies child flips at every depth

Words in the rooted binary tree are read from the root outwards. Write
`g|_u` for the section characterized by

\[
 g(uw)=g(u)\,(g|_u)(w).
\tag{2}
\]

**Fixed-section lemma.** Suppose a binary tree automorphism g fixes the
letter 0 and satisfies `g|_0=g`. Suppose it fixes a vertex v of length d
and its section at v exchanges the two next bits. For `0<=j<=d`, write
`v=a_j b_j`, where `|a_j|=d-j` and `|b_j|=j`, and put

\[
 q_j=g|_{a_j},\qquad J=\langle q_0,\ldots,q_d\rangle.
\tag{3}
\]

Then J is transitive on every finite binary level. Each q_j is a section
of g at a vertex fixed by g; in particular `q_d=g`.

**Proof.** Every prefix a_j of the fixed vertex v is fixed by g.
Equation (2) then shows that q_j fixes b_j and exchanges `b_j0,b_j1`.

Use the following elementary induction step. If a group is transitive on
level n and contains an element fixing some level-n vertex and exchanging
its two children, it is transitive on level `n+1`. Conjugation transports
that child exchange to every level-n vertex. The two children over each
parent lie in one orbit, and transitivity on the parents joins these
orbits.

Level zero is a singleton. Applying this step with `q_j,b_j` for
`j=0,...,d` proves transitivity through level `d+1`. For every `n>=d`,
the original element g fixes

\[
 u_n=0^{n-d}v,
 \qquad g|_{u_n}=g|_v,
\tag{4}
\]

because g fixes every zero prefix and has section g there. Thus g itself
exchanges the children of a fixed vertex at every depth `n>=d`. Repeating
the induction step proves transitivity at all larger levels. QED.

An orbit-signalizer return of g is `(g^t)|_u`, where t is the least
positive integer with `g^t(u)=u`. All q_j in the lemma are such returns
with `t=1`. Therefore any nonidentity g with `g(0)=0` and `g|_0=g` has a
level-transitive orbit-signalizer group: choose a vertex where g first
changes a next bit along any ray it moves. No hypothesis on the order of
g or the index of the generated group is needed.

## 3. The Rule 30 witness and the bound d<=2p

Read the bits preceding a right tail nearest the tail first. With
ordinary rightmost-first composition, the elementary return maps are

```
00: A=(A,C),       01: B=swap(A,C),
10 or 11: C=swap(B,C).
```

The pair on the left consists of the first two bits of the current right
tail. These identities follow directly from the numbered Rule 30 gate.
Consequently, for `g=A^p`,

\[
 g=(A^p,C^p),\qquad g(0)=0,\qquad g|_0=g.
\tag{5}
\]

There is an explicit fixed vertex whose section exchanges its children.
If a nonzero finite integer x has highest occupied bit b, then `A(x)`
has highest occupied bit `b+2`: the term `x<<2` contributes one there,
while `x` and `x<<1` have no bit there, and all higher bits vanish.
Induction gives

\[
 \operatorname{highestbit}(A^p(1))=2p.
\tag{6}
\]

Also A preserves bit zero. Hence `A^p(1)` is odd and differs from 1;
its first changed bit has an index d satisfying `1<=d<=2p`. This index
is precisely the valuation in (1). On the infinite input `10^infinity`,
g therefore fixes

\[
 v=10^{d-1}
\tag{7}
\]

and changes the next bit from zero to one. As a section is a binary tree
automorphism, changing that next zero means that `g|_v` exchanges both
next bits. This is the witness required by the fixed-section lemma.
The argument uses the first change on this particular ray, not an
assumption that g fixes every vertex at depth d.

## 4. Correct tail correspondence and return times

A length-k tree prefix is the k bits immediately left of an external
right-zero boundary, read nearest the boundary first. The prefix
`10^(k-1)` therefore represents the physical right tail
`0^(k-1)1 0^infinity`, with the order reversed. Under G this finite
right-zero word is updated by A on its k-bit integer encoding.

For every `1<=k<=d`, the prefix `10^(k-1)` is fixed by `A^p`. Hence
`G^p(z_(k-1))=z_(k-1)`, including its infinite right-zero suffix. Its
return action on the preceding bits is exactly

\[
 (A^p)|_{10^{k-1}}.
\tag{8}
\]

The empty tree prefix represents the zero right tail and has return
action `A^p`. Taking `k=d-j` in (8), together with this empty-prefix
case when `j=d`, gives exactly the q_j of (3). Their least positive
return times under `G^p` are all one. The fixed-section lemma proves
the all-iterate return theorem.

Every section of a product of p elementary A/B/C maps has a syntactic
expression with p such letters. Thus the displayed return generators
have expanded length at most p in this alphabet. The conjugations in
the level-transitivity proof establish existence of connecting words;
they do not establish a polynomial bound for their lengths.

## 5. Nonzero tails alone suffice for every iterate

**Nonzero all-iterate return theorem.** For every `p>=1`, a finite family
of nonzero finite right tails has a level-transitive generated return
group under `G^p`. Put

\[
 k=p/\gcd(p,2),\qquad m=2k=\operatorname{lcm}(p,2),
 \qquad q=m/p=2/\gcd(p,2).
\tag{9}
\]

One may choose at most `4k-1<=4p-1` tails, all with least `G^p` period q.
More explicitly, put `d=v_2((CA)^k(0))`. The family is precisely
`z_n=0^n1 0^infinity`, for `1<=n<=d+2`. Every tail is fixed by `G^m`.
Each return generator has an expanded expression of length `pq=2k` in
the elementary A/B/C maps. No zero-tail return is needed.

**Proof.** The right tail `10^infinity` is G-fixed, with action C on its
past. Its two one-bit extensions `010^infinity` and `110^infinity` form
an exact two-cycle under G. Their least `G^p` period is q. Since
`pq=2k`, their return actions are respectively

\[
 u=(CB)^k,\qquad v=(BC)^k,
\tag{10}
\]

using `C^2=(CB,BC)`. Direct section multiplication gives

\[
 CB=(CA,BC),\quad BC=(CB,AC),
 \quad u=(x,v),\quad v=(u,y),
\tag{11}
\]

where `x=(CA)^k`, `y=(AC)^k=A x A^(-1)`. The maps u and v fix the
first bit. The two other maps have explicit equally long fixed prefixes
on the zero ray.

For completeness, nontriviality and a finite bound require no group
degree theorem. The recursion gives `C= sigma A`, where sigma subtracts
one modulo four on the first two bits and fixes all higher bits. Thus
`CA(0)=3`. On every nonzero finite integer, CA increases the highest
occupied bit by four, by the same leading-bit argument as (6). Hence

\[
 \operatorname{highestbit}((CA)^k(0))=4k-3.
\tag{12}
\]

In particular, `x(0)` is positive and
`d=v_2(x(0))` satisfies `0<=d<=4k-3`. A fixes the zero ray and preserves
the first occupied bit of every nonzero finite integer: both shifted
terms in its update start strictly above that bit. Therefore
`y(0)=A(x(0))` has the same valuation d. Both x and y fix `0^d` and
exchange its two children. This is a statement about the zero ray, not
a claim that either map fixes the whole level d.

Set `D=d+1`. Equations (11) now give fixed vertices with child exchanges
for u and v at the same depth D:

\[
 a_u=0^{d+1},\qquad a_v=10^d.
\tag{13}
\]

Let J be generated by u and its sections at all prefixes of a_u. These
prefixes are fixed by u. The initial suffix-chain argument in Section 2
proves that J is transitive through level `D+1`.

There are u-fixed child exchanges at every deeper level, despite the
two-state section cycle. For `n>=D`, follow the fixed-letter transitions

```
u --1--> v --0--> u --1--> v --0--> ...
```

for `n-D` letters. Append a_u if the resulting state is u, and a_v if
it is v. Both appended words have length D. The resulting length-n
word is fixed by u and has a section exchanging its two children.
Since u belongs to J, the child-exchange induction proves that J is
transitive on every level. It does not require v itself to be a generator.

All generators of J are actual nonzero-tail returns. A prefix of a_u
has the form `0^j`, for `0<=j<=D`. Prepending it to `010^infinity`
gives exactly `z_(j+1)`. The strict suffix
`010^infinity` has least `G^p` period q, and u fixes `0^j`, so the extended
tail has precisely the same least period q. Its return action is `u|_(0^j)`.
These `D+1<=4k-1` tails all contain the original one. This proves the
nonzero all-iterate return theorem. QED.

These tails are still unrestricted. Neither the choice of their fixed
prefixes nor this proof puts their synchronizing cylinders in a common
hidden-vertex class of an arbitrary invariant sofic presentation.

## 6. Every nonzero island supplies transitivity after any padding cutoff

**Arbitrary-island cutoff theorem.** Let w be any finite binary word
containing a one, let `p>=1`, and let `N>=0`. For every `n>=N`, take
the least positive return of the finite right tail
`z_n=0^n w0^infinity` under `H=G^p`, and its action on the preceding
bits. These actions jointly generate a group transitive on every finite
binary level. The word w need not be a singleton or satisfy a prescribed
period. A finite selection suffices for each fixed target level; one
finite selection working at all levels is not asserted here.

**Proof.** Put `z=w0^infinity`, let q be its least H-period, and let g
be the return action on its past. Such a period exists because G is a
triangular permutation on the finite right-zero word space. The
chronological boundary pairs give g as a positive word of length pq in
A, B and C.

This word contains B or C. Otherwise the first two bits of every tail
in its full `pq`-step G-cycle would be zero. The update
`(Gz)_i=z_i XOR(z_(i+1) OR z_(i+2))` then forces the third bit to be
zero throughout that cycle, then the fourth, and inductively every bit.
This contradicts the one in w.

On nonnegative integers, `B= tau A`, where tau flips bit zero, and
`C= sigma A`, where sigma subtracts one modulo four and fixes higher
bits. Thus `A(0)=0`, `B(0)=1` and `C(0)=3`. Every A, B or C sends a
nonzero integer with highest occupied bit b to an integer with highest
occupied bit `b+2`. Consequently g and all its positive powers send
zero to a positive finite integer. Define

\[
 d_k=v_2\bigl(g^{2^k}(0)\bigr),\qquad k\ge0.
\tag{14}
\]

Every automorphism of the depth-k binary tree has order dividing
`2^k`, by induction using its two depth-`k-1` sections after squaring.
Hence `g^(2^k)` fixes that level and `d_k>=k`. In particular these
finite valuations tend to infinity. By their definition,
`g^(2^k)` fixes `0^(d_k)` and exchanges its two children.

Let P_n be the least orbit length of the tree prefix `0^n` under g.
The least H-period of `z_n` is exactly `q P_n`: a return must first
return its suffix z, and each such q-step return acts on the prepended
bits by g. The corresponding past action is

\[
 T_n=(g^{P_n})|_{0^n}.
\tag{15}
\]

Given a depth `r>=0`, choose k with `d_k>=r+N`, and put `n=d_k-r`.
Then `n>=N`, and `P_n` divides `2^k` because `g^(2^k)` fixes `0^n`.
Sections of powers at a fixed prefix give

\[
 (g^{2^k})|_{0^n}=T_n^{\,2^k/P_n}.
\tag{16}
\]

This element fixes `0^r` and exchanges its children. The group generated
by the T_n therefore contains a fixed-parent child exchange at every
depth. Section 2's induction proves level transitivity. QED.

The proof charges the least-return generator T_n its actual `pq P_n`
elementary updates, and (16) its full `pq 2^k` updates. It provides no
polynomial bound for these costs. Restricting n to one residue modulo a
hidden zero-cycle length is a different question: the choice
`n=d_k-r` need not land in that residue. Transitivity after an arbitrary
cutoff does not establish transitivity, or full exponential orbit
growth, within one hidden-vertex class.

**Zero-cycle entropy bound.** Let X be a nonzero binary label shift of
a finite strongly connected left-resolving graph, suppose
`F^p(X) subseteq X`, and suppose the graph has a zero cycle of length
ell. If lambda is its adjacency Perron root, then

\[
 \lambda\ge 2^{1/\ell},\qquad h_{\rm top}(X)\ge (\log 2)/\ell.
\tag{17}
\]

More precisely, in the incoming-language quotient of
[the synchronizing quotient lemma](RESULTS.md#61-synchronizing-cylinders-and-finite-islands-at-a-zero-vertex),
every zero cycle has a vertex whose reverse zero probability in the
Parry chain is exactly one half.

**Proof.** First work in that quotient. At a zero-cycle vertex v, take
a nonzero closed reverse-synchronizing island w supplied by the quotient
lemma. Its least `G^p`-return action g preserves every finite past law
`nu_v^(r)` by the
[common-vertex return theorem](RESULTS.md#62-different-islands-can-preserve-one-common-conditional-law).
The positivity argument above gives `g(0)>0`. Put `d=v_2(g(0))`.
In tree order, g fixes `0^d` and exchanges `0^d0,0^d1`. Invariance of
`nu_v^(d+1)` makes these two cylinders equally probable. The zero path
of length d has positive probability, so conditioning on it gives

\[
 q_{R_0^d(v)}=1/2,
 \qquad q_u=\frac{l_{R_0(u)}}{\lambda l_u},
\tag{18}
\]

where R_0 is the zero predecessor and l is a positive left Perron
vector. This establishes a fair vertex on the zero cycle through v.
The product of the ell reverse zero probabilities around that cycle
telescopes to `lambda^(-ell)`. Every factor is at most one, and one is
one half. Hence `lambda^(-ell)<=1/2`, proving (17) in the quotient.

The quotient preserves the label shift and its entropy. An original
zero cycle of length ell maps to a zero cycle of length `ell'` dividing
ell: the reverse zero map is a partial function, and its closed orbit
has a period dividing ell. The quotient bound
`lambda>=2^(1/ell')` implies (17) for the original cycle too. QED.

**One-zero-loop rigidity.** If a finite strongly connected left-resolving
presentation has even one zero self-loop and its label shift X satisfies
`F^p(X) subseteq X`, then X is the zero singleton or the full binary
shift. Other zero cycles may have arbitrary lengths.

Indeed, if X is nonzero, (17) with `ell=1` gives `lambda>=2`. A binary
label shift has entropy at most `log 2`, so equality holds. A proper
binary subshift forbids some finite word and therefore has entropy
strictly below `log 2`; hence X is full. This removes the requirement
that every zero cycle be a self-loop from the
[earlier zero-loop theorem](RESULTS.md#4-the-almost-sure-cocycle-and-a-positive-measure-return).

This is an entropy lower bound, not full-shift rigidity for longer zero
cycles. The retained
[Rule90 duplicated-bit control](RESULTS.md#7-rule-90-distinguishes-the-longer-cycle-obstruction)
has `ell=2`, `lambda=sqrt(2)` and reverse zero probabilities `1/2,1`;
it is proper and attains the bound. It illustrates why one fair phase
does not justify pooling all phases.

There is also an exact obstruction to inferring valuation-residue
coverage solely from an infinite zero-ray orbit. For
`G90=I+S^2`, the fixed tail `11 0^infinity` induces
`g90(x)=x XOR(x<<2) XOR 3` on its past. In the polynomial encoding over
`F_2[u]`, summing its affine iterates gives

\[
 g90^{2^k}(0)=(1+u)u^{2(2^k-1)},
 \qquad v_2(g90^{2^k}(0))=2(2^k-1).
\tag{19}
\]

These valuations tend to infinity but are all even. Its even-padding
least returns preserve the subtree of duplicated past bits, because
G90 preserves the duplicated-pair phase. Their zero orbit at depth r
therefore has at most `2^(ceil(r/2))` elements. The pooled cutoff
argument applies to this infinite zero-ray orbit too, while that one
padding residue has at most half the full exponential rate. The Rule 30
support-compatibility and actual-singleton premises remain open.

## 7. Reproduction and limits of the finite checks

```sh
uv run --offline --no-project python experiments/rule30/invariant-sofic-zero-rigidity/verify_all_iterate_returns.py
```

The checker independently evaluates the numbered Rule 30 truth table on
finite rows with the literal right-zero boundary. It compares the
resulting return permutations with symbolic Mealy sections, checks the
fixed-vertex and child-exchange witnesses, and audits full level orbits
for `p in {1,2,3,4,5,8}` through block length eight. The nonzero-tail
checks separately audit the common return time, the equal zero-ray
valuations, the alternating fixed-section cycle, and the singleton-tail
correspondence. It also checks the failure of the earlier two-tail
root control at p=4. Three additional arbitrary-island controls compare
least padded-tail periods and their literal return actions with (15),
then check the powered child exchanges (16) and the generated orbit
through level four after the specified padding cutoffs. The receipt
`all_iterate_returns_verification.json` fingerprints this report and the
checker and records the finite controls.

The proofs in Sections 2-6 establish the all-p, all-level statements.
The finite orbit checks audit its conventions and implementation; they
are not an extrapolation or a replacement for that induction. The
catalog comparison covered orbit signalizers, fixed-prefix sections,
self-sections, all-iterate returns, arbitrary-island padding, cutoff
returns, fair zero-cycle vertices and entropy gaps. No claim is
made that an arbitrary proper sofic support admits the listed tails in
one common hidden-vertex class.

## 8. Padding corrections have no uniform finite-depth bound

**Unbounded phase-correction depth.** Already for `p=1` and the fixed
tail `10^infinity`, whose return action is C, the corrections between
successive padded-tail returns have unbounded finitary depth. More
precisely, let P_n be the least orbit length of `0^n` under C and put

\[
 T_n=(C^{P_n})|_{0^n},\qquad
 P=P_{n+\ell},\quad c=P/P_n,\quad
 E_{n,\ell}=T_{n+\ell}(T_n^c)^{-1},\qquad \ell\ge1.
\tag{20}
\]

Thus T_n is the least G-return action of `0^n1 0^infinity`, and
`T_(n+ell)=(T_n^c)|_(0^ell)`. A finitary map of depth D acts only on
the first D bits and fixes every subsequent bit. These corrections obey

\[
 2P-n\ \le\ \operatorname{depth}(E_{n,\ell})\ \le\ 2P.
\tag{21}
\]

For `ell=1`, there are infinitely many n for which
`P=P_(n+1)` tends to infinity and the lower bound is at least `P+1`.
Consequently the depth cannot be bounded by a function of the padding
difference alone, even with the island and iterate fixed.

**Proof.** The upper bound uses the
[positive-word normal form, Section 2, equation (1)](../../../docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md#2-a-direct-specialization-with-an-explicit-finite-localization).
Every positive length-L word W has the form `W=f_W A^L`, where f_W
is a product of `Ad_A^j(D)` factors for `0<=j<L`, each supported within
depth `2+2j`. Hence f_W is finitary of depth at most `2L`. Two positive
words U,V of the same length therefore satisfy
`UV^(-1)=f_U f_V^(-1)`, also of depth at most `2L`. The maps
`T_(n+ell)` and `T_n^c` have positive expressions of length P, giving
the upper bound.

For the lower bound, `C(0)=3`, and each further C raises the highest
occupied bit by two. Therefore `highestbit(C^P(0))=2P-1`. The prefix
`0^(n+ell)` is fixed by `C^P`, so `T_n^c` and `T_(n+ell)` send zero to

\[
 u=(T_n^c)(0)=C^P(0)/2^n,\qquad
 v=T_{n+\ell}(0)=C^P(0)/2^{n+\ell}.
\tag{22}
\]

Their highest occupied bits are `2P-1-n` and `2P-1-n-ell`.
Since `E_(n,ell)(u)=v`, the correction changes bit `2P-1-n` on this
finite input. Its depth is at least `2P-n`, proving (21).

Finally put `d_k=v_2(C^(2^k)(0))`. These valuations are finite. If
`C^(2^k)` first changes the zero ray at bit d_k, its square fixes the
prefix `0^(d_k+1)`, so `d_(k+1)>d_k`. Binary prefix orbit lengths are
powers of two. It follows that

\[
 P_{d_k}=2^k,\qquad P_{d_k+1}=2^{k+1}.
\tag{23}
\]

Indeed the first power fixes `0^(d_k)` but not its next zero bit;
for `k>=1` the preceding power already changes an earlier bit. The
case `k=0` uses `d_0=0` and `P_0=1`. Taking `n=d_k`, `ell=1` and
`P=2^(k+1)`, the highest-bit bound gives `n<=2^(k+1)-1=P-1`.
Equation (21) then gives depth at least `P+1`, tending to infinity. QED.

This excludes a uniform finite-depth bound for the specific corrections
(20), not every alternative factorization or phase comparison. It does
not refute full exponential zero-orbit growth for one residue, or
possible finite-index statements about other return groups. The
finitary upper bound uses two positive words of equal length; it does
not assert that every signed degree-zero element is
itself finitary. The general normal form only supplies finitariness
after a suitable conjugation.

The existing checker audits `k=0,...,4` using literal numbered Rule 30
forward and inverse updates independently of the Mealy action. It
checks (23), both images in (22), the changed bit giving (21), and the
correction on the same input with an additional bit at the first
guaranteed untouched position `2P`. These finite controls calibrate the
written proof; no orbit census or finite-depth extrapolation is used.

## 9. Odd zero-law returns force full support

**Claim and scope.** The finite Parry past laws on zero-cycle vertices
carry a permutation of 2-power order under the zero-boundary action
`A^p`. An odd return of one such law, together with a nonzero
synchronizing island, forces full support. In particular, for odd p it
suffices that some odd zero-cycle length occur an odd number of times
in the incoming-language quotient. This strengthens the support criteria
above using the existing common-vertex transport, without assuming a
total action of arbitrary carry maps on hidden states. The exact even
control below gives full zero-orbit growth for `<A^2,C>`; it does not
establish the corresponding assertion for every even power and every
nonzero island.

**Odd-power orbit lemma.** Let s be a positive odd integer and let g
be any binary tree automorphism with `g(0^infinity)!=0^infinity`. Let
d be the position of the first one in that output, starting at position
zero. Then, for `H=<A^s,g>` and every `r>=d`,

\[
 |H\mathbin{\cdot}0^r|=2^{r-d}.
\tag{24}
\]

No positivity, finite-state, or finite-output assumption on g is needed.

**Proof.** Both generators fix `0^d`. Their sections there are `A^s`
and `h=g|_(0^d)`, with h exchanging the next two children. At every
finite depth the permutation induced by A has 2-power order, so A is
a power of `A^s` on that level. The finite-level section images thus
equal those of `<A,h>`. This last group is transitive on level one
because h flips the root. For every `j>=1`, A fixes `0^(j-1)1` and
has section C there, which flips the next bit. Section 2's child-flip
induction makes `<A,h>` transitive on every level. Consequently H has
the entire subtree below `0^d` in its orbit, and cannot leave that
subtree. This proves (24). QED.

**Finite zero-law permutation theorem.** Let X be the label shift of a
finite strongly connected left-resolving graph, with
`F^p(X) subseteq X`, and pass to its incoming-language quotient from
[Section 6.1 of the sofic report](RESULTS.md#61-synchronizing-cylinders-and-finite-islands-at-a-zero-vertex).
Let Z be the set of vertices on zero cycles, and let nu_v be the full
past-label law of the stationary Parry chain conditional on vertex v,
read nearest the future first. There is a permutation T of Z such that

\[
 (A^p)_*\nu_v=\nu_{T(v)},\qquad
 T R_0=R_0 T,\qquad q_{T(v)}=q_v,
 \qquad \operatorname{ord}(T)\text{ is a power of two},
\tag{25}
\]

where `q_v=nu_v([0])` and R_0 is the zero predecessor. In particular,
`A^(p t_v)` preserves nu_v when t_v is the T-orbit length of v.

**Proof.** Distinct quotient vertices have distinct incoming languages.
Every allowed finite path has positive Parry probability. Thus a finite
past word present at one vertex and absent at another distinguishes
their past laws; the nu_v are pairwise distinct.

The quotient has a reverse synchronizing word. Under the stationary
irreducible Parry chain this word occurs almost surely in the future.
Its occurrence determines its initial vertex, and left resolution
uniquely reconstructs the preceding vertices back to the origin. The
initial hidden vertex V is therefore measurable from the label future
almost surely. Conditional on that future, the past law is nu_V,
because the Parry past and future are independent given V.

Write `H=G^p`. Its invariant label Parry measure mu and its almost-sure
past-law transport are supplied by
[the sofic measure and block-transport proof](RESULTS.md#62-different-islands-can-preserve-one-common-conditional-law).
For a fixed length-`2p` future word a, the action on the entire past is
one tree automorphism Phi_a. If a path labelled a starts at v, the
event `{V=v, future begins a}` has positive probability. On that event,
transport at every finite past length, outside a countable union of
null sets, gives

\[
 (\Phi_a)_*\nu_v=\nu_{V'},
\tag{26}
\]

where V' is the future-measurable vertex at the image future. Invariance
of mu ensures that the image future also avoids the exceptional sets.
The left side of (26) is fixed. Distinctness of the nu_v makes V' a
single vertex `T_a(v)` on this event. Since Phi_a is invertible,
`T_a` is injective on its domain of vertices admitting a. This is a
partial map; no total action for other boundary words is asserted.

Now take `a=0^(2p)`, so `Phi_a=A^p`. Every v in Z admits arbitrarily
long zero futures with positive conditional probability. On the event
that the first L future bits are zero, the image future begins with
`L-2p` zeros, and its initial vertex is still `T_a(v)`. A zero path
starting outside a zero cycle cannot enter one: a cycle vertex already
has its unique zero incoming edge from the cycle. Such a path also
cannot repeat a vertex, since a repetition would create a zero cycle.
Consequently every zero path of length at least the number of vertices
starts on a zero cycle. Taking L large proves `T_a(v) in Z`. The
restriction T is an injective map of the finite set Z into itself and
is therefore a permutation.

Since `A^p` fixes the first bit and has section `A^p` at zero,
conditioning (26) on that bit being zero gives

\[
 q_{T(v)}=q_v,\qquad
 (A^p)_*\nu_{R_0(v)}=\nu_{R_0(T(v))}.
\tag{27}
\]

All these zero probabilities are positive. Applying (25)'s first
identity at `R_0(v)` and using distinctness of the laws proves
`T R_0=R_0 T`. Finally choose a finite depth b distinguishing all
the finitely many laws at vertices in Z. The action of `A^p` on that
binary level has order dividing `2^b`. Iterating (26) `2^b` times
therefore makes `nu_(T^(2^b)(v))` and nu_v agree at depth b, which
forces `T^(2^b)(v)=v`. This proves the order assertion. QED.

**Odd-zero-cycle rigidity.** Suppose in addition that X contains a
nonzero row, p is odd, and some odd integer ell occurs as a zero-cycle
length an odd number of times in the incoming-language quotient.
Then X is the full binary shift. An odd total number of zero-cycle
vertices in that quotient is sufficient. Without the nonzero assumption
the conclusion is zero singleton or full shift.

**Proof.** Because T commutes with R_0, it permutes the zero cycles
of length ell. Its order is a power of two, so all those cycle-orbits
have power-of-two sizes. An odd number of cycles leaves at least one
fixed cycle. On that cycle T commutes with the cyclic permutation R_0
and hence is a rotation. Its order divides the odd number ell and a
power of two, so it fixes the cycle pointwise. At a vertex v there,
`A^p` preserves nu_v.

The synchronizing quotient lemma supplies a nonzero finite island
whose reverse synchronizing prefix forces v. Its least `G^p`-return
action g preserves nu_v by the common-vertex return theorem, and
Section 6 gives `g(0)>0`. The odd-power orbit lemma applies to
`<A^p,g>`. For every sufficiently large r divisible by ell,
`nu_v([0^r])=lambda^(-r)`, and invariance gives that same probability
to all `2^(r-d)` words in its zero orbit. Thus

\[
 1\ge 2^{r-d}\lambda^{-r}.
\tag{28}
\]

Letting r tend to infinity gives `lambda>=2`. Binary entropy is at
most `log 2`, and a proper binary subshift has strictly smaller entropy;
hence X is full. If the total number of zero-cycle vertices is odd,
the sum of their cycle lengths shows that some odd length occurs an
odd number of times, giving the stated sufficient case. QED.

These parity conditions concern the incoming-language quotient. They
are not asserted to be invariant under adding duplicate hidden states
to a presentation. Odd p alone does not show that T has a fixed
vertex: a permutation of 2-power order can have only even cycles.

**Exact even-power orbit control.** For `H=<A^2,C>`,

\[
 |H\mathbin{\cdot}0^r|=2^{r-1}\quad(r\ge2).
\tag{29}
\]

**Proof.** A squared fixes the first two bits and C complements both,
so the orbit is confined to words whose first two bits agree. The
following exact sections all belong to the image of the stabilizer of
00:

\[
 (A^2)|_{00}=A^2,\qquad
 (C^2)|_{00}=CA,\qquad
 (CA^2C^{-1})|_{00}=C(BC)C^{-1}=CB.
\tag{30}
\]

For the last identity, `C^(-1)(00)=11`, `C|_(11)=C` and
`(A^2)|_(11)=BC`; the conjugate fixes 00 because A squared fixes
the entire second level. Thus that stabilizer image contains
`J=<A^2,CA,CB>`. It contains `sigma=(CA)A^(-2)`, the depth-two
4-cycle, so J is transitive on the first two levels. The recursions

\[
 CB=(CA,BC),\qquad
 CA=\operatorname{swap}(BA,C^2),\qquad
 ((CB)^2)|_{00}=C^2BA
\tag{31}
\]

show that `(CB)^2` fixes 00 and flips its children, giving level-three
transitivity. Also A squared fixes 100, with successive sections
`C^2,CB,CA`; the last section flips the root. Since
`(A^2)|_0=A^2`, it supplies the same fixed-parent flip at
`0^(r-3)100` for every `r>=3`. Child-flip induction makes J
level-transitive. H therefore reaches every suffix after 00, and C
transports that whole subtree to the one after 11. These are exactly
the two allowed first-two-bit prefixes, proving (29). QED.

The checker compares the displayed stabilizer sections and child flips
with literal numbered Rule 30 return maps. It also audits (24) for
three selected odd powers and positive return words, and (29) through
depth eight. These controls are separate from the uniform proofs of
(24)-(29) and the measure-theoretic transport argument.

The general assertion for `<A^s,g>` with even s and arbitrary positive
g satisfying `g(0)>0` remains unproved. Neither the parity criterion nor
the even control establishes the actual-singleton sofic support
premise or the observer-preserving bridge needed for P1/P2. No P3 word
length bound follows.

## 10. A finite doubling run certifies full zero-orbit growth

**Claim card.** The target is the growth of the zero orbit of an arbitrary
subgroup containing a positive power of A. The retained information is
the complete finite permutation action, including stabilizers, rather
than generator counts or distinct positive words. Sections 2 and 9
supply fixed-parent child exchanges and the odd-power case; Section 8
rules out a uniform bound for the particular phase-correction depth.
The new point is a uniform finite-run criterion: a sufficiently long
run of orbit doublings forces every later doubling. Its failure gives
a strict entropy gap. This makes a successful finite computation a
complete all-depth certificate for the specified group. The independent
controls are the proved group `<A^2,C>`, the finitary kick
`<A^2,BA>=<A^2,tau>`, and the Rule 90 sparse-coordinate action below.
The two previously unresolved selected groups are checked only to
depths 12 and 14, respectively; those bounds are sufficient to test the
identified runs and are not extrapolation horizons.

Let the binary tree be read nearest the boundary first, with bit zero
at the root. For any subgroup H of its automorphism group, put

\[
 O_r=H\mathbin{\cdot}0^r,\qquad
 h_0(H)=\limsup_{r\to\infty}\frac{\log_2|O_r|}{r}.
\tag{32}
\]

**Finite-run bootstrap and entropy gap.** Suppose `A^s in H`, where
`s>=1`, and define

\[
 D=v_2\bigl(A^s(1)\mathbin{\mathrm{XOR}}1\bigr),
 \qquad 1\le D\le 2s.
\tag{33}
\]

Here A acts on nonnegative integers by
`A(x)=x XOR ((x<<1) OR (x<<2))`. If, for some `M>=0`,

\[
 |O_{M+j+1}|=2|O_{M+j}|\quad(0\le j<D),
\tag{34}
\]

then, for every `r>=M`,

\[
 O_r=\{u v:u\in O_M,\ v\in\{0,1\}^{r-M}\},
 \qquad |O_r|=|O_M|2^{r-M}.
\tag{35}
\]

Consequently the following are equivalent: `h_0(H)=1`; a finite run
(34) exists; and the closure of `H`'s orbit of `0^infinity` is a clopen
subset of the binary boundary. If no such run exists, then

\[
 |O_r|\le 2^{\,r-\lfloor r/D\rfloor}\quad(r\ge0),
 \qquad h_0(H)\le 1-\frac1D.
\tag{36}
\]

In particular, entropy strictly greater than `1-1/D` already forces
entropy one. The theorem makes no full-growth conclusion at equality
with the lower threshold.

**Proof.** Projection `O_(r+1) -> O_r` is onto and H-equivariant.
Transitivity on `O_r` makes all its fibers have the same size, which
is either one or two. Thus every orbit-size ratio is one or two.
Condition (34) says that the fiber above `0^M` in `O_(M+D)` consists
of all `2^D` extensions. Let K be the image of `Stab_H(0^M)` under
taking the section at `0^M`. K is a group and is transitive on level D.

The recursion `A=(A,C)` gives `A(0^infinity)=0^infinity` and
`(A^s)|_(0^M)=A^s`; hence `A^s in K`. The lowest bit is unchanged
under A. For positive integer input, its highest bit moves exactly two
positions upward under A, so the highest bit of `A^s(1)` is `2s`.
This proves the bounds in (33). The definition of D says that A to
the power s fixes the length-D vertex `1 0^(D-1)` and exchanges
its two children. Its section at every zero prefix is again `A^s`.
It therefore fixes and exchanges the children of

\[
 0^{j-D}1 0^{D-1}\qquad\text{for every }j\ge D.
\tag{37}
\]

If K is transitive on level j, the exchange at (37), conjugated by
elements taking that vertex to any other vertex of length j, gives
a child exchange above every level-j vertex. Transitivity at level j
then implies transitivity at level `j+1`. Starting at D proves that
K is transitive on every level. Accordingly the H-orbit has every
extension above `0^M`. Transport by H gives every extension above
each `u in O_M`, proving (35), including the intermediate levels
between M and `M+D`.

The orbit closure is thus exactly the finite union of cylinders
`union_(u in O_M)[u]`, which is clopen and has entropy one. Conversely,
a clopen orbit closure is a finite union of cylinders of one common
depth M. Every finite prefix in that closure occurs in the orbit,
so (35), and hence (34), holds. Finally, if no D-run exists, each
disjoint block of D ratios contains a ratio one. Among the first r
ratios there are at most `r-floor(r/D)` doublings. This gives (36)
and rules out entropy one. QED.

### 10.1. Complete finite certificates for four groups

The checker constructs the complete generator permutations at the
indicated terminal depth in two ways. One scans the literal numbered
Rule 30 gate with boundary pairs `00`, `01`, and `10` for A, B, and C;
the other uses their Mealy recursions. It compares every image, checks
bijectivity and prefix compatibility, and computes the zero orbit by
closure under the generators. In a finite permutation action that
closure equals the group orbit. It also checks that each generator
maps the resulting orbit onto itself, that all projection fibers have
equal size, and that the terminal orbit is the complete inverse image
of the displayed depth-M orbit. These are finite certificates for
(34); the written theorem supplies all greater depths.

| H | D | M | Terminal depth `M+D` | `O_M` as integers | Terminal orbit size |
| --- | ---: | ---: | ---: | --- | ---: |
| `<A^2,C>` | 3 | 2 | 5 | `{0,3}` | 16 |
| `<A^2,BA>` | 3 | 6 | 9 | `{0,1,8,9,16,17,24,25}` | 64 |
| `<A^4,BCB>` | 4 | 8 | 12 | `{0,27,64,219}` | 64 |
| `<A^8,BCB>` | 6 | 8 | 14 | `{0,27,64,219}` | 256 |

Words denote composition with the rightmost letter acting first.
The complete enumeration makes 42,048 independent permutation-image
comparisons for these four certificates. The depth in the table is
the first terminal depth at which the required run occurs in each
case. No subsequent depth is needed for the conclusion.

For the second row, `B=tau A`, where tau flips bit zero, so
`BA=tau A^2` and `<A^2,BA>=<A^2,tau>`. Its exact orbit consists of
the words whose bits 1, 2, and 5 are zero, whenever those positions
are present. Equality is checked through depth nine. Above depth six,
(35) propagates that equality to every depth; projection gives the
shorter depths. Thus its orbit size is `2^(r-3)` for `r>=6`.

For both of the last two rows, the exact all-depth conclusion is

\[
 O_r=\{x\in\{0,1\}^r:
       x\bmod 256\in\{0,27,64,219\}\},\qquad
 |O_r|=2^{r-6}\quad(r\ge8).
\tag{38}
\]

This resolves those two groups beyond their previously checked
finite prefixes. It does not establish the same property for every
even s and every positive word g.

### 10.2. A sharp sparse-coordinate control

The corresponding Rule 90 carry is `A90(x)=x XOR (x<<2)`. Let
`H90=<A90,tau>`. Then D as defined by (33) is two, but

\[
 H90\mathbin{\cdot}0^r
  =\{x\in\{0,1\}^r:x_{2j+1}=0\},\qquad
 |H90\mathbin{\cdot}0^r|=2^{\lceil r/2\rceil}.
\tag{39}
\]

To prove (39), write a finite prefix as a polynomial in u over the
binary field. A90 multiplies it by `1+u^2`, and tau adds one.
Both preserve the subspace of even powers, including under their
inverses modulo `u^r`. Conjugating tau by successive nonnegative
powers of A90 gives translations by `(1+u^2)^j`. These polynomials
form a triangular basis of the even-power subspace modulo `u^r`.
Every such prefix is therefore reached, proving the formula. The
ratios alternate two and one, so there is no two-doubling run and
the entropy is `1/2=1-1/D`.

The literal Rule 90 gate and full finite orbits through depth ten
independently check this written control. The same bootstrap proof
applies to A90: for every `j>=2`, it fixes the length-j vertex of
integer value `2^(j-2)` and exchanges its children. The checker also
audits these exchanges at depths 2 through 10. Its orbit avoids the
required two-doubling run, attaining (36) in this broader class.
This does not establish sharpness within the Rule 30 family.

### 10.3. The remaining even-power mechanism

For a positive word g of length m with `g(0)>0`, let
`L=lcm(s,m)`. The subgroup `<A^s,g>` contains

\[
 f=g^{L/m}A^{-L},\qquad f(0)=g^{L/m}(0)>0.
\tag{40}
\]

The two positive words compared in (40) have equal length L.
Their numbered Rule 30 cones can differ only in their first `2L`
past coordinates. Hence f is finitary of depth at most `2L`, as
in Section 8's equal-length localization. Positivity ensures that
once a nonzero integer occurs, each following carry state keeps
it nonzero: its highest bit advances by two. Therefore the displayed
nonzero assertion holds.

A proof of full zero-orbit entropy for every group `<A^s,f>` with
such a nonzero finitary kick would settle the positive-word assertion
for `<A^s,g>`. The finite-run theorem reduces each successful case
to an exact finite certificate and gives a strict gap in every
unsuccessful case. It does not bound the first successful M or prove
that a successful run always exists. In particular, the four
certificates above do not resolve arbitrary even powers or arbitrary
hidden-vertex return groups. No finite-index conclusion about H,
bound on connecting word lengths, or actual-singleton support premise
is supplied. P1, P2, and P3 remain open.

Reproduction: run `uv run --offline --no-project python
experiments/rule30/invariant-sofic-zero-rigidity/verify_all_iterate_returns.py`.
The receipt separates these four complete finite certificates from
the other finite controls and fingerprints the source and checker.

### 10.4. A zero-law cycle covered by one transport orbit

**Zero-law cycle-cover corollary.** Under Section 9's invariant
irreducible sofic setup, suppose one orbit of the zero-law permutation
T contains every vertex of an `R_0` zero cycle of length ell. If the
support X contains a nonzero row, then X is the full binary shift.
This holds for every `p>=1`.

**Proof.** Section 6 supplies a vertex on that zero cycle with reverse
zero probability one half. Equation (25) makes this probability
constant on every T-orbit, so all ell vertices have probability one
half. Multiplying the reverse Parry transition probabilities around
the cycle gives

\[
 \lambda^{-\ell}=\prod_{v\text{ on the cycle}}q_v=2^{-\ell}.
\tag{41}
\]

Thus the Perron root is two, and the binary label support is full. QED.

Equivalently, powers of `A^p` transport the padded-island past laws
back to one common law. These powers fix the zero ray, so conjugating
a return preserves the property of fixing `0^r` and exchanging its
two children. The all-padding argument then supplies a compatible
transitive group without bounding the phase-correction depth from
Section 8. The shorter probability proof above already suffices.
Nothing here guarantees that T connects the required zero phases.
The remaining support classes and the actual-singleton support
premise are still open; no prize conclusion follows from this
corollary alone.
