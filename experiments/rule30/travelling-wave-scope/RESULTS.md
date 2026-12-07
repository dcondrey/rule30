# Travelling-wave finiteness and the scope of a published subsystem claim

Date: 2026-09-27. **Written theorem and independent finite controls. P1,
P2, and P3 remain open.**

For a binary, radius-one, left-permutive cellular automaton, a fixed
space-time translation law has only finitely many full-line solutions,
except at the characteristic translation where the permutive input
cancels. This elementary observation corrects a published positive-entropy
interpretation of a particular Rule 30 subsystem. It does not address an
eventually periodic center without a full-row translation law.

## 1. Uniform noncharacteristic travelling-wave theorem

Write `(sigma x)_i=x_(i+1)` and let `F` have neighborhood `[-1,1]` and
local rule `f` permutive in its left argument. Thus, for each fixed `b,c`,
the map `a -> f(a,b,c)` permutes the binary alphabet. No permutivity in
the other arguments is required.

**Travelling-wave finiteness theorem.** For every integer `p>=1` and
integer `s!=-p`, put

\[
X_{p,s}=\{x\in\{0,1\}^{\mathbb Z}:F^p x=\sigma^s x\},
\qquad
d=\max(p,s)-\min(-p,s).
\]

Then `X_(p,s)` has at most `2^d` points. Every such point is spatially
periodic, with least period at most `2^d`. In particular its spatial
topological entropy is zero. The restriction of `F` to this finite set
also has zero topological and measure-theoretic entropy.

**Proof.** Iteration preserves permutivity in the leftmost input: the
local rule for `(F^p x)_i` depends on `x_[i-p,i+p]` and is permutive in
`x_(i-p)`. Induct on `p`; at the next step, the leftmost input first
passes through the leftmost predecessor and then through the left
permutation of the outer rule.

If `s>-p`, the equation `(F^p x)_i=x_(i+s)` uniquely determines
`x_(i-p)` from the `d` bits immediately to its right, extending the
window through `i+s` when `s>p`. If `s<-p`, it directly determines
the leftmost target `x_(i+s)` from the `d` bits to its right. In both
cases there is one function `L:{0,1}^d -> {0,1}` such that all the
equations are equivalent to

\[
x_j=L(x_{j+1},\ldots,x_{j+d}),\qquad j\in\mathbb Z.
\tag{1}
\]

Let `T(u_1,...,u_d)=(L(u),u_1,...,u_(d-1))`. Reading the successive
length-`d` blocks of any solution from right to left gives a bi-infinite
orbit of this function on `2^d` states. Every vertex on a bi-infinite
orbit of a function on a finite set lies on a directed cycle: its
arbitrarily long past has a repeated state, whose forward orbit already
lies on a cycle. A cycle vertex determines the entire bi-infinite orbit,
because its predecessor within that cycle is unique. Consequently there
are at most `2^d` pointed solution rows, and each has period bounded by
its cycle length. Finally, `F` maps `X_(p,s)` into itself by commutation
with both `F^p` and the shift. A map on a finite set has zero entropy.
This proves all assertions. No novelty claim is made for this elementary
permutivity argument.

The proof uses a **functional** graph. A general finite directed graph
can also have bi-infinite heteroclinic paths between cycles; that
possibility cannot be removed merely by listing its recurrent components.

## 2. The characteristic exception is necessary

**Exceptional scope.** At `s=-p`, the target is the leftmost input of
`F^p`, so the equation can cancel that input instead of determining it.
The preceding proof supplies no bound in this case.

This is a genuine exception for the stated class of automata. Rule 240
has `F=sigma^(-1)`, and therefore `X_(p,-p)` is the whole binary full
shift for every `p>=1`. It has spatial entropy one bit per site and
uncountably many aperiodic points.

For Rule 30 itself, let `G=sigma F`, so

\[
(Gx)_i=x_i\mathbin\oplus(x_{i+1}\mathbin\lor x_{i+2}).
\]

The exceptional set is `Fix(G^p)`. Because `G^p` is permutive in `x_i`
and the alphabet is binary, its fixed-point equation depends only on
the following `2p` bits. It is thus a finite-type spatial constraint,
but no all-period entropy bound for these constraints follows from
Section 1.

The checker contains four small controls, not a scaling argument:

| `p` | Admitted words of length `2p` | Bi-infinite core vertices / edges | Recurrent components |
| --- | ---: | ---: | --- |
| 1 | 1 | 1 / 1 | Zero loop |
| 2 | 10 | 6 / 8 | Zero loop and alternating two-cycle |
| 4 | 148 | 14 / 16 | Zero loop and alternating two-cycle |
| 5 | 472 | 6 / 6 | Zero loop and the five-cycle of `(00111)^infinity` |

Every recurrent component in these four graphs is a simple cycle, so
each listed fixed-point subshift has zero spatial entropy. For `p=2,4`,
the bi-infinite cores also contain heteroclinic bridges from the
alternating cycle to the zero loop; these sets are not merely the
three periodic rows. The control at `p=5` includes a noncheckerboard
background. Nothing is inferred for other periods or for an arbitrary
invariant finite-type support.

## 3. Audit of the displayed Rule 30 subsystem

Guan and Wang, [*Complex Shift Dynamics of Some Elementary Cellular
Automaton Rules*, Complex Systems 20 (2011), 31–45,
Section 3.2](https://doi.org/10.25088/ComplexSystems.20.1.31), list five
seven-bit edges for their Rule 30 graph `G_1` and claim positive entropy
and mixing for its subsystem, with `F^3=sigma`. The
[primary PDF, pages 39–40](https://content.wolfram.com/sites/13/2019/01/20-1-3.pdf)
specifies the words

```text
0011100, 0111001, 1001110, 1100111, 1110011.
```

**Exact graph audit.** Under six-bit overlap, these edges form exactly
one directed five-cycle. The visually inspected Figure 4 has edge order
`e1 -> e2 -> e5 -> e4 -> e3 -> e1`, exactly the order given by that
overlap, rather than a different interpretation of the grouped digits.
They are the length-seven windows of
`(00111)^infinity`. The adjacency matrix is a cyclic permutation
matrix, its Perron eigenvalue is `1`, and the subsystem consists of
exactly five rows. Strong connectivity alone does not imply a Perron
eigenvalue greater than one or mixing. On this subsystem Rule 30 is
the permutation `F=sigma^2`; hence `F^3=sigma` is valid, while
positive entropy and mixing are not. No claim about the paper's other
automata or interval-map calculations is made.

The local finite check also classifies the entire Rule 30 equation
`F^3 x=sigma x`: the `64`-state functional graph from Section 1 has
only a zero loop and this five-cycle. Thus its solutions are exactly
the all-zero row and the five phases of `(00111)^infinity`. This
finite classification is independently checked from the numbered
Rule 30 truth table; the general theorem already bounds the set by
`64` points without this enumeration.

## 4. Consequence for the finite-Markov-support route

The retained [all-order Markov rigidity theorem](../markov-gibbs-rigidity/RESULTS.md)
requires full support. The audited subsystem does not justify removing
that hypothesis: its entropy is zero. The following reduction describes
the actual remaining question without searching transition probabilities.

**Markov-support equivalence.** For a fixed `p>=1`, there exists a
spatially stationary, irreducible, finite-order Markov measure of positive
entropy, with proper support and invariant under `F^p`, if and only if
there exists a proper irreducible positive-entropy binary shift of finite
type `X` with `F^p(X)=X`.

**Proof.** The support of an irreducible finite-order Markov measure is
an irreducible shift of finite type. Continuity on the compact full shift
gives `supp((F^p)_*mu)=F^p(supp(mu))`, proving one direction.

Conversely let `X` have the stated properties. Its irreducible
higher-block graph has a unique maximal-entropy stationary measure
`mu`, given by the Perron left and right eigenvectors. This is a
finite-order Markov measure on the original binary coordinates and has
full support relative to `X`; aperiodicity of the graph is unnecessary.
Rule 30 preserves spatial entropy of every spatially stationary measure:
a length-`n` output block of `F^p`, together with the `2p` rightmost
input bits, determines the whole length-`n+2p` input block by leftward
back-solving. The resulting entropy inequalities differ by at most
`2p` bits and give equality of entropy rates. Therefore `(F^p)_*mu`
is another maximal-entropy measure on `X`, and uniqueness makes it
equal to `mu`.

No such positive-entropy proper support is constructed or excluded here.
The finite characteristic controls of Section 2 do not settle this
all-order, all-period question. Nor would such a support automatically
give a periodic-wall entropy interface: invariance of a spatial law
does not prescribe a periodic temporal center. In particular a
characteristic translation channel can transport spatial randomness
from the left.

For singleton P1, eventual center periodicity does not assert
`F^p x=sigma^s x` for an entire row. The finiteness theorem therefore
does not close P1, P2, or P3, or discharge the actual-singleton entropy
premise in the [entropy-profile theorem](../conditional-entropy-rigidity/RESULTS-ENTROPY-PROFILE.md).

## 5. Verification and reproduction

The [independent standard-library checker](verify.py) compares the
numbered Rule 30 lookup with the XOR/OR formula, constructs the
`64`-state `F^3=sigma` recurrence, checks the paper's five-edge graph
and cyclic evolution, and distinguishes the bi-infinite cores from
their recurrent components in the four characteristic controls. Rule
240 is the positive control for failure at the excluded slope.

```sh
uv run --no-project python experiments/rule30/travelling-wave-scope/verify.py
```

The [receipt](verification.json) records these complete finite checks and
the report and checker hashes. The all-`p,s` theorem and the
Markov-support equivalence are written proofs, not consequences of
the finite controls and not claimed as Lean formalizations.

## 6. A finite-difference pair on a heteroclinic bridge

**Exact counterexample to the blanket homoclinic exclusion.** Define full-line
rows by

\[
x_i=\mathbf 1_{\{i<0,\ i\text{ odd}\}},\qquad
y=\sigma^{-2}x=x\oplus\delta_1.
\tag{2}
\]

Then \(G^2x=x\) and \(G^2y=y\), although the distinct rows differ at
only one spatial site. Their discrepancy supports during one full period are

\[
\{i:x_i\ne y_i\}=\{1\},\qquad
\{i:(Gx)_i\ne(Gy)_i\}=\{-1,0,1\},\qquad
\{i:(G^2x)_i\ne(G^2y)_i\}=\{1\}.
\tag{3}
\]

**All-coordinate proof.** Put \(u=Gx\). In the alternating left bulk,
each adjacent OR equals one, so \(G\) complements the bulk phase. At
the interface the triples at \(i=-2,-1\) are \(010,100\), both giving
output one. The right zero half-line remains zero. Thus, for every integer
\(i\),

\[
u_i=\mathbf 1_{\{i\le-2,\ i\text{ even}\}\,\cup\,\{i=-1\}}.
\tag{4}
\]

Applying \(G\) again complements the alternating bulk at \(i\le-4\).
The remaining triples at \(i=-3,-2,-1\) are \(011,110,100\), whose
outputs are respectively \(1,0,1\). All sites \(i\ge0\) stay zero.
These cases cover every integer and give \(Gu=x\). Shift commutation
then gives \(G^2y=\sigma^{-2}G^2x=y\). Formula (2) follows directly
from the parity of \(i\) and \(i-2\); similarly (4) shows that
\(u\) and \(\sigma^{-2}u\) differ exactly at \(-1,0,1\). This proves
(3) on the entire line.

**Scope and consequence.** This refutes the proposed all-period statement
that no two points of \(\operatorname{Fix}(G^p)\) can differ on a finite
nonempty spatial set. It does not refute the zero-entropy classification
of \(\operatorname{Fix}(G^2)\) in Section 2. Both rows follow the
alternating recurrent component on the left and the zero component on the
right; shifting the heteroclinic interface creates the finite difference.
Their existence supplies no branching inside a recurrent component. The
question whether a characteristic fixed-point graph can have a recurrent
component of positive entropy remains open for arbitrary periods.

The rows have infinite left support and are not singleton descendants.
No conclusion about eventual singleton-center periodicity follows. The
checker independently evaluates the numbered Rule 30 cones for every
local case: two left-bulk residues, the finite interface, and the right
zero bulk. It also checks (3) inside the exact finite discrepancy cones;
outside those cones the local inputs agree identically. This is a finite
verification of an exhaustive reduction, not extrapolation from a window.

## 7. An odd-period recurrent cycle with even temporal columns

**Parity-selector counterexample.** Put

\[
w=(100010110100111)^{\mathbb Z},\qquad (\sigma w)_i=w_{i+1}.
\tag{5}
\]

Then

\[
Fw=\sigma^3w,\qquad Gw=\sigma^4w,
\tag{6}
\]

and both the least spatial period of \(w\) and its least period under
\(G\) are 15. Every cyclic temporal column
\((w_i,(Gw)_i,\ldots,(G^{14}w)_i)\) has Hamming weight eight.
Consequently it is false that every column on a nonzero recurrent spatial
cycle of \(\operatorname{Fix}(G^Q)\) has odd weight when \(Q\) is odd.

**Proof on every coordinate.** The 15 residue classes give the following
numbered Rule 30 evaluations. The last row is the corresponding target
bit \(w_{i+3}\); all indices are reduced modulo 15.

| \(i\) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| \(w_{i-1}w_iw_{i+1}\) | 110 | 100 | 000 | 001 | 010 | 101 | 011 | 110 | 101 | 010 | 100 | 001 | 011 | 111 | 111 |
| \((Fw)_i\) | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| \(w_{i+3}\) | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 0 | 0 |

This proves the first identity in (6) on the full line. Shift commutation
and \(G=\sigma F\) give \(G^tw=\sigma^{4t}w\) for every \(t\ge0\).
The least spatial period divides 15; its proper divisors 1, 3, and 5
are excluded by \(w_0=1\) and \(w_1=w_3=w_5=0\). Therefore
\(G^tw=w\) exactly when \(15\mid4t\), so the least temporal period
is 15. Since \(\gcd(4,15)=1\), every temporal column visits every
spatial residue once in that period. The displayed word has eight ones,
proving its even column weights. The cyclic column pairs satisfy

\[
a_i(t+1)\mathbin\oplus a_i(t)
   =a_{i+1}(t)\mathbin\lor a_{i+2}(t),
\qquad a_i(t)=(G^tw)_i.
\tag{7}
\]

Reading \(i\) modulo 15 thus gives a recurrent spatial cycle in the
exact cyclic-column presentation of \(\operatorname{Fix}(G^{15})\).

**Scope.** The proposed parity selector was intended to rule out
recurrent branching in characteristic fixed-point graphs. This exact
cycle refutes its odd-weight premise. The 15 spatial phases themselves
have zero entropy and supply no branching witness; the calculation does
not classify their entire ambient recurrent component. No all-period
zero-entropy theorem, positive-entropy component, or singleton P1
conclusion follows. The earlier controls and the heteroclinic scope in
Sections 2 and 6 remain unchanged.

The separate [checker](verify_parity_selector.py) evaluates all 15 local
neighborhoods using the numbered Rule 30 truth table, independently
evolves all 225 bits of one complete characteristic period, checks (7),
and excludes every smaller spatial and temporal period. Its
[receipt](parity_selector_verification.json) records this finite
counterexample, not an enumeration of an all-period fixed-point graph.
The default command is read-only; `--write` refreshes the receipt.

```sh
uv run --no-project python experiments/rule30/travelling-wave-scope/verify_parity_selector.py
```

## 8. A recurrent cycle with mixed temporal-weight parities

**Parity-constancy counterexample.** Let

\[
v=(110001100)^{\mathbb Z}.
\tag{8}
\]

Its least spatial period is nine, its least \(G\)-period is 57, and
its temporal-column weights over that period, in spatial order, are

\[
(31,26,30,31,26,30,31,26,30).
\tag{9}
\]

Thus even the repaired assertion that temporal-weight parity is constant
on each recurrent spatial component for odd \(Q\) is false.

**Finite-period proof.** Numbered Rule 30, followed by the shift
\((\sigma x)_i=x_{i+1}\), gives these complete nine-site rows:

| \(t\) | \(G^tv\), residues 0 through 8 | \(t\) | \(G^tv\), residues 0 through 8 |
|---:|---|---:|---|
| 0 | 110001100 | 10 | 111101000 |
| 1 | 010110111 | 11 | 000011011 |
| 2 | 101001000 | 12 | 001100101 |
| 3 | 011111011 | 13 | 110111011 |
| 4 | 100000100 | 14 | 001000100 |
| 5 | 100011111 | 15 | 111011100 |
| 6 | 101100000 | 16 | 000100111 |
| 7 | 010100011 | 17 | 011111001 |
| 8 | 101101100 | 18 | 100001110 |
| 9 | 010010111 | 19 | 100110001 |

All coordinates are covered by these residue classes. The last row is
\(\sigma^6v\), so shift commutation gives
\(G^{19j}v=\sigma^{6j}v\) and hence \(G^{57}v=v\). The proper
divisors of 57 are 1, 3, and 19; the displayed rows at those times differ
from \(v\), proving the least temporal period. The least spatial period
divides nine and cannot be 1 or 3 because \(v_0=1\ne v_3=0\).

Summing columns over the first 19 rows, at \(t=0,\ldots,18\), gives
\((10,9,9,10,8,11,11,9,10)\). The next two blocks of 19 rows are
its spatial shifts by 6 and 12. Their column sums give (9). The cyclic
column pairs therefore form a closed spatial walk containing both
parities in one recurrent component of
\(\operatorname{Fix}(G^{57})\).

**Exact remaining scope.** This refutes spatial parity constancy, not
the all-period zero-entropy assertion. The nine spatial phases of \(v\)
form a finite zero-entropy set; no branching in their ambient recurrent
component is established. Neither this cycle nor the period-15 cycle
comes from the singleton, and neither settles P1. The same separate
[checker](verify_parity_selector.py) now independently evolves all 513
bits of the complete 57-step period, checks the 19-step translation,
primitive periods, column sums, and all cyclic-column equations. No
larger-period fixed-point graph is constructed.
