# Period-four general-predecessor bridge and independent audit

Scope: the singleton centre trace, arbitrary onset, and the rotations of
`0001`, `0011`, `0111`. Minimal period two and all-period P1 are outside
the claim. **The shared exclusion is OPEN.**

## 1. Audited interfaces and exact domains

Source HEAD initially inspected: `6a1230407434a899cc499c8609adadbc97fb013e`.
The following are SHA-256 content identifiers, not endorsements:

| Source in `../track-a/` | SHA-256 |
|---|---|
| `LEMMA_M_NOTES.md` | `ca72778cc186db1b838c6d137685a398d61f3425ccac636004b38e4fabcfe7cf` |
| `CLOSURE_MATRIX.md` | `6200d284f30e169efb0f2705b83ecdcc196666e37d4354dfe9d785effe50ba4c` |
| `two_scale_general.py` | `a575cd71349d6d6a6a8fe956d3b0ff4301364870d501430dd159ae9f6f0e402b` |
| `two_scale_minimal.py` | `1fe016b311779be49894246c75df87f50010205dd296d63a466c6120426b5518` |
| `position2_cases.py` | `2937e382bcc057986aa22c89279b77e43cff089503098884258d2680fdbe9522` |
| `position2_check.py` | `b67c1a0076d08ff9a5f8d7fe0b942bf8354650729644708b2d9ff3299577bf22` |

`PERIOD4_PROOF.md` did not exist at this audit. There was no existing
`PERIOD4_BRIDGE_AND_AUDIT.md` to overwrite.

Supporting response definitions were retrieved only for the section-6
entry correction: `experiments/rule30/walls-period-3-4/RESULTS.md`,
SHA-256 `812d5a6e1b1a4f53f6b10835cfff5fe252f1d51060b499c08ca946d4fe42f928`,
and `reduced.py`, SHA-256
`86a8e5c5e39e3a223c7d41f3502b26ce528d23e016b31a03832004556cecbaaa`.

All sums below are in GF(2); OR and multiplication are Boolean OR and AND.
Write `Delta u(t)=u(t+1)+u(t)`, using the indicated full cyclic clock.
An actual finite prefix has

    d_(-1)=0, d_0=1,
    Delta d_i=d_(i-1) OR d_(i-2), i>=1,
    d_i(0) arbitrary.

These are the right-edge diagonals of a finite seed, with arbitrary seed
bits behind its rightmost one. The triangular recurrence gives period
dividing `2^i` from time zero, without M. It does not itself prove that
successive minimal periods are nondecreasing.

At a run start `j`, put `P=2h>=4`, assume `d_j(t+h)=1+d_j(t)`, and assume
`d_(j-1),d_(j-2)` are h-periodic. Through the chosen run position `R`,
assume the actual diagonals `d_(j+1),...,d_(j+R)` are P-periodic. This
assumption describes the prefix being checked; it makes no assumption
about the next diagonal. Set `y=d_(j-1)`, `z=d_(j-2)`, `S=y OR z` on
`Z/h`. The upper letters are `T1` if `y=1`, `T0` if `y=0,z=1`, and `.`
otherwise. In particular `S=1_T`.

For all relevant levels define

    e_i(t)=d_i(t)+d_i(t+h),
    mu_i(t)=d_i(t+d_j(t)h), nu_i(t)=mu_i(t)+e_i(t).

These are h-periodic track histories; `mu_j=0,nu_j=1` and
`e_(j-1)=0,e_j=1`. Their advance is the ordinary diagonal update on each
track, followed by exchanging the tracks exactly when `S(t)=1`.
C' at level `j+R` asserts that the two tracks' freeze indicators for
`(j+R-1,j+R)` differ somewhere. Equivalently,

    Phi_(j+R)=Delta e_(j+R+1) != 0.

The next diagonal need not already be P-periodic to define this difference:
its increment is P-periodic, so the increment of its h-shift difference
is h-periodic. The h-shift difference itself can have complementary
h-halves if the next diagonal doubles to period 2P.

For a general predecessor let its run start be `j'`, with period `h=2q`,
and its terminal level be `j-1=j'+R'`. This describes a contiguous lower
run; it is legitimate inside a first-failure argument, where monotonicity
of earlier levels has already been established. Define lower tracks
`a'_i,b'_i` relative to `d_(j')`, exactly as above with q in place of h.
Then, identically,

    y+tau' y=e'_(j-1), z+tau' z=e'_(j-2),
    e'_i=a'_i+b'_i, tau' u(t)=u(t+q).

For `R'=0` the two right sides are respectively 1 and 0. For `R'>0`
neither substitution is licensed.

## 2. A missing R0 hypothesis and an exact counterexample

**COUNTEREXAMPLE TO:** section 9's literal assertion that conditions
(1)--(3), namely complementary halves of y, q-periodicity of z, and

    Delta y(t)=1, z(t)=0 => z(t+1)=1,

together with the stated twisted closure suffice for parity-free R0.

Take `q=4,h=8,P=16`, with time increasing left to right:

    y = 00001111
    z = 10001000
    d_j     = 0111101010000101
    d_(j+1) = 1101010101111010.

Repeat y,z to period 16 in the two displayed recurrences. Direct
substitution, including every cyclic seam, gives

    Delta d_j = y OR z,
    Delta d_(j+1) = d_j OR y,
    d_j(t+8)=1+d_j(t).

Both upper diagonals have minimal period 16. Moreover
`d_j OR d_(j+1)=1` everywhere, so both tracks have empty freeze sets:
C' fails at run position one. The next diagonal can be the alternating
word and therefore have minimal period two.

The listed three lower conditions hold. The two toggles of y are at
3 and 7, both with z=0 and z=1 immediately afterward. The number of raw
toggles on `[0,q)` is odd; the raw y endpoint is its complement, as the
twisted closure requires. Also `|supp(y OR z)|=5`, so even imposing the
actual upper complementary-half clock does not remove this witness.

The missing necessary condition is

    z <= Delta y.                                      (L1)

The witness violates it at 0 and 4. Actual histories supply (L1), since
`Delta y=z OR d_(j-3)`. They also supply the listed toggle implication,
since `d_(j-3)<=Delta z`. Together these two conditions are equivalent
to existence of a Boolean w with

    Delta y=z OR w, w<=Delta z:

necessity is immediate; for sufficiency take `w=(Delta y)(1+z)`.

The audited automaton already enforces (L1): for `R'=0`, z is the
`T'1` indicator and y flips at every `T'1`. Thus its reported successes
are results for a smaller domain than the literal three-condition R0
statement. This counterexample does **not** refute R0 with (L1), or C'
for actual finite-seed cascades.

The repaired R0 input must include (L1) explicitly, or explicitly assume
the exact lower recurrence producing it. No conditional argument below
accepts the refuted literal R0 statement.

## 3. Independent repair of the position-two proof

**PROVED:** C' at run positions zero, one and two for every actual run
with the hypotheses in section 1, independently of R0 and independently
of the length of the preceding run.

Let `m=mu_(j+1), e=e_(j+1), C=e_(j+2), A=mu_(j+2)`.
Reconstructing both track updates from Rule 30 gives

    Delta e = 1+y,
    m(t+1) = m(t)+S(t)(1+e(t)),
    Delta C = 1+m,
    A(t+1) = A(t)+m(t)+S(t)C(t+1).

At position two, freeze equality is exactly

| `(m,e)` | Required pin |
|---|---|
| `(0,0)` | `C=0` |
| `(0,1)` | `A=1` |
| `(1,1)` | `A+C=1` |
| `(1,0)` | none |

**Local pin lemma.** If freeze equality holds at both t and t+1 and
`m(t)=0`, then `C(t)=e(t)`.

For e=0 this is the first pin. Suppose e=1,C=0. Then A=1,
`m(t+1)=0,C(t+1)=1`. At a `T1` step, `e(t+1)=1` and `A(t+1)=0`,
violating its required A=1. At either a `T0` or `.` step,
`e(t+1)=0,C(t+1)=1`, violating its required C=0. These exhaust the
three letters. Consequently e=1 implies C=1 on every zero of m.

Now assume m is nonconstant and freeze equality holds throughout the
circle. Enter a maximal zero segment `[a,b]` of m from `t=a-1`.
The toggle of m requires `S(t)=1,e(t)=0`. If the entry letter is `T0`,
then `a` is `T1` by the actual relation `z<=Delta y`, and e(a)=1.
The local pin lemma gives C(a)=1. But this `T1` step keeps e=1 while
Delta C=1 on the zero segment, so C(a+1)=0,e(a+1)=1,m(a+1)=0,
contradicting the same lemma. Hence the entry letter is `T1`.

Thus e(a)=0 and C(a)=0. The exit point b has e(b)=0, because it is a
toggle of m, and hence C(b)=0. As Delta C=1 throughout `[a,b]`, the
segment has **odd length**, and C changes from 0 before entry to 1
after exit. On the following m=1 segment Delta C=0. It therefore
enters the next zero segment with C=1, whereas every zero segment
requires C=0 at entry. This also handles a single zero segment after
one full lap. Contradiction. No parity or power-of-two length was used.

For m identically zero, the local pin lemma gives C=e everywhere.
Then `Delta C=1` and `Delta e=1+y` imply y=0. The actual implication
`T0 -> T1` eliminates all `T0`, so S=0. This contradicts the odd
number of swaps inherited from `d_j(t+h)=1+d_j(t)`. This case does
not need `|T1|` even once position-two freeze equality is used.

For m identically one, the m equation requires e=1 at every swap.
A `T0` would force e(t+1)=0 at the following `T1`, impossible.
Thus S=y. Summing `Delta d_j=S` over a half period gives odd |S|;
summing `Delta e=1+y` over its h-period gives even |y|, since h is
even. Contradiction. This same argument proves C' at position one,
whose failure is precisely m identically one.

At position zero, `Delta e_(j+1)=1+y` is nonzero: if y were identically
one, then S=1 and its even h-length could not produce complementary
halves of d_j. This proves all three positions.

**COUNTEREXAMPLE TO:** section 8(iv)'s local inference that the recurrences
and failure pins on a T1-entered maximal zero segment force it to be a
singleton. The following finite segment satisfies all the local recurrences and all
freeze-equality pins, including both endpoints:

| t | letter | m | e | C | A |
|---|---|---|---|---|---|
| 0 | `T1` | 1 | 0 | 0 | 0 |
| 1 | `.` | 0 | 0 | 0 | 1 |
| 2 | `.` | 0 | 1 | 1 | 1 |
| 3 | `T1` | 0 | 0 | 0 | 1 |
| 4 | unspecified | 1 | 0 | 1 | 0 |

Its zero segment has length three. The pins at zero e force C=0 at
both ends of the gap, which allows an **even** gap length before the
exit, contrary to the parity asserted in (iv). This is a counterexample
to that local inference, not a closed failing actual history. The odd
zero-segment argument above supplies the required cyclic contradiction.

For constant m=0 without the position-two failure pins, parity cannot
simply be discarded: an all-gap even circle with e alternating is a
valid relaxed first-level history. This distinguishes the stronger
local pin lemma's hypotheses from the constant-mu argument alone.

## 4. Corrected R0 bridge: what is proved and what is not

Define **R0-L** as the uniform R0 assertion on h-periodic upper tracks,
with `h=2q` and q a positive power of two, y complementary under q-shift,
z q-periodic, (L1), the
toggle implication, and exact two-lap closure. It prohibits pointwise
freeze equality at every run position R>=1, for every initial upper
column whose track history closes. This is a temporary named assumption,
not a proved theorem for arbitrary R.

**PROVED:** R0-L at positions one and two without any parity assumptions.
The position-one failure implies m=1, and the preceding argument
eliminates `T0`, so z<=y. By complementary y and q-periodic z this
forces z=0. The toggle implication then forces Delta y=0, contradicting
complementary halves. At position two, nonconstant m is excluded by
section 3; constant m=1 is excluded by position one; constant m=0
with the failure pins forces y=0, again a contradiction. This works
for every positive q, including q=1 when a closed upper history may
not exist. Period zero is not an admissible clock.

**PROVED CONDITIONAL ON R0-L:** C' at every run position after an actual
length-zero predecessor, and consequently M at those positions.
For `j-1=j'`, actual lower histories give y complementary under q,
z q-periodic, (L1) and the toggle implication. Section 5 verifies the
clock and closure, so the actual upper tracks are in R0-L's domain.
R0-L excludes freeze equality. The next increment has minimal period P,
so its primitive integral has period P or 2P, rather than a drop.

**OPEN:** the extension of this implication to R'>0 and arbitrary R.
The following is an exact actual counterexample to the premise
substitution needed by the direct R0 reduction. Start with the finite
physical row delta_10, so `d_0(0)=1,d_1(0)=...=d_10(0)=0`.
Its diagonal minimal periods are

    d_0,...,d_10: 1,2,2,4,8,8,16,32,32,64,64.

For upper j=9, the lower run starts at j'=7 and has R'=1. With h=32,
q=16 the actual backgrounds and their differences are

    y=d_8 = 00001011101001101010110101010101
    z=d_7 = 00001100101010101111001101010101
    e'_8  = 1010011011110011
    e'_7  = 1111111111111111.

Thus y is not complementary under q, and z is not q-periodic. The
actual recurrence does not supply the R0-L input hypotheses in general.
This example is initialized and reachable and has an upper equal-period
successor, so it cannot be dismissed as an unreachable relaxed history.

Moreover, when h>=4, the lower C' induction hypothesis makes terminal
`e'_(j-1)` **nonconstant** for R'>0, by C' at level j-2. It does not turn it into the
constant 1 required by R0-L. Retaining parity or anchoring cannot fix
this literal substitution; the actual anchored example already fails it.

The exact attempted half-shift projection obeys

    Delta e'_(i+1) = (e'_i OR e'_(i-1)) + kappa_i,
    kappa_i = e'_i a'_(i-1) + e'_(i-1) a'_i,
    (e'_(j'-1),e'_(j'))=(0,1).

To derive this, use the Boolean identity

    (A OR B)+((A+E) OR (B+D)) = (E OR D)+EB+DA.

The XOR of the two lower track advances is unchanged by exchanging
their names at a swap. Substitute `A=a'_i,B=a'_(i-1),E=e'_i,D=e'_(i-1)`
in the identity. This proves the displayed recurrence on the exact
q-clock, including its cyclic seam, rather than postulating a new
independent cascade.

At its first level, `kappa_(j')=d_(j'-1)` and
`Delta e'_(j'+1)=1+d_(j'-1)`. A genuine cascade from (0,1) would have
constant increment 1 there. In the displayed actual example
`d_6=0001010011101011` on the q-clock is nonzero, so this source term
cannot be erased. A q-periodic projection retaining its initialization
and the same observable e' cannot also be a genuine cascade: their
first increments already disagree. The source terms belong to the
actual lower tracks, not freely selectable independent disturbances.

**PROVED:** this first source term is nonzero for every actual lower
run start j'>=1, not merely for the displayed example. The first
diagonal d_1 alternates. If d_i is nonconstant, the driver
`d_i OR d_(i-1)` is not identically zero, so d_(i+1) is nonconstant.
Induction makes every d_i, i>=1, nonconstant. Thus d_(j'-1) is
nonconstant when j'>=2, and is identically one when j'=1. In every
case the first source term is nonzero. Hence the literal e'-projection
of an actual lower run never is a genuine cascade from (0,1) with its
same initialization and clock. This does not rule out an encoding
that retains the source or an as-yet-unproved alternate construction.
An even total source parity does not remove this pointwise obstruction.

The first unresolved mathematical step is therefore a proof for the
source-bearing, reachable lower recurrence when R'>0 and R>=3, or an
observation-preserving alternate construction. No shorter genuine
predecessor and no induction-preserving map has been proved here.
The exact embedding in section 5 is proved, but is not renamed general
C' or M.

## 5. Exact general-predecessor embedding and corrected wrap

**PROVED:** every actual run with the section-1 hypotheses embeds in the
two-lap system, preserving initialization, all clocks, and the C'
observable.

Put `rho'(t)=d_(j')(t)` for `0<=t<q`. For `i=j'+1,...,j-1`, take
the lower columns `a'_i(t)=d_i(t+rho'(t)q)` and the other track b'.
The initial columns are these actual samples of the same initialized
finite prefix; they are not independent reinitialized projections.
The lower letters are those of `(d_(j'-2),d_(j'-1))`.

At a lower letter `.`, advance a',b' separately with bases 0,1 and
background 0. At `T'beta`, advance with background beta and then
exchange a',b'. These are precisely the three-cell Rule-30 equations
at the two physical sample times. For R'=0 the upper backgrounds on
the lower zero and one tracks are `(z,y)=(beta,0)` and `(beta,1)`.
For R'>0 they are the top two actual lower levels on each track.
Consequently lap epsilon reads the lower zero track iff
`epsilon=rho'(t)`; this recovers y,z at both t and t+q.

Let `U_1(t)` and `U_2(t)` be the actual upper track columns at t and
t+q. Each advances under the letter just recovered. This preserves
the two freeze indicators separately, so their equality at all positions
is exactly upper C' failure, with no change of observation phase.

At the last lower step use the raw value

    rho'(q)=rho'(0)+1,
    rho'(q)=rho'(q-1)+1_T'(q-1).

Thus on the restricted q-clock

    rho'((t+1) mod q)
      = rho'(t)+1_T'(t)+[t=q-1].

The lower track columns are q-periodic, but rho' is a raw representative
of a complementary-half physical diagonal. Their endpoints therefore
are `(a',b',rho'+1)`, not `(a',b',rho')`, before the representative
is reset. Simultaneously `U_1(q)=U_2(0),U_2(q)=U_1(0)`.
The exact endpoint involution is

    J(U1,U2,a',b',rho',flag)
       =(U2,U1,a',b',rho'+1,flag).

The flag records whether the preceding lower letter was `T'0` and
must return to its same value. It may be set initially to zero only
after a valid rotation to a point whose predecessor is not `T'0`.
Actual `T'0 -> T'1` guarantees that such a point exists in a nonempty
toggle word; an arbitrary phase retains its actual flag.

Freeze parities are sums over the two actual laps. They are even at
levels followed by a same-period diagonal, and odd at a doubling; the
lower toggle parity is odd. These follow by summing the actual scalar
recurrences. No assumption of M is needed to establish them for a
specified prefix. In the lifted graph J also translates the parity
register by the required target. Its equivariance under the same lower
letters justifies the SCC criterion: a path to J(start) supplies a
return path by applying J, and sharing an SCC supplies such a path.
It does not impose power-of-two path length, so a negative result is
stronger than exclusion at the actual q-clock; a positive result still
requires length and reachability checks.

Deleting the rho' endpoint flip changes this embedding and destroys
the actual closure. It is not an innocuous gauge choice.

The upper first difference's quarter correlation has the exact equation

    b=e_(j+1)+tau' e_(j+1), Delta b=e'_(j-1).

Both its integration constant and all lower source terms are inherited
from the same initialized history. For R'=0 the right side is 1 and b
alternates. For R'>0 the displayed actual example has a nonconstant
right side. The alternating-word argument cannot be transferred by
discarding that source or by silently changing its integration constant.

## 6. The actual exclusion bridge and remaining response theorems

**PROVED:** for a primitive period-four word w, the following response
theorem suffices for every rotation and every onset:

    Aux_w: every finite right seed, driven by w from time zero,
           has eventually periodic h(t)=(1+w(t))x_1(t).

Suppose the singleton centre trace has such a tail. Advance the onset
by at most three steps to phase-align it with w. The full actual row at
that onset is finite and nonempty, and its right restriction is a finite
seed. The driven right evolution is its actual evolution by radius-one
determinism. Under Aux_w, choose Q a common multiple of 4 and an eventual
period of h, and a starting clock t0 beyond the transient. Then

    x_(-1)(t)=c(t+1)+c(t)+h(t)

is Q-periodic for t>=t0. The actual column c also is Q-periodic.
Left permutivity inductively gives the same Q and same onset for every
column to the left:

    x_(i-1)(t)=x_i(t+1)+(x_i(t) OR x_(i+1)(t)).

If ell is the leftmost one at the chosen onset, the actual leftmost one
at clock s is ell-s, since Rule 30 sends `(0,0,1)` to 1 and sends
`(0,0,0)` to 0. Fix m with m-Q>=t0. At column ell-m, the value is 0
at clock m-Q and 1 at clock m. This contradicts Q-periodicity. This
uses the full actual finite-origin history, not a periodic abstract
boundary whose left side has been independently guessed.

The primitive binary words of length four consist exactly of the four
rotations of each of `0001`, `0011`, `0111`: weights one and three give
the first and third necklaces; weight two gives `0011` and the two
period-two words `0101,1010`. The latter are outside this exclusion.
Thus Aux for these three representatives suffices, with arbitrary
seed-dependent period and transient. Neither a uniform lag nor erasure
of the seed is required.

**PROVED:** Aux_0011 is equivalent to eventual periodicity of `x_1(4k)`
for every finite phase-zero seed in `A={x_1 OR x_2=1}`. Universal entry
into A is not an additional necessary hypothesis.
The proved assertion is the equivalence. Eventual periodicity itself,
on either side, is still OPEN in the all-finite-seed scope.

The phase-one sample is `x_1(4k) OR x_2(4k)`. If a row never enters A,
both masked zero-phase samples are zero forever. If it enters A, it
does so at a finite block clock, when the physical right row is still
finite, and the drive restarts in the same phase. The statement for
finite seeds in A therefore applies from that entry onward. Conversely
Aux_0011 applied to seeds in A gives their phase-zero subsequence's
eventual periodicity.

For an independent proof that A is closed, start a block in A. After
the first zero-drive update the first cell is 1; after the second it
is 1; after the first one-drive update it is 0. Write b for the second
cell at this last clock. At the final update the first cell becomes
`1+b` and the second becomes `b OR x_3`. Their OR is 1 regardless of
the exterior. This also fixes the post-entry masked samples as
`(x_1(4k),1)`. The targeted supporting source
`../../walls-period-3-4/RESULTS.md`, section 2.2, already explicitly
states that the 0011 reduction needs no entry. The closure matrix's
extra entry obligation should be removed from the sufficient dependency
chain; the free-bit theorem remains open.

**PROVED:** at a 0011 block in A with `x_1=0`,

    x_1(4k+4)=x_3(4k)(x_4(4k) OR x_5(4k)).

Whenever it is 1, the next block begins with `111`. Indeed x_2=1 in
the source block. At its first update write
`u_2=1,u_3=1+(x_3 OR x_4),u_4=x_3+(x_4 OR x_5)`.
At the second update, the first cell is 1, the second is 0 and
the third is `1+(u_3 OR u_4)`. At the third update the first cell
is 0; if that previous third cell was 1, the second is 0 and the
third is 1. The final update then gives the prefix 111. Expanding
`1+(u_3 OR u_4)` gives the displayed formula.

**COUNTEREXAMPLE TO:** completing this reduction by asserting that a
0-to-1 free-bit change permanently sets the free bit to one. The actual
finite right seed 94, `0111101` on cells 1 through 7 and zero outside,
is already in A and has the following exact block prefixes:

| k | cells 1 through 9 | `x_1(4k)` |
|---|---|---|
| 0 | `011110100` | 0 |
| 1 | `111000111` | 1 |
| 2 | `100011010` | 1 |
| 3 | `010001101` | 0 |

No independent exterior was used: these rows are successive driven
Rule-30 evolutions of that one finite seed. The proposed prefix repair
`B={x_1=1,x_2 OR x_3=1}` is not closed: `1101000` maps to `100` on
the first three cells. Retaining the extra pattern after the trigger
also fails: seed 94 produces the prefix `11100`. Thus the local
trigger calculation supplies no invariant making the free bit permanent.
This witness refutes that proposed transient lemma, not Aux_0011;
no claim about its infinite tail follows from the four displayed blocks.

For `0001`, the source's `D={0001}` also has masked samples `(0,0,0)`.
Its four-step image is D or `0011` in K, for every exterior. A history
that enters `K union D` but never enters K consequently has a periodic
zero masked response. Thus universal entry into K can at least be
relaxed to entry into `K union D`, together with periodicity of the
free bit for finite seeds in K. This does not prove either obligation.

**OPEN:** Aux_0001, Aux_0011 and Aux_0111 in their all-finite-seed scope.
The audited matrix's entry obligations are sufficient targets, subject
to the preceding 0011 correction, rather than necessary conditions for
the desired response theorem. No manuscript giving a
replacement actual-singleton argument was available. M alone supplies
none of these: strip periodicity already follows from the triangular
finite-prefix recurrence, and an individual finite-exponent certificate
does not prove the all-exponent response theorem.

For `0001`, phase-zero safety `x_1(4k)=0` does not control the remaining
masked sample at phase one. After the stated K-entry reduction, that
sample is `e_k=x_2(4k)`, so its eventual periodicity is an additional
obligation. Safety cannot be substituted for it. Likewise, unproved
universal entry into a capture family cannot be used to assert Aux.

To deduce M from C' without circularity, take a first C' failure in an
actual prefix. At earlier periods >=4, C' makes the next OR increment
have full current period and therefore prevents a period drop. A
period-two diagonal cannot be followed by a constant diagonal, because
the latter would have zero increment while its OR driver contains a
nonconstant diagonal. Thus the earlier prefix is monotone, allowing
the run and predecessor interfaces above. A universal contradiction
at that first failing prefix would prove C' and then M. That universal
contradiction remains unproved when R'>0 and R>=3. Using M to first
erase or reinitialize the lower source terms would reverse the dependency.

## 7. Focused original-rule verification

The proof is the algebra above. The following bounded checks reconstruct
the critical interfaces using the original rule's eight-entry table,
without importing the constructor's advance, failure or XOR/OR code:

1. All 48 combinations of a four-bit two-level track state and a gap
   letter reproduce the four position-two equations. Among transitions
   satisfying freeze equality at both endpoints, every m=0 source state
   has C=e. This is an exhaustive local lemma, not a census of histories.
2. All cyclic equations and minimal periods of the section-2 R0 witness
   hold. It violates only the omitted necessary lower constraint, and
   its two upper freeze sets are empty.
3. All four updates and all five endpoint pins of the length-three
   zero-segment witness hold.
4. Direct physical-row evolution of delta_10 through clock 128 matches
   every diagonal equation through depth ten, the displayed periods and
   backgrounds, and all 16 lower-track steps including the wrap flip.
   Repetition of the entire depth-ten diagonal state at clock 64 makes
   the period certificate perpetual by determinism; primitive periods
   are obtained by testing all dyadic divisors of 64.
5. All 64 six-cell cones under 0011 verify closure of A and both masked
   samples; radius-one dependence makes these cones complete for the two
   outputs after four steps. The analytic proof in section 6 handles
   every exterior as well. All 16 four-bit exteriors of the 0001 D-prefix
   give D (10 exteriors) or the K-prefix `0011` (6 exteriors), with the
   three zero-phase samples all zero.

## 8. Source-preserving composition attempt (current constructor audit)

This section uses the source definitions and constructor statement at
HEAD `6004d97b37875e2fedb44b0bec5cee3c65fcd744`, with Claude's
`PERIOD4_PROOF.md` sections 2-4 and `LEMMA_M_NOTES.md` sections 7-8 as
the current descent interface. The manuscript has no explicit R-to-R-1
map: its section 4 says the brief has no candidate map, and its exact
two-scale embedding is section 5. Accordingly, the constructor audited
here is the exact two-lap embedding of section 5, not a presumed descent.

Fix the lower run start `j'`, `q`-clock and actual track convention of
section 5. For every lower level `i`, retain both actual track words
`a_i(t)=d_i(t+rho'(t)q)` and `b_i(t)=d_i(t+(1-rho'(t))q)`, and retain
`rho'`, the lower letter/swap flag, and the boundary involution `J`.
Put `E_i=a_i+b_i`; thus `b_i` is the other physical half sample, not a
new freely chosen word. In particular `a_i+E_i=b_i` is valid by
definition, but it is not an identification with a lower *level*
predecessor. At each nonterminal step the exact pair update is

    A_i = a_(i-1) OR a_(i-2),   B_i = b_(i-1) OR b_(i-2),
    a_i(t+1) = a_i(t) + A_i(t) + 1_T'(t) E_i(t+1),
    b_i(t+1) = b_i(t) + B_i(t) + 1_T'(t) E_i(t+1),
    E_i=a_i+b_i.

Here the common impulse is the swap of the two sampled tracks; at the
terminal clock use the raw `rho'(q)=rho'(0)+1` and the `J` endpoint in
section 5. It follows, with no independent source bits, that

    Delta E_i = (a_(i-1) OR a_(i-2))
                + (b_(i-1) OR b_(i-2))
              = E_(i-1) OR E_(i-2) + K_i,
    K_i = E_(i-1) a_(i-2) + E_(i-2) a_(i-1).

The exact coupled upper lift is equally trackwise. If `u_r,v_r` are
the two actual upper samples at levels `r`, and `p_r=u_r+v_r`, their
Rule-30 OR drivers are `U_r=u_(r-1) OR u_(r-2)` and
`V_r=v_(r-1) OR v_(r-2)`. On the same q-clock each track advances by
its own driver; when the physical upper phase changes, exchange the
sample labels according to the lower `rho'` transition. Equivalently,
in the section-2 coordinates (where the swap set is the upper `T`),

    Delta p_(r+1) = U_r + V_r,
    Delta mu_(r+1) = 1 + [mu_r=mu_(r-1)=0]
                       + 1_T sigma p_(r+1),
    nu_(r+1)=mu_(r+1)+p_(r+1).

These equations retain the upper initial sample bits and its twisted
terminal exchange. `U_r,V_r` are formed from the *actual paired lower
tracks* at the base, then from actual upper tracks thereafter; replacing
them by a projection would lose the correlation being tested.

Now apply the requested identity to each lower source. Since
`a_i+E_i=b_i`,

    K_i = a_(i-1)a_(i-2)
          + b_(i-1)b_(i-2)
          + E_(i-1)E_(i-2).

This is precisely the two product terms plus residual in the prompt;
the residual is not identically zero or licensed to vanish. If one tries
the natural level-difference correction
`H_i=a_(i-1)a_(i-2)+b_(i-1)b_(i-2)`, the projected equation is

    Delta E_i = E_(i-1) OR E_(i-2) + H_i
                + E_(i-1)E_(i-2).

The initialization is not optional: for every `t` on the chosen lap,

    E_i(t) = E_i(0) + sum_(s=0)^(t-1)
             (E_(i-1)(s) OR E_(i-2)(s) + H_i(s)
              + E_(i-1)(s)E_(i-2)(s)).

The base is `E_(j'-1)=0, E_(j')=1`; the values `a_i(0),b_i(0)` are
the two physical samples inherited from the initialized finite prefix.
At `t=q` the lower paired columns close, while the representative `rho'`
has changed by one and the upper endpoints are exchanged by `J`. Thus
the displayed integral uses the actual lap-zero initialization and its
lap-one counterpart; it cannot reset `E_i(0)` or infer a free initial
constant from cyclicity.

Summing over a complete q-lap cancels `Delta E_i` because `E_i` is
q-periodic, but leaves the exact necessary parity

    0 = |E_(i-1) OR E_(i-2)| + |H_i|
        + |E_(i-1)E_(i-2)|  (mod 2).

It does not give the ordinary-cascade parity unless a further identity
for the actual paired products is proved. Summing over two laps does not
help: the paired histories repeat, while the rho representative flips
at the seam and the terminal `J` exchanges upper tracks. Those boundary
operations preserve the pair products but do not cancel their residual.
At the first level `i=j'+1`, `E_(j')=1` and `E_(j'-1)=0`, so
`K_(j'+1)=d_(j'-1)` (the first source already recorded in section 4).
Thus the proposed correction has no base cancellation either.

For completeness, the candidate R-to-R-1 projection would need to
replace an actual paired column `(a_i,b_i)` at q by a valid paired
column at a smaller exponent, while intertwining (i) both OR drivers,
(ii) the common swap impulse, (iii) all initial samples, and (iv) the
twisted `J` endpoint. The product correction only supplies a scalar
identity for the *sum* `E_i`; it supplies no map on `(a_i,b_i)` and
does not transport the endpoint. The uncancelled term is explicitly
`E_(i-1)E_(i-2)` in the corrected projection, with its accumulated
q-parity above; the lap boundary contributes the retained `J` exchange.
No cancellation law for these terms follows from lower C' alone or from
the stated upper failure pins. This is the precise point at which this
composition attempt fails, rather than a counterexample to cancellation
in some different, fully constructed descent.

**Source-class status.** Zero source is handled by the ordinary
initialized cascade only when `K_i=0` at every level and the initial
pair is `(0,1)`; that proves the zero-source projection statement, not
general C'. No nonzero structured source class has been shown to have
preserved upper C'. Every actual predecessor has a paired-track
realization by section 5, but that realization alone does not prove it
belongs to a source class with the needed exclusion theorem. The one
proved universal source fact is the nonzero first source in section 4;
it is not a sufficient admissibility criterion. Therefore this work
discharges no missing response implication for `0001`, `0011`, or
`0111`: in particular Aux_0011 remains equivalent to eventual
periodicity of `x_1(4k)`, not a proof of that periodicity. R-to-R-1
descent, preservation of any stronger admissibility condition, and the
all-representative/onset finite-origin connection remain open.

Reproduction of the critical counterexample and local lemma:

```sh
uv run --no-project python - <<'PY'
from itertools import product

def rule(l, c, r):
    return (30 >> (4*l + 2*c + r)) & 1

def step(s, letter):
    m, n, a, b = s
    beta = int(letter == 'T1')
    M, N = rule(m, 0, beta), rule(n, 1, beta)
    A, B = rule(a, m, 0), rule(b, n, 1)
    return (N, M, B, A) if letter != '.' else (M, N, A, B)

def failure(s):
    m, n, a, b = s
    return (m == a == 0) == (n == b == 0)

for s, letter in product(product((0, 1), repeat=4), ('.', 'T0', 'T1')):
    M, N, A, B = step(s, letter)
    m, n, a, b = s
    S = int(letter != '.')
    assert M ^ N == (m ^ n) ^ int(letter != 'T1')
    assert M == m ^ (S * int((m ^ n) == 0))
    assert A ^ B == (a ^ b) ^ (1 ^ m)
    assert A == a ^ m ^ (S * (A ^ B))
    if failure(s) and failure((M, N, A, B)) and m == 0:
        assert a ^ b == m ^ n
for A, B, E, D in product((0,1), repeat=4):
    assert rule(0,A,B) ^ rule(0,A^E,B^D) == rule(0,E,D) ^ (E*B) ^ (D*A)

y = [int(v) for v in '00001111']
z = [int(v) for v in '10001000']
base = [int(v) for v in '0111101010000101']
top = [int(v) for v in '1101010101111010']
assert all(y[t+4] == 1-y[t] and z[t+4] == z[t] for t in range(4))
assert all(not (y[(t+1) % 8] ^ y[t]) or z[t] or z[(t+1) % 8]
           for t in range(8))
assert all(base[t+8] == 1-base[t] for t in range(8))
assert all(base[(t+1) % 16] == rule(base[t], y[t % 8], z[t % 8])
           and top[(t+1) % 16] == rule(top[t], base[t], y[t % 8])
           and (base[t] | top[t]) == 1 for t in range(16))
assert any(z[t] and not (y[(t+1) % 8] ^ y[t]) for t in range(8))
assert all(top[:p] * (16 // p) != top for p in (1, 2, 4, 8))

segment = [(1,1,0,0), (0,0,1,1), (0,1,1,0),
           (0,0,1,1), (1,1,0,1)]
for s, child, letter in zip(segment, segment[1:], ('T1', '.', '.', 'T1')):
    assert step(s, letter) == child
assert all(failure(s) for s in segment)

row = {10}
d = [[] for _ in range(11)]
for t in range(129):
    for k in range(11):
        d[k].append(int(10+t-k in row))
    if t < 128:
        row = {i for i in range(min(row)-1, max(row)+2)
               if rule(int(i-1 in row), int(i in row), int(i+1 in row))}
def period(w):
    return next(p for p in (1,2,4,8,16,32,64) if w == w[:p]*(64//p))
assert [period(w[:64]) for w in d] == [1,2,2,4,8,8,16,32,32,64,64]
for k in range(11):
    assert d[k][:64] == d[k][64:128]
    for t in range(128):
        assert d[k][t+1] == rule(d[k][t], d[k-1][t] if k else 0,
                                d[k-2][t] if k > 1 else 0)
assert ''.join(map(str, d[6][:16])) == '0001010011101011'
assert ''.join(map(str, d[8][:32])) == '00001011101001101010110101010101'
assert ''.join(map(str, d[7][:32])) == '00001100101010101111001101010101'
rho = d[7][:16]
a = [d[8][t+rho[t]*16] for t in range(16)]
b = [d[8][t+(1-rho[t])*16] for t in range(16)]
ey = [a[t]^b[t] for t in range(16)]
assert ''.join(map(str, ey)) == '1010011011110011'
for t in range(16):
    beta, S = d[6][t], d[6][t] | d[5][t]
    A, B = rule(a[t], 0, beta), rule(b[t], 1, beta)
    if S:
        A, B = B, A
    assert (A, B) == (a[(t+1)%16], b[(t+1)%16])
    assert rho[(t+1)%16] == rho[t] ^ S ^ int(t == 15)
    assert ey[(t+1)%16] ^ ey[t] == 1 ^ d[6][t]
e10 = [d[10][t]^d[10][t+32] for t in range(32)]
quarter = [e10[t]^e10[t+16] for t in range(16)]
assert all(quarter[(t+1)%16]^quarter[t] == ey[t] for t in range(16))

def cone(bits, drive):
    cur, samples = list(bits), []
    for boundary in drive:
        samples.append(cur[0])
        cur = [rule(boundary if i == 0 else cur[i-1], cur[i], cur[i+1])
               for i in range(len(cur)-1)]
    return cur, samples
for bits in product((0,1), repeat=6):
    out, samples = cone(bits, (0,0,1,1))
    in_A = bool(bits[0] or bits[1])
    assert samples[:2] == [bits[0], int(in_A)]
    if in_A:
        assert out[0] or out[1]
    else:
        assert samples[:2] == [0,0]
D = (0,0,0,1)
images = {}
for suffix in product((0,1), repeat=4):
    out, samples = cone(D+suffix, (0,0,0,1))
    assert samples[:3] == [0,0,0]
    images[tuple(out)] = images.get(tuple(out),0)+1
assert images == {D:10, (0,0,1,1):6}
row = {i+1 for i,b in enumerate('0111101') if b == '1'}
prefixes = []
for t in range(13):
    if t % 4 == 0:
        prefixes.append(''.join(str(int(i in row)) for i in range(1,10)))
    if t < 12:
        boundary = (0,0,1,1)[t%4]
        row = {i for i in range(1, max(row, default=0)+2)
               if rule(boundary if i == 1 else int(i-1 in row),
                       int(i in row), int(i+1 in row))}
assert prefixes == ['011110100','111000111','100011010','010001101']
print('Local pins, counterexamples, actual predecessor, wrap, sources and response reductions verified')
PY
```

The stale docstring of `position2_check.py` still claims that seeing
any m=0 is impossible after dropping all parities. Its search returns
a constant-m=0 all-gap walk, which is consistent with the corrected
separation above. Treat that docstring as a false scope statement, not
as a proof of the parity-free constant-zero case without failure pins
or an odd-swap hypothesis.

Publication housekeeping: commit `52cbe2e5` preserves the previously
owned chronological/transfer edits and their six necessary queue/reset
artifacts, explicitly retaining their open scope. The saved receipts'
source hashes matched every source they cover; no old defect program
was resumed. No Claude file or foreign change was staged.
