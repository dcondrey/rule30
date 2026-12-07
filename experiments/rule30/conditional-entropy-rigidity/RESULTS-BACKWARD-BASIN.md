# Exact spatial periods in the backward-zero basin

**Status: written proof with finite exact controls.** A dense backward orbit
of the fixed tail `1000...` would remove the variation-rate hypothesis from
the stationary continuous signed-cocycle argument. Its density is equivalent
to density of the configurations that become identically zero after finitely
many characteristic updates. Every such configuration is purely spatially
periodic, and their exact set of least spatial periods is
`{1} union {3*2^k : k>=0}`. Each listed period occurs, but this does not
establish density in cylinders. A proposed construction using nilpotence
on all rings of length `3^k` fails already at length nine. No P1 or P2
conclusion follows.

## 1. Claim card and comparison

The map throughout is the characteristic one-sided map

    (Gz)_i = z_i XOR (z_(i+1) OR z_(i+2)),    i>=0.

The target concerns a single continuous real function satisfying

    h(Gz)=(-1)^(z_0 OR z_1) h(z)    for every z.               (1)

It is not the ordinary Rule 30 map or a boundary-driven return map.
The [retained entropy report](RESULTS.md#3-removing-directional-ergodicity-an-exact-open-target)
already proves that a dense set of finite, odd-parity periodic points would
force `h=0`. It also records the different sufficient hypothesis of
topological transitivity. The present attempt instead uses backward
preimages of one odd-sign fixed point. The
[inverse reset](RESULTS.md#7-inverse-resets-and-a-binary-factor-criterion-without-spatial-stationarity)
determines preimages when suitable output words occur, but does not imply
that this backward orbit meets every cylinder.

The complete catalog was searched for backward orbits, topological
transitivity, continuous invariant observables, invertible factors and
inverse resets, nilpotent periodic tails, and periodic-preimage monodromy.
The closest additional control is the retained
[nilpotent spatial-periodic tail](../quarter-wave-global-energy/RESULTS.md#5-the-singleton-has-a-phase-biased-completed-time-image).
That is one tail, not a density theorem. The boundary-driven periodic
cylinders belong to another map, as the entropy report explicitly notes.
No literature-priority claim is made for the elementary fiber argument below.

The smallest test of the proposed uniform construction is the lift from
three-cell rings to nine-cell rings. Complete nilpotence of the former is
a positive control; one explicit nonzero traveling cycle in the latter is
a decisive negative control. Neither a larger ring census nor a bounded
backward-depth search can settle the open density quantifier.

## 2. Every finite-time zero preimage is purely spatially periodic

Let `X={0,1}^{N_0}`, let `S` be the spatial shift `(Sz)_i=z_(i+1)`, and set

    Q_n = {z in X : G^n z = 0^infinity},    n>=0.

**Finite-fiber and periodicity theorem.** For every `n>=0`,

    1 <= |Q_n| <= 4^n,

and `S` permutes `Q_n`. Consequently every point of `Q_n` is purely
spatially periodic, with least spatial period at most `4^n`.

**Proof.** For each `n`, iteration of left permutivity gives a Boolean
function `phi_n` with

    (G^n z)_i = z_i XOR phi_n(z_(i+1),...,z_(i+2n)).          (2)

This follows inductively: the first term of the next update contains
`z_i` exactly once, and its other two terms depend only on sites to its
right. For any specified output block of length `m`, choosing the last
`2n` input bits arbitrarily and solving (2) from right to left gives
exactly `2^(2n)` input blocks of length `m+2n`.

If an infinite output had more than `4^n` distinct preimages, a sufficiently
long finite prefix would distinguish that many of them, contradicting
this finite block count. Thus every `G^n` fiber has size at most `4^n`.
The zero point belongs to `Q_n`, so this set is nonempty and finite.

Commutation `SG=GS` makes `S` a self-map of `Q_n`. If `Sz=Sz'` for two
points in `Q_n`, all input coordinates except possibly zero coincide.
Equation (2) at zero then forces `z_0=z'_0`. Hence this self-map is
injective. An injective self-map of a finite set is surjective and is a
permutation. Each of its cycles has length at most `|Q_n|`; the identity
`S^p z=z` on such a cycle says that the whole one-sided word is periodic,
with no transient prefix. The argument also covers `n=0`, where
`Q_0={0^infinity}`. QED.

## 3. Complete classification of the possible spatial periods

**Periodic-preimage theorem.** Let `w` be a nonconstant purely periodic
output of least spatial period `p`. Every `z` with `Gz=w` is purely
periodic and has least spatial period either `p` or `2p`.

**Proof.** The fiber `Y=G^(-1){w}` is finite, with at most four points by
Section 2. The map `S^p` sends it into itself. If `S^p z=S^p z'` for
distinct elements of this fiber, choose their rightmost differing input
coordinate. At that coordinate the two outputs differ, by left
permutivity, a contradiction. Thus `S^p` is a permutation of the finite
fiber. Every input is purely periodic. If its least period is `q`, its
output has period `q`, so `p` divides `q`; its `S^p` orbit has length `q/p`.

The right-to-left inverse pair maps, with pairs encoded as `2b+c`, are

    T_0=[0,2,3,3],       T_1=[2,0,1,1],
    T_y(b,c)=(y XOR (b OR c),b).                            (3)

Both maps identify pair states `2` and `3`. The image of `T_0` is
`{0,2,3}`, so each composition `T_b composed with T_0` has rank at most
two. Since the nonconstant period word contains a zero and `p>=2`,
choose a cyclic cut for which these two consecutive factors occur inside
the period monodromy. That monodromy `M` has rank at most two. It is
enough that one rotated cut has this property; it need not hold at every
cut.

At the chosen cut `r`, let `P(z)=(z_r,z_(r+1))`. This pair map is
injective on `Y`. Indeed, if two periodic preimages have the same pair
there, choose arbitrarily large common multiples of their periods. The
same pair then agrees at `r` plus each such multiple. The inverse
recurrence with the common output determines every input bit to the left
of that pair, proving equality of the whole one-sided inputs.

The inverse recurrence also gives `P(z)=M(P(S^p z))`. As `S^p` permutes
`Y`, its pair image is contained in the image of `M`. Injectivity of `P`
therefore gives `|Y|<=2`. Each `S^p` orbit has length at most two, so
`q/p` is one or two, as claimed. QED.

For constant outputs, the cycles of (3) give the complete exceptions.
The only preimages of `0^infinity` are `0^infinity` and `1^infinity`.
The preimages of `1^infinity` are the three phases of `(100)^infinity`.
There are no transient spatial prefixes: the finite-fiber shift argument
already makes every preimage purely periodic. The pair cycles are
`0` and `3` for `T_0`, and `0 -> 2 -> 1 -> 0` for `T_1`.

**Period doublings cannot be consecutive.** If a purely periodic input
`z` has least period `2p` while `Gz` has least period `p`, then `z`
contains the cyclic word `010`. Its own preimage is unique and has
the same least period `2p`.

To prove the occurrence of `010`, compare the two input phases `z`
and `S^p z`. Their pair states at any fixed cut are distinct: equality
at one cut, periodicity, and the common output would reconstruct the
same entire row by the pair-injectivity argument above. Both phases
are carried backward by the same inverse maps. If `z` avoided `010`,
the transition from input pair state `2` under `T_1` would be forbidden,
since it reconstructs exactly the triple `010`. The complete nonmerging
edges on unordered distinct pair states would then be

    label0: 01->02, 02->03, 03->03, 12->23, 13->23;
    label1: 01->02, 03->12, 13->01.

The only directed cycle is the label-zero loop at `03`. On ordered
pairs its two lifts preserve orientation: `(0,3)` and `(3,0)` are
separate loops. But moving backward by one output period exchanges
the two phases of a strict doubled-period input. Their periodic
ordered-pair path must therefore exchange orientation, which is
impossible in this graph. Thus `010` occurs.

Its preceding cyclic bit makes an output word `0010` or `1010` in `z`.
Either is an inverse reset by the retained exact tables. A periodic
row containing such a word has resets arbitrarily far to the right,
so its entire preimage is uniquely reconstructed. Existence follows
from surjectivity. Shifting that unique preimage by `2p` preserves its
output, so preserves the preimage itself; its least period also must
be a multiple of the output's least period `2p`. It therefore equals
`2p`. This rules out two consecutive doublings along a backward lineage,
without specifying which admissible doubling occurs next.
The cyclic `010` unique-predecessor fact is also explicitly proved in
[Spencer, 2013, Proposition 3.2](https://arxiv.org/pdf/1306.3546#page=25).
That source is supporting provenance for the reset fact, not an attribution
of the period-spectrum theorem.

**Exact zero-basin period spectrum.** For
`Q=union_(n>=0) Q_n`, the set of least spatial periods is exactly

    {1} union {3*2^k : k>=0}.                              (4)

If a nonconstant point lies in `Q_n`, then `n>=2` and its least period
has the form `3*2^k` with `0<=k<=floor((n-2)/2)`. Conversely every period in (4)
is attained by a point of `Q`.

For necessity, follow a nonzero point forward to its last nonzero row,
which must be `1^infinity`. Moving backward, the first nonconstant
predecessor has period three. Each further predecessor can only preserve
or double the period by the preceding theorem. The three period-three
phases contain cyclic `010`, so their next predecessor cannot double.
Every subsequent doubling likewise forces a nondoubling step immediately
after it. Among at most `n-2` further steps this permits at most
`floor((n-2)/2)` doublings.

For existence, `G` is surjective on the one-sided full shift. To see this
without an extra dynamical assumption, solve each finite output prefix
backward after choosing its two right boundary bits. The resulting
nonempty closed sets of infinite inputs are nested; compactness gives
an input for the whole output. Choose an infinite backward lineage
`y_0=1^infinity`, `G y_(j+1)=y_j`. Then `y_j` has exact zero-hitting
time `j+1`: `G^j y_j=1^infinity` and `G^(j+1)y_j=0^infinity`. These
points are therefore distinct. The periods from `y_1` onward start at
three and only stay fixed or double. If their exponents were bounded
by `K`, every point would belong to the finite set of words with period
dividing `3*2^K`, contradicting distinctness. The exponents are thus
unbounded and, since they increase by at most one at each step, every
nonnegative exponent is reached. The constants supply period one. QED.

This is a period-spectrum theorem, not a cylinder-coverage theorem. It
does not assert that every row of an allowed period becomes zero, or
that a prescribed word occurs at any particular annihilation depth.

**Full-line consequence.** Every full-line row that reaches zero under
ordinary Rule 30 is also purely spatially periodic, with the same exact
period spectrum (4). No initial periodicity hypothesis is needed.
Indeed `G=S composed with F`, and `S` commutes with `F`, so
`G^n z=S^n F^n z` on full-line rows. If `F^n x=0`, its restriction to
nonnegative coordinates belongs to `Q_n` and is purely periodic. Extend
that period to a full-line row `z`. Then `G^n z` is periodic and is zero
on the nonnegative half-line, hence is zero everywhere. If `x!=z`, their
disagreements are bounded above and have a rightmost position. Left
permutivity of `G^n` at that position forces different outputs there,
contradicting `G^n x=G^n z=0`. Thus `x=z`. Conversely the periodic
examples already constructed extend to full-line zero preimages.
This observation supplies no conclusion about the temporal center of
a finite singleton row, which itself never reaches the zero row.

## 4. Exact backward-basin correspondence

Let `tau` flip coordinate zero and leave every other coordinate unchanged,
and put `e=tau(0^infinity)=1000...`. Directly from the local rule,

    G tau = tau G,       Ge=e,       e_0 OR e_1=1.

Therefore, for every `n>=0`,

    G^(-n){e} = tau(Q_n).                                   (5)

Here `G^(-n)` denotes a preimage set, not a chosen inverse function.
Both inclusions in (5) follow by commuting `tau` with `G^n` and using
`tau^2=id`. In particular every member of the backward orbit has a
purely periodic strict right tail; only its first bit is changed from a
point in `Q_n`.

**Conditional density criterion.** The following two density statements
are equivalent:

    union_(n>=0) G^(-n){e} is dense in X;
    union_(n>=0) Q_n is dense in X.                          (6)

Either statement implies that every continuous `h` satisfying (1) is zero.
The equivalence follows because `tau` is a homeomorphism. At the fixed
point `e`, equation (1) gives `h(e)=-h(e)`, hence `h(e)=0`. Iterating (1)
propagates this zero to every point of `G^(-n){e}`, because every multiplier
is either `1` or `-1`. Density and continuity then give `h=0` everywhere.

The same proof is not a statement about an arbitrary inhomogeneous family
`h_i(Gz)=(-1)^(z_0 OR z_1)h_(i-1)(z)`: at `e` that equation merely relates
two different functions with opposite signs. The criterion here applies
to the stationary single-function setting of Section 3 of the entropy
report. Density in (6) has not been proved.

## 5. The three-cell construction fails on its first ring lift

Write a spatially periodic row on a ring of length `L` as the integer
`sum_(i=0)^(L-1) z_i 2^i`; index zero is the least significant bit.
Let `G_L` use the same local formula with indices read modulo `L`.

On the three-cell ring every row becomes zero within three updates.
Indeed `111` maps to `000`; each single-one row maps to `111`; and
each two-one row maps to a single-one row. These cases cover all eight
rows. A tempting induction would assert the same eventual nilpotence
for every row on every ring of length `3^k`. That assertion is false.

**Nine-cell countercontrol.** The following eight exact updates hold:

    385 -> 97 -> 473 -> 39 -> 444 -> 323 -> 178 -> 463 -> 56.

The last value is the cyclic left rotation of `385` by five bit positions.
The map commutes with cyclic rotation. Repeating the displayed segment
with the corresponding rotations therefore returns to `385` after
`8*9=72` steps. All displayed rows are nonzero, so every row in this
cycle is nonzero. The ring singleton also enters it immediately:
`G_9(1)=385`. This refutes nilpotence on the entire nine-cell ring and
thus refutes the proposed all-`3^k` construction. The spectrum theorem
explains the obstruction uniformly: on a ring of odd length `3^k`, a
zero-basin point can have least period only one or three, because its
least period must also divide the ring length. For `k>=2`, every row
with larger least period is excluded from that basin.

It does not exhibit an unreachable finite cylinder. A finite word from
this cycle might still extend to a different, longer-period row in some
`Q_n`. The open density problem allows both that larger period and that
larger annihilation time. The countercontrol rules out neither option.

The ring and zero-tail domains must also remain distinct: as an infinite
one-sided word, `1000...` is fixed by `G`; on the nine-cell ring the wrap
creates the two additional ones in `385`. No finite-ring nilpotence
statement can be silently substituted for a zero-tail statement.

**Two same-period predecessors occur inside the zero basin.** The
period-six output `w=49`, written spatially as `100011`, has the exact
zero-hitting path

    49 -> 13 -> 58 -> 5 -> 54 -> 9 -> 63 -> 0.

Its two predecessors are `1` (`100000`) and `30` (`011110`), each with
least spatial period six. Both consequently have exact zero-hitting
time eight. They are the complete full one-sided preimage fiber, not
only two ring solutions: both exist and Section 3 bounds the fiber
of this nonconstant output by two. They are also different cyclic
necklaces, since their populations differ. Thus membership in the zero
basin does not force unique inversion when the spatial period stays
fixed. The no-consecutive-doublings lemma leaves this branching possible;
a density construction cannot discard it as merely a choice of phase.

The converse period-membership shortcut also fails. On a twelve-cell
ring, the row `4032` has least spatial period twelve, an allowed period
in (4), but 34 exact updates take it to `63`, its cyclic rotation by
six positions. The checker and receipt retain the complete nonzero
34-arrow segment. A second rotated segment returns to `4032`, giving
a nonzero cycle of length dividing 68. Hence this allowed-period row
does not belong to the zero basin. The spectrum lists which least
periods are attained somewhere, not which rows of those periods vanish.

## 6. Verification and the exact remaining task

The focused checker
[`verify_backward_basin.py`](verify_backward_basin.py) compares the numbered
Rule 30 truth table with the Boolean formula, checks complete small
finite-block fibers and the coordinate-zero flip identity, and verifies
the inverse pair maps and their rank bound, the three-cell positive
control, and the nine-cell traveling cycle by two
independent update implementations. The latter includes every rotated
copy of the eight-arrow certificate. These controls calibrate the written
proof; they do not prove (6). The receipt is
[`backward-basin-verification.json`](backward-basin-verification.json).

```sh
uv run --no-project python experiments/rule30/conditional-entropy-rigidity/verify_backward_basin.py
```

The default command writes a temporary receipt. Updating the saved receipt
requires `--write-receipt --report-sha SHA256` with this report's current hash.

The outstanding constructive statement is exact: for every finite binary
word `w`, construct a purely periodic extension `z` of `w` and a finite
`n` such that `G^n z=0^infinity`. The spectrum theorem reduces the
nonconstant search to periods `3*2^k`; no bound on `k` or `n` is required.
Proving that statement would close the stationary continuous
signed-cocycle step, while leaving the actual singleton empirical-limit
hypotheses separately open. The present result does not establish it.

## 7. A single-one construction fails at an allowed period

**The single-one row need not lie in the zero basin on a ring of length
`3*2^k`.** On the three-cell ring, the row `1` first reaches zero
after two updates; on the six-cell ring, it first reaches zero after
eight updates, as certified in Section 5. On the twelve-cell ring,
however, 24 exact updates take `1` to `4032`. Section 5 certifies that
the latter row lies on a nonzero cycle. The checker retains the complete
24-arrow entrance path and verifies each arrow independently using both
the numbered Rule 30 gates and the packed Boolean formula.

This also refutes two stronger constructions for density. Both
`(100000)^infinity` and `(000000)^infinity` belong to the zero basin,
but periodically concatenating their six-bit blocks gives
`(100000000000)^infinity`, which does not. Likewise the letter substitution
`0 -> 00`, `1 -> 10` sends the first of these zero-basin rows to that
twelve-period counterexample. Thus neither this equal-length block
gluing nor this zero-insertion substitution preserves basin membership.

These are claims about the specified periodic rows. They do not show
that the cylinder beginning `100000000000` is inaccessible: another
extension with a larger allowed period and a larger zero-hitting time
could still belong to the basin. Arbitrary-prefix realization remains
the exact open step in Section 6.

## 8. Two supplementary controls for the signed-cocycle route

### 8.1. The zero configuration is also a forced zero of the cocycle

**Every continuous real solution of (1) vanishes at `0^infinity`, and
therefore on the entire backward-zero basin.** This supplies a direct
zero anchor without establishing density of that basin.

Let `z_n=0^n 10^infinity`, and let `P_n` be its least temporal period
under `G`. These periods exist by induction: `z_0` is fixed, and the
strict right tail of `z_(n+1)` is `z_n`. Over one period of that tail,
the new first bit either returns to its original value or flips.
Define the gate parity

    epsilon_n = sum_(t=0)^(P_n-1)
                  ((G^t z_n)_0 OR (G^t z_n)_1)  mod 2.

Consequently `P_(n+1)=P_n` when `epsilon_n=0`, and
`P_(n+1)=2P_n` when `epsilon_n=1`. If only finitely many of these
parities were odd, the periods would eventually have one constant
value `P`. Choose an index `n` in that eventual range with `n>=2P`.
The first arrival of the initial isolated one at site `n-2t` has value
one at time `t`: before that arrival the other two inputs at the
leftmost possible affected site are zero. Induction on `t` proves
this assertion. In particular `(G^P z_n)_(n-2P)=1`, whereas the
initial value there is zero. This contradicts period `P`.

Thus `epsilon_n=1` for arbitrarily large `n`. Iterating (1) around
the `P_n`-cycle gives `h(z_n)=-h(z_n)` at those indices, hence
`h(z_n)=0`. Since `z_n` converges to `0^infinity`, continuity gives
`h(0^infinity)=0`. For any `z` in `Q`, iteration of (1) up to its
zero-hitting time now yields `h(z)=0`. Extending this conclusion to
every configuration still requires density of `Q` or another argument.

### 8.2. Finite-prefix Fourier energy can move inward

Under fair product measure put `r_j(z)=(-1)^z_j`, and let `P_1` denote
conditional expectation given the first coordinate `z_0`. Take
`f=r_0 r_2`. Then `P_1 f=0`, but the exact identity

    P_1(f composed with G) = -r_0/4

holds. Indeed

    f(Gz) = r_0 (-1)^(z_1 OR z_2) r_2 (-1)^(z_3 OR z_4).

The expectations of the two independent right-hand factors are
`1/2` and `-1/2`, respectively. Therefore the squared norm of this
prefix projection increases from zero to `1/16`. A proposed universal
nonincrease of finite-prefix Fourier energy under composition with
`G` is false. This does not refute an estimate with other terms,
an averaged estimate, or ergodicity of `G`.

The checker verifies the conditional averages over all 32 five-bit
inputs using exact rational arithmetic and also checks three small
first-arrival cones. The all-index zero-anchor statement rests on the
written period recursion and first-arrival induction, not those finite
controls.
