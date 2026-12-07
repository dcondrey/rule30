# Second-order reversible lift of Rule 30

Date: 2026-09-17

Status: **CLOSED NEGATIVE, BY PROOF.  THE FREDKIN SECOND-ORDER LIFT OF RULE 30
FROM THE SINGLE-CELL SEED HAS A CONSTANT CENTRE COLUMN.  THE ROUTE CANNOT
CARRY P1'S OBJECT AND IS NOT WORTH INSTRUMENTING.**

**Follow-ons closed 2026-09-17, both in the negative.**  Section 6's successor,
the space-direction column automaton as a Kari-Taati transpose candidate, is
disqualified by Theorem 3: its pair CA is not surjective, with an exact image
SFT and a proof.  Section 5's open provenance question is closed by the
primary, obtained the same day: Rule 30 is not "permutive" in Ban, Chang, Chen
and Lin's sense at all, since their definition additionally requires a one-sided
rule to be one-sided in its dependence, and Rule 30 reads `x_1` through the OR.
Their results do not reach it, and they must not be cited for it.  What survives
as open is narrower than either follow-on and now stands alone: whether the
transposed spacetime subshift is conjugate to *some* CA's spacetime subshift.
Formenti-Kari-Taati is also resolved, same day: it never reaches Rule 30 or
any width above 1, so it does not cover the sweep, though it does leave the
group-valued (non-additive) conservation question for Rule 30 explicitly open.

## 1. The construction and why it was checked

Rule 30 is not invertible, which blocks every method that needs a reversible
evolution.  The standard repair is Fredkin's second-order construction: for any
elementary rule `R`, define

```text
u(t+1,x) = R(u(t))(x) XOR u(t-1,x),
```

which is reversible for every `R`, with inverse
`u(t-1,x) = R(u(t))(x) XOR u(t+1,x)`.  The stated motivation for trying it on
Rule 30 is that a reversible system conserves information, is time-symmetric,
and admits the machinery of reversible statistical mechanics.

Prior art.  NKS note p.1018 attributes the construction to Fredkin: "The
concept of getting reversibility in a cellular automaton by having a
second-order rule was apparently first suggested by Edward Fredkin around 1970
in the context of 2D systems"; note the hedge, and note that Margolus, Toffoli
and Vichniac are not named there.  The implementation is NKS note p.1017, and
NKS writes such rules with an `R` suffix, illustrating rule 214 on p.437 and
naming 150R, 154R and 37R elsewhere.  In that notation this document is about
**rule 30R**.  (Toffoli and Margolus, "Invertible cellular automata: a review",
Physica D 45 (1990) 229-253, is the natural published review for the
attribution; it was not fetched and should not be cited here as verified.)

NKS never names rule 30R.  The elementary second-order literature exists and
skips Rule 30: Formenti and Kamilya, "On Elementary Second Order Cellular
Automata", ASCAT 2024, CCIS 2021, restricts to a subclass because the full
class "is to large for the purposes of our paper", and arXiv:2606.13159 treats
rule 115.  Index checks: OpenAlex `title.search:"second order cellular
automata"` returns 15 works, none on Rule 30.  The nearest Rule 30 item is a
different construction, Martinez et al., "Complex dynamics emerging in Rule 30
with majority memory", Complex Systems 18(3) (2009) 345-365, which is majority
memory over past states and is not reversible.

The construction also appears nowhere in this repository.  A keyword search
from the repository root over `docs/` and `experiments/` for `fredkin`,
`toffoli`, `margolus`, `liouville`, `reversible lift` and `reversible
embedding` returns only `docs/references/literature-2026-09-17/symbolic-dynamics.md`
line 54, which lists "Toffoli-Margolus boundaries" under *not searched this
session*.  Every other "second-order" hit in the register is a different
object: the space-direction column automaton, and the inverse-cone recurrences
`Z_{u+1} = Psi(Z_{u-1}, Z_u)`.

Obstruction J (`PATH.md` section 7.3) is the nearest recorded objection, but it
does **not** dispose of this route.  J argues from Rule 30 itself being
measured non-bijective, which is "a structural fact about Rule 30 itself".  The
second-order lift constructs a reversible system *from* a non-invertible rule,
so J as written does not reach it.  This document supplies the missing
objection.

## 2. The result

Take the prize configuration: `u(-1) = 0` and `u(0) = delta_0`.

> **Theorem 1 (solid left cone).**  For every `t >= 0` and every `x` with
> `-t <= x <= 0`, the second-order Rule 30 lift satisfies `u(t,x) = 1`.

> **Corollary.**  The centre column of the lift is the constant sequence
> `111...`, and is therefore periodic with period one.

Rule 30's own centre column begins

```text
11011100110001011001001110101110011101010
```

and whether it is eventually periodic is exactly P1.  The lift replaces that
sequence with a constant.

## 3. Proof

Write `f(p,q,r) = p XOR (q OR r)` for Rule 30, so the lift is

```text
u(t+1,x) = u(t,x-1) XOR (u(t,x) OR u(t,x+1)) XOR u(t-1,x).
```

**Support lemma.**  `u(t,x) = 0` whenever `|x| > t`.  Induction on `t`: it
holds at `t = -1` and `t = 0` by the initial data, and if `|x| > t+1` then
`|x-1|, |x|, |x+1| > t` and `|x| > t-1`, so every term on the right vanishes
and `u(t+1,x) = 0 XOR (0 OR 0) XOR 0 = 0`.

**Theorem 1.**  Induction on `t`, carrying rows `t` and `t-1`.

*Base.*  `u(0,0) = 1`.  For `t = 1`, `u(1,·) = f(delta_0) XOR 0`, and
`f(delta_0)` is `1` at each of `x = -1, 0, 1`, so `u(1,x) = 1` on `[-1,0]`.

*Step.*  Fix `t >= 1` and assume the claim at `t` and at `t-1`.  Take
`-(t+1) <= x <= 0`; three cases exhaust that range.

- `-(t-1) <= x <= 0`.  Then `-t <= x-1 <= -1`, so `u(t,x-1) = 1` and
  `u(t,x) = 1` by the hypothesis at `t`, and `u(t-1,x) = 1` by the hypothesis
  at `t-1`.  Hence
  `u(t+1,x) = 1 XOR (1 OR u(t,x+1)) XOR 1 = 1 XOR 1 XOR 1 = 1`.
- `x = -t`.  The support lemma gives `u(t,-t-1) = 0` and `u(t-1,-t) = 0`, while
  `u(t,-t) = 1` by the hypothesis at `t`.  Hence
  `u(t+1,-t) = 0 XOR (1 OR u(t,-t+1)) XOR 0 = 1`.
- `x = -(t+1)`.  The support lemma gives `u(t,-t-2) = u(t,-t-1) = 0` and
  `u(t-1,-t-1) = 0`, while `u(t,-t) = 1`.  Hence
  `u(t+1,-(t+1)) = 0 XOR (0 OR 1) XOR 0 = 1`.

The OR is absorbing in each case, which is what makes the left cone fill.  The
corollary is the case `x = 0`.  `QED`

Exhaustive check: every cell of the closed left cone equals `1` through
`t = 120`, no exception; the centre column is constant through `t = 400`.

## 4. The degeneracy is a property of the construction

The lift is not selectively hostile to Rule 30.  Centre columns of the lift
from `(u(-1), u(0)) = (0, delta_0)`:

| rule | lifted centre column | period |
|---:|:---|:---|
| 30 | `1111111111111111...` | 1 |
| 90 | `1010101010101010...` | 2 |
| 110 | `1101101101101101...` | 3 |
| 150 | `1101101101101101...` | 3 |
| 45 | `1100101111100101...` | none `<= 8` in 201 symbols |

Changing the initial pair to `(delta_0, delta_0)` moves Rule 30's lifted centre
column to `1010...`, period two.  Either way the object P1 asks about is not
present in the lifted orbit.

## 5. Why no conserved quantity would rescue it

The lift is a different dynamical system.  Since `u(1) = R(u(0)) XOR u(-1) =
R(delta_0)`, the two orbits agree at `t = 0` and `t = 1`, and `t = 2` is the
earliest index at which they can differ.  They do:

> **Proposition 2.**  The lifted orbit and the Rule 30 orbit differ at
> infinitely many `t`.

By Theorem 1 the lifted centre column is identically `1`, so the two rows
differ at every `t` where Rule 30's centre column is `0`.  Rule 30's centre
column is not eventually constant: `RESULTS-zero-tail.md` proves no nonzero
finitely supported configuration has an identically zero future centre trace,
and together with the constant-one argument of `RESULTS-inverse-trace.md` this
rules out every eventually constant lone-seed centre.  Hence the centre column
takes the value `0` infinitely often.  `QED`

Measured: over `0 <= t <= 400` the two orbits coincide only at `t = 0` and
`t = 1`, and Rule 30's centre column is `0` at 193 of the 401 rows.

Any conservation law, Liouville-type invariance, or reversible statistical
mechanics on the lift therefore constrains the lift's orbit and says nothing
about Rule 30's.  Theorem 1 shows the gap is not a subtle one.

Independently, the conserved quantities such an argument would need are already
excluded here:

- `RESULTS-additive-conservation-probe.md`: no nontrivial local real or
  rational additive conserved density, exact rank certificate, **negative
  through density window 12**.
- `FINDINGS.md` row 83 (line 324): conserved non-additive window functions
  **KILLED**, exhaustive absence to `w=12` over `Z`, `Z/2`, `Z/3`, and Rule 90
  gives identical answers, so the family is column-blind.
- `FINDINGS.md` row 86 (line 327): nonabelian conserved transfer invariants
  **KILLED** generally, since any monoid-valued transfer quantity is a finite
  trajectory carrying at most `log2|M|` bits about the whole orbit.

**Provenance question on the first of those three, resolved 2026-09-17: the
window-12 computation is not a finite rediscovery, and Ban et al. must not be
cited as covering Rule 30.**

The question was whether Kari and Taati's reference [2] already proves, in
general, what `RESULTS-additive-conservation-probe.md` computes at density
windows 2 through 12.  It does not, for two independent reasons, and the
citation as this document first gave it was wrong in two ways.

*Citation, corrected.*  The paper has **four** authors and is

> J.-C. Ban, C.-H. Chang, T.-J. Chen and M.-S. Lin, "The complexity of
> permutive cellular automata", J. Cellular Automata **6** (2011) 385--397.

Mei-Shao Lin was omitted here and is omitted in Kari and Taati's own
bibliography entry [2], which additionally misspells two of the other names.
Do not copy [2]; the entry above is Chang's own, from his 2014 reference list.
Separately, the corollary Kari and Taati attach the attribution to is
**Corollary 48 in arXiv:1311.2319v3 and Corollary 46 in the published
J. Stat. Phys. 160(5) (2015) 1198--1243 version**.  Pin the version whenever
citing a number from that paper.

*Reason one: nothing retrievable puts Rule 30 in the hypothesis class.*  The
citing sentence, at v3 PDF page 33, section 4.3, reads in full: "A special case
of the above corollary (for the permutive cellular automata and Bernoulli
measures) is also proven in [2] (Corollary 3.6)."  "The above corollary" is
Corollary 48, whose hypothesis is that `Phi` is a **strongly transitive**
cellular automaton over a strongly irreducible SFT.  The only route into strong
transitivity that paper supplies is its Proposition 51, "every positively
expansive cellular automaton on a one-dimensional mixing shift of finite type is
strongly transitive".  Rule 30 is left-permutive only, hence not positively
expansive, so that route misses it exactly as it misses the transpose in section
6.  A third party reading the same corollary, Hellouin de Menibus, Salo and
Theyssier (arXiv:1703.07289, section 7), describes it as a result about
**bipermutive** CA.  Against that, the Ban-Chang group's own usage does admit
one-sided rules: Chang, J. Algebra Comb. Discrete Appl. 1(1) (2014) 41--51,
Definition 2.3, defines "permutive" as leftmost **or** rightmost or bipermutive.
Which reading Corollary 3.6 carries cannot be settled without the primary.

*Reason two: even granting it, the scope qualifier is width one, not all
widths.*  A Bernoulli measure is a Gibbs measure for a single-site potential,
and the authors' own zbMATH summary (id 6039552) states their uniqueness result
"whenever the potential function depends on one coordinate".  The only
width-like qualifier anywhere in retrievable material is on the potential's
arity.  `RESULTS-additive-conservation-probe.md` ranges over conserved-density
windows 2 through 12, all strictly wider, and its rules have fixed radius one.
So the two statements do not overlap on the axis that matters.

*Resolved 2026-09-17 by obtaining the primary: **Rule 30 is not "permutive" in
this paper's sense, so no result in it applies to Rule 30.***

The NCTS preprint `prep2009-9-004`, 16 pages, is archived at
`docs/rule30/references/ban-chang-chen-lin-2009-permutive-preprint.pdf`.  Its
working definition, immediately after Example 2.3, is narrower than the word
usually suggests and is the whole answer:

> The local rule `f : S^(2k+1) -> S` is called bipermutive if `f` is both
> leftmost and rightmost permutive.  In the rest of this work, `f` is called
> permutive provided `f` is either one of the following three cases:
> (i) `f` is leftmost permutive **and does not depend on `x_i` for `i > 0`**;
> (ii) `f` is rightmost permutive **and does not depend on `x_i` for `i < 0`**;
> (iii) `f` is bipermutive.

Rule 30 is `f(x_(-1), x_0, x_1) = x_(-1) XOR (x_0 OR x_1)`.  It fails all three:

* (i) it is leftmost permutive at `x_(-1)`, but it **does** depend on `x_1`
  through the OR, so the extra clause fails;
* (ii) it is not rightmost permutive at all, since fixing `x_0 = 1` makes
  `x_0 OR x_1` constant and `f` no longer a permutation in `x_1`;
* (iii) not bipermutive, by (ii).

So the hypothesis class excludes Rule 30 outright, on the paper's own
definition, independently of which result is numbered what.  Rule 30 is never
mentioned anywhere in the paper.  **`RESULTS-additive-conservation-probe.md` is
therefore not a rediscovery of anything here, and Ban et al. must not be cited
for Rule 30.**  This is settled, not merely unresolved.

Two secondary observations, recorded because they bear on how the attribution
should be read rather than on the verdict.

*The preprint has no Corollary 3.6.*  Its section 3 runs Lemma 3.1, Theorem 3.2,
Corollary 3.3, Theorem 3.6, Lemma 3.7, Theorem 3.8, Corollary 3.9, Remark 3.10,
Theorem 3.11, Corollary 3.12, Remark 3.13 -- the numbering jumps 3.3 to 3.6.
Published numbering evidently differs from the preprint's, so this is **not**
evidence that the journal version lacks a Corollary 3.6, and no claim is made
that it does.

*The content Kari and Taati gloss is an existence statement here, not an
exclusion.*  The preprint's equilibrium-measure discussion, built on its
Corollaries 3.3 and 3.12, concludes that "uniform Bernoulli measure **is** an
equilibrium measure" when `p_i = 1/r`.  Kari and Taati's Corollary 48, to which
they attach the attribution, is an exclusion: a strongly transitive CA preserves
**no** regular Gibbs measure beyond the trivial ones.  Combined with the
definition above, their one-line "for the permutive cellular automata" gloss is
loose relative to this paper's own usage, and the bipermutive reading of
Hellouin de Menibus, Salo and Theyssier is the closer one.  Both readings are
reported here as readings, not as statements about the journal text, which
remains unread.

*Resolved 2026-09-17 by obtaining the primary: this paper is a structural/
decidability result, never runs on Rule 30 or any named rule at any width above
1, and does not make the width-12 sweep redundant. One real nuance survives.*

Full text obtained from Siamak Taati's homepage
(`siamak.isoperimetric.info/articles/naturalcomputing10.pdf`), archived at
`docs/rule30/references/formenti-kari-taati-2011-hierarchy-of-conservation-laws.pdf`.
Correct DOI is `10.1007/s11047-010-9222-0` (the `...-011-9269-z` guess was
wrong).  Read in full, including the bibliography.

**No rule number appears anywhere in the paper.**  Its two elementary worked
examples are Rule 254 ("spreading 1's", `f(a,b,c) = a OR b OR c`) and Rule 150
("XOR", `f(a,b,c) = a XOR b XOR c`), both on the singleton window `W = {0}`.
Neither is Rule 30, and **no example or theorem in the paper reaches a window
wider than 1**.  The "hierarchy" of the title is two orthogonal axes: window
inclusion `W' subset W` gives conservation laws as homomorphic images (Section
2.2), and separately semigroup-valued laws are more general than group-valued,
which are more general than real-valued (the caller's "additive" case).

**The published machinery does cover width 2 through 12 in principle.**
Theorem 2 gives an effective, terminating de-Bruijn-graph procedure computing
the most general conservation law for any CA and any finite window, and
Section 5 states the group-valued analogue directly.  So the *method* the
width-12 sweep implements as a special case is prior art in the sense that its
correctness and termination are proved here.  Nobody in this paper ran it on
Rule 30, or on anything past width 1, so the **specific negative result is
not** prior art.

**The one shortcut that could have discharged it without computation does not
apply.**  Theorem 5 / Corollary 3: a strongly transitive, or positively
expansive, CA has no non-trivial real-valued conservation law -- which is
exactly why Rule 150 (Example 2, positively expansive) is known in advance to
have none.  Rule 30 is left-permutive only, not bipermutive, hence not
positively expansive, so Corollary 3 does not fire and strong transitivity is
not addressed for it anywhere in the paper.  This is the same permutivity gap
that closed the Ban-Chang-Chen-Lin question and disqualified the column
automaton `G'` as a transpose candidate: three separate literature checks this
session, three times Rule 30's one-sidedness is exactly what keeps it out of
the theorem's reach.

**Real nuance to carry into how the width-12 negative is stated.**  Rule 150
has no non-trivial *real-valued* conservation law but does have a genuine
non-trivial `Z_2`-valued (parity) one on the same window.  A purely
additive/real-valued search reports "none" for Rule 150 while a real conserved
quantity exists in the group-valued sense.  So `RESULTS-additive-conservation-probe.md`'s
result must be read as "no non-trivial *additive/real-valued* local conserved
density through width 12," not "no conserved quantity of any kind" -- the
group-valued question for Rule 30 is untouched by that document and unaddressed
by this paper, and is open.

*If a published anchor is wanted anyway,* Chang 2014 Theorem 3.1, "if `f` is
permutive, then `F` is ergodic" with `mu` the uniform Bernoulli measure, is open
access, radius-unbounded, and demonstrably admits one-sided permutive rules.  It
proves **ergodicity**, not Gibbs-measure uniqueness, so it does not substitute
for Corollary 3.6 and must not be cited as if it did.

The monoid bound is the general reason the route cannot work even in principle.
Reversibility conserves information, but the conserved quantity is the history
itself.  Statistical mechanics earns its leverage by coarse-graining to a small
set of macroscopic conserved quantities; a finite conserved structure carrying
`O(1)` bits cannot determine an infinite aperiodic sequence.

This is the reversible-dynamics instance of obstruction E (`PATH.md` section
7.3): ensemble-level and whole-system theorems do not see the lone seed.

## 6. The idea has a correct version in the literature, and Rule 30's
candidate for it is disqualified

The instinct behind the lift, that reversible structure should let conservation
laws reach an irreversible rule, is sound.  The literature implements it, but
through the **spacetime transpose**, not through a second-order lift.

Kari and Taati, "Statistical Mechanics of Surjective Cellular Automata"
(arXiv:1311.2319v3, J. Stat. Phys.), define two surjective one-dimensional CA
to be transposes when the bi-infinite spacetime diagrams of each are obtained,
up to conjugacy, from the other by swapping the roles of space and time.  Their
**Theorem 52** gives a one-to-one correspondence, up to local physical
equivalence, between the observables locally conserved by `Phi` and those
locally conserved by `Phi^T`.  Corollaries 53 and 54 carry this onto reversible
CA whose transpose is positively expansive, and their Example 49 is a worked
case of information moving between an irreversible CA and a reversible one
through the shared spacetime diagram.

That is a real transfer mechanism, and it is exactly what the lift fails to
provide.  The lift changes the orbit; the transpose keeps the spacetime diagram
and re-reads it along the other axis.

Why it does not immediately apply, and where the opening is.  Positive
expansivity is sufficient for having a transpose, and Kari and Taati state
plainly that not every CA has one.  Rule 30 is left-permutive only, hence not
positively expansive, so the known route to a transpose misses it.  Whether
Rule 30 **has** a transpose is not addressed in any source retrieved.

The candidate is already in this repository.  The space-direction column
automaton `G(u,v)[t] = v[t+1] XOR (v[t] OR u[t])`
(`docs/references/literature-2026-09-17/symbolic-dynamics.md`,
`experiments/rule30/p1-period2-invariant/RESULTS-RIGHT-SEED-MARGIN.md` line 85)
is a one-sided dual precisely because Rule 30 is left-permutive.  It had never
been tested against Kari and Taati's bi-infinite-spacetime-conjugacy definition.
It has now, and it fails the hypothesis.

**Orientation first, because `G` is easy to re-derive backwards.**  Rule 30 is
`s(t+1,x) = s(t,x-1) XOR (s(t,x) OR s(t,x+1))` and is left-permutive, so only
the left argument can be solved for:

```text
s(t,x-1) = s(t+1,x) XOR (s(t,x) OR s(t,x+1)).
```

The sources index columns by `m = -x`, increasing leftward, which sends
`x-1, x, x+1` to `m+1, m, m-1` and gives the published `col_(m+1) =
G(col_(m-1), col_m)`.  In the `+x` convention the same identity reads
`col_(x-1) = G(col_(x+1), col_x)`.  The two are the same statement; a reader who
re-derives it in `+x` and finds the arguments swapped has not found an error.
Verified on real Rule 30 spacetime, 8,280 cells over the lone seed and 39 random
width-13 seeds, zero mismatches.

**Theorem 3.**  Read `G` as the CA `G'(u,v) = (v, G(u,v))` on the pair
alphabet.  Its image is exactly

```text
{ (v,w) : v[t] = 1  =>  w[t] != v[t+1] }.
```

*Proof.*  `w[t] = v[t+1] XOR (v[t] OR u[t])` rearranges to
`v[t] OR u[t] = w[t] XOR v[t+1]`.  If `v[t] = 0` the left side is `u[t]` and the
equation has the unique solution `u[t] = w[t] XOR v[t+1]`.  If `v[t] = 1` the
left side is `1`, so a solution exists iff `w[t] XOR v[t+1] = 1`, and then `u[t]`
is free.  `QED`

That image is a proper subshift of finite type.  Counting pairs visible at
height `h`, where the constraint applies for `t < h-1` because `v[t+1]` must be
in view, a two-state transfer over `v[t]` gives

```text
|image at height h| = 4 * 3^(h-1),     against 4^h for the full pair shift,
```

so the image has entropy `log 3 < log 4` and density `(3/4)^(h-1) -> 0`.  Both
the predicate and the closed form were checked against brute-force enumeration
of `G'` over all sources for `h = 1..9`, with zero mismatches.

**Consequence: the literal candidate is disqualified, not merely untested.**
Kari and Taati define the transpose relation between **surjective** cellular
automata.  (That restriction is as recorded at the head of this section from the
retrieval pass; it was not re-fetched when Theorem 3 was proved.  Theorem 3
itself does not depend on it: the second sentence below is a statement about
this repository's object and stands on its own.)  `G'` is not surjective on the full pair shift, so it is not a CA
their theory speaks about, and Theorem 52 cannot be applied to it as written.
Equivalently and more usefully: the set of column pairs that actually occur in a
bi-infinite Rule 30 spacetime diagram is a proper subshift of
`({0,1}^2)^Z`, whereas the time-zero slice of a CA's spacetime subshift is the
full shift on its alphabet by construction.  In this coding, the transposed
diagram is not a CA spacetime diagram.

**What stays open, stated so it is not mistaken for closed.**  Conjugacy is
allowed in their definition, and a recoding on a wider window changes the
alphabet.  So the surviving question is whether the transposed Rule 30 spacetime
subshift is conjugate to the spacetime subshift of *some* CA, not whether `G'`
is one.  This document does not answer that and should not be read as doing so.
The derived bound `h_top(Omega) <= log 3`, where `Omega` is the set of
right-extendable column pairs, is recorded for whoever picks it up, with the
caveat that the entropy of a fixed-width strip is not a conjugacy invariant of a
two-dimensional subshift and therefore settles nothing on its own.

The concrete next experiment, with its kill condition, so it can be
pre-registered rather than improvised:

> Vertices are pairs `(a,b)` of height-`h` columns.  A rightward edge
> `(a,b) -> (b,c)` exists when `b[t] OR c[t] = a[t] XOR b[t+1]` for all
> `t < h-1`, which has `0` solutions if some `t` has `b[t]=1` and
> `a[t] XOR b[t+1] = 0`, and otherwise `2^(#{t < h-1 : b[t]=1}) * 2`
> solutions.  Iteratively delete vertices with no outgoing edge; the fixed
> point is `Omega` at height `h`.  Report `|Omega_h|` for `h` up to the memory
> limit.  **Kill condition:** if `(1/h) log2 |Omega_h|` is not converging to an
> integer, that is a *measurement*, not a proof, and the route must be
> abandoned rather than written up, because entropy here is an asymptotic
> invariant and no finite `h` bounds it.  A negative that depends on
> extrapolating `h <= 12` is inadmissible under this repository's own standard.

**Status of that experiment, as of 2026-09-24: run, and closed short of its own
kill condition.**  `Omega_h` is submultiplicative in `h`, so
`L = lim (1/h) log2 |Omega_h|` exists and equals `inf_h (1/h) log2 |Omega_h|`.
Every computed `h` is therefore a rigorous upper bound on `L` and the
inadmissibility clause above does not bind in that direction; `h=15` gives
`L <= 1.336972`.  A separate uniform argument gives `L >= 1`, so the only
integer left in the bracket is `1`.  But both facts point the same way, and an
infimum is not bounded below by any finite prefix, so no term of this sequence
at any `h` can decide whether `L = 1`.  The kill condition now rests on one of
two asymptotic inequalities rather than on more compute; see
[RESULTS-omega-h-entropy-bounds.md](RESULTS-omega-h-entropy-bounds.md).

Verified by `experiments/rule30/column-transpose/column_transpose_surjectivity.py`,
which runs the orientation control and the exhaustive image check:

```bash
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python \
  experiments/rule30/column-transpose/column_transpose_surjectivity.py --max-height 9
```

Caution before spending on it.  Their **Theorem 47** states that a strongly
transitive CA conserves no non-trivial Hamiltonian, and Corollary 48 the
corresponding statement for regular Gibbs measures, so a successful transpose
may well transfer a negative.  A negative of that shape would still be worth
having: it would replace this repository's finite window-12 computations with
an all-widths statement.

## 7. Scope

Claimed: the Fredkin second-order lift of Rule 30, from `u(-1) = 0` and
`u(0) = delta_0`, has a constant centre column, by proof, and from
`(delta_0, delta_0)` has period two, by exhaustive check to `t = 400`.  Also
claimed, by proof with an exhaustive check to visible height nine: the pair CA
`G'` of section 6 has image exactly `{(v,w) : v[t]=1 => w[t] != v[t+1]}` and is
therefore not surjective.

Not claimed by that second result: anything about whether Rule 30 has a
transpose.  Theorem 3 disqualifies one explicit candidate under one explicit
coding.  Kari and Taati's definition permits conjugacy, so a recoding on a wider
window is not excluded, and no entropy computed at a finite strip width can
exclude it either.

Not claimed: nothing here rules out reversible *simulation* in the sense of
Morita, where a reversible CA with an enlarged state space reproduces Rule 30's
orbit faithfully.  That is a different construction and was not tested.  Note
that a faithful simulator retains the orbit and therefore inherits obstruction
E along with it, and that section 5's bit-counting bound applies to any finite
conserved structure regardless of the embedding.  No claim is made about
initial pairs other than the two listed, and no claim is made about rule 45,
whose lifted centre column has no period `<= 8` within the first 201 symbols
and was not investigated.

## 8. Reproduction

```bash
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python \
  experiments/rule30/second-order-lift/second_order_lift.py
```

Prints the reversibility control (forward 60 steps then inverse 60 steps must
return the initial pair exactly), the Theorem 1 cone check, the centre columns
for both initial pairs, the cross-rule table, and the unlifted Rule 30 centre
column for comparison.

Section 6's Theorem 3 is a separate script:

```bash
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python \
  experiments/rule30/column-transpose/column_transpose_surjectivity.py --max-height 9
```

Prints the orientation control (`G` against real Rule 30 spacetime on the lone
seed and 39 random width-13 seeds), then for each visible height the brute-force
image of `G'` over all sources, the full pair count `4^h`, the closed form
`4*3^(h-1)`, and whether the predicate of Theorem 3 selects exactly that set.
Exit status is 1 if the control fails or any height disagrees.  Cost is under a
second through `h=9`; `h=10` and beyond is `4^(h+1)` enumeration and is not
needed, the closed form being proved rather than fitted.
