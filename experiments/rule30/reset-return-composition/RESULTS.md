# Reset-return composition excludes an unbounded language of periodic words

**Status: complete written proof with a retained all-tail return certificate
and independent finite controller checks.** A long constant-one capture can
be followed by a programmed boundary block that places every right row in
any specified prefix cylinder. Composing this reset with certified cylinder
returns yields new eventual-period exclusions, with no bound on the number
of intervening returns. All initial right rows and all period onsets are
covered. The resulting language does not cover arbitrary periodic words;
P1 remains open.

## 1. Claim card, comparison, and conventions

Write `G_b` for a right-half-line Rule 30 update with prescribed site-zero
boundary b. For a finite wall word w, `G_w` applies its letters in their
printed chronological order. Right prefixes are printed site one first.
Let `X={0,1}^{N>=1}` and let `[u]` denote the cylinder with prefix u.
There is no Rule 30 equation imposed at the boundary in the driven lemmas.

**Exact target.** Given any N-bit u, construct an N-bit b_u such that
`Q_u=1^(9N)b_u` sends all of X into [u]. If v is a nonempty word of length
at most N with `G_v([u]) subseteq [u]`, every repeated cyclic concatenation
of Q_u and v containing Q_u has a periodic gated neighbor mask. Such words
are excluded as eventual traces of nonzero left-finite full Rule 30 rows.

**Closest results.** The
[constant-one capture theorem](../one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md)
fixes the first 2N cells as `(01)^N` after 9N one updates, for all right
tails. The [zero-origin boundary-control theorem](../boundary-prefix-control/RESULTS.md)
proves a triangular bijection between an N-bit boundary word and the
N-bit final row. The
[periodic-cylinder theorem](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-cylinders.md)
supplies two returning cylinders, but not general entry into them.
The [long-zero theorem](../long-zero-basin-entry/RESULTS.md) and prior
long-one/dominant-run/mixed-run theorems exclude four word families.

A catalog-wide search included capture, periodic drive, periodic cylinders,
reset-return, synchronizing sandwich, programming, monoid, capture plus
return, and control plus cylinder. No matching all-tail programming and
reset-return word theorem was located. No literature-priority claim is
made for triangular boundary control.

**New interface.** A fixed known nonzero input cone also admits triangular
boundary control. This joins universal capture to a cylinder return,
removing the entry requirement for the newly constructed wall words. A
return block consumes no further reset depth, so its multiplicity is
unbounded. Inserting the programming word changes the prescribed wall;
this does not prove entry under an arbitrary pre-existing periodic drive.

**Decisive checks.** Exhaust small fixed-input controller bijections;
construct one exact controller for the retained 104-cell shield; replay its
entry and phase by both a shrinking numbered-rule cone and an independent
integer evolution. Reuse the existing all-tail shield certificate. Reject
reuse of a zero-input controller on the checkerboard and reject a full
neighbor-trace claim during the initial all-one reset.

**Scaling gate.** The all-length proof, not a larger period or prefix census,
must justify arbitrary controller width and arbitrary return multiplicity.

## 2. Programming a prefix from a fixed input cone

**Fixed-input controllability.** For every N>=1 and every fixed initial
right row x, the map from boundary words b of length N to the first N cells
of `G_b(x)` is bijective. It depends only on the initial first 2N cells.

To prove injectivity, take two boundary words first differing at time j,
where `0<=j<N`. The rows agree through time j. After the next update they
first differ at site one. If the rightmost difference is at d, the next
update differs at d+1: the left inputs there differ and the other two
inputs agree. No site farther right can differ. Later boundary differences
enter only at site one and cannot cancel that rightmost difference.
Thus the final rightmost difference is exactly N-j, within the observed
N cells. Injectivity between two sets of size 2^N gives bijectivity.

Radius-one causality gives the initial 2N bound. More explicitly, the
final cell at site N-j has the form

    x_(N-j)(N)=b_j XOR H_j(b_0,...,b_(j-1); x_1(0),...,x_(2N)(0)).  (1)

Hence b_0,...,b_(N-1) can be chosen successively to set the final cells
from right to left. This is an exact controller construction, not a claim
of a new sublinear algorithm.

**Universal programmed reset.** Given an N-bit target u, choose b_u by
this bijection from the initial cone `(01)^N` of width 2N. Then

                   G_(1^ell b_u)(X) subseteq [u]
                         for every ell>=9N.                       (2)

Indeed the retained constant-one capture fixes those first 2N cells by
time 9N and preserves them through any extra one updates. The controller
then fixes the requested output prefix independently of the actual tail.
The tail is neither truncated nor refreshed in this argument: the supplied
cone contains every initial site influencing the claimed output.

During the ell one phases the gated mask `Z=(1-c)x_1` is zero. During the
following N controller phases, each x_1 sample is determined by the reset
cone and the fixed boundary prefix, since its offset is at most N-1.
Thus the entire mask block of `1^ell b_u` is independent of the initial
right row. The unmasked neighbor trace during the first one phases need
not be independent of that row.

## 3. Composing resets and returns

Fix an N-bit u and a nonempty return word v with `p=|v|<=N` and

                         G_v([u]) subseteq [u].                    (3)

At offsets `0,...,p-1` of that block, the first-neighbor samples depend
only on the initial first p cells and the already applied boundary
letters. They are therefore determined by u. The endpoint again lies in
[u], so the same samples and endpoint statement hold for every successive
return, with the actual tail retained.

Let `Q=1^ell b_u` for any fixed `ell>=9N`.

**Reset-return word theorem.** Every periodic wall whose cyclic word has
a decomposition into blocks Q and v, with at least one Q, forces an
eventually periodic gated mask for every initial infinite right row. The
mask has the wall period, possibly nonminimal, and is independent of the
initial row after aligning at a Q start. Arbitrary finite wall prehistory
is allowed.

Choose a Q start after the wall's periodic onset. Section 2 gives a fixed
mask during that Q and places its endpoint in [u]. Each v block then has
its fixed mask and returns to [u]. Each further Q has its fixed mask from
any input and also ends in [u]. Consequently the entire cyclic sequence
of mask blocks repeats from the first chosen Q start. This is a finite
composition of proved implications on actual right-half trajectories,
not an independence assumption about tails between blocks. Different
reset lengths ell>=9N may also be used when they are specified as part
of the repeated finite wall word.

**All-onset P1 consequence.** No nonzero left-finite full Rule 30 orbit
has an eventual center word of the preceding form. If it did, the actual
right half at an aligned Q start would be among the rows just covered.
Its mask Z would be periodic. Full Rule 30 reconstruction gives

                    x_(-1)(t)=c_(t+1) XOR c_t XOR Z_t.             (4)

Thus the center and its left neighbor would both be eventually periodic,
contrary to the retained
[adjacent-column theorem](../one-way-rise-wave/RESULTS-MOVING-OBSERVERS.md).
This applies to every period length and onset in the stated language.
It needs no finite right-support assumption, so includes every finite
right row and every finite boundary prehistory.

## 4. An explicit unbounded family beyond the previous run bounds

Take the retained 104-cell cylinder

    u=10001100101111001011000111001001000111010100100100111110000100100001111011110000011111011000001010101100

and its return word `v=(01)^7`. The published repository certificate proves
`G_v([u]) subseteq [u]` for every right tail, with first-neighbor trace
`11001101000100` over the fourteen phases. Its complete 2^14-tail proof
and independent verification are in the cited periodic-cylinder sources;
this report does not rerun or extrapolate that census.

The fixed-input construction gives the controller

    b=00001100010101110110100001111100011010110110000111101011000100111101000100010011001000011101010101010101.

It has length 104. Put `Q=1^936 b`. For every integer k>=0, the repeated
wall word

                              W_k=Q v^k                            (5)

is excluded as an eventual center word of a nonzero left-finite orbit.
This uses one fixed reset and controller, with arbitrarily many returns.

For k>=1, W_k has length `1040+14k` and exactly one cyclic one-run of
length 937: b begins with zero and the final v bit is one. Every other
one-run has length at most five. Thus W_k is primitive, since a proper
power would repeat its unique longest run.

For k>=8, this family is outside all four previously proved sufficient
classes. The alternating block supplies one-runs and zero-runs of length
one, excluding the all-one-runs-at-least-nine, all-zero-runs-at-least-22,
and mixed ones-at-least-five/zeros-at-least-19 conditions. The longest
one-run has complementary length `103+14k>208`, whereas
`2 floor(937/9)=208`; every shorter run also fails the dominant-run
condition. These are exact word comparisons, not observations about a
sampled orbit. The new exclusion concerns an unbounded set of distinct
primitive periods.

The saved [controller data](controller.json) includes its determined
neighbor trace and mask during programming. The checker independently
verifies the literal word lengths and run comparisons.

## 5. Coverage and nonextensions

The composition defines a regular language of certified wall blocks. It
does not cover every repeated binary word. In particular a short-run word
may contain none of the programming resets. A return certificate assumes
entry into [u]; it does not supply such entry under the same wall word
from an arbitrary finite row. For the explicit u above, even one v block
started from the zero row cannot enter [u]: its support is confined to
sites at most fourteen, while u has occupied sites farther right.
Nothing here asserts that later entry is impossible.

There is also an all-horizon obstruction to extending the universal-reset
premise to every periodic word. Put `B=G_1 o G_0` and start from the finite
row `y=u0^infinity`. The retained certificate gives the nonconstant sampled
neighbor sequence `(1010000)^infinity` under B. The seven finite rows
`y_j=B^j(y)`, `0<=j<7`, start at the same wall phase. For any `k>=0`, their
first bits after B^k are the seven cyclic shifts of the sampled sequence
at index k, so include both zero and one. Therefore no power `(01)^k`
maps all finite initial right rows into any one fixed nonempty prefix
cylinder. At this wall phase the gated mask equals the neighbor, so it
also has no universal fixed first sample. This refutes universal reset
coverage for a given wall, not eventual periodic response or entry into
one of several phase-dependent returning cylinders.

The known short-period return cylinders do not yield a word-induction
step for arbitrary walls merely by concatenating their labels. The
successful composition retains the input-prefix hypothesis on every
return and discharges it with a preceding universal programmed reset.
Finite initial support does not authorize dropping that hypothesis.
To reach all-period P1 by this mechanism, a covering entry/return language
for the remaining periodic words, or an additional actual-orbit argument,
is still required.

## 6. Verification and reproducibility

```sh
uv run --no-project python experiments/rule30/reset-return-composition/verify.py
```

The checker reads the retained shield data, checks all 120 declared small
fixed-input controller cases, reconstructs the exact 104-bit controller,
and verifies its entry and fourteen-step return phase with four distinct
finite tails by an independent integer Rule 30 update. These tail controls
are an implementation audit, not a replacement for the existing all-tail
return certificate or the written arbitrary-input cone proof. The receipt
fingerprints both the controller and the retained proof dependencies.
No new period search, basin census, or unproved attraction premise is used.
