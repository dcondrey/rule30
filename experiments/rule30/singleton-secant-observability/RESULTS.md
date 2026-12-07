# Same-orbit secant observations and exact cancellation controls

Date: 2026-09-27. **Written identities and exact counterexamples.** The
observability statement in section 5 is open. No eventual period of the
singleton is excluded by these new controls.

## 1. Mechanism comparison and claim card

Several mechanisms lead to distinct missing statements.

| Mechanism | Retained information | Missing statement or decisive control |
| --- | --- | --- |
| Entropy transport | An invariant probability law, conditioning on the entire right tail | The [strict entropy theorem](../conditional-entropy-rigidity/RESULTS-ENTROPY-PROFILE.md) still needs an actual-singleton right-entropy lower bound |
| Long center runs | Actual checkerboard patches, their positions and chronological boundary phases | Arbitrarily long constant center runs would suffice, but retained near-edge patches do not establish this at the fixed observer |
| Binary-index construction | Actual Newton supports and their ordered construction | Evaluation at a Mersenne index still has an endpoint correction requiring the next power-of-two time row; no construction saving is established |
| Same-orbit linear observations | Both actual rows at a fixed time lag, finite initial discrepancy support, and every intervening coefficient | Recover the extreme initial coefficient from arbitrarily late center observations, allowing cancellation and invisible right-hand modes |

The last mechanism is the concrete proof attempt here. It keeps the
same-orbit relation discarded by arbitrary finite-row or deep-ancestry
relaxations. The [trace-edge report](../p1-period2-invariant/RESULTS-TRACE-LEFT-EDGE.md)
asks a nonlinear trace-fiber question; the present linear system holds its
coefficients fixed while varying a test vector. These are different domains.

**Exact statement tested.** Can an order or unique-path argument recover
the leftmost difference for every onset and lag? Three finite claims
needed by simple versions of that argument are false: signed variation
does not decrease, a sign gauge cannot make every transfer coefficient
nonnegative, and the first possible arrival need not detect the extreme
coefficient. The examples below all use coefficients from the actual
singleton orbit.

**Duplicate gate.** The entire catalog was searched for observability,
secants, linearized differences, Sturm arguments, sign variation, sign
gauges, and travelling defects. The retained trace reconstruction and
paired-front results do not supply the late-observation span in section 5.

**Smallest decisive tests and controls.** Local identities are checked on
all 64 pairs of binary neighborhoods. The three counterexamples use lags
3, 8, and 4. A shift gives a positive variation control; Rule 90's symmetric
finite perturbation gives an all-time negative control for conclusions
based on left permutivity alone. Scaling requires a structural identity
controlling arbitrarily late observations, not a larger rank table.

## 2. Exact scalar secant system

Let x(t)=F^t(delta_0), fix p>=1, and write y(t)=x(t+p). All arithmetic in
this section is in F_2. Then D_i(t)=y_i(t)+x_i(t) satisfies

    D_i(t+1) = D_(i-1)(t)
             + (1+x_(i+1)(t)) D_i(t)
             + (1+y_i(t)) D_(i+1)(t).                 (1)

Indeed, the difference of the product terms is
y_i y_(i+1)+x_i x_(i+1)=y_i D_(i+1)+x_(i+1)D_i.
Define A_t by the right side of (1), and let v(t+1)=A_t v(t).
The actual D is one solution; an arbitrary solution v need not be the
difference of two binary Rule 30 orbits.

There is an exact algebraic realization of this distinction. For matrices

    M_i = [[y_i, v_i], [0, x_i]]

over F_2, the polynomial matrix update
M_i'=M_(i-1)+M_i+M_(i+1)+M_i M_(i+1) has diagonal entries y_i',x_i'
and off-diagonal entry (A_t v)_i. For v=D all initial matrices are
simultaneously conjugate to diagonal matrices. No such restriction is
imposed on general linear test vectors.

## 3. Actual ancestry does not restore a signed Sturm argument

For integer differences delta_i=y_i-x_i, an exact real-linear secant is

    delta_i' = a_i delta_(i-1) + b_i delta_i + d_i delta_(i+1),
    a_i = 1-2(y_i OR y_(i+1)),
    b_i = (1-2x_(i-1))(1-y_(i+1)),
    d_i = (1-2x_(i-1))(1-x_i).                        (2)

It follows by first changing the left input of XOR, then changing OR.
Let V(delta) count sign changes after zero entries are removed.

**Variation counterexample.** For x=x(0), y=x(3), the nonzero entries
of delta are positive at {-3,-2,1,2,3}; hence V=0. After one update,
the positive sites are {-4,-3,4}, and the negative sites are {-1,1};
hence V=2. The two center traces agree at both times in this calculation.

**Gauge counterexample.** For x(t),y(t)=x(t+8), the centers agree for
t=0,1,2, with word 110. In the time-labelled transfer graph of (2),
there are two paths from site 2 at time 0 to site 2 at time 2:

    2 -> 1 -> 2 has edge signs (-1,-1), product +1;
    2 -> 3 -> 2 has edge signs (+1,-1), product -1.      (3)

A vertex sign gauge multiplies the sign product of every path by the
same two endpoint signs. The opposite products in (3) therefore persist
under every gauge. It is impossible to make all nonzero transfer
coefficients nonnegative, even on this actual finite time interval.

These examples exclude the indicated monotonicity and cooperative-gauge
proofs. They do not exclude coupled quantities, nonlocal transformations,
or a direct argument about the actual vector D.

## 4. Unique extreme paths can be cancelled

Use the F_2 coefficients in (1), with p=4 and t beginning at zero, but
choose the test vector

    v(0)=delta_(-4)+delta_(-3)+delta_2.

Its exact center observation word through time 8 is

    000000001.                                         (4)

The contribution of the initial site -4 has a unique fastest path to
the center, arriving at time 4 with coefficient one. The other initial
sites cancel the time-four contribution, and the total observation remains
zero at times 5, 6, and 7. This
refutes immediate detection by the unique fastest path, while retaining
the actual singleton coefficients and a nonzero extreme left bit.

Equation (4) is a finite counterexample to the proposed detection bound,
not an infinite invisible mode. No extreme-bearing infinite null mode
has been established.

## 5. The sufficient late-observation statement

Keep the original time-zero domain

    V_p = {v: support(v) subset [-p,p]}.

Let O_t be the linear functional v(0) -> v_0(t) for (1), and let e_-p
extract v_-p(0). The following statement would imply all of P1:

    For every p>=1 and every H>=0,
    e_-p belongs to span_F2 {O_t : t>=H}.              (5)

**Implication.** The actual initial vector D(0)=x(p)+x(0) belongs to
V_p and has D_-p(0)=1. If the center were p-periodic from H onward,
then O_t(D(0))=0 for every t>=H. A finite linear combination supplied
by (5) would give 1=0. This covers arbitrary onset without replacing
the initial state by a larger unknown row. QED.

For a fixed p, put K_H=intersection_(t>=H) ker O_t. These subspaces
increase with H inside a space of dimension 2p+1, so the chain is
eventually constant. This proves existence of a stabilization index,
not a bound on it or a method to certify that it has been reached.
Statement (5) says that every eventually invisible vector has zero
extreme coefficient. It is stronger than the corresponding assertion
only for the actual D(0).

Equivalently, let R_p be the set of observation vectors O in V_p* that
occur infinitely often among the O_t. Since V_p* has only 2^(2p+1)
elements, every other observation vector has a last occurrence. Beyond
the largest of those finitely many last occurrences, the span of every
observation tail is exactly span R_p. Thus (5) is equivalent to

    e_-p belongs to span R_p, for every p>=1.          (6)

Only recurrence of a finite certificate spanning the extreme covector
would be sufficient; recurrence of every observation word is unnecessary.
Neither such recurrence nor a closed finite-state update for O_t has
been proved. The times of the finitely many possible dimension changes
are not bounded by their number.

Each true span membership in (5) has a finite certificate, but a finite
window of observations establishes neither its tail quantifier nor an
all-p result. Full observability is unnecessary: invisible vectors whose
extreme coefficient vanishes are allowed. The missing step is a uniform
control of the eventual nullspace despite the cancellations in sections
3 and 4.

## 6. Independent verification

Run:

    uv run python experiments/rule30/singleton-secant-observability/verify.py --write

The checker uses both numbered-rule finite sets and an independently
packed singleton generator, verifies the two secant identities on all
64 neighborhood pairs, checks the matrix realization, and replays
(3)--(4). Its saved receipt is [verification.json](verification.json).
The all-time Rule 90 negative control follows from reflection symmetry:
delta_-1+delta_1 evolves symmetrically, and its center update is the XOR
of equal neighbors, hence is always zero. A finite replay only checks
the implementation of that written argument.

## 7. Initial idempotence fails; common conjugacy leaves only two lifts

The matrix realization in section 2 distinguishes a necessary property of
the actual discrepancy from a restriction on arbitrary linear test vectors.
Write d_i=y_i+x_i at a fixed time. Direct matrix multiplication gives

    M_i^2+M_i = [[0, v_i(1+d_i)], [0, 0]],
    M_i M_j+M_j M_i = [[0, d_i v_j+d_j v_i], [0, 0]].   (7)

Thus all entries are idempotent exactly when support(v) is contained in
support(d). This condition at the initial time is not preserved by the
secant evolution.

**Common-conjugacy classification.** For the initial singleton lag pair,
the matrices M_i are simultaneously conjugate to the displayed diagonal
family diag(y_i,x_i) if and only if v=0 or v=D(0).

**Proof.** Simultaneous conjugacy to diagonal matrices implies pairwise
commutativity. Since d_-p=1, the second identity in (7), with j=-p,
forces v_i=d_i v_-p for every i. Hence v=lambda d with lambda in F_2.
Conversely, put

    U_lambda = [[1, lambda], [0, 1]].

Then U_lambda^(-1)=U_lambda and
U_lambda diag(y_i,x_i) U_lambda^(-1) has upper-right entry lambda d_i.
Both choices therefore give the claimed common conjugacy. The polynomial
matrix update commutes with one fixed simultaneous conjugation, so the
two lifts remain 0 and D(t) at every later time. QED.

In particular, any quantity invariant under common conjugation, including
ranks, determinants, and traces of matrix products, takes the same value
on those two lifts. The classification supplies no additional resource
for recovering their different extreme coefficients from the observer.

**Initial-idempotence counterexample.** Take p=3 and v(0)=delta_-3. Then

    support(D(0)) = {-3,-2,1,2,3},
    support(v(1)) = {-4,-3,-2},
    support(D(1)) = {-4,-3,-1,1,4}.                    (8)

Every initial M_i is idempotent, and the test vector has extreme bit one.
Nevertheless, after one update the matrix at site -2 is
[[0,1],[0,0]], whose square is zero. It is not idempotent. Both actual
center traces agree at times 0 and 1, and the test vector has zero center
output at both times. The initial matrices at -3 and -2 do not commute,
so this does not contradict the common-conjugacy classification.

This refutes preservation of initial idempotence as a shortcut for
restricting the linear test space. Imposing common conjugacy instead
leaves precisely the actual discrepancy and the zero vector; it does
not establish their late observability. The recurrent-covector criterion
(5)--(6) is neither proved nor refuted, and no infinite invisible mode
with a nonzero extreme coefficient follows from this control.

The verifier checks (7) on all eight single matrices and all 64 ordered
pairs, checks the eight conjugation identities, and reproduces (8) using
the actual singleton rows. The true discrepancy provides the positive
control: its matrices remain idempotent across the same update.

## 8. Adjacent commutators do not form a closed state

The common-conjugacy condition in section 7 uses every pair of sites.
A proposed weaker state retains only adjacent commutators, together with
the complete actual background x,y. The following identity and actual
lag-eight control show that this state has no deterministic one-step
update. They do not exclude keeping the full exterior square or additional
history. The catalog duplicate gate covered adjacent minors, exterior
squares, commutators, and Wronskians; the group-word commutator identities
have a different domain from these spatial secant minors.

For any p>=1 and t>=0, retain x(t), y(t)=x(t+p), D=y+x and a test solution
v'=A_t v. Set b_i=1+x_(i+1), c_i=1+y_i and define, over F_2,

    W_(i,j)=D_i v_j+D_j v_i.

These are the upper-right entries of the commutators in (7). In
particular, W_(i,i)=0 and W_(i,j)=W_(j,i).

**Adjacent-minor evolution identity.** At every site i,

    W'_(i,i+1) = W_(i-1,i)
                 + b_(i+1) W_(i-1,i+1)
                 + c_(i+1) W_(i-1,i+2)
                 + (b_i b_(i+1)+c_i) W_(i,i+1)
                 + b_i c_(i+1) W_(i,i+2)
                 + c_i c_(i+1) W_(i+1,i+2).          (9)

**Proof.** Both D and v evolve by the same tridiagonal map (1). Expand
their two products defining W'_(i,i+1). Each pair of input sites a,b
contributes A_(i,a) A_(i+1,b) W_(a,b). The repeated-site terms vanish;
combining the two orientations of the pair (i,i+1) gives its displayed
coefficient. The remaining five terms give (9). This identity holds for
any two solutions of the same tridiagonal system; the same-orbit
coefficients are retained in the control below. QED.

**Adjacent-only closure counterexample.** Take the actual lag p=8 at
time zero and the test vector supported at {-8,-7}. Literal Rule 30 gives

    support(D(0)) = {-8,-7,-4,1,2,8},
    support(v(0)) = {-8,-7},
    support(D(1)) = {-9,-8,-6,-5,-4,-3,1,3,7,8,9},
    support(v(1)) = {-9,-8,-6}.                       (10)

Every initial adjacent minor is zero. After one update the sole nonzero
adjacent minor is W'_(−6,−5)=1. In (9) at i=−6, this value comes solely
from the distance-three minor W_(−7,−4)=1, with c_(−5)=1. The other five
terms vanish. Thus adjacent commutativity can fail at the next time even
though v(0) is contained in D(0) and v(1) is contained in D(1), so every
individual matrix is idempotent at both times.

On exactly the same background, the solution v=0 has the same entire
initial adjacent-minor sequence, namely zero, but its next adjacent-minor
sequence remains zero. This pair refutes every deterministic update based
only on the adjacent minors and the supplied background. Both actual
center words at times zero and one are 11; both test solutions have center
word 00. The control therefore occurs before the observer distinguishes
the actual lag pair, and uses a test vector with the extreme bit −8 set.

The verifier checks (9) for all 4,096 assignments of its four coefficients
and eight input-vector bits, independently replays (10), and compares the
zero solution. This is an exact one-step obstruction, not an infinite
invisible mode or a refutation of (5)--(6). No eventual center period is
excluded or realized by the control.

## 9. The nonlinear lag coordinate has no finite-radius evolution

For finite rows define Phi_p(x)=F^p(x)+x, p>=1, over F_2. This map is
injective: if two inputs have rightmost discrepancy b, left permutivity
places their evolved rightmost discrepancy at b+p. Adding the initial
discrepancy cannot cancel that site or create a later one. Hence

    K_p = Phi_p F Phi_p^(-1)

is well-defined on the finite-row image of Phi_p. Eventual period p at
the center of an F orbit becomes an eventually zero center on the
corresponding K_p orbit. This coordinate change does not preserve the
local Rule 30 dynamics needed to import its constant-tail exclusion.

**All-radius lag-coordinate obstruction.** For every radius R>=0 there
are finite rows x,y for which Phi_1(x) and Phi_1(y) agree on [-R,R], both
have center zero, and K_1(Phi_1(x))_0 differs from K_1(Phi_1(y))_0.
Consequently K_1 has no finite-radius local rule on its finite-row domain.

**Proof.** Choose M>=2 with 2M+1>R, and put

    support(x) = {0},
    support(y) = {-2M,-2M+2,...,2M} minus {0}.

The local rule for Phi_1 is

    Phi_1(a)_i = a_(i-1)+a_(i+1)+a_i a_(i+1),        (11)

which is numbered Rule 210. Since both inputs have no adjacent ones,
the product vanishes, and cancellation of the two shifted alternating
blocks gives

    support(Phi_1(x)) = {-1,1},
    support(Phi_1(y)) = {-1,1,-2M-1,2M+1}.           (12)

The asserted window agreement and zero centers follow. Near the center,
F(x) has word 111 on [-1,1], whereas F(y) has word 101 there.
Thus F(x)_0=1, F^2(x)_0=0 and F(y)_0=F^2(y)_0=0. In particular,

    Phi_1(F(x))_0=1,    Phi_1(F(y))_0=0.             (13)

This proves the claim for every R. QED.

**Supplied-phase limitation.** For any p and z=Phi_p(x), quadratic
polarization of Rule 30 gives the exact identity

    K_p(z)_i = F(z)_i+x_i z_(i+1)+z_i x_(i+1).

In particular, when z_0=0 and the original center C=x_0 is supplied,

    K_p(z)_0 = z_-1+(1+C)z_1.                       (14)

This is the existing gated-discrepancy identity. The two inputs above
have different C, so they do not refute phase-aware center evolution.
Nor do they refute finite-window closure restricted to the actual
singleton lag-image subset: x is the singleton, but y is a different
finite seed. The obstruction concerns all finite inputs and excludes a
local-conjugacy shortcut; it does not establish an eventually zero
K_p center, an invisible actual lag vector, or any period of Rule 30.
The same-orbit and arbitrary-onset requirements in (5)--(6) remain open.
This nonlinear change of row coordinates is distinct from the common
matrix conjugacy in section 7.

The independent checker uses the numbered Rule 30 truth table, checks
(11) against numbered Rule 210 on all eight neighborhoods, and checks
polarization and (14) on all relevant local assignments. It replays
(12)--(13) for M=2,3,8 as finite controls; the all-radius conclusion
comes from the displayed proof, not those three tests. Run

    uv run python experiments/rule30/singleton-secant-observability/verify_lag_coordinate_nonlocality.py --write

The receipt is
[lag_coordinate_nonlocality_verification.json](lag_coordinate_nonlocality_verification.json).

## 10. Controlled polarization and its exact dual span

The two orders in the product secant may be chosen independently at each
space-time gate. This gives additional linear tests while preserving the
actual discrepancy. It does not itself decide the observation quotient
needed for P1. The whole-catalog comparison covered controlled secants,
polarization, divided differences, observability, and matrix gauges; the
closest existing identities are sections 2, 7, and 8 above.

Fix the actual lag pair x(t), y(t)=x(t+p), and D=y+x. For a supplied
binary control theta_i(t), define

    w_i(t) = D_(i+1)(t) e_i* + D_i(t) e_(i+1)*,
    A_t^theta = A_t + sum_i theta_i(t) e_i w_i(t).       (15)

Here e_i is a coordinate vector and e_i* its covector. The controls are
fixed when evaluating a linear test vector; they are not selected as a
function of that test vector. The difference between the two local
polarizations is exactly

    (A_t^theta v)_i+(A_t v)_i
        = theta_i [D_(i+1)v_i+D_i v_(i+1)].            (16)

In particular w_i(D)=0, so every control history has
`A_t^theta D(t)=D(t+1)`.

**Controlled dual-span recurrence.** Fix integers N>=H>=0. On the
finite cone V_s consisting of vectors supported in [-p-s,p+s], let R_s
be the span of all covectors observing site zero at a time
`max(H,s)<=t<=N`, under every subsequent control history. Then

    R_N = span{e_0*},
    R_s = E_s + A_s^* R_(s+1)
          + span{w_i(s): some r in R_(s+1) has r_i=1}, (17)

where `E_s=span{e_0*}` if s>=H and is zero otherwise. Covectors in (17)
are restricted to V_s; i ranges over the output cone V_(s+1), and
`A_s^* r` means pullback of r by A_s.

**Proof.** Pull an observation from time s+1 back through (15). Its
controlled pullback is

    (A_s^theta)^* r = A_s^* r + sum_i theta_i r_i w_i.

Independent choices of the theta_i give exactly the added generators
in (17). Taking spans also permits r to be any linear combination of
later observations. Include the immediate observation when s>=H.
At time N only that immediate observation remains. This proves (17).

If D_0(t)=0 throughout H<=t<=N, induction in (17) gives

    R_s subset {ell: ell(D(s))=0} for every 0<=s<=N.    (18)

Indeed A_s D(s)=D(s+1), each w_i annihilates D(s), and every included
immediate observation vanishes on D(s). Equivalently, two controlled
observations at the same time always differ by a covector annihilating
D(0). Thus control-generated differences can recover relative source
information but supply no nonzero observation of D by themselves.

The all-control symmetry also has an exact matrix form. The controlled
matrix gate is

    M_i' = M_(i-1)+M_i+M_(i+1)
           +(1+theta_i) M_i M_(i+1)+theta_i M_(i+1) M_i. (19)

Its off-diagonal entry is (15); its diagonal entries are the same two
Rule 30 updates for either control. For lambda=0 or1, the families
`M_i=U_lambda diag(y_i,x_i) U_lambda^(-1)` from section 7 commute.
Consequently every product-order choice in (19) preserves both lifts,
with off-diagonal entries respectively zero and D(t). They retain the
identical fixed-lag chronology y(t)=F^p x(t).

For a test vector initially in V_0, its moving extreme coefficient also
satisfies `v_(-p-t)(t)=v_-p(0)` under every control: the newly reached
leftmost site has just the old extreme input, with coefficient one.
The actual extreme value selects lambda=1, but neither its transport
nor common conjugacy establishes a late nonzero center output. Even a
proof that a common nullspace equals span{D(0)} would leave the actual
discrepancy as a possible invisible mode. This does not rule out using
controlled polarization in a stronger observability argument; it locates
the remaining absolute-mode question rather than settling it.

## 11. The next lag leaves an unavoidable quadratic source

To add the actual time-shift relation, put z(t)=x(t+2p) and
`E(t)=z(t)+y(t)=D_p(t+p)`. Direct subtraction of its own secant update
from the update using the pair x,y gives

    E_i' = (A_t E)_i + R_i,
    R_i = E_i(D_(i+1)+E_(i+1)),
    W_i = D_(i+1)E_i+D_i E_(i+1).                     (20)

A polarization change adds theta_i W_i. All quantities in (20) are
evaluated at the current time. Choose theta_i=R_i when W_i=1 and choose
zero when W_i=0. Then the exact forced equation is

    E' = A_t^theta E + S,
    S_i = (1+D_i)(1+D_(i+1)) E_i E_(i+1).             (21)

**Unique local obstruction.** A control can make the residual vanish
unless `(D_i,D_(i+1))=(0,0)` and `(E_i,E_(i+1))=(1,1)`.
To verify this without assuming generic controllability, a nonzero R_i
requires E_i=1. If E_(i+1)=0, it requires D_(i+1)=1 and hence W_i=1.
If E_(i+1)=1, it requires D_(i+1)=0, and then W_i=D_i. The only case
R_i=1, W_i=0 is therefore the one stated. It is exactly S_i=1.

**Mandatory exterior source and its scope.** For every p>=2 and t>=0,
let b=-t-2p be the leftmost occupied site of z(t). Its first two bits
are one, while x and y are zero at both b and b+1. Thus S_b(t)=1.
This uses the retained
[mandatory left-edge pair](../../../docs/rule30/RESULTS-other/RESULTS-duhamel-left-edge-thue-morse.md#2-the-left-edge-source-never-switches-off).
The p=1 front is different: at b=-t-2,

    (D_b,D_(b+1))=(0,1),   (E_b,E_(b+1))=(1,0),

so R_b=W_b=1 and a polarization change removes that residual. No
claim that p=1 has no unavoidable sources elsewhere is made.

At any site where x_i=x_(i+1)=y_i=y_(i+1)=0, the control term in
(15) vanishes and the propagator is exactly Rule 150:

    (A_t^theta v)_i=v_(i-1)+v_i+v_(i+1),
    S_i=E_i E_(i+1).                                  (22)

Thus the exterior source in (21) is the ordinary quadratic Rule 30
source, with no adjustable polarization there. The
[retained Duhamel decomposition](../../../docs/rule30/RESULTS-other/RESULTS-duhamel-left-edge-thue-morse.md#5-rule-30-as-thue-morse-plus-the-remaining-projected-defects)
already evaluates the mandatory front contribution for a global Rule
150 propagator and retains an endogenous residual that can cancel it.
Equation (22) is only an exterior identification: it does not replace
the controlled propagator inside the original pair's cone by Rule 150
or justify importing that closed response for the whole forced system.
No protected center contribution or new cancellation bound is proved.
Under hypothetical eventual p-periodicity, both D_0 and E_0 eventually
vanish; (21) supplies a forced cancellation identity, not a contradiction.

The independent [controlled-polarization checker](verify_controlled_polarization.py)
uses the numbered Rule 30 table for the local secants, both matrix
product orders, common conjugacy, and (20)--(21). It also checks the
p=1 exception and p=2 positive front control on the actual singleton
rows, without a growing-horizon experiment. Its
[receipt](controlled_polarization_verification.json) records the finite
controls and source hashes. The arbitrary-cone dual recurrence and
all-p statements are the written proofs above.

    uv run --offline --no-project python experiments/rule30/singleton-secant-observability/verify_controlled_polarization.py --write

## 12. Fixed-origin persistence: the weaker target and the missing step

Dated 2026-10-04, from an external note; the algebra was re-read and the
finite certificates are replayed by `check_edge_certificates.py`.

**Fixed-origin observation target.** Fix p>0 and keep the original source
interval [-p,p] for the whole argument: x_n=F^n(delta), y_n=F^(n+p)(delta),
d_n=x_n+y_n, V_p=F_2^([-p,p]) of dimension 2p+1, v_p=delta+F^p(delta) with
v_p(-p)=1. With the frozen-pair operator
(L_n v)_i = v_(i-1) + (1+x_n(i+1)) v_i + (1+y_n(i)) v_(i+1) and the
observation rows r_n = e_0^T L_(n-1)...L_0 restricted to V_p,
r_n v_p = c_(n+p)+c_n. Every proposed onset is tested in the same
(2p+1)-dimensional space; a restart at onset T instead admits arbitrary
vectors of F_2^([-T-p,T+p]) and forgets descent from V_p. For T>=0 put
U_T=span{r_n : n>=T}; the chain decreases with at most 2p+1 strict drops
and stabilises at U_infinity, which equals the span of the observation-row
values occurring infinitely often (finitely many values exist; those
occurring finitely often leave every late tail). The exact period-p
exclusion is U_infinity not contained in {r : r v_p=0}; recovering e_(-p)^T
in U_infinity is sufficient and stronger, full observability stronger still.
Quantified over all p>0 this is P1 restated, not a proved premise. Finite
dimension supplies no stabilisation time and no autonomous update of r_n:
the coefficients of L_n are the evolving pair, so neither a stalled
dimension nor a repeated row identifies U_infinity.

**Pullback runs backward in onset.** At time T with R=T+p, for every v
supported on [-R,R], (L_T v)_(-R-1) = v_(-R), since both reference
configurations vanish outside their left support at that input; so
L_T^T e_(-R-1) = e_(-R), and a left-edge certificate at onset T+1 pulls
back to one at onset T with observation times shifted by one. A certificate
at a later onset proves an earlier one; a certificate at onset zero does not
propagate forward. Pulling any restarted certificate to time zero yields a
certificate for the same e_(-p) from observations at global times >= T.
`check_edge_certificates.py` recovers all 240 restarted coordinate
certificates for p = 1..40 at T in {0, 1, 2, 5, 10, 20}, each checked by
forward basis-impulse and backward adjoint propagation against truth-table
and bit-packed orbits, and pulls each back to V_p
(`edge_certificates.json`). For p=2, in coordinates -2..2: r_2 = e_-2,
r_11 + r_12 = e_-2, and r_21 + r_26 = e_-2 (the last by cancelling equal rows
in the pulled-back T=10 certificate); the actual v_2 is (1,1,1,0,1). These
are finite identities and do not improve on the catalog's nonperiodicity
bounds.

**Control.** Rule 90 at p=2 has c_n = c_(n+2) = 0 for n>=1, so every late
observation row pairs to zero with its actual v_p while its source space is
finite-dimensional, its tail spaces stabilise and its left edge advances:
the stabilisation argument cannot be the separating step. What remains is a
Rule-30-specific proof that, for every p, some recurrent observation row
pairs to one with v_p; none is supplied, and one-time recovery does not
imply persistent recovery.

    uv run --offline --no-project python experiments/rule30/singleton-secant-observability/check_edge_certificates.py
