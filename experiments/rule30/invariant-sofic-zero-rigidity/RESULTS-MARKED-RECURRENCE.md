# Periodic observers cannot lie in a recurrent finite-seed sofic component

Date: 2026-09-27. **Written all-period obstruction to a proposed P1 bridge.
P1, P2, and P3 remain open.**

A periodic center can be recorded by a persistent observer carrying a finite
phase clock. Such an encoding cannot have a forward-invariant irreducible
sofic support containing the blank background, a physical one, and an
observer. Allowing arbitrarily many observers does not remove the obstruction.
The contradiction uses separated copies of a finite island and the exact
rightmost-discrepancy motion of Rule 30. It does not assume that Rule 30 has
an eventually periodic finite-seed center.

## 1. Claim card and comparison

**Exact statement and quantifiers.** For every integer `p>=1` and every
binary word `C` of length `p`, the phase-marked update defined below has no
irreducible sofic invariant support containing the blank row and both a
physical-one symbol and a marked symbol. A possibly reducible SFT cannot
contain even one finite augmented row with a physical one and an observer
while satisfying the same invariance and observer constraints.

**Domain and retained information.** The physical update is ordinary Rule
30 at every site. Observer positions persist, and their phases advance by
one each physical update. The observation condition is imposed at every
phase, rather than only at multiples of `p`. Multiple observers are permitted.
The sofic assertion requires the indicated symbols and blank cycle in one
strongly connected presentation; the SFT assertion does not require
irreducibility.

**Closest retained result.** The
[canonical marked-orbit obstruction](RESULTS.md#81-the-canonical-marked-orbit-does-not-supply-a-finite-type-bridge)
shows that a space containing at most one observer and a finite augmented
island is not an SFT, and that its marked edges are transient in any sofic
presentation. That argument uses the bound on the number of marks. The
present theorem removes that bound and instead uses Rule 30 dynamics. The
[finite-left mask language theorem](../periodic-mask-language/RESULTS.md)
separately prevents an exact finite-phase omega-regular encoding of all
finite-left mask continuations. Neither theorem identifies the actual
singleton's unmarked spatial language.

The entire catalog was searched for periodic walls, trace languages,
finite-state spatial supports, blocking words, independent islands,
splicing, recurrent observers and marked sofic encodings. The issue here
is the scope of the proposed recurrent-support bridge. The elementary
discrepancy argument is a left-permutivity/blocking obstruction, not a
new Rule 30-specific dynamical principle.

**What uncertainty is resolved.** Enlarging the marked orbit to permit
recurrent, repeated observers cannot supply the recurrent zero-background
support needed by the finite-type or zero-loop-sofic rigidity arguments.
The corresponding finite-state strengthening is impossible, rather than
an unproved auxiliary premise to pursue.

**Controls and scaling gate.** A three-state Rule 240 support retains a
finite seed and a permanently zero observer, with both nonblank edges
transient. A blank cycle of length two and an island walk of length three
check that hidden phases and unequal walk lengths do not prevent splicing.
The written proof covers arbitrary clocks and presentations. No longer
trajectory or graph census is required.

## 2. The phase-marked system

Let `Q=Z/pZ`, and let `bottom` mean that no observer is present. The augmented
alphabet and blank symbol are

\[
 \mathcal A=\{0,1\}\times(\{\bot\}\cup Q),\qquad e=(0,\bot).
\]

Write an augmented row as `(x,m)`. Define the local clock update by
`tau(bottom)=bottom` and `tau(q)=q+1 mod p`, and set

\[
 \mathcal H(x,m)=(Fx,\tau m),\qquad
 (Fx)_i=x_{i-1}\oplus(x_i\lor x_{i+1}).                 \tag{1}
\]

For the fixed word `C`, require

\[
 m_i=q\ \Longrightarrow\ x_i=C_q
 \quad\text{for every }i\in\mathbb Z.                 \tag{2}
\]

Thus a row whose full forward orbit satisfies (2) has the prescribed
periodic physical trace at each observer, starting at that observer's phase.
There is no restriction on the number of observers. A support in the
theorem is spatially shift-invariant and closed, is contained in the
one-site constraint (2), and satisfies `H(Y) subseteq Y`.

## 3. The discrepancy and splicing lemmas

**Rightmost-discrepancy lemma.** If two physical rows differ on a finite,
nonempty set with rightmost site `r`, then their Rule 30 images differ on
a finite, nonempty set with rightmost site exactly `r+1`.

For `i>r+1`, every input agrees. At `i=r+1`, the center and right input
agree, whereas the left input at `r` differs. XOR with this left input
therefore gives different outputs. Locality preserves finiteness. Induction
makes the rightmost discrepancy at time `t` exactly `r+t`. In particular,
at any observer `j>r` the two traces agree through time `j-r-1` and differ
at time `j-r`.

**Closed-walk splicing lemma.** Suppose a finite labelled graph has a
blank-labelled directed cycle through a vertex `a` and a closed walk `W`
from `a` to itself. Padding `W` by the blank cycle in both directions
gives a finite augmented island. Padding

\[
 W\,E^k\,W                                                   \tag{3}
\]

in the same way gives two identical augmented islands, where `E` is the
blank cycle and `k>=0`. After aligning the right copy with the original
island, the left copy can be placed arbitrarily far away by increasing `k`.
The walk length need not be divisible by the blank cycle length: hidden
phases of the far-left graph paths may differ, but their labels are all
`e`, which is the only background information used in the physical argument.

## 4. Recurrent-sofic and finite-type exclusions

**Recurrent-sofic marked-wall theorem.** No nonempty irreducible sofic
shift `Y` can simultaneously satisfy (1)--(2) and forward invariance,
contain `e^Z`, and have both a physical-one symbol and an observer symbol
in its language.

**Proof.** Choose a finite strongly connected labelled presentation of
`Y`. A presentation of `e^Z` has an arbitrarily long path of blank-labelled
edges; finiteness gives a blank-labelled cycle. Choose a vertex `a` on it.
The two symbol hypotheses supply an edge carrying a physical one and an
edge carrying an observer. Strong connectivity supplies a closed walk `W`
from `a` through both edges and back to `a`.

The first splicing construction gives `u=(x,m) in Y`, with finite nonempty
physical support and an observer at some coordinate `j`, of phase `q`.
The second gives `v=(y,n) in Y`. Align their right islands, and choose
enough blank padding that the left island is disjoint and lies strictly
left of `j`. Their rightmost physical discrepancy `r` is the rightmost
physical one of the added left island, so `r<j`. The marks at `j` are
identical in `u` and `v`.

Forward invariance and (2) require, for every `t>=0`,

\[
 (F^t x)_j=C_{q+t}=(F^t y)_j,                            \tag{4}
\]

with subscripts modulo `p`. At `t=j-r`, the discrepancy lemma gives the
opposite conclusion. This contradiction proves the theorem. No arithmetic
condition on `j-r` modulo `p` is needed because (4) retains every phase.
QED.

The same proof applies to any strongly connected component of a sofic
presentation that contains a blank cycle, a physical-one edge and an
observer edge, provided its label rows are contained in a support obeying
the stated forward invariance and observer constraint. The component
itself need not be forward invariant: its two constructed rows lie in the
larger invariant support, which suffices for (4).

**Finite-type marked-wall corollary.** A possibly reducible SFT satisfying
(1)--(2) and forward invariance cannot contain a finite augmented row with
nonempty physical support and an observer.

**Proof.** Suppose its allowed words of length `m+1` determine membership.
Take two copies of the asserted finite augmented island with a blank gap
longer than `m`. Every length-`m+1` block of the doubled row already occurs
in the single row or its blank background, so the doubled row also belongs
to the SFT. The discrepancy argument proving (4) now applies unchanged.
QED.

Only radius-one locality and permutivity in the leftmost input were used
in the physical argument. Consequently both assertions hold for every
binary radius-one cellular automaton with that property, including Rule
240, with its physical update substituted in (1). Quiescence of zero is
not needed for this extension: the two forward backgrounds may change,
but they agree, and their finite discrepancy still has rightmost site
`r+t`. The Rule 30 application concerns the proposed P1 proof route.

## 5. A forward-invariant transient control

**Rule 240 control.** Replace the physical update by
`(F240 x)_i=x_(i-1)`, take `p=1`, and prescribe `C_0=0`. Use the symbols

\[
 E=(0,\bot),\qquad M=(0,0),\qquad P=(1,\bot).
\]

Consider the three-state labelled graph

```text
A --M--> B --P--> D,
```

with an `E` self-loop at each state. Its bi-infinite label rows have at
most one observer and at most one physical one. If both are present, the
observer lies strictly to the left of the physical one. Rows with only one
of the special symbols, and the blank row, are also included.

Rule 240 moves the physical one one site right at every step and leaves
the observer position fixed. Their order persists, so this sofic support
is forward invariant and the observed bit remains zero forever. It contains
finite augmented rows with both special symbols. Both special edges are
transient; the three recurrent components are the blank self-loops.

This control also has the rightmost-discrepancy property. It is not a
counterexample to either theorem: its support is reducible and is not an
SFT. The SFT failure follows directly by repeating one finite `M...P`
island with an arbitrarily long blank gap; the repetition has only allowed
short words but has multiple marks and physical ones.

The assumptions concerning both special symbols are essential. With no
observers the ordinary full shift is invariant. With no physical ones and
`C=0^p`, the support of all-zero physical rows with arbitrary phase marks
is an invariant SFT. The blank-background hypothesis is also substantive:
fixed checkerboard physical rows, with optional static marks only at zero
sites and `C_0=0`, give an irreducible sofic Rule 30 support having both
special symbols but no blank background.

## 6. Exact consequence for the singleton route

If a singleton center were periodic from an arbitrary onset `T`, write
`y=F^T(delta_0)` and put a phase-zero observer at the origin. Its augmented
forward orbit satisfies (2) for the hypothesized period word. This fact
does not place it in a finite-type support, nor does it put the observer
in a recurrent zero-background component of any sofic presentation.

The theorem rules out precisely the proposed repair of enlarging this
marked orbit to a recurrent finite-state spatial support while preserving
the finite physical seed, persistent observer and exact phase constraint.
Duplicating a seed is allowed by that proposed spatial structure and is
incompatible with its observer constraint. This is not an inference that
the original singleton observer ever disagrees with its hypothetical
period: the added left island changes the initial physical row.

For an unmarked spatial orbit closure `X`, let `X_m` be the SFT allowing
exactly the length-`m+1` words occurring in `X`. If `F^p(X) subseteq X`,
locality gives

\[
 F^p(X_{m+2p})\subseteq X_m.                              \tag{5}
\]

It does not give `F^p(X_m) subseteq X_m`. A periodic marked center has not
supplied closure at a fixed `m`. Nor is every finite-state model excluded:
transient observer components, nonlocal information, and representations
outside the specific phase-marked update remain outside this theorem.
There is no P1, P2 or P3 conclusion.

## 7. Reproduction and evidence scope

The proofs above are written all-parameter arguments. The checker uses
numbered local-rule tables independently of the XOR/OR proof, checks
separated-island local words and first discrepancy arrival, verifies a
two-cycle/three-edge-walk graph splice, and checks the Rule 240 transient
control. Its finite cases audit the indicated identities, not the unbounded
graph or period quantifiers.

```sh
uv run --no-project python experiments/rule30/invariant-sofic-zero-rigidity/verify_marked_recurrence.py
```

The receipt `marked_recurrence_verification.json` records deterministic
results and SHA-256 fingerprints of this report and its checker.
