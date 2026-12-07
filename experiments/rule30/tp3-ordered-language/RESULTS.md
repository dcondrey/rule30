# Every finite branch history occurs in the TP3-011 residual language

Date: 2026-09-26

Status: **WRITTEN ALL-LENGTH THEOREMS; COMPLETE FINITE CERTIFICATE AND
INDEPENDENT CONTROLS.** Every defined dual successor immediately belongs to
the residual language. Every finite binary branch history is realized there.
The following guard can also be forced to fail. Consequently finite residual
lifetimes are unbounded, and there is no finite exact deterministic quotient
retaining transition domain, even without reading out branches. This
does not exhibit a single immortal finite word or settle TP3-011 mortality.

The [cross-route comparison](../additive-summary-collisions/RESULTS.md)
separates several mechanisms with different missing bridges.
[Finite ancestry](../finite-ancestry-tail/RESULTS.md) gives right-half
rigidity but requires the entire right half, which equality of center traces
does not yet supply. The [P2 potential/current identity](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md)
still lacks the required joint cancellation, while the
[P3 actual-orbit decoder criterion](../../../docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md)
does not construct an efficient decoder or account for query reconstruction.
The TP3 group action instead exposes an explicit all-horizon statement with
an inductive proof: its proposed finite closure can be assessed exactly
without extending a numerical survival census.

## Domain and conventions

The generators `a=0`, `b=1`, `c=2` act on binary words read from the least
significant bit. Their root flips and sections are

```text
a: root flip 0, sections (a,c),
b: root flip 1, sections (c,a),
c: root flip 1, sections (c,b).
```

For a generator word `u`, write `h_u` for its action. Letters act from left
to right, so `h_(uv)=h_v o h_u`. For a three-bit input `x`, write `u|x` for
the section word. Put

```text
P_0=200, P_1=202, B_0=0, B_1=7.
```

The zero-tail dual `D` accepts branch `d` exactly when `h_u(B_d)=0` on
three bits; its successor is `P_d (u|B_d)`. At most one branch accepts.
Let `L` be the finite-word language avoiding `01`, `11`, and `220`, and let
`L_P` be its subset beginning with `200` or `202`.

These are the exact generators and dual in
[`period3_011_zero_tail_dual.py`](../period3_011_zero_tail_dual.py).

## Immediate absorption and normalized closure

**For every finite generator word `u` and either branch `d`,**

```text
Theta_d(u) = P_d (u|B_d) belongs to L_P.
```

No acceptance condition is needed for this statement. In particular, every
defined successor `D(u)` belongs to `L_P`, whether or not `u` belongs to `L`.

Here is a complete finite-state proof. While scanning `u`, let `q` be the
current three-bit action state. Consuming one generator gives state `q'`
and emits the section generator `e`. Directly from the generator recursion,

```text
e=0 for q' in {0,1}, e=1 for q' in {2,3}, e=2 for q' in {4,5,6,7}.
```

The language automaton, after a nonempty legal prefix, has states `1`
(last letter 0 or 1), `2` (one trailing 2), and `3` (at least two trailing
2s), with transitions

| Language state | Read 0 | Read 1 | Read 2 |
| --- | --- | --- | --- |
| 1 | 1 | forbidden | 2 |
| 2 | 1 | 1 | 3 |
| 3 | forbidden | 1 | 3 |

Define

```text
q:        0 1 2 3 4 5 6 7
sigma(q): 1 1 1 1 3 2 2 2.
```

Every one of the 24 generator-action edges obeys
`delta_L(sigma(q),e)=sigma(q')`, with no forbidden edge. The fixed prefix
`200` leaves language state 1, matching `sigma(B_0)`; `202` leaves state 2,
matching `sigma(B_1)`. Induction over arbitrary input letters proves the
claim, including empty and short inputs. The full edge certificate is
`absorption-certificate.json`; its checker validates both starts and all
24 edges independently against finite-level generator permutations.

**Normalization preserves the residual boundary after any accepted
nonzero input.** Let `N` delete all trailing generator-0 letters. The
[exact normalization theorem](../tp3-run-energy/RESULTS.md) states that
this operation preserves every future branch and transition domain. On
branch 1, the inserted prefix `202` ends in 2, so normalization cannot
remove it. On branch 0, initial input zeros keep state `q=0` and emit zero;
the first nonzero input letter emits 2. Thus a nonzero input has a nonzero
section, and normalization retains the entire inserted prefix `200`.
Deleting a suffix does not create forbidden factors. Consequently

```text
u nonzero and D(u) defined  =>  N(D(u)) belongs to L_P.
```

In particular, normalized successors of words in `L_P` stay in `L_P`.
The all-zero input `u=0^m`, including the empty word, is the exact exception:
it accepts branch zero, maps to `2000^m`, and then fails. Indeed `200` sends
the branch inputs 0 and 7 to 7 and 4 respectively; trailing zeros do not
change acceptance. The normalized successor is the nonaccepting word `2`.

**Mortality of all finite dual words is equivalent to mortality on
normalized `L_P`.** Equivalence with mortality on raw `L_P` follows directly
from unconditional absorption. For the normalized statement, the forward
implication is restriction of the domain.
For the converse, an input either fails immediately, is all-zero and fails
after one accepted transition, or enters normalized `L_P` after its first
accepted transition. Exact normalization preserves the remaining lifetime.
Thus the [eleven-factor stabilization theorem](../../../docs/rule30/RESULTS-other/RESULTS-period3-active-core.md)
is not needed to reach this residual domain: absorption is immediate.

This eight-state spatial scan certificate describes the language of one
successor. It is not a finite autonomous temporal state for successive
whole dual words; the quotient obstructions below address that different
requirement.

## All-level transitivity using legal positive blocks

**The group generated by `a` and `c` acts transitively on every finite
binary level.** The generator `c` exchanges the two first-level vertices.
For every `n >= 1`, generator `a` fixes the level-`n` vertex `0^(n-1)1`
and has section `c` there. It therefore exchanges that vertex's two children.
Assume transitivity at level `n`. Conjugating `a` by an element that takes
any specified level-`n` vertex to `0^(n-1)1` gives an element fixing that
vertex and exchanging its children. Transitivity among the parents, followed
if necessary by this child exchange, proves transitivity at level `n+1`.
This establishes the induction.

**Positive blocks `0` and `20` already act transitively on every finite
level.** Their actions are `a` and `a o c`. On a finite set, the monoid
generated by permutations is the group generated by them: each inverse is
a positive power of the same finite-order permutation. Moreover
`<a,a o c>=<a,c>`. Thus every vertex can be taken to every other vertex by
a positive concatenation of these two blocks. Their directed action graph
on the `2^n` level-`n` vertices is strongly connected. A shortest path
between two vertices uses at most `2^n-1` blocks.

Every word in `200 {0,20}*` belongs to `L_P`: it contains no `1` and no
adjacent `2`s. This supplies transitivity while preserving the required
residual language and boundary prefix.

## Exact coding of prescribed branches

Define the maps on finite binary prefixes, or equivalently on 2-adic
integers,

```text
Psi_d(z) = B_d + 8 h_(P_d)(z).
```

For a binary word `v=d_0...d_(H-1)`, define

```text
xi_v = Psi_d0 o ... o Psi_d(H-1)(0) modulo 8^H.
```

**For every finite generator word `u`,**

```text
h_u(xi_v)=0 modulo 8^H
```

holds if and only if the next `H` dual transitions exist and their branches
are exactly `v`.

Proof by induction on `H`. The case `H=0` is vacuous. Write `v=dz`.
The lowest three input bits of `xi_v` are `B_d`; the remaining bits are
`h_(P_d)(xi_z)`. The lowest three output bits vanish exactly when branch
`d` accepts. Conditional on this, the remaining action is

```text
h_(u|B_d) o h_(P_d) = h_(P_d (u|B_d)) = h_(D(u)).
```

The induction hypothesis applies to `z`. This also fixes the composition
order: the first requested branch is the outermost map `Psi`.

## Branch universality and quantitative witnesses

**For every `H >= 0` and every `v in {0,1}^H`, there is a word**

```text
u in 200 {0,20}*,       |u| <= 2*8^H+1,
```

whose next `H` dual transitions exist, emit zero digits, and have branches
exactly `v`.

Proof. On binary level `3H`, start at `h_200(xi_v)`. By the positive-block
transitivity theorem, a word `s in {0,20}*` takes this vertex to zero.
Choose a shortest block path, of length at most `8^H-1`. Then `u=200s`
has `h_u(xi_v)=0`, and the coding lemma proves the required history.
Each block has length at most two, giving the stated bound. For `H=0`,
the empty block path gives the word `200` of length three.

**Every intermediate and final raw word already belongs to `L_P`.** This
follows from immediate absorption, with no extra step and no change to the
bound `2*8^H+1`. For `H>=1`, the initial witness accepts a transition, so
its normalization cannot be `2`: a word of the form `2 0^j` does not
accept. Its normalized initial word and every normalized successor therefore
also lie in `L_P`, with the same branch history and length bound. For
`H=0`, the raw witness `200` normalizes to `2`; no normalized bound of
three is asserted. The normalized word `2002` supplies the empty history
with length four. Alternatively, constructing `v0` still gives the valid
conservative bound `2*8^(H+1)+1` for normalized witnesses at every `H`.

The quantifiers are `for every finite history, there exists a finite initial
word`. The initial word may depend on the entire history. This is not a
fixed immortal word or an infinite-trace realization theorem.

## Exact finite lifetimes with prescribed branches

**For every branch word `v` of length `H` and every `r in {1,...,6}`, there
is a word `u in 200 {0,20}*` with exactly `H` accepted dual transitions,
whose branches are `v`, and with**

```text
|u| <= 2*8^(H+1)+1.
```

Use the target `Psi_d0 o ... o Psi_d(H-1)(r)` at binary precision `3(H+1)`
and apply the same positive-block transitivity construction. The coding
induction now says that the first `H` branches are `v` and

```text
h_(D^H(u))(r)=0 on three bits.
```

The three-bit action is a permutation. Since `r` is neither 0 nor 7, neither
allowed branch input is the preimage of zero; the next transition therefore
fails. This also covers `H=0`. The finite graph has `8^(H+1)` vertices,
giving the length bound by the same shortest-path argument.

Every state, including the final rejecting state at time `H`, belongs to
`L_P` by immediate absorption. Define `D_L` to retain a transition of `D`
only when both source and target lie in `L_P`. Since this domain is forward
invariant, `D_L` is exactly the restriction of `D` to `L_P`. The witness
has restricted lifetime exactly `H`, including `H=0`. Thus **every finite
residual lifetime occurs**, not merely initial segments of potentially
immortal trajectories. For `H>=1` the normalized witness and all its
normalized successors remain in `L_P` and have the same exact lifetime.

## Consequences for the mortality proof strategy

**No uniform finite residual mortality bound exists.** For every `H` the
theorem supplies a residual initial word with `H` accepted transitions,
even all of branch zero. In particular, define the complete regular-language
image sequence

```text
X_0=L_P,       X_(j+1)=D(X_j) intersection L_P.
```

Then `X_H` is nonempty for every `H`: follow the first `H` iterates of a
history witness. The displayed intersection is redundant by immediate
absorption. An exact finite empty
image certificate for this domain is therefore impossible. This conclusion
does not rely on observed automaton growth or finite survival measurements.

**No finite exact deterministic quotient can retain all branch histories.**
Suppose an encoding of all words in `L_P` into a finite set `Q` supported a
deterministic next-state rule and branch readout that correctly followed
every dual transition whose source and target remain in `L_P`. A state
determines at most one branch word of any specified length `H`. The
universality theorem supplies all `2^H` such words, so
`|Q| >= 2^H` for every `H`, a contradiction. The initial encoding may be
nonlinear and nonlocal; the obstruction concerns exact deterministic
transition and branch readout, not a particular additive representation.

**Even an exact domain-preserving finite deterministic quotient is
impossible.** Suppose an encoding `phi:L_P -> Q` into a finite set and a
partial deterministic map `delta:Q -> Q` satisfy both

```text
D_L(w) is defined  iff  delta(phi(w)) is defined,
phi(D_L(w)) = delta(phi(w)) whenever these are defined.
```

A finite terminating orbit of a deterministic partial map cannot revisit
a state: a repeated state would force the same future indefinitely. Hence
it has fewer than `|Q|` accepted transitions. The exact-domain and update
conditions make every finite `D_L` lifetime identical to its encoded
lifetime. The arbitrarily long finite witnesses above contradict this
bound. No assumption that all residual words are mortal is used, and no
branch readout is needed for this argument.

This rules out a finite closed quotient for the entire residual problem.
It does not exclude an unbounded, constructible summary or a well-founded
rank depending on the initial word. A finite collection of templates carrying
unbounded parameters is not a finite-state quotient and remains possible.
The result also does not exclude a smaller
domain distinguished by actual reachable ancestry. No computational-work
lower bound for P3 or singleton-center theorem follows.

The remaining TP3-011 target is still mortality of each fixed finite
residual word. Any successful proof on this full domain must accommodate
arbitrarily long finite branch histories and unbounded information.

## Reproducible verification

`verify.py` builds finite generator permutations by recursive tree level,
checks the complete eight-state absorption certificate and normalized
closure, then
constructs positive-block witnesses for every branch word through length
three, and checks their actions and literal dual histories using the
retained recursive bit implementation. Separate witnesses with one appended
branch test every intermediate residual word. It checks the child-swap
elements and complete finite-level transitivity, and exhaustively checks
the coding equivalence on short arbitrary input words. A reversed-composition
negative control distinguishes the branch words `01` and `10`.
Separate terminal-digit constructions prescribe the final three-bit
zero-preimage and verify immediate failure after the requested branch word,
with identical raw and residual-restricted lifetimes and a residual final
state. All-zero inputs and the `H=0` normalization exception are checked
separately.

The output is `verification.json`, including explicit finite witnesses.
These controls verify implementation details; the written induction and
finite-group argument establish all levels and all horizons.

```sh
uv run --no-project python experiments/rule30/tp3-ordered-language/verify.py
```
