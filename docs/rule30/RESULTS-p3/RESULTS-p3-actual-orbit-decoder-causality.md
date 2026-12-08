# Actual-orbit decoder causality: an exact return-period criterion

Date: 2026-09-13. **There is an exact all-length criterion for whether a
two-input-digits-to-one-output-digit decoder is even well-defined on the
actual even-time seed orbit.** The criterion is not proved to hold at
every depth. The initial bounded test covered six output digits; section
8.4's exact return tests establish the gate through sixteen. No finite-state
decoder or P3 speedup is established.

A continuous decoder with unrestricted input delay does exist by the
nested orbit periods. The open point here is the specified rate of one
output digit per two input digits, followed by the separate algorithmic
and reconstruction requirements.

The [verifier](../../../experiments/rule30/p3_actual_orbit_decoder_causality.py)
and [artifact](../../../experiments/rule30/p3-actual-orbit-decoder-causality.json)
use one12-digit residue orbit for256 steps, charging3072 local digit
transitions. These are exact finite-prefix return computations, not a
regenerated center prefix or a fitted transducer.

## 1. The restricted question

Let K be the [itinerary automaton](RESULTS-p3-itinerary-conjugacy.md),
with fixed initial state C, and let0 denote its infinite zero input.
Seek a causal decoder D satisfying only

```
D(K^(2L)(0)) = K^L(0)  for every L>=0.             (1)
```

After2k input digits, the decoder must have determined its first k
output digits. Internal memory may be unbounded. This restriction to
actual seed points is essential: the
[all-input two-to-one intertwiner](RESULTS-p3-digit-pair-renormalization.md#4-no-total-intertwining-decoder-with-or-without-causality)
is already refuted by fixed points of the first-pair permutation.

Let P_m be the primitive period of0 under K modulo4^m. K is a prefix
permutation, so the finite orbit is a cycle from its first point. Thus

```
K^a(0) = K^b(0) mod4^m  iff  a=b mod P_m.         (2)
```

Moreover P_m divides P_(m+1). Each P_m is a power of two. To see the
latter without a group-theory assumption, use compatibility with binary
prefixes, inherited from the isometric ABC conjugacy. Once a binary
prefix returns, its next bit is either fixed by that return or toggled;
the lifted orbit period is therefore the same or twice as large.
Starting at the empty prefix gives a power of two at every precision.
In particular P_1=2 and all P_m are even.

## 2. Necessary and sufficient prefix consistency

Fix k. Two even-time input points have equal2k-digit prefixes exactly
when their indices L differ by a multiple of

```
S_k = P_(2k)/gcd(P_(2k),2) = P_(2k)/2.           (3)
```

Their prescribed k-digit outputs agree exactly when their indices
differ by a multiple of P_k. Therefore the prescribed prefix function
is well-defined if and only if

```
P_k divides S_k.                                  (4)
```

Since these are powers of two and P_k divides P_(2k), (4) is equivalent
to the particularly simple strict inequality

```
P_(2k) > P_k.                                    (5)
```

If (5) fails, use the two actual indices L=0 and L=P_(2k)/2. The fine
input prefixes both equal zero modulo4^(2k), but the target prefix at
the latter index is nonzero modulo4^k. This is a concrete collision of
actual inputs and excludes every decoder with the stated timing,
regardless of the number of its internal states.

There is an unconditional qualitative conclusion. The periods P_m are
unbounded: if all divided some fixed power P, the congruences
K^P(0)=0 modulo every4^m would imply K^P(0)=0 in Z_2. Conjugacy would
then give C^P(0)=0, contrary to its positive width. Therefore, for each k,
the finite precision

```
M(k) = min {m: P_m >= 2*P_k}                      (4a)
```

exists. An actual input prefix of length M(k) uniquely determines its
prescribed k-digit output by the same divisibility argument. Compatible
extension defines a continuous decoder on the actual even-orbit closure
with this possibly large delay. Thus generic continuity is already
available; the specific quantitative question in (5) is M(k)<=2k.

If (5) holds for every k, the resulting finite-prefix functions are
compatible: whenever a longer input prefix is realized by a seed point,
its prescribed output reduces to the already determined shorter output.
They therefore define a continuous causal map with the specified
two-input-digits/one-output-digit timing on the closure of the actual
even-time orbit. They can also be extended to a total
causal map by assigning arbitrary consistent outputs on input prefixes
outside that closure. This extension need not satisfy an all-input
intertwining identity.

Thus (5) at all depths is both necessary and sufficient for existence
of a causal map with possibly unbounded memory satisfying (1). It says
nothing about a finite-state realization or efficient construction of
the prefix functions. Looking up an input's index in a whole period is
not a free operation.

There is also an essential direction issue. D maps already available
doubled-time fine data to half-time coarse data. That operation alone
does not reconstruct an arbitrary requested fine digit from a shorter
coarse computation. Even an efficiently realized D would need an exact
inverse or suitable query reconstruction rule, with its additional
information and cost charged, before yielding an index-halving algorithm.

## 3. An equivalent inequality for power-of-two returns

Define

```
alpha_s = v_4(K^(2^s)(0)),  s>=0,                 (6)
```

where v_4 counts the number of leading zero base-four digits. These
valuations are finite: Phi is injective and C^L(0) has positive width
for every L>0. In particular alpha_0=0. Equation (2) gives

```
alpha_s = max {m>=0: P_m divides2^s},             (7)
```

with P_0=1. Consequently, (5) for all k is equivalent to

```
alpha_s <= 2*alpha_(s-1)+1  for every s>=1.        (8)
```

Indeed a plateau P_k=P_(2k)=2^s is precisely the existence of an integer
k with alpha_(s-1)<k and2k<=alpha_s. Such a k exists if and only if
alpha_s>=2*alpha_(s-1)+2. If this inequality occurs, k=alpha_(s-1)+1
and L=0,2^(s-1) supply the collision just described.

Equation (8) is an exact new formulation of the causal-decoder question;
it is not established here as a universal inequality. Even a proof of
it would establish only the existence of the causal map described above,
leaving its state complexity, evaluation cost, and useful query readout
to be proved separately.

## 4. Bounded exact observation

The saved residue orbit gives these complete first-return periods:

| m | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P_m | 2 | 8 | 16 | 32 | 64 | 64 | 64 | 256 | 256 | 256 | 256 |

At depth12 no return occurs by256, so the power-of-two property gives
P_12>=512. Thus (5) holds for k=1,...,6, including k=6 where only this
lower bound is needed. The same bounded orbit gives

```
s       = 0,1,2,3,4,5,6,7,8,
alpha_s = 0,1,1,2,3,4,7,7,11.
```

These observations satisfy (8) at the checked exponents. Neither the
next valuation nor the all-length inequality is inferred from them.

## 5. Regeneration checkpoint, 2026-10-07: a uniform paid prefix decoder

A suggested transfer from a storage-regeneration scheme is tested here as regeneration of
required orbit values instead of storage of the whole period. This yields
an executable conditional prefix decoder with linear storage in its
explicit input length, but work linear in the fine orbit period. The
global condition (5) remains unproved.

The [official P3](https://www.rule30prize.org/) uses the phrase “at least
O(n) computational effort”; its [background formulation](https://writings.stephenwolfram.com/2019/10/announcing-the-rule-30-prizes/)
asks for a shortcut using less than O(n) effort. We retain that wording
and use the concrete disproof route of a uniform exact algorithm on binary
n with total o(n) work on a deterministic multitape Turing machine.
Preprocessing, data construction, bit arithmetic, storage operations,
access and reconstruction are charged. No unrestricted lower bound is
asserted. The prefix algorithm below is a different, explicit-input
subproblem, whose costs do not settle this original target.

**Algorithm.** Given k>=1 and a 2k-digit input prefix z, initialize a fine
2k-digit row f=0 and a coarse k-digit row g=0. At fine time j retain

    f=K^j(0) mod 4^(2k), g=K^floor(j/2)(0) mod 4^k.

At each even j compare f with z. If they match, save g and j/2. Advance
f once using the three-state K table. Every second fine advance also
advances g once. Stop at the first positive fine return f=0, thereby
discovering P=P_(2k), without a supplied period table. The current g is
then K^(P/2)(0) mod 4^k.

If this final coarse prefix is nonzero, report a rate failure: indices
L=0 and L=P/2 have identical fine inputs K^(2L)(0)=0 mod 4^(2k) and
distinct coarse targets. Otherwise return the saved g for an even-orbit
input z, or report that z is outside that finite even orbit.

Proof: prefix compatibility makes both evolving rows exact; induction
gives the displayed invariant. K is a finite-prefix permutation, so its
seed orbit is a cycle and the fine first return is its primitive period.
Every even-orbit residue appears once before that return. The last coarse
row is zero exactly when P_k divides P/2, precisely (4). When that holds,
the saved g is independent of which actual L realizes z. There is no
unproved test for when a finite-looking orbit should be accepted as
periodic. The routine actually reaches its first return.

**Total cost.** There are exactly 2kP fine digit transitions and kP/2
coarse digit transitions, altogether 5kP/2. Comparisons, initialization,
copying the k-digit result, and the binary time counter take O(kP) more
bit work: P<=4^(2k), so the counter has O(k) bits. On a multitape machine
the digit arrays are sequentially scanned and rewound in O(k) work per
advance; no constant-cost access to a wide integer is assumed. The same
bound therefore covers all head movement and bit arithmetic. A fixed
three-state table is part of the uniform program; there is no input-sized
advice. Work is O(kP_(2k)) and total retained storage is O(k) bits,
including input, current/staged rows, saved output and counter. No period
table is retained. The executable Python checker counts the exact local
transitions; the bit-cost bound is established by the stated array-machine
implementation, not by counting Python wide-integer opcodes.

This supplies a charged effective decoder at each depth satisfying the
criterion, without needing the criterion or its period as free advice.
It does not establish efficient evaluation relative to k, much less a
sublinear center query. Merely writing its explicit k-digit output takes
Omega(k) work. This restriction concerns this full-prefix routine, not
every possible compressed representation or selected-bit algorithm. The
decoder also still maps fine doubled-time input to coarse half-time
output; an exact inverse or selected-query reconstruction remains needed
for an index-halving center algorithm.

### 5.1 A charged selected-digit lift, with the exact missing clock information

Suppose (4) holds at the chosen k. Write P=P_(2k), p=P_k and
Q=P/(2p). Each coarse actual prefix y has a unique phase ell in [0,p).
Its fine even-time preimages are exactly

    K^(2*(ell+r*p))(0) mod 4^(2k), 0<=r<Q.             (5a)

Proof: the fine even orbit has P/2 distinct points, indexed by
L mod P/2. Its prescribed coarse value is indexed by L mod p. The
divisibility p | P/2 makes every fiber have Q distinct fine prefixes.
Consequently an inverse from the coarse prefix alone exists exactly when
Q=1. Identifying a full fine prefix otherwise requires log_2(Q) additional
bits, and the branch r in (5a) supplies exactly that many. This count is
for the full prefix; a particular selected digit can require fewer bits.

There is already selected-digit ambiguity at k=1. The same coarse digit
0 occurs at L=0 and L=2, while the fine prefixes are respectively [0,0]
and [0,2]. Their selected digit at position 1 differs. Thus even on the
actual zero orbit the coarse digit does not determine every fine digit.

**Uniform lift.** Given y, k, r and a selected fine digit position q<2k,
regenerate the same fine/coarse rows as in section 5. At even j count
the occurrences of g=y; save only digit q of f on occurrence r, numbering
from zero. Discover the fine first return P and the coarse first return p
during this same pass. Before emitting anything, test the rate condition,
membership of y and r<Q. The occurrence selected is exactly
j/2=ell+r*p, proving the selected output in (5a). The routine stores no
orbit table and counts the same 5kP/2 digit transitions. Comparisons,
counters and membership/range checks give total O(kP) bit work and O(k)
retained bits on the same sequential array-machine implementation.
Saving one digit does not eliminate the source rows or their construction.

If the requested clock L is supplied, r=floor(L/p) mod Q; because p and
Q are powers of two, this is bit extraction after the periods have been
discovered. Reading a binary clock of length b adds O(b) work. There is
no independent branch ambiguity for a query whose clock is known, but
the generated periods and O(kP_(2k)) reconstruction work are still charged.
This gives an exact reverse selected-digit operation with explicit
information and cost, not an efficient center algorithm. A sublinear
recursion still needs a useful bound for construction at growing depth
and the center readout, including odd-time steps and any other required
digits. Fine-to-coarse decoding alone supplies neither.

## 6. The exact physical source and the failed universal-seed repair

Here is a direct finite-origin connection for the original C map, useful
for keeping its zero orbit distinct from arbitrary inputs. For any finite
physical row with rightmost one at position t, define y_j=x(t-1-j), j>=0,
and retain the time t. Reconstruct x(t)=1 and x(t-1-j)=y_j; all other cells
are zero. The Rule 30 update gives

    y_0'=y_0+1, y_1'=y_1+1,
    y_j'=y_j+(y_(j-1) OR y_(j-2)), j>=2,

because the exterior edge values are y_(-1)=1,y_(-2)=0. These are exactly
the bits of C(y). The map into (t,y) is bijective on the time-indexed
finite-row domain with rightmost one at t, its inverse is the displayed
reconstruction, and it intertwines F with (t,y)->(t+1,C(y)). The full row
is retained. At t=0 the singleton maps to y=0; at t>=1 its center is
bit_(t-1)(C^t(0)). In particular the observer is moving, and fixed-prefix
periods alone supply no center shortcut or P1 conclusion.

To try to remove source dependence, strengthen the valuation bound to
every finite initial C row. This stronger lemma is false at the smallest
positive power doubling:

    C(2)=13, C^2(2)=50,
    v_4(C(2) XOR 2)=0, v_4(C^2(2) XOR 2)=2.

Thus the proposed bound alpha_1<=2alpha_0+1 fails. Its itinerary is
Phi(2)=-2: H(2)=3 and H(3)=3, so the low two base-four digits are 2,3.
Under K these actual fine prefixes have period two already at both
one and two digits. The two prescribed coarse outputs at L=0,1 are
2 and 1. This is an exact rate obstruction for that changed seed,
not for the singleton itinerary seed zero.

**Targeted repair.** The offending first digit 2 lies outside the zero
orbit's root cycle {0,3}. For every physical row with low two bits 00 or
11, C^2 flips bit 2: its two lower drivers are initially equal to a and
then both equal to 1-a, so their two OR increments sum to one. Hence
v_2(C^2(x) XOR x)=2 for this restricted class, proving alpha_1=1.
This repairs the first doubling for the actual seed. It does not propagate
to all powers: later return maps depend on the higher source data and
nonlinear OR cancellations. No universal-seed theorem is reused after
its counterexample, and no substitute initial row is inserted into the
actual zero orbit.

**The root restriction itself also fails later.** The finite physical
C seed x=372 has low two bits 00, but the exact rows are

    C^16(372)=1725718343220,
    C^32(372)=7412068978200590352756.

Their XOR differences from 372 have binary valuations 6 and 16, hence
base-four valuations 3 and 8. Thus the analogous doubling bound fails:
8>2*3+1. Its physical prefix periods at four and eight base-four digits
are both exactly 32. Its eight-digit itinerary is 3964, and L=0,16
gives identical fine inputs but distinct four-digit coarse outputs.
The checker verifies both complete rows against original Rule 30 on the
finite physical seed with rightmost cell 0 and C bits 372 to its left;
scalar physical prefixes and Phi independently verify both primitive
periods and the decoder collision. This excludes extending the first
root-class repair to all powers using only low bits 00/11. It is a
changed-seed counterexample and leaves the singleton-zero criterion open.

## 7. Newton support exposes the closing coefficient, and a summary collision

Reuse the exact binomial/OR support algebra from the
[Fibonacci interpolation audit](RESULTS-p3-fibonacci-interpolation-audit.md#3-exact-support-cutoff-and-its-paid-algorithm),
without claiming the recoding itself as a new mechanism. Set
e_m(t)=binom(t,m) mod 2. Expanding (1+z)^t over F_2 gives
e_a e_b=e_(a OR b), and Pascal summation gives
sum_(r<t)e_m(r)=e_(m+1)(t). The actual C zero orbit therefore has finite
Newton supports S_j with

    S_0=S_1={1},
    S_j={m+1: m in S_(j-1) XOR S_(j-2)
                         XOR (S_(j-1) *_OR S_(j-2))}, j>=2,
    bit_j(C^t(0))=sum_(m in S_j) e_m(t).

Here the OR product counts pairs modulo two; it is not a union of masks.
The proof follows by integrating the physical bit recurrence from its
actual zero initial value. All coefficients are actual physical Newton
coefficients, not generic marker variables.

Let a_s=v_2(C^(2^s)(0)). Then

    a_s=min {j: max(S_j)>=2^s}.                            (9)

Proof: use degree -infinity for an empty support. Before a first threshold
crossing, OR of two indices below 2^s stays
below 2^s, and increment can create only the new index 2^s. Thus the
first crossing has coefficient one at 2^s and none above it. At physical
time 2^s, the only possible nonzero e_m are m=0 and m=2^s; no S_j has
constant term. The first crossing is exactly the first nonzero physical
bit. Existence follows from C^(2^s)(0) having width 2^(s+1).

Equation (8) is consequently the exact coefficient-growth obligation

    a_s <= 4 floor(a_(s-1)/2)+3, s>=1.                    (10)

It is not proved by the support recurrence alone. One must force a
nonzero coefficient at 2^s by the stated depth; a nonzero formal marker
at some different index does not survive this physical specialization.
At a step before the first crossing, the critical coefficient is

    1_[2^s-1 in S_j] + 1_[2^s-1 in S_(j-1)]
       + sum_(a OR b=2^s-1) 1_[a in S_j]1_[b in S_(j-1)].  (11)

This records the exact overlap/cancellation that a regenerative summary
must preserve. Removing low indices solely because they are not in the
final power-time query is invalid: they can participate in the OR product
and subsequent carry into that queried index.

**Actual summary collision.** The degrees of S_0,...,S_14 are

    1,1,2,4,7,8,16,25,32,58,63,63,63,63,64.

The actual pairs (S_10,S_11) and (S_12,S_13) have the same ordered leading
degrees (63,63), but their next degrees are 63 and 64 respectively.
Both contexts are on this same physical zero orbit. Degree-only summaries
therefore fail a one-step congruence needed by (11), rather than merely
failing on artificially chosen polynomials. This does not exclude a richer
nonlinear summary, a compressed proof invariant, or an efficient decoder.
The exact supports and all 128 sampled Newton coefficients per coordinate
are retained by the independent checker, so the witness is reproducible.

**Selector control.** For Rule 90 on the singleton, the same moving frame
has a different root boundary: y_0'=y_0, y_1'=y_1+1 and, for j>=2,
y_j'=y_j+y_(j-2). Its bit functions do not satisfy the displayed OR support
recurrence or C's two flipped root bits. The added term in the selector
is precisely the OR-product contribution and the changed root update.
No dependency depth, regenerated-prefix cost, or degree witness is a
general Rule 30 P3 lower bound; the easy Rule 90 center remains a control.

## 8. An exact finite composition law, and its actual nested-context failure

The preceding degree summary fails. A stronger finite summary does exist
for one driven two-column block, with a precise transfer limit. This is
the C-oriented pair, not the H-oriented reset/toggle pair of the existing
[aggregate affine-block audit](RESULTS-p3-aggregate-affine-blocks.md).

For j>=3 set a=y_(j-1), b=y_j and let the actual driver be
c=y_(j-2), d=y_(j-3). One physical step is

    a'=a+(c OR d), b'=b+(1+c)a+c.

For a driver word h of length L, define its triple (A,B,E) by its action

    a_out=a_in+A, b_out=b_in+B*a_in+E.                    (12)

One letter (c,d) has triple (c OR d,1+c,c). Chronological concatenation
has the exact composition law

    (A,B,E) then (D,F,J)
        = (A+D, B+F, E+J+F*A).                           (13)

Proof: substitute the first displayed affine action into the second.
This proves associativity and closure; the empty word has triple (0,0,0).
The eight triples are distinct transformations of the four parent states:
the image of (0,0) determines A,E and the image of (1,0) determines B.
The square of a triple is (0,0,A*B) and its fourth power is the identity,
so the image is an eight-element permutation group. Include L in the
summary and add lengths on concatenation to preserve elapsed time.
The history map h->(L,A,B,E) is a monoid homomorphism, not a lossless
history encoding. An initialized running triple simulates the driven
parent at every prefix by (12); no full Rule 30 row is reconstructed
from the triple.

Equal summaries of equal-length blocks therefore preserve every parent
endpoint query and every later parent query for every common initial
parent state and common driver continuation. This is a proved congruence
for that driven pair. The proof allows all binary driver words, an enlarged
domain containing actual source histories, so its universal conclusion
transfers back. Construction from an explicitly supplied driver uses one
sequential pass and O(L) bit operations, with O(log(L+1)) working bits
besides that input and the three-bit group state. Binary length-counter
increments have O(L) total carry/rewind work. Source-stream construction
and its storage must still be charged; supplying the word is not a
regeneration theorem for the original center query.

**Exact period-extension test.** At time zero, the two new bits beyond
the 2m-bit actual C prefix are both zero. Let (A_m,B_m,E_m) summarize
their actual lower driver over P_m physical updates. The lower full
prefix returns after P_m and the same driver block then repeats. From
(12)--(13), the new prefix's primitive period is exactly

    P_(m+1)/P_m = 4 if A_m=B_m=1;
                   2 if A_m=1,B_m=0 or A_m=0,E_m=1;
                   1 if A_m=E_m=0.                      (14)

Indeed the orbit of (0,0) under the triple has these respective lengths;
the lower prefix prohibits a period smaller than P_m. This is a complete
finite compositional certificate for each extension, on actual data.
For m=1 the driver is (0,0),(1,1), giving (1,1,1), factor four, and
P_2=8. At m=5 the actual triple is (0,0,0), and at m=6 it is (0,1,0);
both fix the source-initialized (0,0), giving the known plateau at 64.
For (5) one must force a nonfixed extension among m=k,...,2k-1 at every
scale, rather than asserting that every group action is nontrivial.

**Actual first failure when nesting the summary.** Take the same singleton
C zero orbit and lower columns y_2,y_3. During times 4,5 its driver
(c,d)=(y_3,y_2) is (1,0),(1,0); during times 16,17 it is (0,0),(0,0).
Both length-two triples are the identity (0,0,0). At both starting times
the upper four entry bits (y_4,y_5,y_6,y_7) are (0,0,1,1). The complete
physical C rows are respectively

    200,891,3204;
    3370623424,14952195651,53784198092.

The first parent y_4,y_5 returns to (0,0) in both blocks, as (12) predicts.
But its intermediate trace is 00,11 in the first block and 00,00 in the
second. The next parent's final (y_6,y_7) is consequently (0,1) in the
first block and (1,1) in the second. Both histories are genuine intervals
of the same physical orbit, have the same elapsed length and root parity,
and have the same relevant four-bit entry state. No independent drivers
or resampled tail create the discrepancy.

Thus this triple does not preserve every nested reachable parent context;
the invalid inference is substituting an endpoint-equivalent trace as
the intermediate driver of the next pair. Adding the induced four-bit
transformation distinguishes the witness and is a valid one-level repair.
For r parent pairs, the full transformation on 2r entry bits is also an
exact congruence at block endpoints, but its direct table has 4^r entries
and costs O(r*4^r*(L+1)) work to construct from the supplied driver. No claim
that such tables can be constructed or regenerated cheaply from binary n
is made. A small or slowly growing exact quotient of these nested actions
with charged construction would be progress; the three-bit quotient
alone fails at this exhibited first nesting.

Under Rule 90 the pair instead has a'=a+d,b'=b+c. Its interval actions
are commuting translations. Rule 30's B*a shear and the F*A term in
(13) are the exact ordered nonlinear interaction missing from that
control. The shared existence of finite driven-pair summaries implies
no general complexity lower bound for either rule.

### 8.1 A fourteen-bit four-column congruence, and its next actual failure

Refinement checkpoint: 2026-10-08.

The first nested witness admits a smaller exact repair than storing all
sixteen four-bit images. Write the two driven pairs as (a,b),(u,v). An
interval has the normal form

    f(a,b)=(a+A, b+B*a+E),
    u_out=u+U(a,b),
    v_out=v+V(a,b)*u+W(a,b).                            (15)

U and W are arbitrary Boolean functions of two bits, stored by four-bit
truth tables. V is affine, V=v_0+v_a*a+v_b*b, stored by three coefficients.
Together with A,B,E this is fourteen bits; append the binary elapsed
length. For one driver letter (c,d), the root triple is as before and

    U=a OR b, V=1+b, W=b.                              (16)

These are the synchronous physical updates of the upper pair; the root
letter does not change their arguments within that step.

Let the next interval have root map g and upper functions X,Y,Z. Exact
chronological composition substitutes (15) into the next action:

    root = g composed with f,
    U_new=U+X composed with f,
    V_new=V+Y composed with f,
    W_new=W+Z composed with f+(Y composed with f)*U.     (17)

The root law is (13). Because f is affine, V_new remains affine;
U_new,W_new remain two-bit Boolean functions. This proves closure and
associativity at every block length. The identity has all coefficients
zero. Evaluating all lower entries, then u=0 and u=1, uniquely determines
the stored functions, so equal signatures of equal lengths preserve all
four-column endpoint queries and later four-column queries under a common
continuation and common entry state. This is a genuine two-pair congruence.
As a further check, the ab coefficient of U and the b coefficient of V
both equal L mod 2: at each step the lower trace has
a_t=a+A_t, b_t=b+B_t*a+E_t, so a_t OR b_t has ab coefficient one and
1+b_t has b coefficient one. Minimality of the fourteen-bit encoding
is not asserted.

At entry a=b=0 the times-4/16 signatures have (U,V,W) values respectively
(1,1,1) and (0,0,0). They therefore distinguish the recorded actual
four-column witness and give its correct endpoints for every entry.
Construction from an explicit length-L driver is O(L) bit work and
O(log(L+1)) working bits: each append evaluates four fixed table entries
and updates the three affine coefficients and length counter.

The actual return signature at depth m can also be constructed without a
supplied driver or period. Retain just the physical 2m-bit prefix at zero,
read its top two bits before each step, append (16), and advance that
prefix until its first positive return. This discovers P_m and the exact
four-column return signature in O(mP_m) bit work and O(m) retained bits.
There are exactly 2mP_m source cell updates and P_m constant-size signature
appends; P_m<=4^m bounds the counter. Sequential scans, comparisons and
rewinds have the same O(mP_m) bound. No driver history or period table is
retained. The orbit length of 0000 under that return signature is exactly
P_(m+2)/P_m, since the lower prefix returns and repeats the same block.

**The repair still fails at the third pair on actual data.** Use lower
driver (y_3,y_2) over length-sixteen intervals starting at times 14 and 42.
Both four-column signatures are

    root=(0,0,0), U=1, V=0, W=1+a.                     (18)

At both starts (y_4,...,y_9)=(0,1,1,1,0,0) and the root bits are 00.
Both end with (y_4,...,y_7)=(0,1,0,0), as (15) requires, but the third
pair (y_8,y_9) ends at (0,1) and (1,1) respectively. The receipt retains
both complete seventeen-row physical intervals and verifies every row
independently against the original singleton Rule 30 update. Thus even
this fourteen-bit signature cannot be substituted as the driver history
of a third parent pair. The invalid inference is again preservation of
an intermediate trace from an endpoint congruence. It does not contradict
the proved two-pair action or rule out a richer scalable quotient.

### 8.2 A paid actual-return test at the lower period

For a chosen k the gate itself can be tested in O(kP_k) bit work and
O(k) retained bits, without discovering the potentially larger P_(2k).
Start the physical 4k-bit zero prefix and evolve until its low 2k bits
first return. At that time P_k, inspect the entire retained prefix:

    P_(2k)>P_k iff C^(P_k)(0) != 0 mod 4^(2k).         (19)

Indeed P_k | P_(2k), and a zero full prefix at time P_k forces equality
of the primitive periods. If nonzero, its first nonzero base-four digit
m lies in [k,2k-1]. Every prefix at depths k through m has period P_k,
and the next pair has a nonfixed actual return, with A_m or E_m nonzero
in (14).
Conversely such a return forces (19). The implementation makes exactly
4kP_k physical cell updates; comparisons, counter arithmetic and scans
remain O(kP_k), with no retained period table. This is an effective gate
test and bounded witness generator, not an all-k proof of nonvanishing.
The six checked k produce nonfixed depths 1,2,3,4,7,7 respectively.

### 8.3 Intake of the geometric, boundary, folding, wave and pruning proposals

The user's additional frameworks are candidate representations, with
their useful content tested against the actual source and query. The
necessity of sequential center computation is precisely the open
[official P3 question](https://www.rule30prize.org/), not an accepted
irreducibility theorem. Cryptographic security also supplies no premise:
the primary [Meier--Staffelbach analysis](https://link.springer.com/chapter/10.1007/3-540-46416-6_17)
reports a known-plaintext attack on cellular-automaton stream ciphers.
That keyed cipher problem is distinct from this fixed singleton query.

**Exact coordinate test.** An explicit Poincare-disk chart of the cone is

    z_(t,j)=tanh(t/2)*exp(i*pi*j/(2*(t+1))), |j|<=t.

It is injective on integer cell labels: radii separate positive times,
angles separate sites, and time zero has one cell. The cone margins tend
to angles +/-pi/2 independently of the cell colors and rule. Thus their
stable geometric boundaries are built into this chart. No alignment of
black cells or new actual correlation follows from that fact.

More generally, if E_m is an injective encoding of the finite m-digit
physical prefixes, conjugated evolution satisfies

    (E_m C_m E_m^(-1))^t(E_m(0))=E_m(0)
        iff C_m^t(0)=0.                               (20)

So the transported prefix periods and gate are unchanged. A new chart
could expose a fast formula, but that formula, exact readout and encoding
cost need proof. A lossy chart instead needs a congruence: equal summaries
must give equal requested outputs under the relevant common entry states
and compatible continuations. Equations (15)--(18) provide a concrete
successful fixed-depth action and its failed further transfer.

| Proposal | Exact transfer test at this frontier |
|---|---|
| Hyperbolic geometry | Specify the chart and transported observer; prove an efficient new evolution or readout beyond (20). Geometric volume growth alone does not bound the actual return coefficient. |
| Boundary reconstruction | Specify which boundary history is supplied and prove its inverse/readout with construction charged. Phi is an exact two-column temporal itinerary, bijective on the full 2m-bit prefix domain, with a known O(m^2) inverse; compression on the restricted actual orbit remains possible. The actual coarse fiber (5a) and third-pair witness (18) exclude those particular reduced signatures as sufficient boundary data. |
| Chrono-spatial folding | Specify a quotient of overlapping histories with a composition law. The intervals in (18) share six entry bits, elapsed length and their four-column action, yet have different next-pair outputs. Matching local patches alone does not justify continuation. |
| Wave interference | Specify an exact statistic of already generated bits and show how it determines the required parity or period. An invertible transform preserves information; a retained subset needs the same congruence/readout test. A peak on a finite sample supplies no all-time return theorem. |
| Biological pruning | Keep Rule 30's physical truth table fixed. Delete a term only with a proved zero contribution to the actual selected query or exact cancellation. Section 7's OR-overlap coefficient (11) shows why low Newton indices can affect the queried power-time coefficient. Approximate outputs do not discharge the exact P3 route. |

The concrete next use of these proposals is a compressed boundary/history
signature that separates (18), preserves the required actual coefficient
and has a useful charged regeneration recurrence. Section 8.4 supplies
an exact scalable trace representation and paid readout; it does not
force the required nonfixed return or bound its actual growing size.
Neither the chart nor
the physical analogy is assumed to supply that missing theorem. C4's
separate total-response periodicity obligation is preserved.

### 8.4 A scalable three-letter trace congruence and actual-source regeneration

Refinement checkpoint: 2026-10-08. The fourteen-bit endpoint action is
replaced here by a compressed **trace**, with exact transfer through any
number of parent pairs. The representation separates (18), regenerates
actual prefix periods, and supports selected physical-bit readout. Its
size on the growing actual orbit is not proved small. No all-k gate or
sublinear center construction follows.

**A rule-dependent history congruence.** Quotient the physical driver
letters (c,d) by

    chi(0,0)=0, chi(0,1)=1, chi(1,0)=chi(1,1)=2.

Their pair actions (A,B,E) are respectively

    tau_0=(0,1,0), tau_1=(1,1,0), tau_2=(1,0,1).       (21)

When c=1, both OR increments are one independently of d. Hence equal
three-letter driver words give identical lowest-parent trajectories for
every common parent entry. The next pair sees these identical trajectories
as its driver. Induction in the number of pairs proves equality of every
nested trajectory and selected endpoint for every common finite vector
of entries. Concatenation preserves this equality, including under a
common continuation. This is a scalable history congruence. The three
one-letter actions are distinct permutations, so no further merge of
these letters preserves all one-step parent queries. No additional
lossy word quotient is assumed.

For parent state e=a+2b, set rho(e)=min(e,2). This is exactly chi(b,a),
the driver's class seen by the next pair. Given a class word w, let f_w
be its pair action and T_e(w) the class word of the parent's **preupdate**
states rho(e_t), one per letter of w. Then

    f_(uv)=f_v o f_u,
    T_e(uv)=T_e(u) T_(f_u(e))(v).                      (22)

For a single letter, T_e emits rho(e), then applies (21). For the empty
word it emits nothing and fixes e. This proves (22) directly from the
physical update. Although rho discards a when b=1, it discards only a
driver distinction irrelevant to the next pair. Full parent readout is
recovered from its entering state and the lower driver's prefix action;
it is not recovered from rho(e) alone.

**Compressed construction.** Store a straight-line word grammar: an
empty rule, three letter rules, and binary concatenation rules whose
children have smaller IDs. Each rule retains length, height, and its
triple (13). Share identical pairs of child IDs. This sharing recognizes
equal subexpressions; different bracketings of an equal expanded word
need not have the same ID. Semantic equality of the class words is the
congruence just proved, independently of that implementation detail.

Memoize T_e at each source rule and each of the four entries. Equation
(22) builds its output from two already transduced children with the
correct intermediate entry. For g reachable source rules, there are at
most 4g memo entries and 4g new concatenation rules. Output length is
unchanged and output height is at most source height. Thus this operation
retains the intermediate trace in compressed form rather than substituting
an endpoint triple as the next pair's driver. The program uses an explicit
stack, so its definition does not require a fixed recursion-depth limit.

**Actual zero-source periods, without scanning a period.** Let D_m be
the class trace of (y_(2m-2),y_(2m-1)) on times 0,...,P_m-1. Its length
is the primitive period of the full lower prefix; the trace itself can
have a shorter primitive period. Initially

    D_1 = 0 2, P_1=2.

Given D_m, discover q as the first positive return of entry zero under
f_(D_m). Equations (12)--(14) give q in {1,2,4}. Write e_i=f_(D_m)^i(0).
The next actual history and period are exactly

    D_(m+1)=T_(e_0)(D_m) ... T_(e_(q-1))(D_m),
    P_(m+1)=q P_m.                                    (23)

Proof: the entire lower prefix repeats its physical driver after P_m.
The new pair begins at zero and has precisely the q successive entering
states displayed. No return of the enlarged prefix can precede a multiple
of P_m, and q is its first returning multiplier. Induction proves (23)
on the actual singleton source, not on a substituted finite seed. No
period or phase is supplied as advice.

Balanced joining of at most four output roots adds at most three rules
and two levels. If g_m is the reachable size of D_m, one extension adds
at most 4g_m+3 rules and 4g_m memo entries; in particular
g_(m+1)<=4g_m+6 and H_m<=2m-1. These are conservative, proved size
recurrences, not polynomial bounds in m. All stored rules and memo entries
are charged; the absence of a physical orbit-row table does not make
the grammar free.

**The lower-period gate in this representation.** Starting with D_k,
inspect f_(D_k)(0). If it fixes zero, replace the driver by T_0(D_k) and
repeat at the next pair, retaining the same length P_k. The first nonzero
endpoint is the first nonfixed depth in (19). If all k endpoints through
depth 2k-1 vanish, the gate fails. At each step the lower physical prefix
has returned, so the next zero-entered transduction is its actual driver
over that same block. This proves the test without discovering P_(2k).
It still needs an all-k nonvanishing theorem to prove the gate.

**Charged work.** For regeneration through depth d, put

    S=1+d+sum_(m<d) g_m, B=O(d+log(S+1)).

For a gate test also include the reachable sizes of its subsequent
fixed-length transduction sources in S. There are at most O(d) such
stages for a gate at k<=d. Lengths have O(d) bits since P_m<=4^m;
addresses, keys, counters and metadata fit in B bits. The grammar and
memo storage are O(SB) bits. With record access, there are O(S) memo,
concatenation and metadata operations, each with its bit arithmetic
charged; this is not an O(S) multitape time claim.

A simple deterministic multitape implementation scans its sequential
rule and memo directories for each lookup, giving O(S^2 B) total bit
work and O(SB) storage. A tighter construction processes source rules
by height, for all four entries. At each level, sort child-result requests
and merge them with the previously computed records; sort concatenation
descriptors to share equal child pairs, then join child length/action
metadata. Children have strictly lower source height, so their results
already exist. A constant number of sorts and joins processes O(S)
B-bit records per level. Multitape mergesort costs O(S B log(S+1));
the O(d) stages each have O(d) levels. This supplies the uniform bound

    work O(d^2 S B log(S+1)), storage O(SB).             (24)

The sort-based implementation is an array-machine construction justified
here, not a measured Python runtime. The checker measures rule counts
and verifies the transduction; its Python dictionaries are not assigned
constant-cost arbitrary-width operations. Neither (24) nor the simple
scan bound establishes a small actual S or improves the all-depth center
cost. They do supply paid regeneration in terms of retained compressed
histories, without a hidden factor P_m per generated pair.

**Actual interval construction.** Once D_m is generated, a block starting
at a with length L is a suffix at phase a mod P_m, repeated whole D_m
blocks, and a prefix. A contiguous grammar slice has O(H_m) covering
subtrees; binary repeated squaring and balanced joins use
O(H_m+log(L+1)) new rules, even for binary L much larger than P_m. The
source grammar, binary lengths, phase extraction and directory access
remain charged. For example, the simple sequential-directory implementation
uses O((N+H_m+log(L+1))^2 B) work plus reading a, where N counts retained
source records and B includes the new length/address widths. This
constructs actual boundary history, not an externally supplied free word.

The witness (18) is regenerated from D_2 of period eight. Starts 14 and
42 have phases six and two. Their reduced driver blocks are respectively
two copies of

    1 2 0 0 2 1 2 2;   2 1 2 2 1 2 0 0.

Transducing through common entries (2,3,0) yields pair endpoints
(2,0,2) and (2,0,3). Thus the source-built grammar separates that witness
and preserves the third-pair output. There is no further fixed nesting
at which the trace congruence's proved transfer ceases; its possible
growth is the remaining representation issue.

**A source invariant and its exact limitation.** The actual class word
D_m starts with exactly m zero letters, followed by 2; also P_m>m.
Indeed C^t(0) has width 2t and its highest two bits are 11 for every
t>=1: the next two exterior bits both become one, with every further
bit zero. The pair at depth m is therefore zero before time m and 11
at time m. A return P_m<=m would retain the highest nonzero pair inside
the returning prefix, which is impossible. This proves the stated word
prefix and also distinguishes the actual D_m at every spatial depth.

That onset invariant alone cannot force the return action. A synthetic
class driver (0 0 0 2)^16 of length 64 fixes three zero-entered successive
parent pairs. Their traces have first nonzero letters at positions 3,
4 and 5 respectively. The checker verifies all 65 six-bit tail states
against the physical truth table under this **externally supplied**
driver. It is not the actual D_3 (whose certified period is 16), and its
letters are not claimed to satisfy the lower physical recurrence.
This excludes using only the leading zero run and the power-of-two
length bound as the missing gate lemma; it does not refute the singleton
gate. Actual source constraints beyond that onset still matter.

**Selected physical-bit and center readout.** For pair depth d>=2 at
clock n, let p=P_(d-1), q=P_d/p, r=floor(n/p) mod q and t=n mod p.
Start at e=f_(D_(d-1))^r(0), then apply the first t letters' action to e.
This is exactly the full two-bit physical pair at time n. A prefix query
descends the grammar; whenever it skips a left subtree, it applies that
subtree's triple. It never expands the represented word. At d=1 the
pair is 00 at even times and 11 at odd times.

Retain the left child's length and triple in each concatenation record
as constant-factor metadata. The selected descent then visits strictly
decreasing rule IDs and can scan a topologically ordered tape directory
backward once. For N retained grammar, memo and prefix-root records,
existing-grammar readout costs
O(NB+b) bit work on a multitape machine, where b is the supplied clock's
bit length; grammar height bounds the number of arithmetic decisions.
Period reductions are bit extraction because all periods and q are
powers of two. This cost includes the clock and rule access, and excludes
none of the preceding construction (24).

For n>=1, the singleton center is bit (n-1) mod 2 of pair depth
ceil(n/2); at n=0 it is one. This is the exact moving observer of section
6. It supplies a selected-center readout after paid construction, not a
sublinear construction: this particular column-by-column routine performs
ceil(n/2) layers. Skipping or composing those layers efficiently remains
necessary for a P3 shortcut. No coarse-prefix inverse is asserted without
section 5.1's required clock/branch information.

**Bounded receipt.** The checker validates 21824 six-column cases against
the original Rule 30 truth table, all 1593 composition seams through
driver length four, and 288 actual periodic interval cases. A separate
64-bit scalar physical evolution takes 4096 steps, certifying primitive
prefix periods through depth 16 and all sixteen grammar gate witnesses.
Their nonfixed depths are

    1,2,3,4,7,7,7,11,11,11,11,12,13,14,16,16.

It checks 13050 selected pair phases, 141 directed binary-clock cases,
and centers through time 32 against complete physical singleton rows.
A length 2^80+1 interval at start 2^100+14 requires 153 new rules in the
tested source grammar; its length and selected letters are checked, not
its enormous expanded word. Through depth 16, the source-rule sum for
period generation is 2249, with 2004 retained grammar rules and 2616
memoized transductions. These are finite counts, not an asymptotic size
estimate or an extrapolation of the legacy report. The original 34
complete physical witness rows remain in the receipt. The actual
leading-zero-run invariant and the separate synthetic-driver control
are recorded with their distinct source scopes.

### 8.5 Counterfactual completion and a completed prefix-power construction

Construction checkpoint: 2026-10-08. The concrete selected-center object
is now a power of one prefix-compatible four-state transduction on an
alternating word. Its formula and uniform readout are proved below;
its construction is not proved sublinear. This section does not replace
the actual-zero gate or the P1/C4 total-response checkpoint.

**Counterfactual completion test, with a provisional assumption.**
Temporarily assume

    G: P_(2k)>P_k for every k on the actual zero orbit.

G is provisional, not a proved premise. Sections 1--3 then give a
well-defined fine-to-coarse decoder. They do not give its inverse, a
fast representation, or a sublinear center algorithm. Here is a complete
uniform center algorithm using only established constructions, even
under G. Read the canonical binary n, handle n=0 by c_0=1, and set
d=ceil(n/2), e=(n-1) mod 2. At d=1 use the alternating root pair. Otherwise
initialize D_1=02 and generate D_2,...,D_(d-1) by (23), discovering each
return factor q from at most four applications of the stored triple.
For the last source also discover q=P_d/P_(d-1), without needing its
output word. With p=P_(d-1), select the branch
r=floor(n/p) mod q, compute f_(D_(d-1))^r(0), and descend its first
n mod p letters as in section 8.4. Read bit e of that physical pair.
The physical recurrence proves correctness for every n.

There are d-2 generated parent histories, at most 4(d-2) top-level
transduction requests, and at most four memoized transductions per
reachable source rule. No period or branch is supplied as advice. With
S and B as in (24), initialization, return discovery, lengths, rule IDs,
memo access, sorting and history construction cost O(d^2 S B log(S+1))
bit work and O(SB) storage; direct sequential directories instead cost
O(S^2 B). Reading n and forming d costs O(b), b=bitlength(n).
Period and branch arithmetic is bit extraction because p and q are
powers of two. Final directory descent and readout cost O(SB+b).
The explicit d-2 spatial iterations already cost Omega(n), regardless
of G. The remaining independent closing obligation is a constructor
that bypasses those iterations with total o(n) charged work. A small
endpoint signature alone does not discharge it. Proving G remains a
separate obligation for the originally proposed D1 route; the alternative
construction below is correct without it.

**Remove the known onset before building the history.** Let Q_m be the
infinite class trace of physical pair depth m starting at time m. The
proved onset in section 8.4 gives a leading 2, and Q_1=202020... . If
w=2v, the initial zero parent becomes 3 on the leading letter. Therefore
the next onset-normalized trace is T_3(v). Its leading letter is 2.
On a finite input this operation U loses one letter. From an explicit
n-1-letter prefix of Q_1, U^(d-2) followed by zero-entry action gives
the selected depth-d pair at clock n. Period discovery and branch search
are both absent, but d-2 spatial passes remain.

The first attempted closure retained just length, leading 2 and the
three-bit action. It fails on actual five-letter normalized histories:

| Actual pair depth / starting clock | Word | Action | Action after U | Next zero-entry endpoint |
|---|---|---|---|---|
| 1 / 1 | 20202 | (1,0,0) | (0,1,0) | 0 |
| 2 / 2 | 21221 | (1,0,0) | (0,0,1) | 2 |

These are histories of the same singleton orbit. The endpoints are
physical depth-three/four pairs at clocks 6/7, with complete C rows
3204/14239. An exact one-step repair uses (15): for a word starting in 2,

    action(U(w)) = (U(0), 1+V(0), W(0)).              (25)

To prove (25), evolve the lower pair from zero and the upper pair from
an arbitrary entry. The first lower letter sends zero to 3; the upper
pair's first driver is 0, whose action is (0,1,0). The rest of its driver
is precisely U(w). Comparing (15) after this initial action gives (25).
All additions here are in F_2.

This repairs one action query, but not recursive closure. The actual
length-31 words starting at depth/clock 1/1 and 2/2 have the same nested
signature

    ((0,1,0),(0,1,1,1),(1,1,1),(0,1,1,1)).

After U their fourteen-bit signatures differ; after U twice their
zero-entry endpoints are 0 and 3. These are actual depth-four/five
pairs at clocks 32/33. The receipt retains and independently verifies
all 34 complete C rows at times 0,...,33. Thus (25) cannot be iterated
by silently treating the repaired action as a sufficient history.

**Targeted repair: complete the prefix output rather than discard a
letter.** Define F_a(w) to emit the parent's class after each input
update, starting in entry a. If w=i_1...i_L and a_t=tau_(i_t)(a_(t-1)),
then F_a(w)=rho(a_1)...rho(a_L). It obeys the exact seam law

    F_a(uv)=F_a(u) F_(f_u(a))(v).                     (26)

On infinite words, T_3(v)=2 F_3(v). The last output of a finite F_3
prefix is determined by its final state, without another input letter.
Consequently the completed onset operation is

    mathcal U(2v)=2 F_3(v),
    Q_m=2 F_3^(m-1)(020202...).                       (27)

This operation preserves finite prefix length and requires no future
source bit. Set h=d-2, ell=n-d, and let v_ell be the ell-letter prefix
of 020202... . For every n>=3 the exact center formula is

    c_n = bit_e( f_(F_3^h(v_ell))(3) ),
    d=ceil(n/2), e=(n-1) mod 2.                       (28)

At times before d-1 the lower driver is zero, which fixes the parent
entry zero. Its first letter 2 at time d-1 sends that entry to 3.
The remaining ell updates have exactly the driver F_3^(d-2)(v_ell)
by (27). This proves (28) at every n, not just the checked clocks.
The exceptional values are c_0=1,c_1=1,c_2=0. Equivalently,
c_(2h+3) is the low bit with ell=h+1 and c_(2h+4) is the high bit
with ell=h+2. This is the candidate object for a closing constructor.

**Uniform construction and fully charged powering.** From binary ell,
build v_ell by repeated doubling of the block 02, with a final 0 when
ell is odd. This takes O(log(ell+1)) grammar rules and O(b^2) bit work,
including lengths, before directory charges. Equation (26) constructs
each F_a at at most 4g source rules and new concatenations for a
g-rule source. Source shape, length and height are preserved exactly.
Exact child-pair sharing therefore recognizes repetitions with this
common bracketing; no free semantic-equivalence oracle is used.

The explicit-stack power routine memoizes (root,j). To compute j>1,
it first computes (root,floor(j/2)), then powers that result for the
remaining j-floor(j/2) layers. The bases j=0 and j=1 are identity and
(26). Induction proves the output is F_3^j(root). There are at most h
atomic passes and max(1,2h-1) composition records; a logarithmic stack
does not itself reduce the number of passes. The earlier length-losing
U routine performs exactly h passes because its successive lengths
are different and cannot share a memo key.

Let M be the retained power-record count and g_j the reachable source
rule count for each atomic pass actually requested. Put

    S=1+M+log(ell+1)+sum_j g_j,
    B=O(log(h+ell+S+2)).

All lengths are at most ell; exponents are at most h, and rule IDs are
O(S). Retaining grammar rules, both memo directories, traversal marks,
power records and stacks costs O(SB) bits. Replacing every Python
dictionary/set lookup with a paid sequential tape-directory scan gives
O(S^2 B+b^2) bit work, including source-rule counting, interning,
arithmetic, stack operations, memory access and final triple readout.
The number of source visits, not an enormous represented period, enters
this bound. Since g_j<=2ell-1 for a nonempty fixed-shape word, the only
general bound is S=O(h ell+h+log(ell+1)); it supplies no o(n) claim.

A simpler fully paid implementation holds the explicit ell-letter
word on a tape, makes h passes of F_3 from entry 3, and scans the final
word for its action on 3. With binary counters it costs
O((h+1)ell+h log(h+1)+b) work and O(ell+b) bits. On the center diagonal
it performs Theta(n^2) letter updates. Thus (28) supplies a complete
uniform algorithm and exact readout, while the missing speedup has not
been hidden in a table, recursive call, branch or memory operation.

There is one verified restricted acceleration. For the actual
one-letter suffix prefix, F_3(0)=1 and F_3(1)=0. The power 2^80 is
computed with two atomic passes, 82 power records and 81 stack frames,
using four letter/empty grammar rules and two post-transduction memo
entries. This is an exact two-cycle argument with polylogarithmic paid
work in the exponent; it does not cover the growing ell=h+1/h+2 window.
At n=16,32,64, the actual growing-window constructor still makes
6,14,30 atomic passes and retains 25,71,213 grammar rules respectively.
These finite counters do not prove an asymptotic lower bound.

An attempted four-state compiler for arbitrary powers also fails at
the first doubling. Streaming F_3 twice uses two entering pair states,
initially (3,3); each input updates the first state and its emitted
class then updates the second. All sixteen states are reachable and
every pair has a distinguishing continuation. The receipt contains
sixteen access words and 120 distinguishing words, independently
generated with the original Rule 30 truth table. Hence this all-tail
two-layer transducer has sixteen minimal states. This rules out a
four-state closure for all ternary tails, not an efficient singleton
power algorithm or a P3 lower bound.

**Exact half-time wiring, then a failed diagonal observer.** In the
itinerary automaton, classes 0,1,2 are letters A,B,C. The section of
their chronological action word at input digit 3 is precisely F_3 of
that word: each section is selected by the updated root digit. Thus
the pair in (28) is digit_h of

    (AC)^r A^epsilon(-1), r=floor(ell/2), epsilon=ell mod 2,

where -1 is the constant base-four input 333... . This is an algebraic
input used only to establish the following identity on the actual zero
orbit. Let s=r+1 and Z=K_C^(2s)(0). Since A(0)=0, AC(0)=-1, and
the zero section of C^(2s) is (CA)^s, chronological conjugation gives
the exact selected pair

    epsilon=1: digit_(h+1)(Z),
    epsilon=0: digit_h( K_A^(-1)(Z>>2) ).             (29)

The inverse A readout needs at most two adjacent Z digits: at h=0
invert P_A on Z_1; at h>0 invert P_(psi(Z_h)) on Z_(h+1).
The actual clock 2s is about n/2, but the required itinerary precision
is h+2, still about n/2. A complete paid implementation constructs
the 2(h+2)-bit physical C prefix for 2s scalar updates, applies Phi
at precision h+2, and uses this one/two-digit readout. It makes exactly
2(h+2)(2s) physical cell updates and (h+2)(h+1) itinerary bit updates,
with O(n) storage and O(n^2) work. It supplies an exact wiring, not an
uncharged selected-only lift. Formula (29) agrees with complete physical
centers and with (28) at every tested n=0,...,64.

Generic local inverse lifts remain insufficient even when branch and
clock phase are included. The receipt gives three actual-orbit
collisions: k=3 with a one-digit window and clock modulus 2 at L=0,2;
k=4 with two digits and modulus 4 at L=8,12; and k=5 with two digits
and modulus 8 at L=20,28. Each pair has the same branch zero and local
data but different final fine digits. These do not by themselves test
the center's coupled clock/depth condition.

We therefore tested a diagonal-specific candidate and its repair.
At n=4k-1, (29) gives

    c_(4k-1)=lowbit( digit_(2k-1)(K_C^(2k)(0)) ).     (30)

The known coarse clock is k, so its branch is exactly zero because
P_k>k. Candidate one says this bit is determined by k mod 8 and the
last two digits of K_C^k(0) modulo 4^k. It fails at k=14,22:
the phase is 6 and the common two-digit window is 2, but centers at
55/87 are 1/0. The targeted repair retains four digits and k mod 16.
It fails at k=122,138: the phase is 10 and the common four-digit window
is 83, but centers at 487/551 are 0/1. All coarse and fine itineraries
are independently rebuilt from complete physical singleton rows;
the selected bits are independently compared with physical centers
at all four final clocks. Thus the failure reaches the actual center
diagonal, without an arbitrary source or a hidden branch. It excludes
these two proposed finite observers, not every richer observer.

**An exact dyadic seam lift; its finite quotient fails.** Put
rho(q)=min(q,2). For any class word u and H>=1, retain the whole seam

    S_H(u)_j = f_(F_3^(j-1)(u))(3), 1<=j<=H.        (31)

The empty seam is 3^H. Appending a class letter i updates its states by

    q'_1=tau_i(q_1),
    q'_j=tau_(rho(q'_(j-1)))(q_j), 2<=j<=H.         (32)

Indeed the last letter emitted by the previous layer is its updated
state's class; the post-update seam law (26) gives (32) at every layer.
The permutations tau_0,tau_1,tau_2 are exactly P_A,P_B,P_C. Thus (32)
is K_i applied to the seam's H digits. This proves the complete lift
S_H(u)=K_u(3^H) for arbitrary finite class words, without a guessed
endpoint substitution. For an alternating prefix v_w it is the H-digit
prefix of (AC)^r A^epsilon(-1), with r=floor(w/2), epsilon=w mod 2.
The selected pair in (28) is the last seam state with H=h+1:
ell=H at n=2H+1 and ell=H+1 at n=2H+2. This remains an exact uniform
construction at every clock, without G.

Both seam directions now have specified interfaces. A horizontal split
uv passes all H exiting pair states from u into the H layers driven by v.
A vertical split of one sweep passes the class of the lower block's
last emitted digit into the upper block. For an appended 02, the two
sweeps need two entering generators: the classes of the last lower-block
outputs after the 0 sweep and after the subsequent 2 sweep. These are
the complete interfaces, rather than free clock or branch information.

**Paid cost of the exact lift.** With an explicit two-bit seam tape,
initialize H states to 3, perform ell sweeps of (32), and retain the
last output state for readout. There are exactly H ell pair-state
updates. Validation, copying and rewinding cost O(H) per sweep;
binary counters cost O(ell log(ell+1)). Reading binary n and forming
H,ell,e costs O(b), b=bitlength(n). Total multitape work is
O(H ell+ell log(ell+1)+b), with O(H+b) bits of storage. The final pair
is already in a two-bit register, so its bit readout is O(1) after the
charged construction. There are no rule-directory lookups, period
tables or branch searches in this implementation.

A recursive height-halving implementation of each sweep has exactly
2H-1 calls, including H leaves; ell sweeps have ell(2H-1) calls.
Length arithmetic and explicit stack frames have O(b) bits, giving
O(H ell b+b^2) work and O(H+b^2) storage for this simple recursive
version. An explicit dyadic directory instead introduces H-1 internal
records and must pay their construction and access; sequential scans
of G retained B-bit records give O(G^2 B) work for O(G) lookups.
Neither recursive notation nor a free directory removes the seam's
linear size. On the center diagonal both explicit implementations
still make Theta(n^2) pair-state updates.

**First uncertain inference, then a targeted repair.** Test a fixed
append-02 transition whose retained seam state is the fourteen-bit
normal form Sigma from (15), interpreted on the physical two-bit seam
digits, together with the last two seam digits, height H and w mod 16.
The exact numerical width is used as a loop counter, but this candidate
transition receives only its stated phase. At H=4096, the actual seams
after w=548 and w=1572 have phase 4, terminal digits (0,0), and common
normal form

    ((0,0,0),(1,0,1,0),(0,1,0),(1,0,1,1)).

After one more 02, their terminal digits are (1,0) and (2,2).
Their last pair states are therefore 0 and 2. The proposed quotient
cannot perform even this next exact readout. Retaining a separate
summary for each half separates this witness, so test the repair's
first required inference: can a child summary be updated from itself
and the two exact entering generators?

It cannot. At H=256, take the right half, of length 128, after actual
alternating prefixes w=20 and w=52. Both phases are 4. Both entering
generator pairs are (C,B). Both child normal forms are the identity
and both terminal digit pairs are (3,1). After the same two sweeps,
the child normal forms remain the identity, but the terminal pairs are
(0,1) and (2,1). Thus a per-half version of the quotient fails at its
first local transport step, even with both entering generators supplied.
All four prefix lengths, including the appended 02, lie within their
corresponding left-half width budget. We backtrack from a child update
using only this quotient. A deeper tree can consult additional child
data, but those descents and records must be charged; opening all H
leaves restores the explicit linear sweep.

These are reachable alternating-source seams, with no arbitrary input
seed. For even w, (29)'s word identity gives the independent certificate

    S_H(v_w) = prefix_H K_A^(-1)
                  ((K_C^(w+2)(0))>>2).             (33)

The checker rebuilds complete singleton physical rows by the original
Rule 30 truth table, applies scalar Phi at precision H+1, and performs
the local inverse-A readout. It checks every seam digit both before
and after the appended 02 and retains those rows and itineraries in
the receipt. It also verifies 1023 original-rule seam sweeps, their
inverses, 4779 vertical composition seams, 81 comparisons with F_3
powers, and the selected center through clock 64. The finite witnesses
exclude the specified uniform seam quotients; they do not constitute
center-diagonal collisions or a complexity lower bound. A different
constructor may use additional clock or source information.

**Changed repair: use the native itinerary transport action.** For
each of the nine entering generator pairs (a,b), retain the final
generator pair and last two output digits of K_b(K_a(q)). Call this
table M_2(q). Unlike Sigma, it answers the next appended 02's terminal
query exactly, by its (A,C) row. It separates both preceding witnesses.
It is also a genuine concatenation congruence: for uv, use u's final
generator pair to select v's row, and take the last two digits of the
concatenated retained suffixes. This proves exact vertical composition
from the two child tables, including empty and one-digit children.

Building M_2 from an explicit H-digit seam uses exactly 18H pair-state
updates. Given a g-rule seam grammar, each rule instead needs nine
fixed-size profile compositions. Rule IDs and lengths have B bits;
retained source/profile records cost O(gB) bits and simple sequential
rule-directory scans cost O(g^2 B) work. The source grammar must still
be constructed. The selected row's terminal readout has fixed size
after the root profile is retrieved. Thus the new action repairs a
specific readout with all construction and directory costs exposed.

Its first uncertain inference is recursive append closure. That fails
on actual height-256 seams after w=60 and w=76, both of phase 12 and
with terminal digits (1,2). Their entire nine-row M_2 tables agree:
every entering pair ends in (B,C) and emits terminal digits (1,2).
After one appended 02, the current terminal digits still agree at
(1,2), but their M_2 tables differ. Every row now emits (1,2) for the
first source and (2,2) for the second, while both final generator pairs
remain (B,C). Both sources and two successive 02 appends are independently
rebuilt using (33), at physical clocks 62/64/66 and 78/80/82. The failure
therefore concerns the complete next-query profile, rather than an
omitted entering state. It rules out this stated profile update;
no direct diagonal-center collision is inferred.

There is an exact expanding repair. Define M_p(q) on all 3^p entering
generator vectors of a p-layer itinerary cascade, retaining its final
generator vector and last two emitted digits. The same concatenation
law holds for every p>=1. The profile after r appended 02 blocks is
obtained from M_(p+2r)(q) by fixing the first 2r entering generators
to (A,C)^r and selecting the remaining p entering generators. Discard
the first 2r final generator states. This proves a recursive transport
hierarchy, but its literal all-entry table has 3^(p+2r) records per
source word. For a g-rule grammar, put t=p+2r, G=O(g 3^t) and
B=O(t+log(g+H+r+2)). Compiling the four digit leaves costs O(t 3^t)
local updates; all records, addresses, lengths and state vectors cost
O(GB) bits. Each rule composition performs 3^t row selections and
copies O(t) state bits per row. A simple sequential-directory realization
costs O(G^2 B+t 3^t) work, including arithmetic and final row retrieval.
These are construction bounds for the stated full-table implementation.
It supplies no sublinear construction. A restricted or compressed hierarchy still
needs an all-n size, transport and readout bound. The checker verifies
3069 native-profile entry cases against the original rule and 1593
profile composition seams, in addition to the physical witness rows.

**Precise unfinished construction.** Construct the action/readout in
(28) on ell=h+1 and ell=h+2 with total o(h+ell) charged work, or construct
a sufficiently rich actual-diagonal lift for (29) that closes under
recursive halving with total o(n) work. The initial alternating prefix
and exact readout are specified; no downstream construction is left as
an unspecified decoder. Reusing (25), a four-state all-tail compiler,
or either failed diagonal observer does not discharge this obligation.
The whole seam (31) is closed under transport but still costs quadratic
work when explicit. A useful implicit seam must support exact transport
through recursive halves and a proved growing-height power/readout bound;
its state must separate the seam witnesses before being reused.
The native transport profile repairs one query and word concatenation,
but its fixed-order update fails; the expanding hierarchy must pay its
growing cascade width and every retained entering-state record.
The receipt's 121 onset steps, 547 clipped powers, 484 one-step repair
checks, 484 post-update truth-table checks, 64 fixed-prefix powers,
and centers through 64 are bounded verification of the stated objects.
The proofs of (25)--(30) are separate all-input/all-clock arguments.
Equations (31)--(33) supply exact all-word interfaces, and the new finite
quotient tests are hash-bound in the same receipt. G is still unproved;
none of P1, P2 or P3 follows from this checkpoint.

### 8.6 A query-restricted rectangle constructor, with every demanded boundary charged

Continuation from the supplied snapshot. **An exact constructor is established;
no total sublinear work bound, all-k gate, or prize statement is established.**
This section uses the actual center representation (28) and seam law (31)--(33)
without assuming G. It does not replace the P1/C4 frontier. The supplied archive
and patch were reviewed and narrowly imported into the canonical volume. The
legacy checker and receipt were byte-identical to the canonical versions before
import; both constructor checks subsequently passed. Unrelated files were not
imported from the archive.

The new implementation is
[restricted_rectangle.py](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/restricted_rectangle.py).
Its separate verifier and receipt are
[check_restricted_rectangle.py](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/check_restricted_rectangle.py)
and [restricted_verification.json](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/restricted_verification.json).
The pre-existing required checker and receipt are preserved, not repurposed as
certificates for the new program.

**Object.** Retain two actual finite boundary words: a vertical seam
q in {0,1,2,3}^H and a chronological generator word u in {0,1,2}^L.
With rho(d)=min(d,2) and the three permutations in (21)/(32), define the
rectangle by

    q_(j,0)=q_j, i_(0,t)=u_t,
    q_(j,t)=tau_(i_(j-1,t))(q_(j,t-1)),
    i_(j,t)=rho(q_(j,t)),                   1<=j<=H, 1<=t<=L.

Write Q(q,u)=q_(1,L)...q_(H,L) for the output seam and
V(q,u)=i_(H,1)...i_(H,L) for the outgoing generator word. The selected
corner is C(q,u)=q_(H,L). Empty boundaries act as identities; C requires
H>=1. For the actual query the inputs are exactly q=3^H and
u=prefix_L(020202...). No independent entering-state enumeration is used.

**Exact two-direction composition.** Let a,b be adjacent pieces of q,
and c,d be adjacent chronological pieces of u. Then

    Q(ab,u)=Q(a,u) Q(b,V(a,u)),
    V(ab,u)=V(b,V(a,u)),
    C(ab,u)=C(b,V(a,u));                              (34)

    Q(q,cd)=Q(Q(q,c),d),
    V(q,cd)=V(q,c) V(Q(q,c),d),
    C(q,cd)=C(Q(q,c),d).                              (35)

Proof: the rectangle over a emits exactly V(a,u), which is the generator
boundary of the rectangle over b, at every chronological position. This
is (34), with no omission of a generator or assumption of independence.
The first chronological block c leaves the exact seam Q(q,c), which is
the input seam of block d. This is (35). Local determinism identifies
every tile of the composed rectangles with the original grid. These
identities hold for arbitrary finite input boundaries, not only for the
actual alternating source.

**Demand restriction.** The root asks only for C. A vertical split asks
for V on the lower block, then C on the upper block. A horizontal split
asks for Q on the first block, then C on the second. Internal Q and V
requests use (34)--(35), requesting additional fields only when needed.
For example, a V-only vertical request never constructs the outgoing
Q boundary just to discard it.

At each request split the longer dimension into floor/ceiling halves
(height first in a tie). Memoize by the TWO COMPLETE boundary-word IDs.
Each cache entry has up to three fields: Q, V, and C. Different requests
can share a computed field, but an identical terminal digit, fourteen-bit
signature, clock residue, or M_2 table is not an equality key. Equality of
both exact boundaries, rather than a claim of physical row equality,
suffices because the tile system is deterministic.

**Canonical compressed words, not a semantic-equality oracle.** A word of
length n>=2 always splits after floor(n/2). Empty and one-symbol words
are canonical leaves. Intern a node by its ordered pair of child IDs,
retaining length and final symbol. All joins in (34)--(35) preserve this
bracketing because outputs preserve the two input lengths. Induction in
n shows that two represented words of the same length have the same ID
if and only if their full words are equal. Dictionary equality tests
actual integer keys; no probabilistic fingerprint decides equality.

Construct 3^H and the alternating L-letter input by this same recursion.
For those period-one and period-two inputs, only a constant number of
length/phase types occur at each depth. Thus initialization uses
O(log(H+L+2)) word records, rather than H or L explicit letters.
The implementation uses explicit stacks, so correctness does not depend
on a fixed language recursion limit.

**Correctness at every clock.** Every nontrivial recursive request has a
strictly smaller rectangle area. The dependency that computes its actual
intermediate boundary is completed before that boundary is used. The
one-tile case is the exact permutation tau; (34)--(35) prove the two
inductive cases. Memoization reuses only equal-boundary evaluations.
Therefore the routine returns Q, V or C as requested, on every finite
input in its domain.

For n>=3 put

    d=ceil(n/2), H=d-1, L=n-d, e=(n-1) mod 2.

Equations (28) and (31) give the exact query

    c_n = bit_e C(3^H,prefix_L(020202...)).             (36)

Use c_0=1, c_1=1, c_2=0 for the remaining clocks. This is one uniform
algorithm from binary n; no orbit period, branch, physical row, or
precomputed response is supplied. The arrays in the verifier are
reference data only and are not inputs to the constructor.

**Relation to M_p.** A V request on a fixed seam and a specified p-letter
entering word computes that ONE actual exiting generator vector. A Q
request supplies its actual output word; a corner request supplies only
its last pair state. These are restricted evaluations of the same exact
cascade underlying M_p, composed via actual intermediate boundaries.
There is no loop through all 3^p inputs. However, new actual intermediate
words can be created, and all of them are counted. The construction
avoids prescribed layer-by-layer iteration as a control structure; that
is not a claim of sublinear total work.

**Fully charged construction.** For ONE cold-start center query, let R be
the number of distinct boundary-pair records, W the number of word
records including unused retained words, and

    S=1+R+W+bitlength(n), B=O(log(n+R+W+2)).

Every completed field uses at most three previously computed fields and
one join. There are at most three fields per pair record. Thus the total
number of requests, directory operations, joins, metadata calculations
and stack operations is O(S), each on O(B)-bit records. A recursion path
has O(log(H+1)+log(L+1)) frames; the full work is NOT its depth. Computing
the reported counters scans the retained tables at most once and is
included in O(S).

For a deterministic word RAM with word length Theta(log(n+2)), replace
Python dictionaries with paid balanced search-tree directories. There
are O(S log(S+1)+bitlength(n)) word operations and O(S) words of storage.
This model charges each directory traversal and memory access; it does
not grant constant-time search through an unbounded table. The word-size
claim follows from the polynomial general bound below. Python timings
and dictionary behavior are not asserted to prove this worst-case bound.

A direct deterministic multitape realization stores sequential
B-bit record directories. Each of O(S) operations scans at most O(S)
records, giving O(S^2 B+bitlength(n)^2) bit work and O(SB) stored bits.
These are two explicitly different implementation/model envelopes,
not a claim that random-access work is automatically multitape bit work.
Readout is a bit of the already returned two-bit corner after binary n
and e have been processed. It hides no further scan or constructor.

For reference, unfold the full two-output rectangle recursion without
sharing: its leaves are the HL local tiles and its binary tree has
2HL-1 nodes. The demand-restricted run requests only fields of this
full computation; merging equal boundaries cannot add a new geometric
subproblem to that unfolding. Hence R=O(HL) and W=O(HL+log(H+L+2)).
On the center diagonal, S=O(n^2+log(n+2)), so B=O(log(n+2)). This is
only a general upper bound. No source-specific bound sufficient for
S log(S+1)=o(n) on the stated RAM, or S^2 B=o(n) for the simple tape
implementation, is proved. An improved directory implementation would
need its own cost proof.

**Persisted witnesses are all retained.** The verifier compares every
digit of all fourteen independently certified physical seams in the
supplied receipt, at their original heights and widths. It separately
reproduces the whole-seam failure, the right-half failure with both
entering generators, and the M_2 append failure. For the latter, the
nine initial rows agree at widths 60 and 76, but the next profiles
are respectively ((B,C),(1,2)) and ((B,C),(2,2)) in every row, just as
in section 8.5. This constructor keeps the different complete boundary
words and consequently does not merge those two inputs.

**Defined complexity test, not a new census.** Cold-start selected-center
queries use only binary n. The following are actual retained counts:

| n | H | L | word records W | boundary-pair records R |
|---:|---:|---:|---:|---:|
| 33 | 16 | 16 | 56 | 124 |
| 65 | 32 | 32 | 133 | 308 |
| 129 | 64 | 64 | 340 | 812 |
| 257 | 128 | 128 | 860 | 2121 |
| 513 | 256 | 256 | 2074 | 5952 |
| 1025 | 512 | 512 | 6188 | 17225 |
| 2049 | 1024 | 1024 | 21144 | 50180 |

The adjacent even-clock cases are also in the receipt. Reusing a fixed
local tile limits the number of distinct computed one-tile entries to
at most twelve; those twelve entries are NOT the work count. At n=2049
there are 845385 recorded profile lookups. The composition and directory
work cannot be ignored. These finite counts show no demonstrated
sublinear regime, but are not an asymptotic lower bound or a refutation
of all query-restricted algorithms.

The verifier covers 3101 complete small-boundary rectangles with outputs
derived independently from the original Rule 30 truth table, canonical
word-ID round trips, all fourteen saved physical seam certificates,
and 139 selected-center checks through time 2050. Controls with dimensions
(2^80,1) and (1,2^80) use respectively 82 and 92 demanded pairs; they check
that a very long repetitive input axis is not explicitly initialized or
swept. They are not growing-diagonal complexity results. The all-input
and all-clock correctness assertions rely on the induction and readout
proof above, not on these finite test ranges.

**First unresolved implication.** Exact restriction to demanded entering
words has removed full-table enumeration and repaired the three recorded
quotient collisions. It has NOT bounded the number/size of the actual
intermediate boundary words strongly enough. In particular a corner-only
request can still require a whole intermediate generator word, represented
by its grammar, before the next subrectangle can be determined. The
remaining cost is those created boundaries and composed requests, not
an omitted clock or free table. No prize claim or new all-k gate follows.

Run both checks separately:

    uv run --offline --no-project python experiments/rule30/p3-regeneration-transfer/check.py
    uv run --offline --no-project python experiments/rule30/p3-regeneration-transfer/query-restricted/check_restricted_rectangle.py

The original check.py hash remains
7eb4eb65e264c0fc32fd02170edd0dfbc07939699d98eff344af1654f2e221b6.
The new receipt binds the new constructor and its independent checker by
separate SHA-256 hashes. A PASS from the old checker alone is not validation
of the new constructor.

### 8.7 Observable-specific controls: periodic cylinders, linear doubling and consumer fusion

Continuation checkpoint: 2026-10-08. These are exact identities and directed
failures of specified candidates. They do not establish the hypothetical
dyadic sign-cancellation theorem, a quarter-scale query reduction, universality,
or any prize. P1/C4 is preserved.

**What actually makes Rule 90 fast.** Work over F_2 and let S be spatial shift.
Rule 90 is L=S+S^(-1). Its commuting linear summands satisfy

    L^(2^r)=S^(2^r)+S^(-2^r).

Indeed squaring cancels the two cross terms; induction proves the identity
at every scale. Binary time decomposition is therefore an exact operator
identity, not an empirical recurrence. For the singleton at site zero,

    x_j(t)=binomial(t,(t+j)/2) mod 2

when |j|<=t and t+j is even, and is zero otherwise. The coefficient is one
exactly when (t+j)/2 is a binary submask of t: the generating polynomial factors
as the product of (1+z^(2^r)) over the set bits r of t. This gives a selected
cell in O(bitlength(t+|j|+2)) bit work, including arithmetic and readout.
For j=0 it is zero at every t>0: the least set bit of t/2 is absent from t
when t is positive and even. The t=0 center is one.

Removing Rule 30's nonlinear term gives Rule 150, not Rule 90. Its operator
S+I+S^(-1) also has the exact three-shift doubling identity. Rule 30 instead is

    F(x)_i=x_(i-1)+x_i+x_(i+1)+x_i x_(i+1).

Its superposition defect is exactly

    F(x+y)_i+F(x)_i+F(y)_i=x_i y_(i+1)+y_i x_(i+1).       (37)

Thus the missing cancellation is a state-dependent bilinear interaction.
For a=x_(i-2), b=x_(i-1), c=x_i, d=x_(i+1), e=x_(i+2), Boolean polynomial
composition, with x^2=x, gives

    F^2(x)_i=a+d+e+bd+be+cd+ce+de+bde+cde.               (38)

The singleton already disproves using Rule 150's doubled linear operator
in its place: at time two the Rule 30 center is zero and the linear center
is one. Nonlinearity alone is not a lower bound or a universality theorem.
These formulas identify the defect a new exact observable identity must
control rather than remove by assumption.

**A cylinder changes the source after a precise transfer window.** A width-m
periodic cylinder lifts to the infinite initial row with ones at every multiple
of m. Radius-one locality makes its center identical to the original singleton
for every 0<=t<m: no additional source lies in the center's backward cone.
This is a sufficient guarantee, not a claim that every later bit differs.
No smaller width is justified for an arbitrary growing query by locality alone.

On a cylinder S^m=I. For Rule 90 and m=2^r>=2 the two shifts in L^(m/2)
coincide, so L^(m/2)=0 for EVERY initial row. Width one becomes zero in one
step. Rule 30 has a stationary checkerboard on every even-width cylinder,
so it is not nilpotent there. The following are complete singleton cylinder
orbits, not searches over all initial states:

| width m | transient | period | retained orbit records | first center disagreement |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 2 | 1 |
| 2 | 0 | 1 | 1 | 2 |
| 3 | 2 | 1 | 3 | 3 |
| 4 | 0 | 8 | 8 | 4 |
| 8 | 1 | 40 | 41 | 10 |
| 16 | 58 | 6016 | 6074 | 16 |

All listed disagreements are directly checked against the physical singleton
through time 64. These spatial-ring periods are different objects from D1's
dyadic prefix returns: the width-16 ring period is 6016=128*47. They cannot
be substituted into the all-k prefix gate. The periods are charged cold-start
discoveries: if rho is
the visited-state count, explicit orbit retention takes O(rho m) bits and
rho updates, each touching m cells. Sequential tape directories give the
conservative total O(rho^2 m+b^2+m^2) bit work, including discovery, record
comparisons, binary-clock remainder and final retrieval, where b=bitlength(n).
Fixed m has at most 2^m states. Allowing m to grow must pay that construction;
no period is advice. Choosing m>n to use only the locality guarantee entails
Omega(n) work for an explicit ring row. This does not exclude a new implicit
ring lift with an independent correctness and cost proof.

For Rule 90/150, binary powering of an explicitly supplied ring row uses at
most b applications of the two/three-shift identity. With B-bit RAM words,
B=Theta(log(n+m+2)), the row work is O(b(1+ceil(m/B))) word operations.
A simple tape implementation is bounded by O(m b log(m+2)+b^2) bit work.
These charge all shifted row copies and arithmetic; neither is a claim of
constant work for an arbitrarily wide integer.

**Test the fold at the observable, then repair its first defect.** For a finite
physical row define parity folding and the aligned adjacent correlation

    A_i= sum_(j congruent i mod m) x_j,
    P_i= sum_(j congruent i mod m) x_j x_(j+1),           (39)

with sums in F_2. Rule 90 folding commutes with evolution because it is linear.
For Rule 30 the exact projected update is

    A'_i=A_(i-1)+A_i+A_(i+1)+P_i.                       (40)

Replacing P_i by A_i A_(i+1) introduces products between distinct winding
copies. It is not a semiconjugacy. On the actual singleton with m=2, the
first failure occurs from time one to two: the small ring predicts folded
bits (1,0), while the physical parity fold is (0,1).

Retaining P repairs (40). Its FIRST uncertain inference is closure of P,
and that fails on the actual singleton, even with clock mod 8. At times
2 and 10 the complete retained state agrees:

    (A,P)=((0,1),(1,0)), time mod 8=2, current center=0.

At the next step both A's are (1,1), but the P's are respectively (0,0)
and (1,1). After two steps the folds are respectively (1,1) and (0,0).
The actual requested physical centers ALSO differ: c_4=1 and c_12=0.
The receipt retains all complete physical rows from times zero through
twelve, independently generated from the original Rule 30 truth table.
This excludes the stated fold-plus-adjacent-parity observer, not descriptors
retaining exact clocks or additional source-compatible information.

The missing update is identifiable algebraically. With a=x_(i-1), b=x_i,
c=x_(i+1), d=x_(i+2),

    F(x)_i F(x)_(i+1)=b+c+ab+ac+ad+bd+acd+bcd.          (41)

Updating P therefore requests additional separated-pair and three-point
correlations. An unproved bound on their evolving hierarchy cannot be
substituted for a paid constructor. We backtrack from closure using (39)
and clock mod 8. A proposed consumer-specific repair must first reproduce
the different c_4/c_12 answers before being used recursively.

**Exact consumer fusion on thin axes.** A positive control is implemented in
[axis_observer.py](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/axis_observer.py).
Each existing complete-word grammar node now additionally retains the four
values of its chronological action P(u)(q)=f_u(q), and the three values
T(a)(g)=lastdigit(K_g(a)) for a nonempty seam a. A seam digit used in P is
first projected by rho; entering generator words are separately validated
as ternary words. The empty action is identity; the empty tail is a sentinel.
For nonempty a,b and arbitrary u,v,

    P(uv)=P(v) composed with P(u),
    T(ab)(g)=T(b)(rho(T(a)(g))).                       (42)

These are exact concatenation identities. Induction constructs the seven
entries at each new word node using only its two child profiles. Consequently

    C(q_1,u)=P(u)(q_1),
    C(q,u_1)=T(q)(u_1).                               (43)

The first identity also answers Q as one pair leaf; the second answers V
as the one generator leaf rho(C). The consumer never constructs the unused
outgoing word in these cases. The remaining multi-axis requests retain
the exact composition (34)--(35), and cache equality still uses BOTH
COMPLETE boundary-word IDs. Profiles are not equality keys.

There are seven constant-size entries and one validity flag per word record.
The empty/leaf initialization sets 35 entries; every later record computes
seven entries, with at most nineteen profile/flag entry reads plus constant
bookkeeping. Every lookup, field request and stack operation remains charged.
With S and B from section 8.6, the deterministic RAM envelope remains
O(S log(S+1)+b); sequential tape directories remain O(S^2 B+b^2).
No profile is supplied as an oracle. On either repetitive axis of length
2^80 the corner uses 85 word records, 560 composed profile entries and ONE
boundary-pair record; source construction, metadata and directory work are
polylogarithmic in the axis length.

The growing-diagonal cost inference fails for a structural reason. Starting
with H=L=2^r, the prescribed longer-axis splitting encounters only rectangles
(2^j,2^j) and (2^j,2^(j+1)); output boundaries preserve those lengths.
Induction on j proves this shape invariant. Thus every eligible thin-axis
request has shape (1,1) or (1,2). There are at most 12+36 complete input pairs
of those shapes and at most three fields per pair. Fusion changes only a
constant number of leaf-level demands on this infinite center subsequence;
it does not bypass any growing boundary or recursively reduce the selected
query. The metadata still has to be constructed for every created word.
We retain (43) as an exact observable control and backtrack from treating it
as the prize shortcut. This statement is about this algorithm's requests,
not a lower bound for all algorithms.

| n | baseline / observer word records | baseline / observer pair records | baseline / observer lookups | additional composed profile entries |
|---:|---:|---:|---:|---:|
| 129 | 340 / 340 | 812 / 812 | 12852 / 12600 | 2345 |
| 513 | 2074 / 2074 | 5952 / 5952 | 98604 / 98352 | 14483 |
| 1025 | 6188 / 6188 | 17225 / 17225 | 288548 / 288296 | 43281 |
| 2049 | 21144 / 21144 | 50180 / 50180 | 845385 / 845133 | 147973 |

The new checker validates 3101 complete rectangles, 5548 profile entries
against original-rule rectangles, all 18944 digits of the fourteen saved
seams, and 139 centers through 2050. These finite controls are separate
from (42)--(43)'s all-word proof and the shape-invariant argument.

**Universality has a different quantifier.** A fixed finite cylinder cannot
simulate arbitrary unbounded tape computations: it has finitely many states
and every orbit eventually repeats. A family of growing cylinders would
need uniform program/input encoding, simulation, output decoding, and paid
space/time overhead to establish a form of universality. Arbitrary-initial-row
universality still would not imply a bound for the fixed singleton center;
that requires an additional efficient reduction to this exact seed and
selected indices. Encoding an input in a very large observation index also
requires a quantitatively appropriate bound; existential universality alone
does not provide one.

There is a direct obstacle to one familiar engineering route. If two infinite
Rule 30 rows differ at finitely many sites and r is their rightmost difference,
their next rows agree beyond r+1 and differ at r+1. The latter update has
the same center/right inputs and opposite left input, which flips Rule 30's
output. Induction gives rightmost difference r+t for EVERY t. Consequently
a uniformly bounded localized particle relative to the same evolving
background can have only rightward velocity one. A stationary bounded
perturbation and localized particles of distinct velocities on that same
background are excluded. This does not exclude phase-separated infinite
backgrounds, delocalized information, or all possible universality encodings. Periodic
wraparound eventually invalidates the finite-difference front argument.
Moving with this speed-one front returns exactly to section 6's triangular
C dynamics. Its singleton observer is bit_(t-1)(C^t(0)), a changing diagonal;
a result about a fixed coordinate in that frame cannot replace the center query.

[Cook's 2004 theorem](https://www.complex-systems.com/abstracts/v15_i01_a01/)
establishes universality of Rule 110. [Wolfram's prize discussion](https://writings.stephenwolfram.com/2019/10/announcing-the-rule-30-prizes/)
poses Rule 30 universality as a separate conjectural research direction and
explicitly distinguishes it from a fixed initial condition and time bound.
Neither source is a Rule 30 universality certificate; none is constructed here.

**The sign-cancellation and query-reduction targets remain hypothetical.**
Here s(t)=1-2c_t, Q_k=sum_(0<=t<4^k)(sum_(j<k)s(t+2^j))^2, and
V_k=Q_k/(4^k k^2), using the center of the rule under discussion.
For Rule 90's singleton, s(t+2^j)=1 for every t>=0 and j>=0, so the user's
dyadic quantity is exactly Q_k=4^k k^2 and V_k=1. Fast cell evaluation thus
does not imply the correlation cancellation needed for P1/P2. A fixed
cylinder is eventually periodic and also cannot meet V_k->0 at every scale.
The proposed Rule 30 inequality Q_k<=C 4^k k^(3/2), an independently specified
sign-reversing correspondence, and a closed reduction to at most three
quarter-scale selected queries are not established by these controls.

Next constructive obligation: define an actual consumer descriptor that
eliminates a growing intermediate boundary BEFORE constructing it, supports
source-compatible recursive reduction, and proves total o(n) bit work.
Count descriptor initialization, each child and combination, arithmetic
width, copying, stack frames, directory operations and readout. Equations
(37)--(43) locate exact cancellations and defects; none supplies the missing
growing-scale correspondence.

Reproduction and receipts:

    uv run --offline --no-project python experiments/rule30/p3-regeneration-transfer/cylinder-linear-lift/check_cylinder.py
    uv run --offline --no-project python experiments/rule30/p3-regeneration-transfer/query-restricted/check_axis_observer.py

The cylinder checker binds its source and
[space-time comparison](../../../experiments/rule30/p3-regeneration-transfer/cylinder-linear-lift/cylinder-comparison.svg)
in [verification.json](../../../experiments/rule30/p3-regeneration-transfer/cylinder-linear-lift/verification.json).
It compares bitwise ring updates with 378 original truth-table cases,
4160 linear jumps, 4485 singleton point queries, all 276 Rule 90 rows on widths
2/4/8 at nilpotent time,
1536 finite-row folding identities, the complete source witness, and 189
localized-front comparisons. The observable checker binds both its own
sources and the imported/legacy sources and receipt in
[axis_verification.json](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/axis_verification.json).
The required legacy checker and the imported independent checker are still
run separately; their receipts certify their stated original objects.
The three downloaded files, archive/source comparisons and unchanged protected
file hashes are recorded in
[import_verification.json](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/import_verification.json),
with the pre-import hashes in
[import_baseline.json](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/import_baseline.json).

### 8.8 Backward defect consumers and a local cancellation obstruction

Continuation checkpoint: 2026-10-08. A changed consumer now eliminates
intermediate physical rows before constructing them. It is exact at every
clock, but its explicitly retained correction has a proved linear record
lower bound on dyadic center queries. A further cancellation attempt gives
an all-width obstruction for scalar local factors into Rules 90/150, with
separate actual-source certificates at bounded widths. Neither result is
a lower bound for all singleton algorithms. P1/C4 is preserved.

**Pull the observable back, leaving its nonlinear source explicit.** Write
x(t) for the complete physical singleton row, L=S+I+S^(-1) for Rule 150,
and N(x)_j=x_j x_(j+1). Define the consumer descriptor

    D(a,m,j) = sum_(r=0..m-1)
                  (L^r N(x(a+m-1-r)))_j.             (44)

The empty consumer is zero. Induction in m, using F=L+N, gives

    x_j(a+m) = (L^m x(a))_j + D(a,m,j).              (45)

These are XOR sums. A descriptor retains a, m and j; it does not retain
a row or a boundary word. For m=p+q with q a power of two,

    D(a,p+q,j) = D(a,p,j-q) + D(a,p,j)
                  + D(a,p,j+q) + D(a+p,q,j).          (46)

Split the sum in (44) into its early and late temporal blocks. The early
block is L^q D(a,p), and section 8.7's three-shift identity evaluates its
selected coordinate. This proves (46), including every child and its
actual source clock. The leaf is the actual adjacent-product query
D(a,1,j)=x_j(a)x_(j+1)(a).

For a selected cell x_j(t), take m to be the greatest power of two <=t
and a=t-m. Equation (45) requests just x_(j-m)(a), x_j(a), x_(j+m)(a)
and D(a,m,j). Its earlier intermediate row of growing width is never
built, including when all four requests are themselves expanded. A D
request of width m>1 uses q as the greatest power of two <m and p=m-q;
thus 1<=p<=q<m, and (46) supplies its four smaller consumers.

The source facts are explicit: x_j(t)=0 outside |j|<=t, and
x_(-t)(t)=x_t(t)=1. Since N(x(t)) has support inside [-t,t-1] and
L^r has radius r, (44) has support inside

    [-(a+m-1), a+m-2].                              (47)

Consequently D is zero when j<=-(a+m) or j>=a+m-1, before any child
is constructed. This includes the empty support of N(x(0)). These
source tests are sufficient bounds, not assertions that every remaining
product is nonzero.

**First uncertain cancellation, and an actual witness.** For a dyadic d,
the five nonzero coefficients of L^(3d) have shifts -3d,-2d,0,2d,3d.
At starting clock d, four shifted cells are outside the singleton cone.
Thus the growing-block identity is exactly

    c_(4d) = c_d + D(d,3d,0).                       (48)

This removes the whole intermediate row and reduces its LINEAR part to
one quarter-scale center query. It does not remove the correction. The
first candidate was to pair away its off-axis products and retain only
sum_(t=d..4d-1) x_0(t)x_1(t). At d=1 both corrections are zero. At d=2,
the complete correction has exactly these three one-valued terms:

    (t,j)=(5,-2), (5,0), (3,0).

Their XOR is one; the central-line XOR is zero. In particular c_2=0
and c_8=1. The receipt retains all 24 weighted terms of (44), every
complete physical row through time eight, and the earlier d=1 control,
each independently generated with the original Rule 30 truth table.
Thus neither erasing the correction nor pairing all its off-axis terms
is a valid actual-source reduction. This excludes that correspondence,
not a different quarter-scale query theorem. We repair by retaining the
full consumer (44), without granting its evaluation as an oracle.

**An implemented, uniform, boundary-free evaluation.** The implementation
is [defect_consumer.py](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/defect_consumer.py).
It takes canonical binary n and requests the actual physical cell x_0(n).
All recursive queries retain their full time, position and, for D,
duration. Memo equality uses those exact tuples on this one specified
singleton source. No finite summary, branch, itinerary period or reference
row is an input. This is the same moving center diagonal as (36), expressed
in physical coordinates; it does not replace it with a fixed C coordinate.
The n=0,1,2 cases follow from the same source facts and identities.

The explicit stack evaluates every requested child before its combination.
For termination, order requests by their ending clock, then with a cell
above a defect at the same clock, then by defect duration. A cell's D
child has the same end but lower kind; its other children have smaller
clocks. A defect's early children have smaller ends; its late child has
the same end and smaller duration. A product leaf requests cells one
clock earlier. Every edge strictly decreases this well-founded order.
Equations (45)--(47), induction in that order, and exact-tuple memoization
prove all-n correctness. The program constructs no Q/V words, physical
row arrays, grammar boundaries, or full entering-state tables.

**All work is charged, and this implementation cannot be sublinear.** For
one cold-start center query let S=1+the number of retained cell/defect
records+bitlength(n), and B=O(log(n+S+2)). Initialization reads and
validates the binary clock and constructs one root descriptor. Each
nonfree record creates at most four child links and one fixed-size
combination; product leaves have two children. Every key copy, arithmetic
operation, lookup, metadata update and stack frame has O(B) bits. The
metric scan costs O(S) accesses and is included. The final cached answer
is already one bit; readout constructs nothing else.

All nonfree cells have time <=n and |j|<time. Their free children and
defect descendants have |j|<=2n. Defect starts are <=n and, for this
center evaluator, every positive duration is dyadic. Thus there are
O(n^2 log(n+2)) possible retained records. This bounds B by O(log(n+2)).
Paid balanced-tree directories give O(S log(S+1)+b) word operations,
b=bitlength(n), on a deterministic Theta(log(n+2))-bit word RAM.
Sequential B-bit tape directories give O(S^2 B+b^2) bit work and
O(SB) stored bits, including the explicit stack, counter arithmetic,
operand copying and input conversion. Python dictionaries are an
implementation convenience, not the justification of either bound.

For every dyadic n>=4 the root necessarily requests D(n/2,n/2,0).
Inside that subtree, repeatedly selecting its unshifted early child and
its late child reaches every distinct leaf

    D(t,1,0), n/2<=t<n.                             (49)

None passes (47)'s zero test. The specified evaluator requests all children
before XOR or product combination, so all n/2 leaves are retained even
when their numerical values cancel. Sharing cannot identify different
absolute clocks. Therefore this algorithm requires Omega(n) records on
that infinite center subsequence and cannot meet total o(n) work in either
charged model. This is an all-n statement about this consumer expansion;
it does not preclude cancellation BEFORE those records are initialized.

The independent checker compares 1221 complete source cell queries through
clock 32, 11375 source defect queries with end <=24 (including non-dyadic
durations and both support boundaries), and 68 cold-start centers through
129. It also checks the exact central leaves (49) at n=4,8,...,128 and
four known source-boundary consumers at 2^80 using four records. These
finite controls are separate from the induction and record-count proof.

**A more ambitious cancellation: make the defect a local coboundary.** Seek
a finite-window primitive P with

    N(x) = P(F(x)) + L P(x).

Then (44) would telescope to two endpoint observations. Equivalently
phi(x)=x+P(x) must satisfy phi(F(x))=L phi(x). The apparent primitive
P(x)=x merely returns (45)'s original unknown output. A useful primitive
needs a nonconstant factor phi and an independently paid readout.

There is an all-width obstruction for THIS scalar local architecture.
Allow any finite window width w, any finite clock period p, and phase
functions phi_s on w adjacent bits. Let the proposed target rule be
left XOR (lambda times center) XOR right, where lambda=0 gives Rule 90
and lambda=1 gives Rule 150. Require the factor identity on arbitrary
rows, at every phase. Then every phi_s is constant. Rule 90 permits only
zero; Rule 150 permits a common constant, which also becomes zero under
the quiescent condition phi_s(0...0)=0.

Proof: translate the window to inputs x_1,...,x_w and put
g_s=Delta_last phi_s, a Boolean function of w-1 bits. Taking the
derivative of the factor identity in x_(w+1) gives

    (1+x_w) g_(s+1)(y_1,...,y_(w-1))
        = g_s(x_2,...,x_w),                         (50)

where y_i=F(x)_i. Only the right shifted phi on the target side contains
x_(w+1); changing it toggles y_w exactly when x_w=0.

Set x_w=0. Suppose every g_s already ignores its first k arguments,
starting at k=0. Vary x_k. The right side of (50) does not change:
for k=0,1 it never contained x_k, and for k>=2 that argument is among
the ignored ones. On the left, x_k can change only y_(k-1), y_k and
y_(k+1). The first k outputs are ignored, while y_(k+1) toggles because
Rule 30 is permutative in its left input. Every setting of the remaining
output suffix is attainable with x_w=0: solve backwards for the successive
left inputs. Hence g_(s+1) ignores argument k+1 as well. Induction over
all phases makes every g_s constant. With x_w=1, (50) then forces each
constant to zero. Thus every phi_s ignores its last variable. Repeat
after deleting it until the functions are constants. Their phase law is
constant_(s+1)=lambda constant_s, giving the stated possibilities. The
w=1 derivative is already constant and is killed directly by x_w=1.

The same argument also excludes finite-window factors into any coupled
LINEAR nearest-neighbor fields. For vector-valued phi and a target
update A phi_(j-1)+B phi_j+R phi_(j+1), equation (50)'s right side becomes
R g_s(x_2,...,x_w). The argument that removes the successive first arguments
is unchanged. After each derivative is constant, setting x_w=1 gives
R g_s=0; setting x_w=0 then gives g_(s+1)=R g_s=0. Every derivative
therefore vanishes, including when R is singular or zero. Deleting the
last variable repeatedly again makes every factor spatially constant;
imposing the quiescent condition kills it. This permits any finite binary
field dimension and finite clock period, with phase-dependent matrices.
It concerns one native spatial step and
one fine time update: blocking/retiming is not silently covered.

These theorems concern arbitrary-row local factors. They do not
silently assume that the singleton visits every finite pattern. The
separate actual-source checker supplies that bridge only for widths
1 through 6 and clock parity: every width-(w+2) input word occurs at
both time parities in independently built singleton rows. The latest
required clocks are respectively 10,12,24,32,58,92. The receipt retains
all 1008 context witnesses, their original-rule successors and all
94 complete rows through time 93.

For each width, the factor constraints are a homogeneous F_2 linear
system on 2*2^w unknown truth-table entries. Rule 90 has full rank;
Rule 150 has nullity one, exactly its common constant factor. Adding
the quiescent conditions gives full rank in both cases. Two elimination
orders independently confirm the ranks, and the echelon pivots are
retained. These finite certificates also exclude the corresponding
source-wide local factor on the actual singleton, even with clock
parity. A further 64 systems test two coupled output bits at widths 1..4,
identity left/center transport and every one of the sixteen binary
2-by-2 right matrices. Their kernels contain only the predicted phase
cycles of spatial constants; all quiescent systems have full rank. The
same actual contexts supply each equation. A factor required only at the
center, a scale-dependent or nonlocal primitive, nonlinear coupled fields,
or a blocked/retimed target lies outside this
specified obstruction. No all-width singleton-language claim is made.

**Try nonlinear blocking instead of linearization.** Group adjacent physical
bits into pairs and advance two fine updates per coarse step. The central
output pair is an exact function of six entering bits, or three adjacent
pair states. Seek a memoryless pair code with at most three coarse states;
allow the coarse nearest-neighbor update to be ANY nonlinear function, and
allow different entering/exiting codes at different clock phases.

The direct even-site readout already fails on the actual center diagonal.
At fine clocks 2 and 18, the bits at sites -2,0,2 are (1,0,1), and both
macro clocks are odd. Two fine updates later, the requested centers at
4 and 20 are respectively 1 and 0. Thus even-space/even-time projection
is not closed under any coarse rule depending on that triple and phase.

The stronger code test is complete, rather than a fitted candidate list.
Up to relabeling, the four pair states have exactly fourteen partitions
into at most three classes: one constant, seven binary and six ternary.
For every entering partition and every nonconstant exiting partition,
two six-bit inputs give the same complete entering coarse triple and
different exiting classes. The receipt supplies all 14*13=182 witnesses.
Consequently a two-site/two-step, memoryless factor into at most three
states cannot have any nearest-neighbor coarse update on arbitrary rows.
This also permits finite clock-phase changes of code: each individual
transition already requires its exiting code to be constant.

Independently, all 64 six-bit input words occur at aligned even sites of
actual even-clock singleton rows at BOTH macro clock parities. The latest
required fine clock is 74. Original-rule rows through 76 certify every
two-update successor, so the same 182 transitions also fail on the actual
source with macro clock parity. Four-state codes, larger spatial blocks,
extra memory, nonlinear coupled fields and query-only reductions remain
open. This is a specified factor obstruction, not a P3 lower bound.

We backtrack from finite-window scalar linearization, the tested nonlinear
blocking codes, and from constructing
the literal defect leaves. A changed route must cancel growing collections
before creating (49), or supply a genuinely different executable consumer.
A proposed recurrence with three quarter-scale children still needs its
actual-source identity, initialization, all child/combination costs,
arithmetic widths, directories, copying, stack and readout proved; neither
(48) nor a named primitive supplies those costs.

Reproduction and receipts:

    uv run --offline --no-project python experiments/rule30/p3-regeneration-transfer/query-restricted/check_defect_consumer.py
    uv run --offline --no-project python experiments/rule30/p3-regeneration-transfer/query-restricted/check_local_linear_factor.py
    uv run --offline --no-project python experiments/rule30/p3-regeneration-transfer/query-restricted/check_blocked_consumer.py

The hash-bound receipts are
[defect_consumer_verification.json](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/defect_consumer_verification.json)
and [local_linear_factor_verification.json](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/local_linear_factor_verification.json);
the nonlinear-blocking certificate is
[blocked_consumer_verification.json](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/blocked_consumer_verification.json).
The former checks all 41 existing changed/untracked files recorded in
[defect_consumer_baseline.json](../../../experiments/rule30/p3-regeneration-transfer/query-restricted/defect_consumer_baseline.json),
excluding the deliberately continued canonical D1 document. The import
integrity receipt remains unchanged. No catalog, commit, push or submission
is made, and no all-k gate, sign-cancellation theorem, universality theorem
or prize is proved.

## 9. Proof state D1, receipts and first unresolved inference

**Backward-consumer continuation (section 8.8).** The source-compatible
descriptor (44)--(47) eliminates whole intermediate physical rows before
constructing them and preserves the changing center query. It has an
all-n proof and paid directories, arithmetic, copying, child and stack
costs. Central-line cancellation fails at actual clock eight. The retained
full correction necessarily creates at least n/2 product descriptors on
dyadic center queries, so this particular expansion cannot be sublinear.
A finite-window, finite-clock-period factor into Rules 90/150, or any
coupled linear nearest-neighbor fields, is spatially constant on
arbitrary rows; the actual singleton independently excludes the scalar
quiescent factor through width six with clock parity. These results leave
scale-dependent, nonlocal, nonlinear coupled-field and diagonal-only
cancellation open. The two-site/two-step nonlinear blocking attempt also
fails: the direct center projection collides at final clocks 4/20, and all
182 nonconstant transitions between at-most-three-state pair partitions
fail on independently certified actual source contexts. The next consumer
must remove growing correction
collections before their leaf descriptors are initialized, rather than
only eliminating their boundary words.

**Observable continuation (section 8.7).** Exact Rule 90/150 doubling and
Rule 30's bilinear defect identify what a cylinder lift must preserve.
Parity fold plus aligned adjacent parity and clock mod 8 fails at actual
times 2/10, including the physical center two steps later. One-axis consumer
fusion is exact and independently verified, but the rectangle-shape invariant
shows that it only bypasses finitely many leaf cases on dyadic squares.
The constructor's growing intermediate boundaries and total-work bound are
still unresolved. The rightmost-difference lemma restricts one localized
particle route; it is not a universality theorem or a prize lower bound.
The user's sign-cancellation theorem and reduction to three queries at one
quarter of the scale remain targets,
not premises. The next useful test must concern a changed growing-scale
consumer descriptor rather than another fixed seam summary.

**Query-restricted continuation (section 8.6).** A second exact constructor
now requests only actual rectangle-boundary pairs and the output fields
needed by the selected corner. It avoids the literal M_p table and keeps
all fourteen saved seam witnesses distinct. Correctness and a charged
work bound in terms of created grammar/profile records are proved. The
actual record count has no established sublinear bound on the center
diagonal. This is a construction/verification result, not closure of the
all-k gate or P3. The original required checker is unchanged; the new
constructor has a separate original-rule verifier and hash-bound receipt.

**D1 / parent user-directed regeneration transfer — live P3 frontier.**
Claim sought: P_(2k)>P_k for every k on the actual zero orbit, then an
efficient decoder and an exact sublinear selected-center reconstruction.
Premises: sections 1--3's proved period criterion and itinerary conjugacy;
the physical C reconstruction in section 6; the exact support algebra.
Map/transfer: physical rows <-> time-indexed C rows, then the bijective
itinerary Phi and K; prefix regeneration returns coarse data from a
supplied fine actual prefix. This direction alone gives no center algorithm.
Proved delta: a uniform O(k)-space, O(kP_(2k))-work prefix routine that
discovers and checks its period condition; the O(kP_k)-work actual-return
gate test (19); the arbitrary-seed and root-class counterexamples; the
actual degree-summary collision (11); the exact pair-group and fourteen-bit
two-pair congruences (12)--(18), with O(mP_m)-work return construction;
the branch-indexed selected-digit lift (5a) with charged O(kP_(2k)) work;
the scalable three-letter trace congruence (21)--(23), actual period and
interval regeneration, compressed-size work bounds (24), and exact
selected physical/center readout with rule access charged. The new trace
representation separates (18) at every required nesting; a useful bound
on its actual growing size and the all-k gate remain open.
The counterfactual completion in section 8.5 isolates the linear layer
count even after provisionally granting the gate. Its completed-prefix
operator gives the unconditional exact center formula (28), with a
fully paid uniform constructor, and the actual half-time readout (29).
One-step fourteen-bit repair (25) is proved but has an actual length-31
recursive failure. Short-prefix powering is fast on its proved two-cycle;
no growing-window size or power bound is inferred. Two bounded diagonal
observers fail at actual center clocks 55/87 and 487/551.
The exact seam lift (31)--(33) supplies both halving interfaces and a
fully charged quadratic constructor. A whole-seam fourteen-bit quotient
with two terminal digits fails at height 4096, widths 548/1572; a
per-half repair fails at height 256, widths 20/52, even with both entering
generators supplied. These are actual alternating-source seam controls,
with every digit independently reconstructed from physical singleton
rows. The explicit lift does not yet compress its growing interface.
The native nine-row itinerary profile repairs those next readouts and
is closed under word concatenation, but its append update fails at
height 256, widths 60/76. Its all-order repair is exact and charges
3^p entering-state records at cascade width p; a useful restricted
profile bound remains unproved.
First unresolved inference: force the critical actual coefficient in
(11) by depth (10) at every scale. Proving that would discharge only
decoder existence. Efficient generation and a sublinear selected-center
reconstruction, including all required clock information, remain separate.
Next obligation: force a nonfixed actual pair extension from (14) within
the required scale, now equivalently from (23)'s generated trace actions,
or prove useful actual-size bounds and a way to skip growing spatial
layers for the selected center. Reopening the seam quotient requires a
changed state separating the (31)--(33) and native-profile witnesses,
plus a proved child transition. Reopening
degree-only, pair-only or four-column-only recursive closure needs a changed
summary separating the corresponding actual witnesses. The four-column
repair separates the first witness but fails at (18)'s third pair. Root
bits 00/11 cannot replace the actual zero source. Section 8.4 retains
the trace rather than reusing either failed endpoint signature. Its
period-generation size recurrence and selected readout are proved, but
do not force a nonfixed return or produce sublinear center construction.
The growing support table or full nested transformation table also has
no proved sublinear construction; the exact selected lift does not
improve its period-sized work bound.

Completion priority after the counterfactual test: construct (28)'s
selected action at ell=h+1/h+2 with total sublinear work, or an actual
diagonal observer closed under (29)'s recursive time halving. This is
a specified alternative P3 construction, correct without assuming G.
The exact implicit-seam alternative must pay every recursive call,
both entering-generator transfers, growing seam representation,
arithmetic width, directory access and selected readout. Per-node
quotient metadata alone does not define the child update.
Accessing more child records or widening the native profile requires
a new transport and total-work bound.
Proving G would still discharge only the original decoder-existence
gate. The failed finite observers and fixed-depth compilers are not
lower bounds for every correct algorithm.

Run:

    uv run --offline --no-project python experiments/rule30/p3-regeneration-transfer/check.py

The receipt is
[verification.json](../../../experiments/rule30/p3-regeneration-transfer/verification.json).
It obtains fine/coarse periods independently from scalar physical C
prefixes and Phi, compares every actual even input through k=3 and four
directed inputs at each k=4,5,6, and charges every decoder digit update.
It independently derives Newton coefficients by finite differences on
physical rows, checks the actual degree witness and (9) through s=6,
and verifies 24 complete singleton rows and their centers by the original
Rule 30 truth table, including the full rows of the nested witness.
It checks all four parent states and every composition seam through
driver length four, independently compares period-extension factors
at six depths, and retains the complete actual rows of the nested witness.
The new k=6 fine period is exactly 512; this is a bounded certificate,
not evidence completing (5). The four-column normal form is compared with
5456 original-rule entry/driver cases and every seam through length four;
six regenerated two-depth return factors are compared with independent
physical prefix periods. All 34 complete rows of the third-pair witness
are checked against original physical Rule 30. Six lower-period gate
certificates and the root-class seed-372 failure are independently checked.
The selected lift is compared with independent physical/itinerary data in
128 selected-digit cases, exhausting all fine even indices through k=3 at
the first and last fine digit and checking four indices at k=4,5,6. Actual
inverse ambiguity, outside-orbit input and branch-range rejection are
retained. Legacy measurements through s=36 were read
as a separate finite report and were not rerun or extrapolated. The new
trace-grammar construction and its independent finite controls are listed
in section 8.4; the sixteen lower-period witnesses still prove only a
bounded gate, and the sort-based cost proof is separate from the Python
node counts. Section 8.5's normalized and completed-prefix constructions,
power counters, all-tail compiler certificates, exact half-time readout
and actual diagonal-observer failures are in the same hash-bound receipt.
The seam lift's original-rule controls, exact center readout, native
profile composition and all three independently rebuilt quotient
witnesses are retained there as well.
Nothing
here proves RP, P1, P2 or P3; no catalog, commit or submission is changed.
