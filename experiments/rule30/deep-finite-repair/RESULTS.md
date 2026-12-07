# Full finite-error cubes inside an exact finite-ancestry image

Date: 2026-09-27.

Every prescribed finite set of output cells can be varied independently
inside one common finite exterior, while every resulting Rule 30 row has
exactly the same prescribed finite-ancestry depth. The precursor rows and
output rows can all have common support endpoints and be irreducible under
the retained right-tail quotient. An explicit precursor-width bound is
linear in the output-window width and `O(h log(h+1))` in ancestry depth.

This excludes a proposed generic repair obstruction even after those
constraints are retained. It does not impose singleton ancestry, a fixed
original core width, or a same-forward-orbit relation. P1 remains open.

## 1. Mechanism comparison and claim card

| Mechanism | Retained scope | Consequence for the selected question |
|---|---|---|
| Actual singleton splice ranks | Both raw and age-corrected deficits increase at an accepted source event | Scalar descent is refuted; a history-dependent resource remains possible |
| Right-tail E/O collisions | Exact one- and two-bit gliders alternate under every iterate | Arbitrarily deep one-bit image pairs alone are already known |
| Finite-ancestry suffix fibers | An entire prescribed right suffix and endpoints leave an exactly counted free left prefix | This does not fix the output exterior on both sides of a freely varying finite window |
| Additive-summary history collisions | Every fixed observation memory and minimum ancestry admit collisions | This concerns specified additive observations, not arbitrary coordinate errors with a common exterior |
| Inverse-reset coupling | Exact four-state reset words merge inverse boundary states | It supplies the common-exterior cube proved below |

The closest sources are the
[singleton splice report](../singleton-splice-ancestry/RESULTS.md),
[tail-quotient report, Sections 2 and 7](../p1-period2-invariant/RESULTS-TRACE-LEFT-EDGE.md),
[finite-ancestry suffix theorem](../finite-ancestry-tail/RESULTS.md),
[additive-summary history theorem](../additive-summary-collisions/RESULTS.md),
and [inverse-reset argument](../conditional-entropy-rigidity/RESULTS.md#7-inverse-resets-and-a-binary-factor-criterion-without-spatial-stationarity).
The full catalog was checked for finite image codes, Hamming distance,
homoclinic or finite-perturbation stability, preimage resets, simultaneous
cubes, and normalized image pairs. No equivalent simultaneous-cube theorem
was located. The one-bit minimum-distance conclusion is explicitly not
claimed as new.

**Exact statement and quantifiers.** For every finite set `S` of spatial
coordinates and every integer `h>=0`, construct a whole coordinate cube
`{Y XOR 1_D : D subseteq S}` of finite rows with exact ancestry depth h.
All rows have common support endpoints and are irreducible; so are their
precursors. For nonempty S an explicit width bound is given below.

**Retained information.** The whole output exterior, support endpoints,
exact depth, common ancestral deficit, and literal right-tail normal-form
condition are kept. The actual singleton right half and the relation
`b=F^p(a)` are not imposed.

**Uncertainty and consequence.** A generic argument cannot reject a finite
repair merely because it must stay inside a deep finite image, preserve
edges, or survive tail normalization. A successful singleton splice budget
must additionally use the actual histories or a controlled original width.

**Smallest decisive controls.** Reuse the E/O one-bit identities as a
positive control; check the inverse reset table, finite common-exterior
cubes, exact precursor markers, and finite-cone truncation. Rule 90 is a
negative control: every finite image has even row parity, so its image
cannot contain such a cube on a single cell. Larger finite searches are
not needed for the all-size proof.

## 2. Quantitative simultaneous-cube theorem

Write `Fin` for the finite binary configurations on `Z`, and `1_D` for
ones precisely on a finite set D. Let F be Rule 30. For a nonzero finite
row z, `d_fin(z)` is its maximum finite predecessor depth. The unguarded
right-tail normalizer is the one in the tail-quotient source: a row is
irreducible exactly when its last three cells, including implicit zeros,
are `001` or `111`.

**Theorem.** Let `S` be nonempty and finite, set

    a=min S, b=max S, m=b-a+1,
    q=ceil(log_2(2h)), L=64q                 when h>=1,
    L=0                                   when h=0.

There are finite precursors `A_D`, indexed by every subset `D` of S, such
that, with `Y=F^h(A_empty)`:

    F^h(A_D) = Y XOR 1_D.                              (1)

All `A_D` have the same exact support endpoints

    P=a-hL-2h-2,       R=b+h+3,                        (2)

and hence the same actual width

    W=R-P+1 = m+hL+3h+5.                              (3)

Each precursor begins with `10`, ends with `001`, and has `d_fin=0`.
Each output has exactly `d_fin=h`, endpoints `[P-h,R+h]`, and is
irreducible. In particular all outputs have the same ancestral deficit

    J = (output width)-1-2*d_fin = W-1.                (4)

For nonempty D, the corresponding distinct outputs are not equivalent
under the unguarded tail quotient: both are already its normal forms.
They are also irreducible under the coordinate-guarded version.

If S is empty, take every precursor to be one singleton; the unique output
has exact depth h and is irreducible. No formula involving min S or max S
is needed in that case.

The simultaneous statement implies, in particular, that for every finite
error pattern D and every h there are finite A,B with
`F^h(A) XOR F^h(B)=1_D`. The rows and their width may depend on h and D.
The existence theorem makes no efficiency claim for constructing them.

## 3. Inverse reset and finite-disagreement pullback

Let lambda be fair product measure on the two-sided full shift. The
characteristic map

    (Gx)_i=x_i XOR(x_(i+1) OR x_(i+2))

satisfies `G=S F`, where `(Sx)_i=x_(i+1)`. An output block of length n
under G has exactly four preimage blocks of length n+2: choose the two
rightmost input bits and solve backward. Therefore G, and hence F,
preserves lambda. The same backward equations and compactness show
surjectivity on the full shift.

For ordinary F, an output bit y_i and an input pair `(x_i,x_(i+1))`
determine `x_(i-1)`. Encode the pair by `2b+c`. The two inverse updates are

    T_y(b,c)=(y XOR(b OR c),b),
    T_0=(0,2,3,3),       T_1=(2,0,1,1).

Reading spatial output words from right to left gives the exact resets

    0010 : every incoming pair -> 11,
    1010 : every incoming pair -> 01.                 (5)

Thus a reset beginning at output coordinate c determines the predecessor
pair at `(c-1,c)`, independently of the incoming state to its right.
These are the retained reset words; reversing their spatial orientation
without reversing composition is not allowed.

A lambda-typical output has these words arbitrarily far in both directions.
A reset to the right of any given site determines that predecessor site,
so a typical output has a unique full predecessor. Surjectivity supplies
existence. The inverse V of F on this full-measure set is measurable,
because each coordinate is determined by a finite search for a right-hand
reset. It preserves lambda: `F_*lambda=lambda`, uniqueness, and the fact
that F-inverse images of full-measure sets have full measure give
`V_*lambda=lambda`.

**Finite-disagreement pullback.** Suppose two such outputs agree outside
`[A,B]` and share a reset word beginning at `c<A`. Their predecessors
agree at every coordinate at least B, by reconstruction from arbitrarily
far common right resets. The reset at c forces equality at `(c-1,c)`;
continuing backward through their common left output tail forces equality
at every coordinate at most c. Their predecessor disagreement is therefore
contained in `[c+1,B-1]`.

For one finite perturbation this proves preservation of finite disagreement
under any fixed number of typical inverse steps. The next section keeps
one set of reset corridors for all perturbations simultaneously and bounds
the size of their union.

## 4. Fixed corridors, simultaneous typicality, and the width bound

Assume `h>=1`. Put `k=16q`, so `L=4k`. For every `D subseteq S`, the finite
coordinate flip `tau_D(y)=y XOR 1_D` preserves lambda. Since V also preserves
lambda, almost every y has all the following finitely many inverse histories
well defined and typical:

    y_D^(-j) = V^j(tau_D(y)),  D subseteq S, 0<=j<=h.   (6)

In particular each history row has resets arbitrarily far right and left.
No uniform count independent of S is needed: there are only finitely many
subsets of the given finite S.

For each `j=1,...,h`, require the baseline row `y_empty^(-j+1)` to contain
0010 in at least one of the k disjoint four-cell blocks partitioning

    C_j=[a-jL, a-(j-1)L-1].                            (7)

Each baseline row is marginally fair product. Hence the probability of
failure at that one level is `(15/16)^k`. Independence is used only among
the disjoint blocks within that row; no independence between inverse times
is assumed. Since `(15/16)^16<1/2` and `2^q>=2h`, the union bound gives

    P(some corridor fails) <= h*(15/16)^(16q) < 1/2.   (8)

The full-measure simultaneous-typicality set (6) therefore meets the
positive-measure set where all h corridors work. Fix y in that intersection.

Induction using the pullback lemma now gives, for every D simultaneously,

    supp(y_D^(-j) XOR y_empty^(-j))
                   subseteq J_j=[a-jL,b-j].            (9)

At step j, corridor C_j lies strictly left of the previous possible
agreement-failure interval J_(j-1); its baseline reset is consequently a
common reset for every D. If that reset starts at c, then `c>=a-jL`.
The pullback lemma gives a lower disagreement bound `c+1>=a-jL`
and upper bound `b-j`, establishing (9). This proves the all-h and all-D
induction without assuming independence after conditioning on earlier
corridor successes.

Let `u_D=y_D^(-h)` and retain these rows on

    I=[a-hL-2h, b+h] = J_h enlarged by 2h each way.     (10)

Outside I set all cells to zero, except for common ones at P and R from
(2). These define A_D. The left marker P is two cells before I, so the
first two cells are `10`. The right marker R is three cells after I,
so the final three are `001`. All A_D have exactly the stated endpoints.

The truncation preserves the output differences. An output site farther
than h from J_h has an input cone containing no difference between the
A_D, so their outputs agree there. At any site within distance h of J_h,
its full radius-h input cone lies inside I; both truncated inputs agree
there with their corresponding untruncated inputs u_D. Therefore their
output differences are exactly those in `F^h u_D=y XOR 1_D`. This proves
(1) and the width formula.

For `h=0`, take u_empty zero on `[a,b]`, set u_D to its D-perturbation,
and add the same markers P=a-2, R=b+3. This proves the zero-depth case
directly.

## 5. Exact depth, quotient scope, and what is still missing for P1

Every nonzero finite Rule 30 image begins with `11` at its left support
edge, by the two local output gates just outside and at the old left edge.
The precursor marker `10` therefore proves `d_fin(A_D)=0`.

Rule 30 is injective on finite rows: common zeros sufficiently far right
and the inverse local equation reconstruct the entire predecessor leftward.
Consequently, if `F^h(A_D)` had more than h finite predecessors, pulling
back its first h steps would give A_D a finite predecessor. Thus its depth
is exactly h. The outward expansion of both endpoints proves the endpoint
and deficit formulas.

For a right-edge triple `ab1`, one forward step gives `(1-a)(1-b)1`.
Thus `001` and `111` alternate and irreducibility is forward invariant,
as in the retained tail-quotient theorem. All precursor and output rows in
the cube are irreducible. This is not another E/O collision in disguise.

The exact selected obstruction is now closed: deep finite ancestry,
common edges, common ancestral deficit, and tail normalization do not
prevent arbitrary finite output corrections. This does not refute a budget
for a fixed original core width; here `W` grows with h. In fact the explicit
nonzero deficit is `W-1`, whereas an actual singleton row has deficit zero.
No pair here is asserted to have `B=F^p(A)` or matching infinite center
traces. An actual-singleton splice argument must retain that additional
origin or time-band information; its central upper-budget question remains
open. No prize problem is settled by this result.

## 6. Finite verification and negative controls

The standalone checker [`verify.py`](verify.py) derives the inverse gates
from the numbered Rule 30 truth table, checks both reset words on every
incoming pair, and rejects the wrong orientation. It verifies the
finite-block preimage counts used for fair-product preservation, small
complete coordinate cubes with independent scalar and packed evolution,
marker-based exact ancestry, common endpoints, irreducibility, and literal
output differences. It also checks the elementary probability and buffer
arithmetic. The receipt is [`verification.json`](verification.json).

The Rule 90 control is exact at every depth: for a finite row x,
`sum_i F90(x)_i=0 mod 2`, since each input bit is counted twice. Hence two
finite Rule 90 h-step images, h>=1, always have an even-parity difference.
A one-cell output cube is impossible. Its inverse pair updates are
permutations, so the resetting step (5) also fails. Left permutivity and
fair-product invariance alone do not prove the theorem.

Finite controls calibrate the implementation and the finite identities.
The simultaneous all-depth existence statement is supplied by the written
measure-preservation, reset, union-bound, and truncation proof, not by a
bounded image census.

```sh
uv run --no-project python experiments/rule30/deep-finite-repair/verify.py
```
