# Exact finite-tail rewrite and a quantified finite exclusion bridge

2026-10-11. Original Rule 30 throughout. The all-onset 0011 coverage lemma
remains open. Neither of the following theorems closes a representative.
Outcome C is accepted and archived; Section 38 records the strengthened
left obstruction and the independent right investigation, which obtained
no all-onset right-dynamical implication.
The 0001 and 0111 routes have not been expanded while 0011 is open.

## 1. The missing quantifier

Let X_t=F^t(delta_0), Y_T=(X_T(1),X_T(2),...), and H_T=(X_0,...,X_T).
Every row has zero exterior. Let w=0011 and G=G_w. The sufficient response
obligation is

    for every T>=0:
      [for every s>=0, X_(T+s)(0)=w[s mod 4]]
      implies [h_T(s)=(1 XOR w[s mod 4])*X_(T+s)(1)
               is eventually periodic].

For a response-certificate class C, the preferred sufficient coverage is

    for every T>=0:
      [H_T is the complete singleton derivation and
       for every s>=0, X_(T+s)(0)=w[s mod 4]]
      implies [there is k>=0 with G^k(Y_T) in C].

The existing closed-prefix families A^r X, 000 A^r X, B^r Y and the
209-block two-domain families belong to such a C. Here A=0100000,
B=1111110; X,Y are the exact caps in ../../../safe-invariant-multi/caps.json.
No result shows that this C covers the histories in the antecedent.

A0={x1 OR x2=1} is closed. Before entry, both masked zero-phase samples
are zero; a trajectory never entering A0 already has periodic response.
After entry its first-column trace is (e,1,1,0), and its masked block is
(e,1,0,0). Thus the only open dynamics branch is eventual periodicity of
e(k)=x1(4k) after entry. Universal A0 entry is not a prerequisite.

## 2. An exact reduction retaining the evolving tail

**Finite-tail rewrite theorem.** For every u in {0,...,127} and every
finite nonnegative integer v, encode the right row as u+128v, with x1
as the low bit and zero exterior. There are explicitly tabulated functions
p_u:{0,...,255}->{0,...,127} and q_u:{0,...,255}->{0,...,15} such that

    G(u+128v) = p_u(v mod 256) + 128*(G(v) XOR q_u(v mod 256)).

The exact autonomous state is (u,v), not u alone. The transition retains
the whole v and applies G to it before the finitely supported correction.
The four emitted masked samples are

    (u mod 2, [(u mod 4)!=0], 0, 0).

Every transition lasts one block, i.e. four physical updates. Iterating
this transition reconstructs the original Rule 30 finite-row trajectory
at every block, including its expanding right support. No independently
chosen incoming word occurs in this reduction.

Proof. For cells j>=12, the four-update cone lies entirely in the initial
tail, and cannot see the external boundary or u. Shifting by seven cells
therefore gives exactly the same output as G(v) at tail cells >=5.
The first eleven outputs depend only on the first fifteen inputs. Hence
the prefix p and discrepancy q depend only on u and the first eight tail
bits, and the discrepancy has support in the first four tail cells.
For each (u,r), evaluate four updates on those fifteen known cells,
shrinking the known region by one cell per update. The eleven survivors
give p and q; the tail's four survivors give the comparison with G(v).
This finite construction proves the identity for every exterior, and in
particular for every finite v of arbitrarily large width. The first two
samples follow from x1'=x1 OR x2 at the first zero-drive step. The other
two masked samples are zero. Applying the identity inductively proves
the trajectory assertion.

For an actual-origin use, retain the decorated state

    (T,k,H_(T+4k),u_k,v_k), u_k+128v_k=Y_(T+4k).

The transition extends the complete H by four actual rows. Its agreement
with the displayed driven rewrite is conditional on the four required
center values. Infinite compatibility is retained in the coverage
antecedent and is not certified by a finite matching prefix.

Inside A0 define the next-change return n=min{j>=1:e_j!=e_0}, if such
j exists. Compose exactly n of the displayed transitions; retain v_n,
the duration 4n, and the concatenation of all n emitted blocks. This is
an exact return rule for the whole finite tail, allowing seed-dependent
durations. If no next change exists, e is constant and the response is
period four. If infinitely many returns exist, this reduction alone gives
no eventual output clock or well-founded rank.

## 3. What the relay fault actually permits

Specializing u to A=2 and B=63 gives the precise mechanism behind the
conditional relay lifting. When the tail's entire one-block masked trace
is 01 for A, or 11 for B, the prefix returns to that relay and q is zero.
All-time commutation requires this condition at every subsequent block,
exactly as in the established relay theorem.

The candidate rank was: a nonzero q strictly decreases the finite-tail
integer G(v) when applied by XOR. It fails, with independently replayed
zero-exterior rows:

| Relay | Finite v | Combined seed | G(v) | p | q | G(v) XOR q |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 7 | 898 | 113 | 98 | 6 | 119 |
| B | 0 | 63 | 2 | 87 | 5 | 7 |

These are the smallest increasing-fault tails for their respective relays
in the complete local table. Their complete one-block combined histories
are respectively (898,1223,3945,4398,15330) and (63,65,227,308,983).
The failed rank loses the accompanying prefix defect p. A valid rank
must control that defect together with the legally evolved tail, or
must use additional singleton-origin and compatibility information.
This is not a counterexample to eventual response periodicity.

## 4. A finite exclusion horizon, quantified over all onsets

**Finite bridge theorem.** Let T>=0 be any singleton onset. Evolve Y_T
under a drive c^* of period four from T onward. Suppose a response
certificate proves h^*(t)=(1 XOR c^*(t))*x1^*(t) is Q-periodic for all
t>=t0, where t0>=T, Q>=1, and 4 divides Q. Then the actual singleton
center cannot agree with c^* at every integer time in

    [T, 2*t0+2*Q].

This quantifies over every T, every certified t0 and Q, and every finite
Y_T with its complete origin derivation. A cap captured at block K with
constant masked block has t0=T+4K,Q=4. Its sufficient compatibility
horizon is therefore 2T+8K+8, inclusive, or T+8K+9 samples from onset.
The theorem does not assert that such a response certificate exists for
every onset.

Proof. Put z_0(t)=c^*(t) and

    z_(-1)(t)=c^*(t+1) XOR c^*(t) XOR h^*(t).

For j>=2 recursively define

    z_(-j)(t)=z_(-(j-1))(t+1)
              XOR (z_(-(j-1))(t) OR z_(-(j-2))(t)).

All these columns have period Q from the same t0, by induction on j.
Rule 30's left-permutive inverse is precisely the displayed recursion.
If the actual center matches through U, determinism gives the actual
right half through U, and the inverse recursion gives

    X_t(-j)=z_(-j)(t) whenever T<=t and t+j<=U.

Set m=t0+Q and U=2m. Both t=m-Q=t0 and t=m satisfy the matching
condition at j=m. Periodicity therefore gives X_(m-Q)(-m)=X_m(-m).
The singleton's left edge is exactly -t at time t: f(0,0,0)=0 and
f(0,0,1)=1 prove this inductively from delta_0. Consequently the first
of these two values is zero and the second is one, a contradiction.
This proves the finite horizon without an induction over sampled onsets.

**Finite-window strengthening.** The response certificate need only prove
Q-periodicity on the finite interval [t0,2*t0+2*Q-1], meaning equality
h^*(t+Q)=h^*(t) for t0<=t<=2*t0+Q-1. No response assertion beyond this
interval is needed. To see this, suppose center matching through U=2m,
m=t0+Q. The inverse columns are defined only on their finite cones.
Induction on j gives z_(-j)(t+Q)=z_(-j)(t) whenever
t>=t0 and t+Q+j<=U: j=0 uses the center drive, j=1 uses the response
equality through U-Q-1, and each subsequent inverse step stays in the
preceding column's stated range. At j=m,t=t0 the required inequality
is equality. The same edge contradiction follows. Eventual response
periodicity and cap capture are sufficient ways to supply this finite
window, but neither is necessary for this direct contradiction.

The two finite examples in finite_bridge.json retain all origin rows at
T=6 and T=20. Their imposed-drive captures are at K=8 and K=59, giving
horizons 84 and 520. The actual center already mismatches at times 12
and 24. Neither imposed evolution is labelled an infinitely compatible
singleton tail or an actual captured right row.

## 5. Explicit remaining obligation

The finite-tail rewrite removes arbitrary input streams from the return
system, and the finite bridge converts any response certificate into
an independently replayable onset refutation. Missing is a liveness
argument: for every decorated, future-compatible singleton state, prove
eventual periodic masked output of this exact unbounded-tail system, or
prove a center mismatch directly. Equivalently, prove the coverage
implication in Section 1 for a sufficient response-certificate class.

A strictly weaker sufficient target, avoiding family entry, is

    for every T>=0:
      [complete H_T and compatible 0011 tail for every s>=0]
      implies [there are t0>=T and Q>=1, 4 dividing Q, such that
               h^*(t+Q)=h^*(t) for every t0<=t<=2*t0+Q-1].

This response-window coverage is also open. A long quiet interval does
not automatically qualify: its endpoint must reach 2*t0+2*Q-1 in the
absolute singleton clock. The explicit affine endpoint is essential.

The relay-fault integer rank is refuted. No replacement rank, normalization
grammar with inductive coverage, or terminal output-clock argument has
been proved. A finite graph of u values cannot supply this missing
argument; successive tail prefixes must come from the displayed evolution
of v. The 209-block theorem remains usable exactly on its original domain.
All three primitive period-four rotation classes remain open here.

Reproduction uses the repository environment:

    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/relay_rewrite.py
    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/finite_bridge.py
    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/verify_coverage.py

## 6. A0-restricted inverse pins and their exact event fault

The unrestricted pinned left-half route in ../../../left-pin-forcing/RESULTS.md
allows both zero-phase responses freely. A0 gives the additional phase-one
pin x_(-1)=0. It is legitimate to investigate this stronger restriction;
it still does not replace the complete origin or future compatibility.

**Seven-column identity.** Suppose the center has tail 0011, the right
trajectory is in A0, and e_k=x1 at its block boundaries. Write e=e_k,
f=e_(k+1),g=e_(k+2). The inverse reconstruction gives these four samples
of each left column at block k:

| Column | Phase 0 | Phase 1 | Phase 2 | Phase 3 |
| --- | --- | --- | --- | --- |
| -1 | e | 0 | 0 | 1 |
| -2 | e | 0 | 0 | 1-f |
| -3 | e | 0 | 1-f | 1-f |
| -4 | e | 1-f | 0 | 1 |
| -5 | 1 XOR e XOR f | 1-f | f | 1-f |
| -6 | e AND f | 1 | 1 | f XOR g |
| -7 | e XOR f | 0 | 1 XOR f XOR g | 1 |

Proof: the first row follows from c(t+1) XOR c(t) XOR h(t).
Apply z_(-j)(t)=z_(-(j-1))(t+1) XOR
(z_(-(j-1))(t) OR z_(-(j-2))(t)) successively for j=2,...,7.
These expressions use only three binary variables; all eight assignments
are independently reconstructed with the inverse of the original truth
table. Radius of the inverse cone and shifting the block origin prove
the identity for every k and arbitrary infinite e sequences. When used
for the singleton, actual-column identification retains H and compatible
future through the relevant inverse cone, as in Section 4.

In particular x_(-7)(4k+3)=1 is forced independently of e. The proposed
extension x_(-7m)(4k+3)=1 for every m>=1 is false already at m=2.
The exact replacement at that first failed layer is

    x_(-14)(4k+3) = 1 XOR Rule30(d3,d2,d1),
    d_i = e_(k+i) XOR e_(k+i+1), i=1,2,3.

Here Rule30(l,c,r)=l XOR(c OR r); the reversed input order is explicit.
Fourteen inverse steps give the formula, verified for all five-bit e
assignments needed by this cone. This is one exact local fault identity,
not an unbounded renormalization theorem for successive seven-cell layers.

An isolated free pulse (0,1,0,0,0) makes the displayed bit zero. More
strongly, the legal finite right seed 94 has e=(0,1,1,0,0) on the first
five blocks and also makes it zero. This keeps the evolving finite tail;
the counterexample is not an arbitrarily replaced incoming stream.

The completion is independently realized in the finite nonsingleton
full row encoded by integer 197148444 on the fixed window [-20,7], with
zero exterior. Its saved full history matches center 0011 through time
20, and has x_(-14)(3)=0. This is a real finite-row counterexample to the
uniform pin claim over the tested cone. It is not delta_0, not an actual
singleton H_T, and not an infinitely compatible period-four tail. No
counterexample to the restricted singleton coverage obligation is asserted.

Constant e=0 and e=1 both have the proposed depth-fourteen pin, explaining
why the two periodic backgrounds do not expose its failure. A corrected
spatial induction must retain the change differences d_i and their legal
right-tail generation; the phase-three pin at depth seven cannot simply
be repeated. Coverage and all three rotation-class exclusions remain open.

Reproduce the added certificate with left_completion.py, then run the
same independent verify_coverage.py above.

## 7. Necessary event deadlines in the absolute singleton clock

**Origin-clock deadline theorem.** Fix any T>=0 with complete singleton
history H_T, and suppose its center is compatible with 0011 for every
future time. Put C=floor((T+7)/4). The imposed right trajectory must enter
A0 at some block J<=C. For every block a>=J, there is a response change
e_i!=e_(i-1) at some i satisfying

    a+1 <= i <= 2a+C.

This is a necessary condition on a hypothetical compatible history, not
a proof that one exists or that its response eventually becomes periodic.
It does not require any closed-prefix family entry.

Proof of entry. If the trajectory stays outside A0 at block boundaries
0,...,C, both masked samples at each of those blocks are zero. Its response
is therefore zero on [T,2T+7], since floor((T+7)/4)=C. The finite bridge
with t0=T,Q=4 contradicts center agreement through 2T+8. Thus entry must
occur by C for an infinitely compatible tail. A0 closure preserves entry.

Proof of the return deadline. Suppose e is constant at every block in
[a,2a+C]. Set t0=T+4a and U=2t0+8. In A0, the four masked samples are
(e,1,0,0). For each t in [t0,2t0+3], a phase-zero comparison h(t+4)=h(t)
uses the two heads e_k and e_(k+1), with

    a <= k <= 2a+floor((T+3)/4) = 2a+C-1.

They agree by the constant-head assumption; the other phases agree by
their fixed samples. This supplies exactly the response window
[t0,2t0+7]. The finite bridge contradicts center agreement through U.
The whole right trajectory through this interval and all singleton rows
in H_T are retained. No independently chosen successor tail is used.

Consequently, if a_0=J and a_n is the nth later change index, then all
a_n must exist and

    a_(n+1) <= 2a_n+C,
    a_n <= 2^n(J+C)-C.

The number of changes by block K>=J is therefore at least
floor(log2((K+C)/(J+C))). Here C>=1, so the denominator is positive.
This lower bound follows by induction on event number. An indefinitely
quiet tail, a finite event budget, or a return gap exceeding this exact
deadline would close this hypothetical branch. No such budget or gap
theorem has been proved for every decorated singleton state.

The T term is essential. A constant interval [a,2a+C-1] can fail its last
required phase-zero comparison: choose e_(2a+C) opposite to the preceding
constant value. The failed comparison occurs at T+4(2a+C-1), which lies
in [t0,2t0+3]. The saved controls test all four residues of T modulo four,
including onsets 6 and 20, and reject this shortened interval. Their e
streams are explicitly synthetic inverse-cone controls, not the actual
right responses of the separately saved singleton histories. They
validate the clock algebra; the displayed proof gives the all-T statement.

## 8. The next spatial fault needs an absolute head bit

**Depth-twenty-one identity.** Under the same A0-restricted inverse
completion, set a=e_(k+1), b=d1, c=d2, d=d3, f=d4, with
d_i=e_(k+i) XOR e_(k+i+1). Then

    x_(-21)(4k+3) = 1 XOR f(1 XOR c) XOR bd(c XOR f)
                     XOR a[bc XOR d(1 XOR b XOR cf)].

Juxtaposition denotes Boolean AND. The original inverse truth table
checks the displayed identity on every one of the 128 seven-bit e words
in the cone. Only e_(k+1),...,e_(k+5) are essential. In variables
(a,b,c,d,f), the algebraic normal form has monomial masks
0,7,9,11,14,16,20,26,29, with the first variable as the low bit.
These finite truth tables are exhaustive Boolean identities, so locality
and block shifting prove the formula for every k and every infinite e
stream. Singleton identification still requires its full history and
center agreement throughout the inverse cone.

The proposed continuation of Section 6,

    x_(-21)(4k+3) = 1 XOR Rule30^2(d5,d4,d3,d2,d1),

is false. Rule30^2 here means two updates on the reversed five-cell word,
taking the central survivor. It disagrees on 64 of the 128 assignments.
The unchanged legal finite seed 94 gives output 1 and candidate output 0;
seed 7 is another saved finite witness. More fundamentally, 48 assignments
change the actual output under simultaneous complementation of every e
bit, which leaves every d_i unchanged.

This dependence is realized by two legal finite right seeds:

| Seed | First seven e heads | First six change differences | x_(-21)(3) |
| --- | --- | --- | ---: |
| 38 | 0000111 | 000100 | 1 |
| 59 | 1111000 | 000100 | 0 |

Their complete evolving right rows are saved. Each inverse completion is
also independently realized by a finite nonsingleton full row with zero
exterior on an initial window starting at -28; every row through time 28
is saved and agrees with center 0011 on that finite interval. Thus no
function of those six local change differences alone gives this spatial
bit, even on the legal finite-tail domain. A spatial induction must carry
the absolute head information or both adjacent inverse columns as well.
This is not an obstruction to ranks that retain the whole right row and H.

The two complete response streams are not claimed to be complements.
Seed 38 reaches Y state 1405 at block 5; seed 59 reaches Y state 5501 at
block 25, with response retriggers before capture. Their head complementation
first fails at block 11. These certified captures reject the attempted
all-time extension of the local pair witness. All witnesses remain
nonsingleton, and no infinite compatible center tail is asserted.

The new artifact is origin_events.json, independently checked by
verify_origin_events.py against the numbered Rule 30 truth table. Ten
substantive negative controls reject altered inverse outputs, a discarded
absolute-head term, illegal tail evolution, a changed full-row witness,
forged capture, false infinite compatibility, false stream extension,
an altered singleton origin, and both shortened response-window claims.

    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/origin_events.py
    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/verify_origin_events.py

Neither the necessary event deadlines nor the next exact spatial fault
supplies the missing rank/coverage implication in Section 5. All three
representatives remain open, and the original_returns theorem is unchanged.

## 9. Challenge of the representation and of the closure target

The objective remains the all-onset singleton exclusions for 0011, then
0001 with K union {0001} and retriggers, then 0111 with pumped C_m and
conditional commutation. All three mathematical coverage proofs,
reproducible certificates and independent negative controls remain required.
The obstruction is an unsolved coverage implication, not a proved
impossibility, conditional impossibility of the goal, or established
resource limit. Confidence 10/10 applies to the narrower statement that
the six local differences cannot determine the depth-21 bit on all legal
finite seeds: the independently replayed 38/59 pair proves this. That
statement supplies no confidence rating against the original goal.

The explicit objection is: if a universal finite-tail spatial induction
represents its next depth-21 bit by a function of only those six local
differences, it cannot be correct. Its premises are that particular
representation and that domain. Retaining absolute heads defeats the
representation premise. Restricting a lemma to actually singleton-derived,
infinitely compatible states would require checking whether its witnesses
belong to that domain; the nonsingleton witnesses do not. Neither response
licenses dropping full H_T or legal-tail evolution. The independent
remaining obligation is progress/termination on the complete decorated
singleton domain, and the other two representatives are still unclosed.

**Paired-stream transition theorem.** Let R_k,C_k be the four temporal
samples of adjacent inverse columns, with R on the right. The next column
has block

    N_k = (C_(k,1),C_(k,2),C_(k,3),C_(k+1,0)) XOR (C_k OR R_k),
    (R,C) -> (C,N).

OR and XOR act componentwise. Each component is the unique original-rule
inverse of output C(t+1) at center C(t) and right neighbor R(t). Checking
the 512 choices R_k,C_k in {0,1}^4 and C_(k+1,0) in {0,1} proves the local
identity; applying it to all k proves the stream identity at every depth.
Both complete streams, including the absolute head, are retained. This
is not an autonomous machine with 256 states: C_(k+1,0) belongs to the
evolving complete stream, not an independent input that can be chosen
again at each depth. No terminal-clock theorem is obtained from finiteness
of its local alphabet.

The first candidate invariant, that two adjacent columns never both have
zero four-sample blocks, is false. Seed 94 has e_0=0,e_1=1, so the exact
seven-column table already gives columns -2 and -3 both equal to 0000 at
block zero. The registered depth-128 check finds first zero pairs
(rightmost depth is j-1, leftmost is j):

| Legal seed | First (j,k) | Checked zero pairs | Largest checked zero run |
| ---: | --- | ---: | ---: |
| 7 | (3,10) | 15 | 6 |
| 38 | (3,3) | 1 | 2 |
| 59 | (3,10) | 14 | 5 |
| 94 | (3,0) | 16 | 4 |

Each certificate retains all 257 driven right rows, all 65 heads and a
finite nonsingleton full-row realization with zero exterior, replayed
through all 129 rows of center agreement to time 128. The zero pairs are
therefore legal finite-tail witnesses. The largest zero runs are bounded
measurements only; they are neither upper bounds at arbitrary depth nor
singleton counterexamples. A replacement spatial argument must exclude
an entire origin-compatible zero exterior, rather than each local zero
pair or each missing pin.

**All-phase finite-window endpoint theorem.** In A0 let

    t0 = T+4a+r,  0<=r<=3,  a>=J,  Q=4q,  q>=1,
    A = a+[r>0],
    B = 2a+q+floor((T+2r-1)/4).

The masked response is Q-periodic on [t0,2t0+2Q-1] if and only if

    e_k = e_(k+q) for every A<=k<=B.

Equivalently the finite head word e_A,...,e_(B+q) has period q. Under that
condition, singleton center agreement through U=2t0+2Q is impossible.
No eventual periodicity, constant-head interval or family entry is needed.

Proof. Periodicity of that response interval means the comparisons
h(t)=h(t+Q) for t0<=t<=2t0+Q-1. Since Q is divisible by four, its three
fixed phases agree automatically. The phase-zero times are exactly
t=T+4k with A<=k<=B. Taking the first ceiling and last floor gives the
displayed endpoints. Their comparisons are precisely e_k=e_(k+q).
The unchanged finite bridge then supplies the contradiction. Its inverse
cone has depth m=t0+Q and compares times t0 and t0+Q at column -m.
The singleton edge gives bits zero and one at these two absolute times.
As before this identification retains the complete H_T and center
agreement through the whole cone.

The last required head e_(B+q) cannot be dropped: flip only this head of
a q-periodic word. The comparison at T+4B then fails inside the required
interval. The independent checker validates 240 cases covering all four
r and all residues of T, with T in {0,1,2,3,6,20}, a in {0,1} and
q in {1,2,3,7,9}. These examples are synthetic inverse-cone controls;
the arithmetic argument proves the all-T,r,q statement.

Nonconstant windows actually occur in legal finite-tail evolution:

| Seed | T used for clock | a | q | Response onset t0 | Sufficient center horizon U |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | 3 | 5 | 9 | 23 | 118 |
| 94 | 0 | 5 | 7 | 20 | 96 |

Both pass the q-periodic comparisons and fail the q=1 comparisons at the
same start. They start before the saved cap captures at blocks 26 and 48,
respectively. Seed 7 is exactly the actual singleton right row at T=3,
with full H_3 saved, but its actual center already mismatches at time 3.
Seed 94 is not asserted to be a singleton right row. These are positive
controls for a weaker response certificate, not new singleton exclusions
or any infinite-compatibility assertion.

**Free-stream obstruction theorem.** Even the paired-stream identity,
A0 structural pins and all the necessary change deadlines do not force
an adequate response window on arbitrary incoming streams. Choose

    e_k = popcount(k) mod 2,  h(T+4k,...,T+4k+3)=(e_k,1,0,0).

For every T>=5 this synthetic stream has no adequate bridge window for
any t0>=T and any positive Q divisible by four, including unaligned
t0. It supplies all adjacent inverse columns by the exact recurrence and
meets the change deadlines with J=0. It is not asserted to be generated
by a legal finite right tail or to have a singleton origin.

Proof of the no-window claim. The Thue-Morse word defined by
e_(2n)=e_n, e_(2n+1)=1 XOR e_n has no factor of length 2q+1 with period q.
Here is a self-contained descent. It has no equal triple, since every
three consecutive positions contain an opposite aligned pair. It has
no alternating factor of length five: at either starting parity such
a factor would force three consecutive parent bits to agree. An odd
period-q overlap with q>=3 forces every adjacent pair in its length
2q+1 interval to be opposite. Indeed an adjacent pair and its period-q
translate have opposite alignment parity, so one is an aligned pair;
the period equalities transfer its opposition to the other. The whole
interval would alternate, contradicting the length-five fact. q=1 is
excluded by the equal-triple fact. For even q, sample the overlap's
starting parity. The 2q+1 positions yield q+1 sampled positions with
period q/2. The dyadic identities give a shorter overlap in e, up to
complementation. Repeated division eventually reaches an impossible
odd period. Thus no such overlap exists at any location.

This also checks the applicable hypotheses of the published morphism
result: the binary Latin square has rows 01 and 10 and first column 0,1;
its fixed point starting at zero is precisely our e. See Theorem 1 in
[Tompkins, Latin Square Thue-Morse Sequences are Overlap-Free (2007)](https://dmtcs.episciences.org/400/pdf).
No theorem about original Rule 30 is being inferred from that result.

The required head interval in the endpoint theorem has length

    (B+q)-A+1 = a+2q+floor((T+2r-1)/4)-[r>0]+1.

For T>=5 this is greater than 2q for every a>=0 and every r. An adequate
response window would therefore give an overlap in e, a contradiction.
The absence of an equal triple also gives a change by a+2<=2a+C with
C=floor((T+7)/4)>=3, so every necessary deadline is satisfied. A0 entry
is stipulated at block zero for this free-stream control. The registered
bounded check independently constructs 512 bits by morphism iteration,
rejects 16,384 overlaps and saves 8,448 failed windows at T=6. The descent
proof, rather than that census, establishes the infinite free-stream claim.

The consequential revisable assumptions are therefore:

1. A difference-only summary is sufficient. This was a design choice,
   disproved on legal finite seeds. Retaining both full adjacent streams
   removes the collision, at the cost of an unbounded stream state and a
   new induction obligation. Its local mechanism is decisively checked
   on all 512 assignments; the proposed zero-pair invariant is rejected.
2. Progress must mean eventual constancy or closed-cap entry. This was a
   sufficient proof target, not a requirement. The all-phase finite word
   comparisons permit q>1, nonconstant transient certificates. The cost
   is an unbounded period/start search; seed 7 and 94 show that reducing
   this target back to q=1 loses actual windows.
3. A spatial induction should work for every free A0 stream or every
   legal finite seed. This is a stronger domain choice, not a requirement.
   Restricting it to complete singleton origins plus infinite center
   compatibility may remove counterexamples. Both restrictions must be
   proved to survive transitions. Free-stream substitution would violate
   the original requirement; it is used here only as a negative control.
   The overlap-free stream decisively rejects structural/deadline-only
   coverage. No singleton counterexample rejects the restricted route.

The best surviving candidate retains exact origin equations rather than
a forced bit. Write z_j(s)=X_(T+s)(-j), with z_0(s)=0011[s mod 4], and
z_1(s)=z_0(s+1) XOR z_0(s) XOR h(T+s). Propagate both adjacent streams
by the proved inverse recurrence. At the onset impose every origin bit:

    z_j(0)=X_T(-j) for 1<=j<=T,
    z_j(0)=0 for every j>T.

All X_T bits come from the saved complete H_T. The legal right heads
are generated from Y_T and the exact evolving (u,v) rewrite, never chosen
independently. An increasing finite-cone implementation can stop either
at an origin-equation mismatch (a direct contradiction) or at a proved
head window with the displayed clock endpoints. It retains the complete
right rows, both full inverse cones and all prefix defects; a local zero
pair is allowed. This escapes the six-difference and zero-pair objections
without changing any original requirement.

The exact unsolved claim is termination of this construction on every
hypothetically infinitely compatible singleton onset. Proving it requires
a well-founded rank or a direct induction that respects both the origin
equations and the legal right evolution; no such rank is claimed here.
The free-stream theorem shows why structural preservation and event
deadlines alone cannot discharge progress. No bounded experiment is
promoted to that universal termination theorem.

Reproduce this challenge and its independent original-rule checks with:

    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/stream_challenge.py
    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/verify_stream_challenge.py

The independent checker rejects twelve additional mutations, including
discarding the next stream head, a false finite autonomous machine,
illegal right evolution, altered full histories, false zero witnesses,
short endpoints, altered origin/morphism bits and false domain promotion.
All three representatives remain open. The original_returns 209-block
theorem retains its original domain and supplies no singleton coverage.

## 10. Exact origin defects and legal birth resets

The finite-origin reduction is already proved in
`r30-dac-unique-left-completion` and
`r30-frs-sustain-time-left-completion-reduction`, with implementations in
`experiments/rule30/finite-row-sustain/extremal_rows.py`. The current
work reuses that reduction and validates its specialization to full
singleton histories; it does not claim a new liveness theorem from it.

For an onset T and finite horizon N, drive the complete actual right seed
Y_T by c(s)=0011[s mod 4]. Starting with this full legal right quadrant,
compute its unique inverse left columns z_j(s) on s+j<=N. Define

    delta_0 = X_T(0) XOR c(0),
    delta_j = z_j(0) XOR X_T(-j),  1<=j<=N,
    epsilon_j = X_(T+j)(0) XOR c(j),  0<=j<=N.

**Exact origin-defect reduction (existing completion specialized).** For
every n<=N, delta_0,...,delta_n are all zero if and only if
epsilon_0,...,epsilon_n are all zero. In particular the first nonzero
indices agree, including index zero. This is an all-T statement about
finite matching prefixes, not a bound on the location of the first defect.

Necessity follows by inverse uniqueness on a matching actual cone.
For sufficiency, the completed left initial bits through depth n, the
initial center and the entire right initial row agree with X_T throughout
the initial dependency cone [-n,n]. The inverse construction and driven
right quadrant satisfy every original-rule equation in the corresponding
finite cone. Forward determinism therefore reproduces the actual center
through n. This proves both directions while retaining all H_T and all
right rows; no freshly chosen boundary input is introduced.

The reduction is triangular, not a componentwise equality delta=epsilon.
After the first defect, the imposed right evolution need not equal the
actual right evolution, and later errors interact with earlier defects.
The retained complete singleton controls give first inverse defects at
(T,j)=(3,0),(6,6),(20,4). At T=6 the two full error vectors already differ
at j=7; at T=20 they differ at j=5. These reject replacing the entire
prefix defect vector by an independently copied center-error vector.
Origin-defect completeness by itself merely reexpresses the missing
termination claim; it does not establish progress toward a first defect.

The local birth reset below is inherited from the exact change law in
`../RESULTS.md` section 2 and `../fundamentals/RESULTS.md` section 1.
The present use adds its consequence for the free-stream control and
combines it with singleton onset deadlines; it is not a new reset law.

**Legal birth-reset theorem.** Let R_k be any original-rule right trajectory
under 0011, in A0 at block k, and write e_k=R_k mod 2. If
e_k=0,e_(k+1)=1, then

    R_(k+1) mod 8 = 7,
    e_(k+2) = 1.

Consequently the head word 010 is impossible on any legal A0 trajectory,
including infinite initial tails. This restricts actual legal responses;
it is stronger than merely labelling an arbitrary e stream as A0.

Proof. Write the first five cells at block k as (a,b,c,d,f), and
D=d OR f. Direct four-step original-rule algebra on A0 gives

    e_(k+1) = c AND D                    if a=0 (then b=1),
    e_(k+1) = b OR c OR (1 XOR D)        if a=1.

A birth therefore starts with a=0,b=c=1,D=1. At the first three updates,
the first cells have the following forced values:

    time 1: (1,1,0,0),
    time 2: (1,0,1, *),
    time 3: (0,0,1, *),
    time 4: (1,1,1, *).

Each row follows immediately from l XOR (center OR right), independent
of all starred cells and all farther cells. Thus the birth resets the
first three cells to 111. At the next block its head remains one by the
a=1,b=1 branch of the displayed head law. The independent numbered truth
table checks all 384 A0 assignments in the nine-cell/eight-update cone,
including all 48 birth assignments. Radius eight makes this exhaustive
finite check valid for arbitrary finite or infinite exterior tails.

In particular, the earlier synthetic Thue-Morse free-stream control is
now proved inadmissible as a legal A0 response: its heads at indices
3,4,5 are 010. Its unrestricted no-window theorem remains correct, but
it is not a counterexample in the required legal-tail domain.

**All-onset birth-return reduction.** Suppose a complete singleton H_T is
infinitely compatible with 0011, and set C=floor((T+7)/4). The previously
proved deadline theorem supplies A0 entry at J<=C and infinitely many
head changes. There must therefore be infinitely many births, each
entering the exact return set

    R = { r finite : r mod 8 = 7 }.

The first birth-reset block b obeys b<=4J+3C<=7C. If e_J=0, the first
change is a birth by 2J+C. If e_J=1, the first change is a death at
d<=2J+C, and the next change is a birth by 2d+C. Every later birth-reset
b has a subsequent birth-reset b' with

    b+3 <= b' <= 4b+3C.

The lower bound uses the birth-reset theorem's additional one block and
the intervening death; the upper bound applies the change deadline first
at b and then at that death. No claim that b'-b is at least seven is made.
All rows in these returns are the actual complete legally driven rows
under the hypothetical center agreement; the complete H and previous
prefix defects are carried forward. Thus entry into this return set is
proved for every hypothetical onset, although termination of its return
operator is not. This is a quantified reduction, not an exclusion.

The concrete remaining return operator is: from a complete state r mod 8=7,
iterate the exact original G until the first head zero, then until the next
head one, retaining every intervening full row. The birth-reset theorem
proves that any resulting return is again in R. If either stage never
finishes, the head becomes constant and the finite bridge contradicts
infinite singleton compatibility. If a return misses its displayed
origin-clock deadline, the same bridge gives a finite contradiction.
What is missing is a rank or induction excluding indefinitely recurring
on-time returns while every origin constraint still holds. The 209-block
original_returns theorem does not cover this entire return set.

## 11. Larger zero strips and simple birth clocks still do not supply a rank

The proposed strengthening of the failed zero-pair invariant forbade
seven adjacent inverse columns all equal to 0000 in one temporal block.
The free-A0 test rejects it at depths 22..28 for e-prefix 01010011. Filtering
out 010 still rejects it at depths 26..32 for prefix 011001100. Those free
words do not themselves establish a legal-tail witness. A bounded legal
search over all 49,152 A0 seeds of width at most sixteen found none through
inverse depth 56, and direct complete legal SAT cones at last depths
32,40,56,80 returned exploratory UNSAT. None of these is coverage evidence.

An existing, independently replayed sustain witness decisively rejects the
legal invariant at a larger depth:

    initial support [-86,86], center 0011 through time 100,
    full initial integer 25504588778649181192954482441400810307941849,
    legal finite right seed 164819541944032075, in A0,
    inverse columns -90,...,-96 all zero at times 0,...,3.

This is the recorded W=86, phase-zero witness in
`experiments/rule30/finite-row-sustain/generated/sustain_state.json`.
Its complete actual rows and complete driven right rows through time 104
are retained and independently replayed. The first actual center mismatch
and first inverse initial defect both occur at 101. It is a finite
nonsingleton witness, not a singleton orbit or an infinite compatible tail.
The deeper duplicate SAT query at j=128 was terminated without an answer;
it is not used as evidence. The witness rejects this fixed seven-column
bound, not every conceivable larger or state-dependent zero-gap bound.

**Zero-rectangle diagnostic.** For original Rule 30, a strip of width w>=2
zero at times 0,...,m is equivalent to an initial zero interval extended
by m on both sides. Indeed two consecutive all-zero strips force both
exterior neighbor cells at the earlier time to be zero: at the left edge
the output is the left neighbor, and at the right edge it is the right
neighbor. Repeating this argument expands the strip backwards in time.
The converse is finite-cone locality. The seven-column/four-time rectangle
is therefore an initial thirteen-zero run. Width one is excluded from
this argument: the initial pattern 101 has center zero at both times zero
and one, without either exterior neighbor being zero.

The birth reset does not imply an early permanent latch or a seven-block
birth clock. The independently replayed finite legal examples are:

| Right seed | Saved head prefix | Consequence |
| ---: | --- | --- |
| 48118 | 011101111111 | A triggered three-one run can end; it is not a permanent latch. |
| 1019926 | 011101111111 | Consecutive births can be four blocks apart. |
| 516771702 | 011111011111 | Consecutive births can be six blocks apart. |
| 7621288510 | 011000001100 | A seven-block birth gap is a legal positive control. |

Each case retains all 45 driven rows through time 44 and a finite
nonsingleton full-row realization matching center 0011 through time 40.
Every evolving tail is complete. The SAT observations about the excluded
prefix 011001100 and birth gaps three and five remain explicitly
unverified UNSAT observations, not proved constraints.

Reproduce these certificates and their independent checks with:

    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/origin_defects.py
    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/verify_origin_defects.py

The new state reduction preserves origin constraints and legal birth resets
for every onset. Universal progress remains unproved: no return rank is
claimed, no representative is closed, and the original_returns theorem
and all unrelated work remain unchanged.

## 12. Prefix offsets fail; the actual outgoing drive removes the XOR fault

The fixed objective is still all-onset singleton exclusion of 0011,
followed by 0001 and 0111 with their original coverage requirements.
The precise unsolved claim is termination of the complete origin-aware
birth-return construction, or another proof of a sufficient response
window or direct contradiction, for every hypothetically infinitely
compatible T. The evidence proves limitations of several representations;
it proves no impossibility of this goal and establishes no resource lower
bound. The strongest new obstruction below is a proved impossibility of
one *specified normalization inequality* on all legal finite A0 rows.
Confidence 10/10 applies to that inequality's impossibility: two separately
replayed original-rule edges give incompatible requirements. It supplies
no confidence estimate that the singleton goal itself is unachievable.

### The exact objection and its hypotheses

**Prefix-offset normalization is impossible.** There are no function
psi:{u in 0..127: u mod4!=0}->R and scalar lambda>0 satisfying

    psi(p_u(v mod256)) + lambda*(G(v) XOR q_u(v mod256))
       <= psi(u) + lambda*G(v)

for every such u and every finite nonnegative integer v. This was a
proposed repair of the increasing tail fault, comparing the correction
with its unfaulted recursive baseline. It is not itself a whole-orbit rank.

The complete local search found no increasing self-loop, so that cheapest
test did not reject the potential. Its full difference-constraint graph
has 96 vertices and 24,576 independently witnessed edges. A positive
two-edge cycle does reject it:

| u | v | p | q | G(v) | Corrected tail | Increment |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 125 | 2 | 87 | 12 | 34 | 46 | 12 |
| 87 | 7 | 125 | 14 | 113 | 127 | 14 |

The inequalities require psi(125)-psi(87)>=12*lambda and
psi(87)-psi(125)>=14*lambda. Adding gives 0>=26*lambda, impossible.
The combined finite seeds are 381 and 983, with full one-block rows

    381, 773, 1421, 3284, 5975;
    983, 1105, 3803, 4680, 16381.

Both edges are legal zero-exterior evolutions. They are not consecutive
edges of a single orbit: the first outgoing full tail is 46, whereas the
second incoming tail is 7. The contradiction needs the inequality for
all finite tails with a single prefix-only psi. No theorem here excludes
a potential depending on the full tail, event history, or complete H_T.
The same two edges also reject replacing lambda*w by any single strictly
increasing real function Phi(w): adding the required inequalities gives
0>=(Phi(46)-Phi(34))+(Phi(127)-Phi(113))>0. A merely nondecreasing Phi,
or a different tail function for each prefix, is not rejected by that
corollary.
Neither edge is asserted to belong to the infinitely compatible singleton
domain. Removing that universal-domain premise also defeats the objection;
it requires proving the restricted domain is preserved, not dropping it.

### Revisable assumptions and the concrete alternative

Two assumptions matter for this attempt. First, prefix defects were to be
paid for by a fixed additive prefix offset while the remaining dynamics
used the same inner drive G. This is a design choice, not a requirement.
The displayed cycle decisively rejects this choice on the stated domain.
Retaining full history can avoid the two-edge cancellation, but requires
a history-dependent nonnegative rank and a proof on every onset.

Second, peeling a prefix was implicitly allowed to leave a fixed repeating
boundary word on the inner tail. Periodicity of the top center is required
in the contradiction antecedent; periodicity of each internal boundary is
an unproved belief. The workaround is to emit and retain the entire actual
internal schedule. It has no new oracle and violates no original
requirement. The cost is a coupled controller hierarchy whose drive
alphabet is finite but whose full schedule is unbounded. Treating its
letters as independently selectable would violate legal-tail evolution.
The minimal seed-14 two-block check below rejects premature repetition.

**Exact outgoing-drive factorization.** For every prefix length m>=1,
four-bit chronological drive alpha, m-bit prefix u, and full finite tail v,
there are local p and beta such that

    G_alpha(u+2^m*v) = p + 2^m*G_beta(v),
    beta(t) = x_m(t),  t=0,1,2,3.

Here x is the actual alpha-driven row, p is its final m-cell prefix,
and beta is the terminal prefix cell at the four input times. The
prefix p needs only the first four tail bits; beta needs only the first
three. There is no XOR fault on the complete inner row.

Proof. At each physical step, every cell of the suffix has exactly its
original right and center neighbors; its first cell has actual left
neighbor x_m(t). Therefore restriction to the suffix obeys the original
half-line update driven by beta(t). Four iterations prove literal suffix
equality, including all high bits and the zero exterior. Radius-four
locality proves the stated dependence of p, and radius three proves the
dependence of beta. This is the standard causal peeling identity already
used at 0111 in `../../../bare-wall-return/RESULTS.md`, applied here to
the actual varying drive. No general settling theorem follows from it.
The independent checker exhausts all 34,816 alpha,u,r cones at m=3,7;
these certificates validate the local mechanism, while the restriction
argument proves arbitrary m, widths and compositions.

For a birth input in A0 the near prefix is u=6, written 011 in low-cell-first
order, and v mod4!=0. The exact reset and twelve complete local exterior
cases give

    G_0011(6+8v) = 7 + 8*G_1011(v).

This challenges the failed fixed-drive normalization: the full tail is
updated under its actual outgoing word instead of G_0011 followed by a
fault. It reduces the initial tail width by three but changes the future
boundary schedule, so width alone is not a valid inductive measure.

The strongest surviving construction retains a coupled controller at
each peeled prefix. At block k, write y_(j,k)=Y_(T+4k)>>m*j,
u_(j,k)=y_(j,k) mod2^m, and y_(j+1,k)=y_(j,k)>>m. The top input word
is alpha_(0,k)=0011. Each actual prefix emits alpha_(j+1,k)=beta_(j,k)
from its four intervening rows, and

    y_(j,k+1) = p_(j,k) + 2^m*G_(alpha_(j+1,k))(y_(j+1,k)).

At every finite block the entire active row is finite; retain its complete
controller words and all zero-exterior cells. Reconstructing all prefixes
and tails returns the exact original right row. Carry the complete H and
every inverse-origin defect alongside it; all their matching-prefix
equations remain the same. Any proposed rank must account for both the
reduced seed and the generated internal schedule, and preserve the origin
clock bounds on birth returns. Independent drive replacement is never
permitted. This escapes the prefix-offset obstruction because it has no
same-drive tail correction to which that inequality applies.

### Decisive attack and actual advance

**A birth's outgoing word cannot be repeated without proof.** The smallest
finite A0 birth seed is 14=6+8*1. Its actual eight-update right rows are

    14,19,61,68,239,289,1011,1052,3623.

The two emitted three-cell boundary words are respectively 1011 and
1001. The complete inner seed 1 first becomes 29. At the second block,
G_1001(29)=452 is the actual suffix of 3623; incorrectly repeating 1011
gives G_1011(29)=454. Thus the shorter-seed induction under a stationary
internal drive fails before its second block. Both words belong to
different phases of least-period-four drive classes; no unproved 0111
or 0001 exclusion is invoked to discharge their changing schedule.

The repaired construction retains each actual word. It is independently
replayed for sixteen blocks on seed 14 and for both m=3,7 on the complete
singleton origins T=6,20. Every control saves all 65 full right rows and
80 inner rows including shared endpoints. The singleton controls retain
full H through T+64, every inverse column and every initial origin defect.
Their first actual center mismatches and inverse defects remain 6 and 4;
after those times the actual singleton and hypothetical driven right
histories are explicitly different objects. No infinite compatibility is
claimed from this bounded replay.

The result establishes an exact representation without XOR faults and
rejects all fixed prefix offsets in the specified normalization, plus
the simplest fixed-internal-drive induction. A proof that the complete
coupled schedules and origin constraints cannot permit infinitely many
on-time birth returns remains missing. The controller's finite alphabet
does not supply that proof. All three representatives remain open, and
the original_returns 209-block theorem is unchanged on its original
two-domain family.

Reproduction:

    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/outgoing_drive.py
    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/verify_outgoing_drive.py

The nine new independent negative controls reject an altered outgoing
phase, an increase relabelled as descent, distinct graph edges promoted
to one orbit, premature drive repetition, high-tail truncation, discarded
prefix defects, changed H, suppressed origin equations, and finite
replay promoted to infinite compatibility.

## 13. Challenging the representation: exact left-core entry rank

### Obstruction and revisable assumptions

The goal remains all-onset singleton exclusions of 0011, then 0001 and
0111, with complete histories, legal full tails, mathematical coverage,
certificates and independent negative controls. No representative is
closed. The precise missing theorem is liveness or contradiction for
every infinitely compatible singleton onset, not a lack of additional
bounded examples. Confidence **10/10 that this implication has not been
proved in these artifacts**: every final representative-closure flag is
false, and the available positive theorems explicitly retain hypotheses
which are not yet discharged. This rates the documented proof gap, not
an impossibility of the goal. No proved or conditional impossibility of
the requested exclusions is known here; no resource bound is being
offered as a mathematical obstruction.

The strongest proved objection from Section 12 is the explicit claim:
no fixed prefix-only psi and positive lambda satisfy the stated
same-drive fault-normalization inequality on *every* finite A0 row.
Its premises include that precise seven-cell decomposition, the
unrestricted A0 domain, and comparison against the same G_0011 on the
inner row. Summing its two separately legal edges gives 0>=26lambda.
Changing the rank's state dependence, restricting to a proved compatible
origin domain, or changing the representation removes a necessary
premise. It is not an objection to every admissible proof. The two edges
are not asserted to be a single trajectory. Its exact hypotheses apply
to that normalization only, so no theorem makes the original goal
impossible. The failed relay integer descent and repeated-column pin
remain separate negative results after abandoning that normalization.

Three consequential choices can be changed without changing the goal.
First, seeking progress exclusively on the expanding right row is a
design choice. Complete singleton agreement also constrains the finite
left row. Tracking its exact core gives a different rank, at the cost of
carrying two full half-lines and checking their phase-zero head equality.
The smallest decisive check is the four-bit left guard derived below.
Second, core length was a plausible decreasing measure, not a required
invariant. It actually increases by two at every accepted nonempty macro.
Counting specified defects instead removes this objection; a positive
accepting path or incorrect potential would reject that workaround.
Third, proving mortality for *every* finite guarded left core is only a
sufficient strengthening, not an original requirement. If its zero-defect
language is hard, the replacement may retain complete H and lawful right
births on the smaller coupled domain. This costs a joint progress proof.
The finite paired controls below reject immediate head constancy even
after using lawful right evolution, but none is a singleton counterexample
or an infinitely compatible tail. None of these workarounds violates an
original constraint; substituting independent incoming letters would.

### Exact mechanism and mathematical coverage

**A0-strengthened left guard.** Write L for the complete finite left
half-row, with bit j-1 equal to cell -j. Its original-rule update with
center bit c is

    H_c(L)=(L>>1) XOR (L OR (L<<1)) XOR c*(1-(L AND 1)).

Under hypothetical center 0011, a lawful A0 right response has trace
(e,1,1,0). The center equations force the first left-cell trace
(e,0,0,1). With input left bits a,b,c,d, its phase-one value is b XOR a;
setting it zero gives b=a. Its phase-two value then is c XOR a, giving
c=a; its phase-three value is 1 XOR d XOR a, giving d=a. Thus the four
pins hold exactly when L mod16 is 0 or 15, with e=L AND 1.
This is valid at every A0 block, for arbitrary finite widths. The complete
physical truth table checks all sixteen low-nibble cones.

Use the retained three-letter carry core, deep to shallow, with leading
zeros removed. The interior scan E starts with carry zero; letter a emits
2 if the carry is one, otherwise [a=2], then toggles the carry iff a!=0.
Let p(w) be nonzero-letter parity and
S(w)=sum_(j>=0) p(E^j(w))*2^j. Two E scans increase the leading-zero
prefix, so S is a finite integer. A free step is
Q_c(w)=N_L(E(w),b), b=2 if p(w)=1, otherwise b=c. The retained
signature identity is S(Q_c(w))=H_c(S(w)); its carry proof is independent
of period. In particular, canonical singleton cores exist from time zero:
w_0=empty and w_(t+1)=Q_(X_t(0))(w_t), using *every* actual center bit
from complete H. Induction gives S(w_t)=the actual complete left row.
No family-entry census or arbitrary incoming stream is needed.

**Four-step core theorem.** Let M4 be the four free Q steps with left
pins p=0 at phases one and two and p=1 at phase three. Its exact domain
and output are

    (p(w),p(Ew),p(E²w),p(E³w))=(d,d,d,d), d in {0,1};
    M4(w)=N_L(E^4(w) (2d,0,0,2)).

Proof. Write q_j=p(E^j(w)). At the first append the boundary tail is
(2q_0). The next pin requires q_1=q_0 and gives tail (2d,0).
The following pin requires q_2=d and gives tail (2d,0,1).
The final pin requires q_3=d; the scan of that tail and final append
give (2d,0,0,2). Leading zeros affect neither carries nor pins, so they
may be stripped after every step or only after the macro. These are
sixteen exhaustive carry-vector cases, not a length-limited argument.

For the normalized dual word u=J(w), use inverse generators h_a. On an
input bit b, h_a emits b XOR[a!=0] and then takes section letter 2 if
that recovered bit is one, otherwise [a=2]. Define B_d=15d,
P_0=2000,P_1=2002. The exact partial dual is

    D4(u)=N_R(P_d (u|B_d)), iff h_u(B_d)=0.

The four-layer forward carry scan of w from 0000 ends in the displayed
q vector and emits E^4(w). The inverse scan through J(w) retraces each
transition, ending in 0000 and emitting J(E^4(w)). Reversal of P_d is
(2d,0,0,2), proving both domains and the complete word identity for
every length. The checker reconstructs the 48 generator/low-carry cases
from the forward-bit rule rather than importing the new producer.

**Length descent is impossible on this guarded domain.** For a normalized
nonempty w starting in a!=0, E²(w) starts (0,a), and E^4(w) starts
(0,0,a), whenever those positions exist. The finite length-one,
length-two and length-three normalized cases admit no macro. Consequently
every accepted nonempty length n maps to length n+2. The family
w=1 followed by 4m+3 zeros gives accepted examples at arbitrarily large
lengths, each rejecting its next macro in the saved controls. This
refutes length descent, not termination of a hypothetical compatible
origin or the goal. The empty core maps to 2 and then rejects.

**Strict defect rank and all-finite-core zero-defect entry theorem.** For
normalized u, pad by two zeros and set

    BAD={001,010,011,012,101,110,111,112,201,211,220};
    Phi(u)=number of BAD trigrams beginning in u, including the padding.

Every accepted D4 step satisfies Phi(D4(u))<=Phi(u), and the inequality
is strict whenever Phi(u)>0. Thus every finite core either rejects or
enters Phi=0 after at most its initial Phi successful macros. Phi=0 is
preserved by every accepted step. This is an all-length progress theorem,
not just the 59,049-word census and not mortality in Phi=0.

Here is the exact finite certificate proof of its universal quantifier.
For each branch pair (d,e), a state retains both four-bit inverse carries
q1,q2 and the preceding two input and two output letters. Start at
(B_d,h_(P_d)(B_e),3,3,last2(P_d)), where marker 3 cannot match BAD.
Reading a applies h_a to q1, emitting b, then h_b to q2. Shift both
contexts and assign edge weight
[output completed trigram in BAD]-[input completed trigram in BAD].
The prefix P_d has no internal BAD factors. Two terminal zero letters
are counted explicitly, including the input 220 defect if present.

Each of the four graphs has exactly 2,308 reachable states. The saved
integer potential h covers *all* of them, has h(initial)=0 and values
only -1 or 0, and obeys h(target)>=h(source)+weight on all 27,696
edges. Therefore every cumulative input/output count difference is
at most zero. At every first-carry-zero state the output context is
00, the padding weight is nonpositive, and h+padding<=0. This proves
Phi nonincrease for an accepted first macro even if the second carry
is not zero; no unproved second-macro restriction was smuggled in.
Trailing-zero normalization leaves padded Phi unchanged.

For strictness, an actual Phi-flat accepted path must use only tight
edges and satisfy h+padding=0: otherwise its telescoping slack makes
the total negative. Adjoin a Boolean recording any input BAD factor.
For first branch d=0,1 use the corresponding (d,0) graph; the second
carry has no acceptance restriction. Each tight graph has a closed
reachable augmented set of 2,308 states. There is no state with first
carry zero, nonzero last input letter, h+padding=0, and either the
BAD flag or a BAD terminal-padding factor. The independent checker
reconstructs all edges, verifies reachability and closure, and rejects
every such terminal. An accepted normalized positive-Phi word would
be just such a terminal, contradiction. The empty word has Phi=0.
This supplies a finite universal certificate, not a capped search.

The initially proposed secondary distance sum R is therefore unnecessary
for progress outside Phi=0. The registered bounded check confirms all
6,933 positive-Phi accepted macros strictly drop Phi and all 478
zero-Phi macros remain zero. No positive-Phi flat position-drop witness
exists in that census; the missing control is reported as absent.
The simultaneous eleven-factor sum is a four-step specialization; the
general carry/signature machinery and the BAD list already existed in
the retained period-three work, whose files and theorems are unchanged.

**All-onset necessary zero-defect entry.** For every T and infinitely
compatible hypothetical singleton 0011 center tail, retain its complete
H_T, every actual prior center bit, both complete evolving half-lines,
and every inverse-origin equation. The existing deadline theorem supplies
A0 entry J<=floor((T+7)/4). At absolute time T+4J the canonical finite
core w obeys the strengthened guard forever and its branch equals the
actual lawful right head. The strict rank then forces Phi(Jw)=0 within
Phi(Jw) further blocks; rejection would directly violate center agreement.
This proves coverage into an exact regular zero-defect family for *every*
onset under the hypothesis, while preserving legal-tail evolution and
all prefix defects. The further attack below proves that this family
entry is already automatic for the canonical singleton representation:
the positive-Phi rank cannot supply progress on an actual singleton
orbit. It does not discharge infinite compatibility in that family and
does not invoke the 209-block original_returns theorem.

## 14. Attacking the zero-defect candidate and the remaining obligation

Phi=0 is precisely avoidance of 01,11 and 220 in u00. Indeed all eleven
BAD factors contain one of those substrings, and each occurrence of 01
or 11 starts a forbidden trigram because of the two terminal zeros;
220 is itself forbidden. This regular language is the surviving
candidate domain, retaining all its core letters and the exact D4 rule.

**The new rank is inert on canonical singleton cores.** The strongest
additional attack is whether canonical complete-origin cores ever have
positive Phi. All saved actual cores through time twenty are zero, a
bounded observation which alone proves nothing. A complete free-step
graph instead proves

    Phi(Jw)=0 implies Phi(JQ_c(w))=0 for either center bit c.

In core orientation validity means that 00w avoids 10,11,022. Track the
interior scan carry and the previous two input and output letters, with
initial state (0,00,00). Admit precisely input letters preserving that
grammar. Every emitted letter preserves the output grammar, and at each
reachable state both actual boundary choices b=2 if carry is one,
otherwise b=c, preserve it too. There are exactly fourteen reachable
states and the independent checker verifies their entire edge closure,
reachability and all twenty-eight terminal boundary appends. It recognizes
the reversed eleven BAD factors directly rather than importing the
producer's three-pattern predicate. Leading-zero removal preserves
validity. This finite graph proves the free-step implication for all word
lengths and either c, with no periodicity or compatibility hypothesis.

The empty singleton left core has Phi=0, so induction proves Phi=0 at
**every** canonical singleton time, for every free center history, and
also along each hypothetical driven continuation. Thus the strict rank
is a valid universal theorem on the larger finite-core domain but has
value zero on every state relevant to the original singleton goal. It
does not discharge any singleton progress obligation. The exact guard
and coupled zero-defect representation remain available; actual progress
must use another invariant inside this language. This is a limitation
of the candidate, not an impossibility theorem for the requested goal.

**Flat branch-change exclusion fails even with finite lawful right rows.**
The proposed claim that three accepted macros with two Phi-flat comparisons
cannot change the first branch is false for each of 010,011,100,101.
The exact finite dual words are respectively

    00020002000202, 00000222121, 0221021202, 2002221021.

Their complete physical left rows and all successive words are saved.
All displayed Phi values are zero. Branch 010 is incompatible with a
lawful A0 right response by the already proved birth-reset theorem.
The other three pair with full finite right seeds 14,17,9 respectively.
Combining their complete left signatures and these right rows, the
checker replays every physical cell in twelve updates and verifies the
center 0011 through inclusive time twelve. These finite initial rows
are explicitly nonsingleton; they refute immediate head-change exclusion
on this strengthened finite coupled domain, not all-onset singleton
exclusion or a later origin-dependent progress argument.

**Letter-count descent fails on the zero-defect two-macro domain.**
Core 12002020 has Phi=0 and admits two macros. Its first successor is
1212200002: the counts of 1 and 2 both increase, from (1,3) to (2,4).
The complete physical left signatures are 0x6410,0x64250,0x642f64,
with all eight intermediate original-rule updates saved. Thus no
nonnegative weighted sum of those two counts strictly decreases on every
such transition. This counterexample is within the stronger two-accepted-
macro domain; mere strengthening to require a successor does not repair
this count rank. Separate counts can stay equal while the branch changes,
also with two accepted macros, as recorded in the certificate. These
controls do not settle every statistic on the regular language.

The exact flat-product searches return witnesses for two and three
accepted macros. The four-macro product reaches 250,000 states and is
**incomplete**, never an emptiness certificate. It supplies no uniform
flat-time bound. The strongest surviving strategy is the exact canonical
zero-defect representation followed by a proof for the coupled state
(H,origin equations,full right row,complete Phi-zero left core,clock).
Its complete evolution is fixed, and the left branch must equal the
lawful right head at every block. A new progress invariant inside this
domain, a sufficient response window, or a direct origin contradiction
is still required. The rank outside Phi=0 is proved and inert on canonical
singleton orbits; mortality or
eventual head periodicity inside Phi=0 remains unproved. No conclusion
for 0001 or 0111 has been added ahead of closing 0011.

Reproduction:

    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/left_guard.py
    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/left_rank.py
    PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/verify_left_rank.py

The new independent checker shares the original local truth table and
previous independent full-row/right/inverse validators, but imports
neither new producer. Its fifteen negative controls reject missing
pins, a truncated boundary flush, altered or positive potentials,
missing reachable strictness states, omitted terminal accounting,
changed H, discarded complete right or left rows, suppressed origin
defects, finite controls promoted to singleton or infinite compatibility,
zero-defect entry promoted to mortality, a state cap promoted to
emptiness, and a missing free-step invariant state. All three all-onset
exclusions remain open.

## 15. A coupled birth-rank criterion and its complete all-word model

The canonical zero-defect invariant makes a positive-Phi descent useless
on singleton origins. A replacement can charge lawful head births while
reading the complete ordered left word. Unlike an unordered count rank,
it sees the running four-bit carry at every letter. The full right tail
continues to evolve by the original G; its seven-cell prefix is an
argument of the proposed potential, not an autonomous state.

**Coupled birth-rank coverage criterion.** Retain full right integer y,
complete normalized Phi-zero left dual u, complete H, clock and every
origin equation. Put s=y mod128 in A0 and d=s mod2. Starting with q_0=15d,
run the actual inverse action of each u_i on q_i. Consider

    R(s,u)=psi_s + sum_i W_(s,q_i,u_i),          W>=0.

Suppose a single finite coefficient table satisfies, for every complete
finite coupled pair admitting two successive guarded left macros,

    R(p,D4(u)) <= R(s,u)-[d=0 and p mod2=1],
    p=G_0011(y) mod128,

with both left branches equal to the actual lawful right heads. Then
0011 is excluded for every singleton onset T.

Proof. Complete H gives the exact canonical finite u at every time,
already Phi-zero by Section 14. Under hypothetical infinite 0011
agreement, A0 entry occurs at J<=C=floor((T+7)/4), the strengthened left
guard holds forever, and every full-state step satisfies the displayed
inequality. The potential is bounded below by min_s psi_s since every
W is nonnegative. Thus at most floor(R_initial-min psi) births can occur
after J. The existing all-onset head-change deadlines require infinitely
many changes, hence infinitely many births; contradiction. No tail is
replaced by an independently selected incoming stream. The inequality
is applied to the full actual G orbit with all origin constraints retained.

There is also an explicit origin-dependent budget: a free canonical Q
step adds at most one letter, so |u|<=T+4J<=2T+7 at entry. Consequently
the number of later births is at most

    floor(max psi-min psi+(2T+7)*max W).

This covers every T if a universal table is verified; it is not supplied
by bounded feasibility. The unchanged 209-block original_returns theorem
plays no role. More generally a signed-weight table would suffice with
a separately proved uniform lower bound on the live coupled domain;
coefficientwise nonnegativity is a sufficient design choice here.

**Exact finite formulation of the universal premise.** Original-rule
radius-four locality makes p depend on s and the first four bits of
the full tail y>>7. The 1,536 finite zero-exterior eleven-cell cones
give 238 distinct lawful prefix edges. For each edge (s,p), put
d=s mod2,e=p mod2. A graph starts at
(15d,h_(P_d)(15e),3,3), retaining both four-bit carries and two preceding
input letters. It admits exactly words avoiding 01,11,220; terminals
require both carries zero, a nonzero last letter and no final 22.
These are precisely normalized Phi-zero words admitting the two left
branches d,e. The input markers 3 match no forbidden factor.

Consuming a applies h_a to the first carry, emits b, and applies h_b
to the second carry. Its rank-difference cost is
W_(p,q2,b)-W_(s,q1,a). Initial cost includes psi_p-psi_s and all four
inserted P_d letters, scanned from 15e. The unnormalized output ends
in exactly two zero letters, so the terminal subtracts 2*W_(p,0,0).
Both raw and normalized second carries are zero there. Dropping this
terminal correction would test a different rank.

Each of the four branch graphs has 1,796 reachable/coaccessible states,
4,106 live edges and three terminals. A separate unrestricted potential
for each lawful prefix edge bounds the initial cost, every live-edge
cost, and each terminal by minus its birth indicator. Together with
W>=0, this gives 432,152 variables and 982,788 inequalities. The
independent bit-action/forbidden-factor reconstruction agrees on all
four graph counts; no optimizer result is needed for those local facts.

The maximum-path argument used in the retained period-three rank work
proves equivalence with the universal rank premise. Summing potential
inequalities along any accepting path proves the rank inequality.
Conversely, an all-word-valid coefficient table permits no positive
live cycle, since it could be pumped in arbitrarily long accepted finite
words, paired with the same lawful right cone. Maximum path costs from
the start are then finite, obey every edge inequality and the initial
and terminal bounds. This supplies the auxiliary potentials. Their
finite-state graph is a word validator, not a temporal quotient of G.

### Attempt status and exact arithmetic discipline

The first finite necessary model used 88 left transitions and all 1,536
lawful right cones. Its 4,704-variable, 9,130-inequality rational solution
failed universal validation. Counterexample refinement returned larger
finite words; these are counterexamples to individual coefficient
candidates, never infinite compatible singleton tails. Each right cone
remains an individually lawful finite original-rule row.

Two floating solutions failed direct rational rounding. Exact active-face
recovery subsequently verified further candidate tables against every
finite inequality. Refinement 29 stopped when the numerically selected
active equations were not exactly consistent; this rejection does not
prove infeasibility of the rank class. Complete words, cone rows, live
cycles and model hashes survive in `coupled_refinement_state.json`, with
the rejected numerical candidate in `coupled_numeric_rejection.json`.
The archived attempt logs retain these failures.

The complete all-word potential model was constructed and started by
`coupled_universal_rank.py`. Its optimizer did not finish. It was stopped
only after the independent exact subset refutation in Section 16 made
that larger nonnegative rank class mathematically impossible. The retained
`coupled_universal_rank_superseded.json` records this reason; no floating
outcome for the large model is asserted. Neither the original goal nor its
success criteria were changed. No new representative exclusion is asserted.

## 16. A necessary image domain and an exact coupled rank-class refutation

**All-onset mandatory image-domain theorem.** Under hypothetical infinite
0011 agreement, every complete singleton orbit enters the following domain
by block J+2, where J<=floor((T+7)/4): its seven-cell right control belongs
to the 44-element set S saved in `coupled_image_rank.json`; its complete
normalized left dual begins P_f, with f an allowed predecessor head for
that right control. The complete evolving right integer, canonical left
word, H and all origin equations are retained.

Proof. The exact original-rule eleven-cell cones define the relation
F on 96 A0 controls. Direct exhaustive local checking gives |F(A0)|=44
and F(F(A0))=F(A0)=S. Radius-four locality makes this a necessary prefix
condition for every full finite right orbit, irrespective of its higher
bits. It never identifies the relation with an autonomous temporal map.
After J+1 the actual control is in S, so at J+2 its predecessor head f
belongs to {r mod2:r in S and (r,s) in F}. Thirty controls have one
allowed predecessor head, and fourteen have two.

The empty left dual has D4(empty)=2, which fails its next strengthened
guard; infinite compatibility therefore excludes it. Every accepted
nonempty normalized dual has length at least four, and its successor has
length n+2 by the already proved scan/normalization theorem. Its raw
successor is P_f followed by its complete section, and deleting exactly
two terminal zeros cannot remove any of P_f. Thus after one accepted
macro the full left word begins that actual preceding head's P_f.
Both necessary conditions hold together from J+2 onward. In particular
its entry word length is at most T+4(J+2)<=2T+15.

This removes a self-imposed requirement to cover unrelated boundary
states. It does not assume family entry, replace legal tails by incoming
streams, or derive coverage from a bounded census. Consuming P_f in the
paired four-bit graph leaves 1,792 live states, 4,096 edges and three
terminals for each of the eight (f,d,e) cases. The restriction changes
the exact boundary costs more than the interior language.

**Nonnegative ordered birth-rank impossibility on this necessary domain.**
No table psi_s,W_(s,q,a)>=0 satisfies the birth-descent inequality of
Section 15 on every finite zero-defect two-macro pair in this mandatory
image domain. The offsets remain unrestricted. This is an impossibility
theorem for that stated template and enlarged finite-pair domain, not for
singleton period-four exclusion.

The necessary finite model has 2,156 variables and 4,270 inequalities,
using 60 normalized left words, all lawful local right cones restricted
to the 111 S-prefix edges, 41 independently pumpable live-cycle cuts and
nonnegative weights. The exact rational Farkas witness has 1,222 positive
multipliers: 397 transition rows, 24 cycle rows and 801 nonnegativity rows.
Every coefficient cancels and the right sides sum to -1, giving 0<=-1.
The checker reconstructs each participating inequality from its original
bit-action semantics, legal cone and accepted word or coaccessible cycle.
All 397 participating finite coupled controls are replayed through their
complete eight-update original-rule histories. They are nonsingleton,
finite compatibility witnesses, never one spliced orbit or infinite tails.

The 41 refinement counterexamples include the first accepted 23-letter
word at 18->54 with rank gain 3. Two numerical stages failed: direct
rational rounding at refinement 17, and loose-tolerance dual rounding at
refinement 41. Neither was treated as infeasibility. Strict-tolerance
solving and exact active-face recovery produced subsequent tables;
the final strict dual's rational reconstruction is the proof. Raw early
logs, checkpoints and exact rejected tables retain the failed approaches.
`verify_coupled_image_rank.py` independently verifies the Farkas witness,
all 41 candidate counterexamples, complete physical controls and ten
negative controls. A table on the original 96-control domain would
restrict to this impossible 44-control table, so the same refutation
also defeats the broader nonnegative template of Section 15.

## 17. Reopening the objection: signed weights with a proved lower bound

The goal remains all three all-onset singleton exclusions, in the requested
order, with mathematical coverage, reproducible certificates and independent
negative controls. The unresolved obstruction is the implication from
every complete singleton origin and infinite hypothetical 0011 agreement
to progress or contradiction. There is no proved impossibility of that
goal, no applicable theorem forbidding its proof, and no established
resource ceiling. Confidence 10/10 concerns only the Section 16 template
refutation: an independently verified exact sum gives 0<=-1. That rating
is not evidence that the original goal is unattainable.

The strongest precise objection is: on the mandatory image domain, a rank
with fixed seven-cell offsets, fixed running-four-bit additive letter
weights, coefficientwise nonnegative weights, and descent on **all**
finite two-macro coupled pairs cannot exist. Its necessary premises are
that formula, nonnegativity and that larger-than-singleton domain. The
exact Farkas certificate proves the claim under those premises. Allowing
signed weights defeats one premise; restricting further to actually
singleton-derived states could defeat another, but requires a preserved
all-onset reachability proof. The prior difference-only and stationary
outgoing-drive objections still apply to their own narrower representations.
None applies to a full ordered left word and full lawful right evolution.

Two consequential design choices were challenged:

1. Covering every zero-defect finite pair was sufficient but was never an
   original requirement. The necessary image-domain theorem supplies an
   all-onset workaround and exact additional boundary coupling. Its cost
   is predecessor tracking and prefix accounting; a missing legal cone or
   accepting path would reject it. The complete local and language checks
   validate the repair, although the repaired nonnegative class still fails.
2. Coefficientwise nonnegativity was a convenient lower-bound proof, not a
   requirement or established property of a useful rank. Signed letters
   may cancel on a legal word. A separately certified all-word lower bound
   replaces this premise. It costs another word recognizer and unrestricted
   path potentials; a negative accepting path or failed terminal bound
   decisively rejects the replacement. Discarding the lower bound altogether
   would invalidate the proposed descent argument and is not used.

**Actual alternative mechanism.** Keep the rank formula and mandatory
image domain but allow signed W. For each s recognize every normalized
Phi-zero word with an allowed P_f prefix and h_u(15d)=0. After consuming
P_f the state is the current four-bit carry and two previous input letters.
The two complete lower-bound graphs each have 112 live states, 256 live
edges and three terminals. A potential ell_s satisfies

    ell_s(start_f) <= psi_s + cost_s(P_f),
    ell_s(target) <= ell_s(source) + W_(s,q,a),
    ell_s(terminal) >= 0.

Summing along any accepting finite word proves R(s,u)>=0, independently
of its length and without nonnegative coefficients. If the same table
also satisfies universal birth descent, the all-onset infinitely-many-
births theorem gives a contradiction from entry J+2 for every T. This
is an explicit mathematical coverage criterion, not a named technique
or numerical conjecture. The unvalidated claim is universal descent.

The first signed probe used 9,196 variables and 17,772 inequalities,
with 58 left words and 39 lawful live-cycle cuts. Its exact rational table
has 25 negative letter weights. The independent checker proves its
all-length lower bound by checking all 4,928 live states and 11,264 edges
across the 44 controls; it also verifies 2,055 finite descent inequalities
and those 39 necessary cycle inequalities. Thus the nonnegativity premise
has actually been removed while retaining a mathematical lower bound.

The candidate fails universal descent at a legal 24-letter word with
f=1, s=1, p=39. Its exact positive rank gain is saved in
`signed_coupled_rank.json`; all complete left, right and full physical
rows through eight updates are independently replayed. This is a
counterexample to that table, not to signed ranks generally. Eight new
negative controls reject missing lower-bound states, a negative terminal,
an unsupported bound, silently discarded signed coefficients, an erased
rank gain, finite checks promoted to universal descent, a truncated legal
tail and a nonsingleton control promoted to a singleton.

The best surviving candidate is a signed, independently bounded-below
ordered coupled rank, with new accepting path/cycle constraints retained
during refinement; a more precise singleton-reachable domain remains
another possible repair requiring proof. Universal descent on that domain
is still missing. No mathematical progress for 0001 or 0111 is claimed
ahead of closing 0011, and the original_returns 209-block theorem remains
unchanged. All three representatives remain open.

## 18. The signed template itself is refuted on its stated larger domain

**Exact signed-template obstruction, with its hypotheses retained.**
The 24-letter counterexample was used in exact counterexample-guided
refinement rather than treated as an objection to the goal. Thirteen
rejected tables led to 71 finite words and 52 pumpable cycle constraints.
The 9,196-variable,18,344-inequality necessary model is exactly infeasible.
`signed_refinement.json` stores a positive rational combination of 528
rows with every coefficient cancelled and bound -1: 90 finite transition
rows,23 live-cycle rows and415 lower-bound graph edges. No numerical
optimizer status is substituted for that sum. The independent checker
replays all90 participating complete finite physical configurations,
all13 countervalues and ten negative controls.

The impossibility claim requires fixed seven-cell offsets, additive
running-four-bit signed weights, descent on every finite two-macro pair
in the Phi-zero mandatory-prefix domain, and a uniform all-word lower
bound on the corresponding one-guard domain. The actual witness uses
only lower-bound edge inequalities: its lower cycles are necessary even
if the finite lower bound is another constant. Confidence10/10 is in
this exact conditional template refutation. It supplies no confidence
rating for impossibility of all-onset singleton exclusion. The latter
is an unsolved problem in this work, not a proved impossibility, a
resource prohibition or a consequence of an applicable general limit.

## 19. The overapproximation premise fails for exact free origins

**A proper exact origin image with an all-onset necessity proof.**
The assumption that every normalized Phi-zero core could arise from
the empty left half-line under a complete free center history is false.
Let L0 be that normalized language and L1=Q0(L0) union Q1(L0).
Its exact output NFA has16 states and64 edges, retaining the complete
E scan, one initial hidden zero, carry and final center append. Core1200
belongs to L0 but is not in L1; its physical signature is0x66. Independent
original-rule replay of every one of64 width-seven free histories after
the first1 also excludes that signature. Width grows by one on each
positive free physical left update, so this exact-width enumeration
does not leave longer-history occurrences untested.

Since free Q preserves L0, L1 is contained in L0, and Q(L1) is contained
in Q(L0)=L1. Empty belongs to L1 via Q0(empty)=empty. Induction therefore
puts every canonical core from every complete free history in L1 at
every time. Actual singleton histories are among these histories; this
necessary condition retains their complete H, complete lawful right
tail and clock and never asserts that free histories are actual ones.
The independent implementation checks the exact NFA,156 complete
canonical origin controls and131 old-word classifications, and rejects
nine negative controls. Of the signed model's71 words,30 are absent.

This refutes a consequential domain premise of the signed-template
objection. The workaround costs an exact image recognizer and its
preservation proof; a missing edge or canonical word would reject it.
The next rank is tested on the smaller necessary domain, not inferred
from a bounded admissibility census.

## 20. The first-image nonnegative template also fails exactly

**First-image rank-class refutation.**
The ordered nonnegative rank was rebuilt on L1 with its actual P_f
prefix. All eight(f,d,e) paired products have2,048 live states,4,352
live edges and three accepting terminals. The fifth state component
is the complete reversed-image subset; pump cycles close that subset
and have a genuine accepting suffix. Old Phi-zero cycles were not
silently reused. The first42-word table failed at lawful edge7->49.
Thirty-four exact refinements led to76 words and34 new image-live cycles.
The2,156-variable,5,089-inequality necessary model has a312-row positive
Farkas sum with bound-1:94 transition rows,22 cycle rows and196
nonnegativity rows. Every94 participating finite physical control is
independently replayed, with nine negative controls. This refutes that
nonnegative template on L1, not every potential on canonical singleton
states, signed weights on L1, or the goal.

## 21. Onset parity is an invariant rank component

**All-length signature width and invariant deep color.**
The inverse generator sends0 to0,1,3 for letters0,1,2. On a positive
input signature of width h, processing its highest1 leaves carry2,
regardless of the incoming generator state. The following zeros emit
1,1,0 while the carry moves2->1->0->0. Hence every generator increases
positive width by two. A normalized nonempty deep core w of length n
has signature width2n-1 if its first letter is1 and2n if it is2.
Original Rule30 has TABLE[000]=0 and TABLE[001]=1, so a positive physical
left row gains exactly one outer cell per free update. The singleton
starts with center1: its left row at absolute time t>=1 has width t.
Thus its canonical core has length ceil(t/2), deep letter1 for odd t
and2 for even t. Every accepted strengthened four-update macro preserves
this deep letter, equivalently the last dual letter. At mandatory image
entry J+2 its length is ceil(T/2)+2J+4<=T+8.

The checker validates the finite carry flush that proves the all-length
identity,156 canonical origin controls,149 accepted dual controls and
seven negative controls. The width theorem is not inferred from those
finite controls. Sharing a coefficient table across these invariant
colors was a design choice, not a requirement. The signed obstruction
uses37 transition rows of color1 and53 of color2; removing cross-color
coupling therefore invalidates that particular certificate as a
certificate for two independent tables. New colored ranks still require
universal descent and a lower bound in each color. A rank for only one
parity would not close0011.

The separate first probes were finite feasible but failed exact universal
checking at25->30 for color1 and30->55 for color2. Subsequent cycle
refinement repeatedly failed at the same color1 case(f,s,p)=(1,1,7),
so the stronger computation adds every complete live-graph potential
inequality for a failing case at once. Initial cost is bounded by h(start),
h(target)>=h(source)+edge cost, and terminal h-2W_(p,0,0)<=-birth.
Telescoping proves universal descent for any accepted word; reachable
positive cycles would contradict universal descent, so these constraints
are necessary as well. Color1 resolved exactly infeasible after ten
complete graph cases. Independent reconstruction gives a1,239-row
Farkas sum with bound-1:84 finite transition rows,12 live-cycle rows,
93 nonnegativity rows,three graph-initial rows,1,044 graph edges and
three graph terminals. Thus even separate color1 nonnegative weights
cannot satisfy this L1 domain. Color2 is resolved below. The old
single-cycle refinement exited1 at refinement24 with "no mathematical
rank resolution"; it produced no mathematical infeasibility outcome.
The complete-case proof supersedes that numerical failure for the
universal color1 template, without reclassifying the failed optimizer.

Color2 also resolved exactly infeasible after nine complete graph cases.
Its independent972-row sum has bound-1:46 finite transition rows,
78 nonnegativity rows,three initial rows,840 graph edges and five
terminals. Both colored refutations and130 complete finite physical
controls pass the independent checker. The saved first probes'3,386 and
3,750 finite inequalities, their two exact countervalues and complete
physical controls are checked independently as well. Fifteen negative
controls reject proof and scope mutations. Thus splitting colors alone
does not rescue nonnegative weights on L1.

## 22. A second origin layer narrows the obstruction again

**A proper second exact image with all-onset necessity.**
L2=Q0(L1) union Q1(L1) has an independently reconstructed25-state,
91-edge output NFA. Core2000 is accepted by L1 but rejected by L2.
The product search stopped upon this decisive witness after25 visited
pairs; no exhaustive equivalence claim is made. Composition consumes
the whole L1 input subset, the actual E carry, normalization and final
center choice. Since L1 is contained in L0, L2 is contained in L1;
Q(L2) is contained in Q(L1)=L2, and empty belongs to L2. The same induction
proves L2 membership for every canonical free-history core and every
actual singleton onset, without changing H or legal right evolution.
Seven negative controls and156 complete canonical controls pass the
independent checker. L2 admits only33 of the76 first-image rank words,
24 of71 signed-model words and33 of73 separate first-probe words.
These admission counts are finite evidence of domain reduction, not
progress or exclusion proofs. Any use in a rank must rebuild complete
word and cycle graphs on L2; L1 pump cuts do not automatically apply.

**Nonnegative color1 birth ranks on L2 are exactly refuted.**
The first fifteen admitted color1 words were combined with complete
descent graphs for eleven exact failing(f,s,p) cases. The35,948-variable,
72,922-inequality model has a1,691-row positive Farkas sum with bound-1:
25 finite transitions,57 nonnegativity rows,seven initial rows,1,589
graph edges and13 graph terminals. Independent reconstruction verifies
the L2 masks, exact rational sum, all25 physical transition controls,
all11 rejected tables and eleven negative controls. Color2 was not tested
by this second-image calculation. A simultaneous pair of nonnegative
tables is already ruled out by its color1 obstruction.

The original simplex process remained live on the same saved model.
An interior-point solve resolved it exactly; the process was then stopped
with exit143, only after independent same-model replay. Its duration
and termination are not mathematical evidence or a simplex outcome.
`second_image_simplex_superseded.json` retains its checkpoint and reason.

## 23. A signed second-image rank removes the latest objection

**A uniform all-word lower bound for an actual signed L2 table.**
The strongest current impossibility objection required nonnegative
weights on L2. That is still a design choice. The alternative admits
signed W and constructs a separate exact single-carry/reversed-L2
product for each(f,d) and invariant color1. Each graph has192 live
states,400 live edges and two terminals. For every control s and allowed
predecessor f, assign a potential ell with

    ell(target) <= ell(source) + W_(s,q,a).

For any accepted word, telescoping gives the finite lower bound

    R(s,u) >= psi_s + cost_s(P_f)
                  + min_terminal ell - ell(start_f).

The minimum over the58 legal(s,f) domains is uniform over all finite
word lengths. A reachable negative cycle with an accepting suffix would
defeat any uniform bound; finite shortest-path potentials therefore give
the same necessary cycle condition. No coefficientwise sign assumption,
zero-bound requirement or prefix truncation is introduced.

The47,084-variable,94,010-inequality model retains the same fifteen L2
words and eleven complete paired descent graphs. Its exact rational
table has four negative weights. Independent checking of every original
inequality and all58 complete lower graphs proves R>=-1 for every word
in this stated color1 domain. Ten negative controls pass. The strongest
nonnegative-template objection has therefore actually been escaped,
while retaining the lower bound needed for the all-onset birth argument.

The table fails universal descent on the L2-accepted27-letter dual
200212121202000222121222121 at f=1, s=1, p=39, rightseed1793.
Its exact gain is4 against bound0, with both guards accepted. Complete
physical left,right and full original-rule rows through eight updates
are independently replayed; the witness is finite and nonsingleton.
It refutes this table, not signed L2 ranks generally. The missing
universal case(1,1,39) is retained in continued complete-graph refinement.

## 24. Numerical reconstruction is being revised, not promoted to proof

Four exact rejected tables added complete cases(1,1,39),(0,15,29),
(0,15,93),(0,15,125) to the signed color1 model. At fifteen cases,
59,372 variables and119,622 inequalities, interior-point numerical
feasibility passed but independent coordinate rounding broke5,216
exact inequalities, including27 finite transitions. This result is
unresolved, not a signed-template refutation or a successful table.
Raw floats, exact checkpoint and every prior countercontrol are retained.

The successful reconstruction eliminates graph potentials before rank weights:
tight difference edges express each potential as a component root plus
an affine rank form, and tight cycles produce equations on the small
rank-variable set. Recovered values must pass every original inequality
exactly before refinement resumes. The numerical face selection is not
proof. The recovered point passes all119,622 original inequalities
exactly:319 active rank variables have319 exact pivots,11,224 active
potentials form one anchored component, and92,419 projected tight
equations require no free rank choice. The repair is successful;
continued universal descent refinement remains unresolved.

The recovered point is now independently checked in
`potential_face_verification.json`: all119,622 inequalities hold,
and its79 negative weights still give the uniform all-word bound
-37633704/20746589 across58 legal lower domains. The next28-letter
counterword has exact gain598689548/145226123. Eight new negative
controls pass. This verifies the numerical repair and a stronger finite
candidate, rather than treating successful reconstruction as liveness.

The recovered table gives another exact countercontrol at(1,1,87),
gain598689548/145226123, and the next table fails at(1,25,94),gain6.
The17-case model has65,516 variables and132,428 inequalities. Its
interior-point solver returns status4,"HiGHS Status4: Solve error";
this is explicitly unresolved. The same exact rational model was
submitted to QF_LRA with cached z3-solver5.1.0. Exact SAT coordinates
must pass all original rows; UNSAT is only exploratory until a positive
exact Farkas sum is reconstructed from actual core rows. Neither a
numerical failure nor an SMT status will be promoted to exclusion.
After both saved counterwords were proved unreachable from every free
origin, this broader-domain probe was stopped with exit143 for the
documented domain repair. It supplied no solver outcome; its checkpoint
and reason are preserved in `signed_second_z3_superseded.json`.

The best surviving mechanism is a signed, uniformly bounded-below
ordered birth rank on L2 with separate invariant onset colors and
complete graph descent. Universal progress on every actual infinitely
compatible singleton state is still missing. The exact remaining
obligation retains all T, full H, the complete lawful right row, full
left word, every origin equation and clock. No0011,0001 or0111
representative is closed; the original_returns209-block theorem is
unchanged and supplies no singleton coverage.

## 25. Challenging the strongest remaining table objection

**Exact origin reachability defeats both saved countercontrols.**
The precise unsolved goal is the all-onset 0011 progress implication:
every T, full H_T and an infinitely compatible hypothetical tail must
yield a sufficient periodic response window or a direct contradiction.
This is a problem not yet solved. There is no proved impossibility of
the goal, conditional impossibility theorem for the goal, or demonstrated
resource lower bound. Confidence10/10 applies only to the scoped facts
below, whose complete finite certificates have exact independent replay.
It does not rate a belief that the goal cannot be achieved.

The strongest objection to the saved signed tables was: a necessary
domain contains an exact positive-gain coupled word, therefore the
table cannot give universal progress on singleton histories. Its
necessary premises are (i) exact positive gain, (ii) the counterword
belongs to the intended actual-origin domain, and (iii) the required
descent applies to that state. Premise(i) holds. L2 membership alone
never established(ii). In fact(ii) is false for both saved counterwords.

For positive physical left output y of width h, every finite predecessor
has width h-1. Choose its center c and nearest bit x1, then recover all
other bits uniquely using

    x_(j+1) = y_j XOR (x_j OR x_(j-1)),   x0=c.

The four choices(c,x1) exhaust all predecessors; outer zeros and a full
original-rule step decide each choice. Width strictly decreases, so a
closed predecessor DAG with no zero node is an all-history proof of
unreachability, without a time, width or state cap. The27-letter signed
counterword has a closed38,329-node DAG and the28-letter recovered
counterword has a closed105,753-node DAG. Neither arises from the empty
left row under any free center history, hence neither can be an actual
singleton left row. Independent reconstruction checks every predecessor,
closure and strict width decrease, with positive one-letter controls
and eight negative mutations. This does not prove progress or exclusion.

The exact Farkas results still refute their specified larger-domain
templates. They do not obstruct tables restricted to actual origins.
Universal descent on that domain, color2 and both later representatives
remain independent obligations after this objection is defeated.

Three consequential restrictions have now been challenged:

1. Coefficientwise nonnegative weights were a design choice, not an
   acceptance requirement. Signed weights with all-word shortest-path
   lower potentials remove it. Actual signed tables and their uniform
   bounds have been checked. The cost is a second complete graph and
   exact potential reconstruction; one negative accepting cycle would
   decisively defeat the lower-bound construction.
2. Treating necessary L2 membership as adequate origin admission was a
   search choice, not sufficiency established by its image theorem.
   Complete predecessor DAGs reject the two decisive ghost controls;
   a finite-state actual-front condition gives a cheaper necessary
   refinement. The cost is another exact language product. A legal
   singleton H violating the condition would reject that refinement.
   Free-origin membership alone would still not identify actual H or
   infinitely compatible future evolution.
3. Sharing weights within each of two deep colors was a design choice.
   Physical time modulo four is also invariant under a guarded macro,
   so four independent tables are admissible. This doubles the tables
   and requires four coverage arguments. A macro changing its assigned
   clock component would decisively reject this split. The exact width
   and length identities exclude that failure. No workaround changes
   an original requirement or discards full histories or legal tails.

## 26. The actual singleton front supplies a new all-onset invariant

**All-onset necessary actual-front entry theorem.**
Let z_t(k)=x_t(-t+k),0<=k<9. For t>=9, all these cells lie strictly
left of center. Original Rule30 and the zero exterior give the genuinely
closed triangular map

    z_(t+1)(k)=Rule30(z_t(k-2),z_t(k-1),z_t(k)),

where negative indices are zero. It is a left-front subsystem, not an
autonomous right controller. Starting from the actual full H9 gives
period4 with preperiod0. Its front rows at absolute residues0,1,2,3
are respectively275,379,19,123, using outermost-bit-first encoding.
All512 transitions are independently checked against original Rule30.

For each signature generator F_a, all three initial carry states
coalesce after two input bits. Thus above the lowest two output bits,
F_a has the same triangular action on the top nine signature bits.
A normalized five-letter core has width9 or10. For every normalized
core w of length n>=5, with Pi denoting the front map,

    top9(S(w))=Pi^(n-5)(top9(S(w[:5]))).

The12 coalescence cases and all162 normalized five-letter seeds give
an induction for arbitrary lengths. Every seed orbit has period4 and
preperiod at most4, so for n>=9 the predicate is determined by the first
five deep letters and n modulo four. Width equals2n-1 for deep color1
and2n for color2; the actual singleton width equals t. Hence at every
actual clock t>=18 this predicate must equal its actual front phase.
Every onset T<9 already has an explicit center mismatch in full H12.
For any remaining infinitely compatible onset, take a block

    k >= max(J+2, ceil((18-T)/4), 0),   J<=floor((T+7)/4).

All subsequent complete coupled states then lie in L2, have the actual
predecessor prefix and44-control image, and satisfy this clock predicate.
This is an all-T entry implication under hypothetical compatibility,
not a bounded census. An accepted macro advances physical clock4 and
normalized length2, so four clock components stay separate.

Independent checking proves the local map, complete early H, all seed
orbits, coalescence, all-length formula and finite controls, rejecting
nine negative mutations. Of108 saved rank words,19 pass this necessary
actual-front condition. Both specific27- and28-letter signed counterwords
fail it, independently confirming that their gains do not reject the
tables on the actual singleton domain. The admission counts are only
finite evidence; the entry and formula have mathematical coverage.

The strongest alternative now uses four signed ranks

    R_r(s,u)=psi_(r,s)+sum_i W_(r,s,q_i,u_i),
    q0=15*(s mod2), q_(i+1)=h_(u_i)(q_i), r=t mod4,

on full ordered words in L2 intersected with this actual-front language.
Complete two-carry graphs test nonincrease and one-unit lawful-birth
drops; single-carry graphs supply a uniform lower bound. Prefix defects
are retained in every q_i and in the complete words. Uniform lower bound
plus infinitely many necessary births would give the already proved
conditional all-onset contradiction for0011. New claims requiring proof
are existence and universal descent for all four components, the exact
word-language product and its lower bounds. The saved color1 bounds
remain valid on any subdomain. Later0001 and0111 obligations are unchanged.

The decisive next calculation intersects complete reversed L2 graphs
with an exact suffix/length front recognizer and rechecks both saved
signed color1 tables at clock residues1 and3. A surviving table requires
every live-edge potential and terminal. A new finite countercontrol
requires complete original-rule replay and origin analysis, rather
than automatic rejection on the singleton domain. Neither the ongoing
broader-domain SMT search nor a future failure of this candidate can
establish impossibility of the original goal.

## 27. Complete actual-front word tests and revised rank fitting

**The saved tables still fail on the necessary actual-front word domain.**
The exact suffix/length recognizers retain minimum length9, all162
five-letter seed possibilities and absolute clock. At residues1 and3
their reachable raw sizes are699 and857; verified equivalence quotients
each have22 states. Intersecting with complete reversed L2 and both
guard carries gives13,316 or13,317 live states at residue1, and15,366
or15,368 at residue3, depending on actual predecessor prefix. Each graph
has two terminals. Reachability and coaccessibility are exhausted,
without a state cap or a census-based coverage claim.

At residue1 the first signed table fails again at(f,s,p)=(1,1,39),
now with a33-letter accepted dual and exact gain9. The recovered table
fails at(1,1,87), with a33-letter dual and gain4558944671/726130615.
At residue3 the respective exact gains are9 and1526198039/207465890.
The complete finite left and lawful right histories through eight
original-rule steps are retained. These words satisfy the necessary
actual front, not the whole singleton origin or infinite compatibility.
They reject the saved tables on this larger word domain only.
The nine-cell refinement is mathematically valid but insufficient to
rescue those two specific tables; signed front-domain ranks generally
remain open. Full origin ancestry of these new words is unperformed.

The surgical five-letter suffix-replacement probe found no accepted
two-macro words for the old counterwords. This finite failure merely
rejects that repair; the complete word graphs then supplied the new
countercontrols. Neither probe is promoted to all-onset progress.

New nonnegative tables are being fitted independently at all four
absolute residues. Immediate parent-cycle detection supplies exact
positive cycles and complete pumpable words; each cut restores both
carry states, L2 subset, length and front-recognizer state. This replaces
the slow graph-depth trigger without truncating word coverage. The
saved cut streams reached129,71,83,102 words and124,67,78,97 cycles
for residues0,1,2,3. Residue1 failed numerical face reconstruction with
"numerical face inconsistent"; residue3 ended with "no mathematical
rank resolution". Residue0 and2 streams were deliberately stopped
with exit143 after switching to complete cases. These are unresolved
numerical/model outcomes, not rank-template refutations.

The revised residue1 model retains all old words and cycles and replaces
each of its eight already rejected cases by the full word graph at once:
108,688 variables and231,052 inequalities. An interior-point solve and
exact Farkas recovery resolve this component template as described
below. The independent QF_LRA probe retained the identical smaller
2,156-variable,5,680-row failed cut model; after the complete-domain
refutation passed independent replay, that partial probe was stopped
with exit143 and no solver outcome. Other individual clock components
and signed weights remain admissible; numerical failure does not rule
them out. `front_rank_cut_superseded.json` retains every checkpoint and
the specific replacement reasons.

The actual advance is a proved all-onset necessary clock predicate,
exact exclusion of both old ghost counterwords, complete word-domain
tests and a revised fit retaining all prefix defects. The best surviving
mechanism is still a uniformly bounded-below ordered birth rank on a
more precise actual-origin domain, with separate clock information and
full legal-tail evolution. Its exact remaining obstacle is universal
origin-compatible progress for every T under infinite compatibility.
No0011,0001 or0111 representative is closed. The unchanged209-block
original_returns theorem supplies no singleton coverage.

## 28. The narrower refutation still uses ghost origin states

**Exact nonnegative actual-front residue1 template refutation.**
Complete-case refinement of the residue1 model yields a2,456-row
positive exact Farkas sum with bound-1:198 finite transitions,three
live-cycle rows,144 nonnegativity rows,four graph-initial rows,
2,101 graph edges and six terminals. It cancels every rank weight,
offset and descent-potential coefficient in the108,688-variable,
231,052-inequality model. This rejects the fixed nonnegative additive
template on L2 intersected with the necessary actual-front predicate
at residue1. Its eight complete cases and all198 finite coupled
transition controls are independently reconstructed. Signed weights
are not refuted, and no result for the other three component templates
is inferred. A four-component nonnegative solution to this stated
larger word domain is impossible because its residue1 part is impossible.

**All new decisive finite controls fail their complete singleton origins.**
The strongest possible promotion of this refutation would again require
its selected states to be actual origins. Signature width fixes the
only possible singleton clock h for each finite word; actual singleton
left width is exactly h at time h and at no other time. Compare the
entire left row and complete right row against actual H_h, retaining
all original-rule rows from time0 through the largest selected h.

The four new signed counterwords and the40 distinct finite words used
by the Farkas transitions give44 selected words and202 complete controls.
Their largest unique clock is1,881. All44 left rows differ from their
actual singleton left rows, and all202 right rows differ from their
actual singleton right rows. The full H_1881, entire words and all
comparisons are retained. Independent original-rule reconstruction and
seven negative controls establish these exclusions for the specified
finite states at every possible onset; this is not a census supplying
coverage of all onsets or all words.

Their first differences from actual origins occur at outer-front widths
24 through401. Every selected word therefore agrees with the actual
first23 outer cells despite failing the complete origin. These are
exact finite defect locations, independently recomputed bit by bit;
they give no general depth bound. Increasing the observer from9 to13
would remove none of these selected words. A replacement must retain
deeper prefix defects and the full actual clock, or use a stronger
origin induction, rather than treating a short front as sufficient.

Thus even the new necessary front domain contains enough ghost controls
to refute a template that has not been refuted on actual singleton
states. Its exact larger-domain impossibility remains valid. The
actual-origin premise needed to turn that result into an obstruction
to the requested goal is false for every selected finite transition.
No impossibility theorem for0011 has been found. The confidence10/10
rating remains confined to the exact scoped certificates, not to
unattainability of the goal. A signed, history-aware bounded birth rank
or a stronger exact origin-domain induction remains admissible; its
universal progress obligation is open. All original success criteria
and constraints remain fixed, and all three representatives remain open.

## 29. A lawful third guard defeats the old witnesses but not their tables

**All-onset necessary lawful third-guard theorem.**
Let G be the complete four-update original-rule right map driven by
0011 and define mu(z)=G(z) mod2 for0<=z<32. Four-step radius-one
locality gives head(G(R))=mu(R mod32) for every finite R, without
discarding its higher cells. If p is the next seven-cell control,
the third macro head is necessarily g=mu(p mod32). An infinitely
compatible hypothetical center tail must therefore have three
accepted left macros with branches d=s mod2,e=p mod2,g. This applies
at every late macro after the already proved necessary entry; it
adds no onset restriction and does not make the right controls autonomous.

All32 shrinking five-cell causal cones are independently checked with
the original Rule30 table. The four old signed countercontrols and
all198 finite Farkas transition controls are retained through12
original-rule updates, including complete words, left rows, right
rows and full finite states. All four signed controls fail the third
guard;195 of198 Farkas controls fail it as well. The surviving three
have(s,p)=(103,25),(103,25),(111,103). Nine negative mutations pass.
Thus the two-guard Farkas certificate cannot be reused unchanged on
the three-guard domain, and the four saved signed counterexamples do
not disprove descent on that refinement. These are exact selected
control results, not universal progress.

**Complete three-carry replacement and its attack.**
For normalized dual u, write D_d(u)=trim(P_d+section_u(15d)), with
P0=2000,P1=2002. Initialize q1=15d, q2=h_(P_d)(15e), and
q3=h_(P_e+section_(P_d)(15e))(15g). Read mandatory P_f and then every
remaining letter of the entire u. An input a produces

    (q1',b)=INV(a,q1), (q2',c)=INV(b,q2), q3'=h_c(q3).

Accept only when q1=q2=q3=0, with the complete L2 and actual-clock
front predicates retained. The zero-letter inverse action is a
permutation fixing zero and emits zero from zero carry; removing
trailing normalization zeros therefore preserves zero acceptance.
The existing two-zero rank correction remains exact. Transition cost
is W_p(q2,b)-W_s(q1,a), with the original offsets and both mandatory
prefix costs included. At terminals subtract2*W_p(0,0).

The complete live product at(f,d,e,g)=(1,1,1,1) has212,997 states
at absolute residue1 and245,768 at residue3, with two terminals each.
Independent graph reconstruction, prior potential replay, L2/front
membership and full12-step physical controls show that both saved
signed tables still fail. Their counterword lengths and exact gains
are respectively(37,9),(41,2978607563/1452261230) at residue1 and
(36,9),(48,1221920285/290452246) at residue3. Seven negative mutations
pass. The finite controls agree with0011 through time12 but are not
asserted infinitely compatible. Constant-plus-exceptions encoding
preserves every exact potential value while reducing the main saved
artifact from roughly707MB to152,173 bytes; its complete replay passes.

This decisively rejects reuse of those two tables on the stated
three-guard word domain. It does not refute existence of another
table, actual-origin descent or the all-onset goal. Full unique-clock
origin comparison of these four new words retains H95. None of the
four complete left rows or four complete right rows equals its actual
singleton origin. Six independent negative controls pass. Once again,
the actual-origin premise required to promote a larger-domain
counterexample into an objection to the requested theorem fails.

## 30. A new rank is being fitted on the narrower domain

The surviving mechanism is a uniformly bounded-below rank on complete
origin-compatible guarded states, nonincreasing at each lawful macro
and dropping by at least one at each lawful0->1 birth. Infinite-birth
necessity then gives a direct contradiction for every T. Full words,
prefix defects, all H and the full evolving finite v remain required.
Three guards are a necessary refinement, not sufficient origin coverage;
signed weights, nonadditive ranks and four separate clock components
remain admissible. No original requirement has been relaxed.

A new nonnegative trial at residue1 keeps49 coefficients for each of
the44 stable controls. Old words without a third accepted macro remain
as preserved evidence but supply no transition row in this new model.
Admit a transition only when its third branch equals mu(p mod32).
The cut stream reached156 words and138 cycles; its repeated positive
cycles motivated replacing its most frequent case(1,1,7) by all of
that case's complete graph constraints. The stopped cut process exited
143 and supplies no terminal solver outcome. Its frozen checkpoint,
exact model digest, all words, all candidate tables and all full
12-step controls are retained. These exploratory cuts have not been
promoted to independently verified template refutation.

The replacement probe has215,153 variables and456,888 inequalities,
retaining all prior word and cycle rows. It returned HiGHS status4,
Solve error, and the producer faithfully recorded unresolved status;
it has no exact point, Farkas sum or mathematical solver outcome.
The same retained finite-master subset is submitted separately to
exact QF_LRA with a declared60-second diagnostic budget. Any point
must satisfy every original rational row and then face complete word
validation; timeout or numerical error never refutes the template.
One complete case does not supply
the other cases or the other three clock components. The latest
verified seal before this additional research passed22 proof checkers,
210 negative controls,32,768 local transitions, seven existing gates,
live snapshot verification and all41 protected hashes. That seal's
canonical-source fingerprints become historical when these sections
are appended; it is not a current fresh verification receipt.

The precise remaining obstacle is universal origin-compatible progress
for every T under infinite hypothetical0011 compatibility. This is
unsolved, not a proved impossibility, conditional goal impossibility
or demonstrated resource lower bound. Confidence10/10 remains confined
to independently replayed scoped claims. All three representatives
remain open, and original_returns remains the unchanged209-block theorem
without singleton coverage.

## 31. A two-carry rank escapes the fixed one-carry representation

**Two-carry finite candidate, uniform lower bound and decisive failure.**
For a stable current right control s, put d=s mod2 and e=mu(s mod32).
Both heads are lawfully known without discarding the complete tail.
Initialize q1=15d,q2=h_(P_d)(15e), and define

    R_s(u)=psi_s+sum_i W_s(q1_i,q2_i,a_i),
    (q1',b)=INV(a,q1), (q2',c)=INV(b,q2).

This revises the old one-carry representation. A descent edge on the
complete third-guard graph now costs

    W_p(q2,q3,b)-W_s(q1,q2,a),

with output-prefix P_d, mandatory input-prefix P_f, offsets and the
terminal correction-2*W_p(0,0,0) all retained. The third-guard
zero-normalization proof justifies the correction. The rank at s uses
e=mu(s mod32), so it is a function of the current full word and current
control; it does not assume an autonomous right-control trajectory.
The original one-carry Farkas sums do not refute this larger class.

The identical frozen156-word,138-cycle finite master is lifted to
33,836 variables and37,996 inequalities. An exact rational point
satisfies all these rows and has nonnegative letter weights and
min_s psi_s=0. Consequently R_s(u)>=0 for every accepted normalized
word, by its explicit nonnegative feature sum. Independent checking
reconstructs the entire rational model and all138 pump paths through
the complete L2/clock/three-carry monitors; closed pump states prove
acceptance for every repetition, not just a bounded sample.

The complete graph attack reaches a new37-letter counterword at
(f,s,p,r)=(0,18,54,12) with exact gain2 and bound0. Its full finite
left/right/original-rule histories match0011 through time12. The
producer had supplied42 preceding descent cases, which are not promoted
here as an independently verified universal certificate. The point's
finite feasibility, uniform all-word lower bound and positive counter
gain are independently replayed. Its only possible singleton clock
is73; complete H95 independently excludes both its entire left and
right rows from the actual singleton origin. Eight negative mutations
pass. This rejects this point
on the necessary larger domain, not the two-carry class or the goal.

The best surviving candidate is a repaired two-carry or signed,
history-aware birth rank retaining all complete words, prefix defects,
actual H, absolute clock and full legal v. Add the new word and its
closed pump cycle before refitting, or impose its complete case;
every new point still requires all word graphs and all four clock
components. The precise remaining obstacle is unchanged: universal
origin-compatible progress for every T under infinite hypothetical
0011 compatibility. No0011,0001 or0111 representative is closed.

The continuing two-carry refinement retains the verified first point,
adds this new word and closed pump, and saves a checkpoint before each
new solve. Its mutable state and log are `two_carry_refinement_state_1.json`
and `two_carry_refinement_1.log`; no result from that unfinished
refinement is adopted by this section or by a verification seal.

## 32. Reopening the objection: carry width and the finite master

**The obstruction remains an unproved universal singleton implication.**
The fixed objective is all-onset exclusion of0011, then0001 with
K union {0001} and retriggers, then0111 with pumped C_m and conditional
commutation. Every full H_T and legal evolving v must be retained.
No representative is closed. Existing finite points and larger-domain
refutations do not prove the required implication for every T.
Confidence10/10 refers to that precise limitation of the saved
certificates, not to any claim that the objective is impossible.
There is no proved goal impossibility, conditional goal impossibility,
or resource lower bound.

The strongest established objection to an earlier strategy is explicit:
if the proof requires nonnegative four-bit running-carry weights with
seven-cell offsets satisfying birth descent on the entire necessary
L2/clock1/two-guard domain, then no such table exists. Its premises are
that fixed template, that larger domain and the independently replayed
2456-row Farkas sum0<=-1. The template and larger-domain demand are
design choices, not requirements of the original goal. The Farkas
hypotheses apply to that exact model; they do not apply to signed
weights, larger carries, a third lawful guard or the exact singleton
origin domain. A table on one of these revised domains would defeat
the use of this objection against the goal, without contradicting the
Farkas theorem. The third guard already removes195 of198 supported
finite transition controls. Other obligations would remain: universal
lower bound and progress, all four clocks, and then the other two
representatives.

Three consequential assumptions can be revised. First, certifying a
necessary word superset is sufficient but need not be necessary; exact
origin images and lawful future guards can remove ghost constraints.
Their cost is additional automaton or history state, and their smallest
decisive rejection is a surviving bad path or an actual origin omitted
by the proposed invariant. Second, carry width need not be four or a
multiple of four. The bitwise inverse action can retain any N bits;
partial blocks cost2^N weight states and require exact prefix and
terminal accounting. The decisive check is direct bitwise reconstruction
against the projected feature rows. Third, coefficientwise nonnegativity
is a sufficient lower-bound construction, not an original requirement.
Signed weights with independently checked all-word lower potentials
remain admissible; a negative live cycle defeats a proposed bound.
None of these workarounds changes the success criteria.

The eight-bit refinement completed208 new cuts and saved364 complete
words and346 closed pumps, then exited1 with "numerical face
inconsistent" during exact recovery. No terminal mathematical solver
outcome is asserted. The complete checkpoint, failure record and log
are preserved. They are not evidence of class or goal impossibility.
`carry_width_input.json` freezes all those word and pump constraints.

**Four exact finite projected ranks survive the numerical obstruction.**
For N=4,5,6,7 define q_i as the N-bit inverse carry of the complete
physical signature through the ordered letters and set

    R_(s,N)(u)=psi_s+sum_i W_s(q_i,u_i),   W>=0.

Equivalently q_i=(q1_i+16*q2_i) mod2^N. All3840 local projections
for N=4 through8 agree with direct bitwise actions, and concatenation
induction extends this identity to every length. Every full input and
output word, mandatory prefix and complete closed pump is retained.
The four finite masters have respectively2156,4268,8492,16940
variables and14179,16291,20515,28963 exact inequalities. Every one has
an independently reconstructed rational feasible point. Nonnegative
letter weights give an all-word lower bound min_s psi_s at each width.
This is an exact finite-model result and a mathematical lower bound,
not universal descent or bounded-census coverage.

The width-four point is then attacked on complete212996/212997-state
L2/clock1/three-guard products. It passes25 producer cases and fails at
(f,s,p,r)=(0,30,55,12) on a27-letter word with exact difference
1522732811350022/2677605710917659 against birth bound-1. Complete
original-rule replay supplies all twelve physical updates. Independent
transfer to the other widths compares this same complete word with
each point; template nesting alone does not imply transfer. The word's
exact gains at widths5 and6 are strictly between-1 and0, and its gain
at width7 is0: all four points fail the required birth decrement.
Thirteen independent negative mutations pass. The word's
only possible singleton clock is53. Complete H95 excludes both its
entire left and entire right rows at H53. These finite point failures
do not refute any projected class or establish failure on the singleton
domain.

The surviving mechanism is a repaired additive rank with complete
word-language descent potentials, or an origin-aware refinement of its
domain. Universal descent still requires every accepted word and every
legal control case at every absolute clock. Once that and a uniform
lower bound are independently proved, Section15 supplies the direct
all-onset contradiction from infinitely many lawful births. This
conditional mechanism retains full H and v and does not use the
unchanged original_returns209-block theorem. It has not yet been closed.

The next implementation repairs the365-word finite master and fixes
the24-feature support of its new point. This exploratory support
restriction contracts the new failing case's212996 live states and
450568 edges to five zero-edge components; its73-variable complete-case
fit is producer-exact feasible. These producer outputs are not promoted
to independently verified rank proofs. The complete sparse universal
fit is preregistered in `SPARSE_UNIVERSAL_PREREGISTRATION.md` and saves
`sparse_universal_state.json`, `sparse_universal.json` and
`sparse_universal.log`. It retains every full graph, contracts only
identically zero strongly connected components and counts duplicate
inequalities before removing them. Other cases can have large quotients;
neither compression nor feasibility of one case supplies all-word or
all-onset progress. Any terminal outcome requires independent replay.

## 33. Verification compression: exact identities and a complete criterion

2026-10-12. The result in this section is an exact replacement of the
infinite word inequalities by finite extension inequalities. It does
not assert that the saved sparse coefficients satisfy them. In fact,
the saved complete-case point fails another admissible control case,
as shown below. No word-length cutoff is an assumption of the result.

**Extension and concatenation identities, including the boundaries.**
Write the four-bit generator action as

    T_a(q) = (h_a(q), b_a(q)),     q in {0,...,15}, a in {0,1,2}.

Its bit recursion is ROOT_XOR=(0,1,1) and
SECTION=((0,2),(2,0),(2,1)), using the old input bit to select the
section. Extend it to words by left-to-right scanning:
T_u(q)=(h_u(q),sigma_q(u)). Let F_q(u)[r,a] count readings of letter
a with incoming carry r, without imposing a terminal condition. Then

    h_(uv)(q) = h_v(h_u(q)),
    sigma_q(uv) = sigma_q(u) sigma_(h_u(q))(v),
    F_q(uv) = F_q(u) + F_(h_u(q))(v),
    F_q(ua) = F_q(u) + unit_(h_u(q),a).                 (33.1)

These identities follow directly by splitting the scan after u; in
particular, the carry for v cannot be reset to q. With P0=2000 and
P1=2002, set v=trim(P_d sigma_(15d)(u)). If the untrimmed word is
v0^ell and the second guard holds, the exact difference for the
width-four rank R_s(u)=psi_s+W_s.F_(15d)(u), d=s mod2, is

    R_p(v)-R_s(u)
      = psi_p-psi_s + W_p.F_(15e)(P_d)
        + sum_i [W_p(q2_i,b_i)-W_s(q1_i,a_i)]
        - ell W_p(0,0),                                (33.2)

where q1 starts at 15d, q2 starts at h_(P_d)(15e), e=p mod2,
and (q1',b)=T_a(q1), (q2',c)=T_b(q2). The offset difference is
charged once, the inserted output prefix once, and normalization once.
Splitting the input into pieces partitions the displayed sum exactly;
it creates no extra offset or normalization cost.

Here is an explicit proof of ell=2 on the language used by the code.
An admissible word has length at least nine, ends nonzero, and avoids
01,11,220 even after appending 00. Its last three letters must be one
of the following seven triples. The table gives the unique incoming
four-bit carry that sends the triple to carry zero and its output:

| Input triple | Incoming carry | Section triple |
|---|---:|---|
| 002 | 3 | 200 |
| 021 | 10 | 100 |
| 102 | 2 | 200 |
| 121 | 11 | 100 |
| 202 | 2 | 200 |
| 212 | 7 | 200 |
| 221 | 9 | 100 |

To verify the table, apply the displayed bit recursion four times per
letter. Each h_a is a permutation: given its output bits, recover each
input bit successively by undoing the known xor, then update the
section. Thus each triple has exactly one preimage of zero; there are
no missing carry cases. Enumerating the terminal grammar gives exactly
the seven listed triples. Their sections end in a nonzero letter and
00, proving precisely two trailing zeros. Also h_0 is a permutation
fixing zero and b_0(0)=0. Consequently h_(00)(q)=0 iff q=0, and both
removed letters are read at second carry zero. This proves the last
term of (33.2), not just its sign.

The third guard starts q3 at

    h_(P_e sigma_(15e)(P_d))(15g)

and updates q3'=h_c(q3). Removing the two zeros from the first output
leaves the second section unchanged except for two trailing zeros:
the second carry was already zero before those zeros. Removing any
subsequent normalization zeros preserves third-carry zero acceptance
because h_0 fixes zero and has no other preimage of zero. This proves
that the three raw terminal carries being zero is exactly the three
normalized guards, with no extra boundary predicate omitted.

For the wider features in `two_carry_rank.py` and `carry_width.py`,
replace unit_(q1,a) by unit_((q1+16*q2) & (2^k-1),a). The after-word
feature uses (q2,q3). The extension identity still holds with the
pair of carries as scan state. The output-prefix scan includes its
initialized third carry; the terminal correction is again exactly
-2 W_p(0,0), now in the projected coordinate. The theorem below is
therefore not tied to the frozen 24-feature support or to width four.

**The precise domain recovered from the implementation.** The current
sparse task is the absolute-residue-one product, not all four clocks.
Its finite right-control relation is constructed by `cones()`:
s ranges over seven-bit integers with s&3 != 0, r over four-bit
integers, and p=G(s+128r)&127, with four successive updates

    y <- ((y << 1) | c) XOR (y | (y >> 1)), c=0,0,1,1.

Let S be the set of image controls, retain edges (s,p) with s in S,
and put pred(s)={t mod2: t in S and (t,s) is an edge}. The code
gives 44 controls, 111 retained pairs, and 147 cases (f,s,p),
f in pred(s). Multiple r with the same pair have the same obligation.
Set d=s mod2, e=p mod2 and g=G(p&31) mod2. For each such case,
an admissible word u satisfies all of the following:

1. u starts with P_f, is normalized (last letter nonzero), and u00
   avoids 01,11,220. Equivalently, `phi(u)==0` with the listed BAD
   trigrams in `left_rank.py`.
2. reverse(u) belongs to L2, the output language of
   `second_origin_image.machine()`. This is a necessary origin
   language; membership is not a claim of a singleton history.
3. The DFA `front_word_rank.recognizer(1)` accepts u. On the grammar
   in item 1, this is exactly n=|u|>=9 and: for n mod4=1 the last
   five letters are 12121 or 22121; for n mod4=3 they are one of
   00021,02021,02121,10021,12021,20021,21021. The other residues
   reject. These lists are the stored clock patterns intersected
   with the local grammar, not patterns inferred from a word census.
4. The three successive normalized dual steps exist with branches
   d,e,g, respectively.

The precise finite definition of L2 is also recoverable without an
infinite-history assumption. The first origin transducer's interior
state (q,i1,i2) reads a core letter a, rejects an invalid core triple,
emits 2 if q=1 and otherwise [a=2], and replaces q by q XOR [a!=0].
Its start/finish transitions in `free_origin_image.machine()` encode
leading-zero trimming and the freely chosen final center bit. The
second transducer tracks a subset of this first input recognizer along
with (q,first); it uses the same output rule, suppresses a first zero
output, and allows a final center bit precisely when the input subset
is accepting. The result has 25 states and 91 edges, with -1 denoting
epsilon. Reverse those output edges, swap start and final, and take
epsilon closures: this recognizes u rather than reverse(u). This
finite construction, including the start/finish transitions, is the
definition of the origin predicate used here.

For every case and every such u the required inequality is

    R_p(D_d(u)) - R_s(u) <= B_(s,p),
    B_(s,p) = -[d=0 and e=1].                          (33.3)

Nonnegative W and finite S separately give the uniform lower bound
R_s(u)>=min_s psi_s. The bound does not imply (33.3).

**Coverage lemma for the finite graph.** For a case (f,s,p), form G
with state (q1,q2,x,y,M,z,q3): the three four-bit carries; the last
two input letters, initially the sentinel 3; the epsilon-closed
subset M of the reversed L2 machine; and the clock-DFA state z.
Initialize the carries as above, initialize M and z at their starts,
and consume the mandatory P_f. Thereafter read any a in {0,1,2}
unless y in {0,1},a=1, or (x,y,a)=220. Update the carries as above,
(x,y) to (y,a), M by its epsilon-closed a transition, and z by its
DFA transition. Reject empty M. Accept exactly when all carries
are zero, y is nonzero, (x,y)!=22, M contains its final NFA state,
and z is accepting. Retain only reachable, coaccessible vertices.

There is a bijection between admissible words u=P_f x and accepting
paths labelled x in this deterministic graph. Proof: by induction on
the consumed letters, each coordinate is its specified scan value.
The local rejection rule enforces every internal forbidden substring.
The terminal rule enforces precisely the two padding checks and
normalization. Induction on epsilon-closed subsets says that M is
exactly the set of NFA states attainable on the entire consumed word;
its terminal test is therefore equivalent to L2 membership. The DFA
coordinate enforces item 3. The boundary argument above proves the
equivalence of carry-zero tests to item 4. The initial consumption
enforces item 1's prefix, and the outer case enumeration enforces
all controls. Finally, every vertex on an accepting path is reachable
and has its remaining path to a terminal, so live-state pruning
removes no admissible word. Conversely an accepting path satisfies
each of the four predicates. No induction on an unproved census is
used, and prefixes along a path need not themselves be admissible
complete words.

Assign edge a/b at state x cost
c(x,a)=W_p(q2,b)-W_s(q1,a). Let I be the offset and inserted-prefix
cost in (33.2), plus all four edge costs incurred by the mandatory
input prefix P_f. Let J=-2W_p(0,0). Then coverage and (33.2) give

    R_p(D_d(u))-R_s(u) = I + cost(path(u)) + J.         (33.4)

**Preservation theorem (the finite replacement).** For a nonempty
finite live graph G with start o and terminals A, rational costs,
and the constants I,J,B just specified, the following are equivalent:

(a) Every admissible word satisfies (33.3).

(b) There is a rational H on all live vertices such that

    I <= H(o),
    H(x)+c(x,a) <= H(y)       for every live edge x --a--> y,
    H(t)+J <= B              for every t in A.         (33.5)

(c) Every directed simple cycle has cost <=0, and every simple
start-to-terminal path P satisfies I+cost(P)+J<=B.
The length-zero path is included when o is terminal.

Proof of (b)=>(a): for every admissible prefix path pi ending at x,
maintain I+cost(pi)<=H(x). The initial inequality establishes it for
the empty suffix after P_f. Appending an edge and using its inequality
preserves it. At a terminal, the last inequality and (33.4) prove
(33.3). This is the required extension-preservation lemma.

Proof of (a)=>(c): a simple accepting path is an admissible word by
coverage. If a live cycle had positive cost C, reach it from o and
continue from it to a terminal. Repeating it k times would give
admissible words with difference I+A+kC+J, exceeding B for a large
enough integer k. For example choose k>=0 with
k>(B-I-A-J)/C. Thus no positive cycle exists.

Proof of (c)=>(b): every closed walk decomposes into simple cycles
by splitting at repeated vertices, so every closed walk has cost
<=0. Delete such subwalks from any path; its cost cannot decrease.
Define H(x) as I plus the maximum cost of a simple path from o to x.
The maximum exists over a finite nonempty set. For any edge x->y,
append it to a maximizing path to x and delete closed subwalks;
the resulting simple path to y has at least the appended cost.
This proves the edge inequality. The empty path proves the initial
inequality, and (c) proves each terminal inequality. All maxima are
rational. This completes all implications.

Empty languages are vacuous and must be established by complete
reachability/coaccessibility, not by failing to find a word below a
cutoff. Multiple starts use the same initial inequality at each start;
the proof is unchanged, taking maxima over all starting paths.

For rank synthesis, introduce W,psi,H simultaneously and impose
(33.5) in every case and W>=0. This finite rational linear system
is equivalent to universal descent in the full chosen finite feature
class. It is not only a sufficient relaxation. In particular, it
may use all 44*48 letter weights instead of the frozen support.
The equivalence does not assert feasibility of this system. Signed
weights are also allowed in the theorem, but need a separate lower
bound for a birth-rank argument.

**Exact quotient and further elimination.** The current sparse code
sets unsupported weights to zero and keeps the symbolic linear form
c_e on each edge. It contracts strongly connected components of
edges for which that entire form is identically zero, retaining
every remaining edge inequality, the start cost, and terminal
correction. This contraction is exact for the chosen support:
zero edges imply H(x)<=H(y), and zero paths both ways force equality.
Hence every full potential factors through those components, while
every quotient potential lifts by H(x)=H([x]). A nonzero edge whose
ends collapse must remain as the self-loop inequality c_e<=0.
Duplicate inequalities may be removed, but weighted self-loops may
not. Small cost or cancellation at a floating point approximation
does not justify symbolic contraction. At a fixed rational point,
exactly zero evaluated edges may be contracted for that point only.

There is a second exact compression that does not require a cycle.
Call the start, all terminals, and both ends of every nonzero edge
portals. Retain the nonzero edges. Replace each directed zero-cost
path between portals with no internal portal by one zero-cost edge,
and delete all nonportal vertices. Keep one actual path witness per
new edge. It suffices to discover one such path per ordered portal
pair; there may be arbitrarily many zero-only paths with those ends.

**Zero-interior elimination lemma.** The original and portal graphs
have exactly the same set of accepting path costs, including I,J.
To prove forward coverage, cut any accepting path at all its visits
to portals. Each segment is either a retained nonzero edge or a
zero-only segment represented by a replacement edge. Zero excursions
returning to the same portal may be deleted. The projected path has
the same cost and accepting endpoints. For reverse coverage, replace
each new edge by its saved original zero path and concatenate. The
endpoints are the identical full states, so this concatenation is
legal; it has the same cost. This also shows why merging merely by
feature value would be unsound: matching costs do not match states.

Thus (33.5) can be checked on this graph. A potential can also be
extended explicitly: at a removed vertex v, set H(v) to the maximum
H(u) over portals u that reach v through zero edges with no other
portal. This set is nonempty because v is reachable and a path's
last nonzero edge ends at a portal. Zero edges preserve the maximum;
when the next vertex is a portal, the corresponding portal-edge
constraint bounds it. All nonzero edges already have portal ends.
This proves preservation on the full graph. The same argument works
symbolically for identically-zero forms, before choosing W. The
implementation `eliminate_zero_interiors` takes exact rational costs;
using it on a point is not a proof of validity for other coefficients.

This lemma removes acyclic zero interiors as well as zero SCCs.
It makes no claim that the resulting portal graph is small for every
support. Its coverage does not depend on measured compression ratios.

**The five alternatives considered separately.**

1. Decomposition into verified complete words does not follow from
   this domain: a cut changes carries, origin/front states, prefix
   status, and terminal normalization. Equations (33.1)-(33.4)
   instead give an exact decomposition into state-labelled pieces.
   Each piece can be certified by cost<=H(end)-H(start), and these
   inequalities telescope. A different complete exact decomposition
   removes closed walks until a simple accepting path remains; its
   correctness is the proof of (c)=>(b). Zero-interior elimination
   is a third, cost-preserving decomposition. None resets a carry
   or charges the boundary terms more than once.
2. Extension induction is (33.5), on all live prefixes. It does not
   require every prefix to be an accepted word, or assume acceptance
   is prefix-closed. This is a finite inductively checkable invariant
   with a proved initialization, preservation, and terminal rule.
3. A finite sufficient summary is the full product in the coverage
   lemma. Carries q1,q2 alone determine the width-four increment but
   not the allowed continuations; q3, grammar, origin and clock state
   supply the latter. An independent representation uses one state
   of the reversed origin NFA per run instead of a subset. Every
   accepted word has a run, and every accepting run reads a word in
   L2. All runs reading the same word have identical costs and other
   coordinates. Universal verification over runs is therefore
   equivalent, although the runs need not be unique. This does not
   promise a smaller reachable product: the completed measurement
   for (f,d,e,g)=(1,1,1,1) gives 1,015,838 live NFA-product states
   and 2,203,706 edges, versus 212,997 live states for the existing
   subset product. `verification_compression_nfa.log` records the
   NFA run; the default full graph keeps the existing representation.
4. A well-founded reduction exists conditional on nonpositive live
   cycles: delete a subpath between equal full states from a violating
   path. The shortened path is still accepting, and its violation
   I+cost+J-B cannot decrease. Its edge length strictly decreases.
   An unconditional deletion rule fails on a positive cycle: removing
   it reduces the violation. Such a cycle instead produces arbitrarily
   large violations by pumping, as proved above. The initial P_f is
   fixed outside the path and is never deleted.
5. Under the cycle inequalities, a shortest violating accepting path
   has no repeated vertex. Otherwise item 4 contradicts minimality.
   It therefore has at most |V|-1 edges. Checking simple-path bounds,
   or equivalently the finite potential inequalities, makes existence
   of such a minimal violation impossible. This is a consequence of
   a proved reduction, not an empirically selected maximum length.
   Without the cycle inequalities or the path bounds, minimality
   alone gives no contradiction.

**Checker coverage and termination.** `verification_compression.py`
provides an exact-rational potential checker, zero-interior elimination,
and a finite decision procedure `decide`. The latter propagates maxima
for paths of length at most k from all starts. This identity is proved
by induction on k from its synchronous relaxation. A fixed point
satisfies every edge inequality and is verified again by the checker.
A bad terminal provides a literal violating path. If a strict update
remains in relaxation |V|, its improving path has a repeated vertex;
if all its closed subpaths had cost <=0, deleting them would give a
path of length <=|V|-1 with at least its value, contradicting strict
improvement. Thus it contains a positive closed subpath, which the
procedure returns with exact positive cost. Splitting this closed
walk yields a positive simple cycle if desired. Live-state pruning
supplies both a reaching prefix and a terminal suffix, so pumping
gives an admissible violating word. The procedure terminates by
|V| relaxations. Its length bound is justified by the reduction above.
The public graph routines expect a finite reachable/coaccessible
graph; the constructors establish that premise.

An independent certificate checker must reconstruct the entire graph
from the finite definitions and check (33.5) on every live edge and
terminal, for every one of the 147 cases. Merely checking a supplied
list of edges would not prove closure or coverage. The proof of the
coverage lemma explains why this complete reconstruction represents
every admissible word; the preservation theorem then removes the
need to enumerate words. For a compressed certificate it must also
reconstruct the zero relation or verify every eliminated region's
closure and its portal exits. The finite feasible model is not used
as a coverage premise anywhere in these proofs.

**Exact failure of the saved input point.** Reconstructing the variable
order of `sparse_quotient.json`'s `quotient_solver.values` gives
psi_42=-1, psi_34=0, and no nonzero letter weights at either control.
The lawful case is (f,s,p,r)=(1,42,34,15), with (d,e,g)=(0,0,0).
The word and its normalized next word are

    u = 200212020022221212121
    v = 20002212000221200202121.

The entire u satisfies the prefix, padded grammar, L2, clock-one,
and all three guard predicates. In particular n=21 and its final
five letters are 12121. Direct scans give D_0(u)=v and the next two
branch choices zero. Hence R_34(v)-R_42(u)=1, while (33.3) requires
<=0. This single inequality refutes the saved complete-case point on
the stated word domain, independently of any potential search. By
itself it does not refute the support class. Section 34 supplies the
additional inequalities that do refute that class. Neither result
refutes the unrestricted class or the singleton domain.
The word and exact replay are stored in `verification_compression.json`.

The positive mathematical deliverable is the preservation equivalence
and the zero-interior elimination lemma with both coverage directions.
There is no asserted universal birth-decrement certificate for this
point, and no asserted all-onset exclusion. A replacement rank must
satisfy (33.5) in every case; unrestricted features can be used without
changing either proof. Feasibility of a new rank remains a distinct
synthesis question, not something implied by verification compression.

## 34. Archived exact obstruction to the frozen support

**Status: the frozen 24-coordinate support is infeasible. Do not refit
it.** The certificate is `witness_structure_obstruction.json`, checked
by `verify_witness_structure.py`. Its eleven multipliers are all one;
their exact symbolic sum is 0<=-1. This supersedes the unresolved
optimizer status of the historical sparse-universal run without
modifying that run's artifacts.

The support has coordinates only at controls 25,57,94,121. For any
other control s, its entire weight table is zero as a formal function
of the free supported coefficients, so R_s(u)=psi_s for every u.
This follows from the control index in the feature map, not from a
numerical point. There are 98 retained control pairs with neither
endpoint in that set. Each nonempty such case therefore contributes
exactly psi_p-psi_s<=[s odd or p even]-1. Equivalently, the bound is
-1 on an even-to-odd edge and 0 on every other edge.

The following eleven nonempty cases suffice. The complete word
predicates and original-rule control cones have been independently
replayed for every row; the JSON certificate includes every accepting
path, all three normalized dual steps, and every boundary cost.

| j | s -> p | f | r | Word | Bound |
|---:|---|---:|---:|---|---:|
| 1 | 30 -> 55 | 0 | 12 | A | -1 |
| 2 | 55 -> 29 | 1 | 15 | B | 0 |
| 3 | 29 -> 111 | 1 | 15 | B | 0 |
| 4 | 111 -> 39 | 1 | 14 | B | 0 |
| 5 | 39 -> 89 | 1 | 15 | C | 0 |
| 6 | 89 -> 42 | 1 | 15 | D | 0 |
| 7 | 42 -> 34 | 1 | 15 | E | 0 |
| 8 | 34 -> 74 | 1 | 14 | E | 0 |
| 9 | 74 -> 66 | 1 | 15 | E | 0 |
| 10 | 66 -> 114 | 0 | 14 | F | 0 |
| 11 | 114 -> 30 | 0 | 15 | G | 0 |

    A = 20002020020200000202121
    B = 20021202212100000000000221022102121
    C = 2002022120020200020200020200020212121
    D = 200212100202002022121
    E = 200212020022221212121
    F = 20000000022102021202121
    G = 2000202121202121221000212121021212121

No control on this circuit has a supported weight. Sum all eleven
inequalities: every psi occurs once with each sign, every supported
weight has coefficient zero, and exactly one edge is a birth. Thus

    0 = sum_j (psi_(p_j)-psi_(s_j)) <= -1.

This proof holds even if the 24 allowed weights are signed. It is
an obstruction to a common rank representation, not a claim that
the eleven different input words concatenate into one physical orbit.
No repeatable word-level cycle is inferred from the control circuit.

For E, `witness_structure_path.json` gives the full independent replay.
The normalized output is 20002212000221200202121. Its three branch
choices are 0,0,0. The inserted P0 cost, all 21 scanned edge costs,
and the normalization cost are zero. At the archived numerical point,
psi_42=-1 and psi_34=0, so the complete telescoping calculation is

    [psi_34-psi_42] + cost(P0) + sum_(i=1)^21 cost_i - 2 W_34(0,0)
      = 1 + 0 + sum_(i=1)^21 0 - 0 = 1 > 0.

Here is the accepting path, including the forced prefix. States are
displayed as three carries, the last two input letters, the origin
mask in hexadecimal, and the clock-DFA state. The input/output column
gives the input letter and the first emitted section letter. Every
edge's two rank contributions are separately zero.

| i | Input/output | q1,q2,q3 | Last two | Origin mask | Clock state | W_after-W_before |
|---:|---|---|---|---|---:|---|
| 0 | -- | 0,1,8 | 33 | 3001 | 0 | -- |
| 1 | 2/2 | 15,14,7 | 32 | 1fff000 | 1 | 0-0 |
| 2 | 0/2 | 9,9,12 | 20 | 39c | 2 | 0-0 |
| 3 | 0/1 | 7,8,3 | 00 | 31c | 3 | 0-0 |
| 4 | 2/2 | 12,7,14 | 02 | 1fb0000 | 4 | 0-0 |
| 5 | 1/0 | 3,1,2 | 21 | de8 | 6 | 0-0 |
| 6 | 2/0 | 0,15,13 | 12 | 1ffb000 | 8 | 0-0 |
| 7 | 0/0 | 0,9,2 | 20 | 39c | 9 | 0-0 |
| 8 | 2/2 | 15,6,13 | 02 | 1ff3000 | 12 | 0-0 |
| 9 | 0/2 | 9,1,3 | 20 | 39c | 15 | 0-0 |
| 10 | 0/1 | 7,0,13 | 00 | 31c | 7 | 0-0 |
| 11 | 2/2 | 12,15,2 | 02 | 1fb0000 | 10 | 0-0 |
| 12 | 2/0 | 3,9,13 | 22 | 638000 | 13 | 0-0 |
| 13 | 2/0 | 0,7,4 | 22 | 638000 | 6 | 0-0 |
| 14 | 2/2 | 15,12,11 | 22 | 638000 | 8 | 0-0 |
| 15 | 1/0 | 2,4,6 | 21 | 3fd8 | 11 | 0-0 |
| 16 | 2/2 | 13,11,1 | 12 | 1bdb000 | 14 | 0-0 |
| 17 | 1/1 | 4,6,0 | 21 | 3ff8 | 17 | 0-0 |
| 18 | 2/2 | 11,1,0 | 12 | 1ffb000 | 8 | 0-0 |
| 19 | 1/1 | 6,0,0 | 21 | 3ff8 | 11 | 0-0 |
| 20 | 2/0 | 1,0,0 | 12 | 1ffb000 | 14 | 0-0 |
| 21 | 1/0 | 0,0,0 | 21 | 3ff8 | 17 | 0-0 |

Origin bit 12 is accepting and present in 0x3ff8; clock state 17
accepts. All three carries vanish at the exit. After mandatory prefix
2002, the portal compression is exactly

    x4 --0--> x21,
    entry = (12,7,14; 02; 0x1fb0000; 4),
    exit  = (0,0,0; 21; 0x3ff8; 17).

Vertices x5,...,x20 disappear. None is a terminal or the start, and
all intermediate edges are identically zero on the whole support
family. The original 17-letter suffix supplies an explicit lift.
Including the external boundaries gives start --1--> x4 --0--> x21
--0--> finish at the saved point. All full path states are distinct.
Thus this witness exposes positive entry cost from incompatible
offsets, with no missing normalization and no positive interior cycle.
The representation has discarded all word information at these
controls. Its failure is not loss of word coverage in the automaton.

For this pair the exact set of complete accepting-path costs is
{psi_34-psi_42}, or {1} at the saved point: there is a universal upper
bound, but it exceeds the required bound zero. The same singleton
description applies to each nonempty offset-only case on the circuit.
The combined singletons have no simultaneous legal offset assignment.

For a general finite weighted compressed system, an exact description
of *all* accepting costs is obtained without guessing independently
repeatable cycles. Adjoin start and finish boundary edges and perform
state elimination. Edge labels are sets of symbolic cost vectors;
union is alternative choice, addition is Minkowski sum, and A-star
is the union of all finite sums of members of A, including zero.
When eliminating k, replace the cost set C_ij by

    C_ij union (C_ik + (C_kk)-star + C_kj),

then remove k. Inductively, the labels are exactly the costs of
paths whose internal states have been eliminated. Cutting a path at
successive visits to k proves forward coverage; concatenating the
saved subpaths at the identical state k proves reverse coverage.
After all internal states are removed, the start-to-finish expression
is the exact cost set. The graph and expression are finite; stars
encode arbitrary word lengths. For scalar rational coefficients,
unboundedness above is equivalent to a positive live cycle, and in
its absence the maximum is attained on a simple path, as proved in
Section 33. This does not treat incompatible cycle traversals as
independent choices.

## 35. Extension screening by exact obstruction sums

Let F(s,u) be any proposed feature and define its complete contribution
on the archived jth inequality by

    delta_j(F) = F(p_j,D_(d_j)(u_j)) - F(s_j,u_j),
    S_F = sum_(j=1)^11 delta_j(F).

Normalized outputs, rather than untrimmed sections, are essential in
this definition. For a carry-additive feature, `extension_obstruction.py`
independently compares the direct difference with its inserted-prefix,
all-letter, and minus-two-terminal contributions from (33.2). For
bounded state indicators it evaluates both complete normalized words.

**Necessary-extension lemma.** An extension with coefficients theta_i
must satisfy sum_i theta_i S_(F_i)<=-1. Proof: sum the eleven required
inequalities. All old offsets telescope, all old supported feature
contributions vanish identically, and the right-hand sides sum to -1.
Only the stated new-feature sum remains. In particular, if all S_F=0,
reject the extension for every coefficient domain before fitting it.
For independent nonnegative coefficients, all S_F>=0 is also an
immediate refutation. More generally the coefficient domain C must
intersect the half-space S.theta<=-1; intersecting that half-space is
only necessary, since it tests one positive combination of rows.
The implemented interval-domain screen computes the exact minimum of
S.theta over a product of coefficient intervals. It does not claim
to solve coupled coefficient constraints.

Every function of the control alone has S=0. All 24 old features have
delta_j=0 individually, since their four controls do not occur on the
circuit. This is the precise information loss: incoming and outgoing
words at a control have been identified solely because the control
matches. For example, at control 39 the incoming normalized word from
row 4 and outgoing input C both have length 37 and length remainder 1,
but their counts of readings (carry=13,letter=0) are respectively 0
and 3. A carry-sensitive feature distinguishes them even though length
and phase do not.

The exact first obstruction sums are:

| Feature F(s,u) | S_F | Consequence of this sum alone |
|---|---:|---|
| Any old coordinate or any control-only offset | 0 | Reject |
| Length | 22 | Reject nonnegative coefficient |
| Number of 0 letters | 0 | Reject |
| Number of 1 letters | 17 | Reject nonnegative coefficient |
| Number of 2 letters | 5 | Reject nonnegative coefficient |
| Phi | 0 | Reject |
| Number of readings (q,a)=(0,0) | -41 | Opportunity only |
| Length at control 55 | -10 | Opportunity only |
| Length at control 114 | -12 | Opportunity only |
| Number of 0 letters at control 55 | -8 | Opportunity only |
| Number of readings (0,0) at control 55 | -11 | Opportunity only |
| Number of 2 letters at control 42 | -2 | Opportunity only |
| Indicator s=42 and length mod4=1 | -1 | Opportunity only |
| Indicator s=42 and terminal origin mask=0x3ff8 | 0 | Reject |
| Indicator s=42 and suffix=12121 | -1 | Opportunity only |
| Number of readings (13,0) at control 39 | -3 | Opportunity only |
| Number of readings (13,0) at either control 39 or 103 | -3 | Opportunity only |

The complete eleven delta values for each row of this table, not just
their sums, are in `extension_obstruction.json`. All counts are
nonnegative features; nonnegative coefficients preserve the uniform
lower bound min psi. Finite-state indicators allow signed coefficients
while retaining a finite lower bound. A negative coefficient of length
or an unbounded letter count is not justified by offset feasibility;
it requires a separate lower-bound argument. In particular the live
pump below makes each of length, number of 1s, and number of 2s
unbounded at an unsupported control, so their negative single-feature
extensions have no uniform lower bound there.

**Escaping the original sum is a proved local statement.** If a scalar
feature has S<0, set theta=-1/S>0. Along the simple eleven-control
circuit, initialize psi_30=0 and recursively set

    psi_(p_j) = psi_(s_j) + B_j - theta*delta_j.

The closing value is zero because sum B=-1 and theta*S=-1. Thus all
eleven inequalities hold with equality. This constructs a repair of
the entire archived circuit without optimization. It is not a repair
of every required word inequality.

For F=1_(s=39)*F_(15(s mod2))(u)[13,0], the eleven-vector is
(0,0,0,0,-3,0,0,0,0,0,0). Theta=1/3 and psi=-1 on
{29,39,55,111}, zero elsewhere, make the eleven rows tight. They
also make the ten rows of the next obstruction tight. Nevertheless
this explicit point fails 748 of the 11,776 independently admissible
word inequalities used in the subsequent gate. For instance,
(f,s,p)=(1,30,87), u=20020222102022121 has difference 0 against
birth bound -1. Its 346 saved cycle inequalities all pass. Hence
passing the old cycles and repairing the summed contradiction are
both insufficient; neither the point nor its family is promoted to
a universal certificate.

**A full phase refinement also fails.** The representation
R_s(u)=psi_(s,|u| mod4) is bounded and finite, and normalization gives
|D_d(u)|=|u|+2 exactly. Consequently its complete costs for a case are
the finite set

    {psi_(p,r+2 mod4)-psi_(s,r): r in A_(f,d,e,g)},

where A is the set of terminal length remainders of the exact language.
It is not legitimate to replace A by the remainders present in the
finite input. A candidate satisfying all retained finite word rows
failed on four supposedly absent geometry/remainder cases:
(0,0,1,1;1), (1,0,1,1;1), (1,1,0,0;3), (1,1,1,0;3).
Complete independent graph reconstruction found both terminal phases
in every one. `phase_extension_verification.json` records all terminal
states, accepting counterwords, graph digests, and the 294 phase/case
obligations. The coverage theorem of Section 33 applies to those
reconstructions; no word-length bound was used.

Those accepted words give the refined-state circuit

    (39,1) -> (89,3) -> (106,1) -> (34,3) -> (10,1)
      -> (2,3) -> (66,1) -> (82,3) -> (54,1)
      -> (111,3) -> (39,1).

Only (54,1)->(111,3) has bound -1; all other bounds are zero. None
of these controls has an old supported weight. Thus all 88 phase
offsets telescope to 0<=-1 even when all old weights are retained.
`phase_refinement_obstruction.json` includes a verified accepting
word for every edge. This refutes the whole phase-offset extension,
not just its finite-input point. Again, this is a circuit of required
inequalities, not an asserted orbit of consecutive physical words.

The sums on this second circuit are -16 for global (0,0) readings,
-3 for (13,0) readings at control 39 (or at 39/103), and zero for
all the proposed features restricted to controls 42,55,114. Thus
extensions consisting solely of those latter features are also
rejected. Their success on the first sum cannot help on the second.

**A genuine live pump rejects the global (0,0) feature.** Saved cycle
8 has case (f,s,p,r)=(0,2,2,14), reaching prefix P, loop C, and
accepting suffix Q given by

    P = 2000000212210,
    C = 00212222210002221210,
    Q = 00021221210020222121.

The independent `cycle_checker` verifies every edge, return to the
identical full seven-coordinate state, the reaching prefix, and the
accepting continuation. Therefore P C^k Q is admissible for every
k>=0. This is the required repetition proof, not merely a cycle in
a projected control graph. The old supported feature vector is zero,
and global (0,0)-reading count has complete difference 1+3k; direct
normalized replays at k=0,1,2 give 1,4,7. Exact edge addition proves
the formula for all k. Hence a positive coefficient gives unbounded
gain on a live accepted pump. The first obstruction requires that
coefficient to be at least 1/41 in a single-feature extension, whereas
this case requires it to be nonpositive. The proposed single-feature
family is therefore impossible, regardless of coefficient sign.

**Local carry repairs must also be screened against other rows.**
Using only already retained admissible words, form an edge s->p when
all old supported contributions and the proposed new feature's
complete delta are zero. A negative-bound circuit again proves
0<=-1 for every value of the proposed coefficient. This test rejects
each proposed single-control repair, including (13,0) at control 39.
It also rejects tying that coordinate at both 39 and 103, despite
the structural motivation that these controls agree modulo 64.
For the latter, a certified zero-delta circuit is

    34 -> 74 -> 66 -> 82 -> 54 -> 111 -> 39 -> 89 -> 106 -> 34,

with its only negative bound on 54->111. All words, actual r values,
normalized outputs, and zero deltas appear under the feature's
`single_feature_family_null_word_screen` in `extension_obstruction.json`.
This is an exact family obstruction obtained without refitting or
enlarging a word census.

**A structurally motivated remaining candidate is a joint carry map.**
Instead of selecting a feature from one failed row, retain independent
transition counts that distinguish the mismatched incoming/outgoing
carry histories at more than one control. Among all four-bit
control/carry/letter coordinates, the following nine have negative
sums on both archived circuits and nonpositive gains on all 307
saved cycles whose old supported vector vanishes identically:

| (control,carry,letter) | First sum | Second sum |
|---|---:|---:|
| (39,1,2) | -2 | -2 |
| (39,9,0) | -2 | -2 |
| (39,13,0) | -3 | -3 |
| (39,14,0) | -2 | -2 |
| (39,15,0) | -2 | -2 |
| (111,4,1) | -1 | -1 |
| (111,5,1) | -1 | -1 |
| (111,11,0) | -1 | -1 |
| (111,11,1) | -1 | -2 |

For independent nonnegative coefficients, the first necessary
constraint is

    2 theta_(39,1,2) + 2 theta_(39,9,0) + 3 theta_(39,13,0)
      + 2 theta_(39,14,0) + 2 theta_(39,15,0)
      + theta_(111,4,1) + theta_(111,5,1)
      + theta_(111,11,0) + theta_(111,11,1) >= 1.

The second has one additional theta_(111,11,1) on the left, so the
first implies it. Assigning 1/15 to each coefficient passes both
summed tests. Nonnegative combinations also preserve all 307 null
cycle inequalities by linearity. The joint null-word circuit test on
the retained admissible rows found no obstruction for these nine
coordinates together; that negative search result is not a feasibility
certificate. No extended family has been proved universally feasible.

These are ordinary coordinates of the unrestricted four-bit feature
map already present in the code. Their complete obstruction vectors
are stored in `extension_obstruction.json`, alongside the sums of
every other controlled four-bit coordinate. Thus the proposed change
is to restore particular lost carry histories, not to increase a word
cutoff. The reason it escapes the *two specified* summed contradictions
is proved by the displayed vectors and admissible coefficient cone.

The full remaining obligation is still (33.5) for every complete
admissibility graph, with the expanded coordinate vector on every
edge, both prefixes, and terminal correction. Adding coordinates
invalidates any old contraction whose formerly zero edge now has a
nonzero symbolic form; zero SCCs and zero interiors must be recomputed.
The original full state already tracks every new coordinate's
increment, so the coverage and preservation proofs remain valid.
A bounded state refinement must similarly retain enough state to
compute its own complete contribution. Neither a nonzero obstruction
sum, a successful local repair, nor feasibility of an offset subsystem
is substituted for this universal gate.

Reproduction uses `uv run --no-project python` on
`verify_witness_structure.py`, then `phase_extension_verify.py` when
reconstructing its complete graphs, and `extension_obstruction.py`.
`test_verification_compression.py` checks exact terminal boundaries,
cost-preserving lifts, positive-cycle detection, rational inequalities
at and on both sides of a boundary, coefficient-domain rejection,
and the normalization mutation. No optimizer is called by these
extension analyses.

## 36. Direct defect-budget attack: unbounded birth gain and replenishment

**Archived: both defect-count arguments failed.** No offsets or additional
features are being fitted. Section 37 records the completed balances and
the origin-property audit.

The proof attempt and full derivation are in
`constraint_relaxations_strengthening.md`, Section 7. It begins with
the finite-budget telescoping proof for arbitrary singleton onset r,
then tests discrepancies from the two exact period-seven left templates.
It does not resume coefficient fitting or enlarge an observer.

For n>=3, the complete finite configuration with left 4032+2^(7n),
center 0 and right 14 has lawful heads 011 and center 0011 through time
12. Its count of left-template discrepancies inside the moving support
changes from n+5 to 6n-11 at the first birth, an unbounded gain 5n-16.
The proof uses separated radius-four cones, not a bounded census.
Subtracting the template's exterior baseline yields a finite signed
count, but the complete legal configuration (left,center,right)=
(233408,0,94), matching through time20, has signed block counts
7,-12,-12,9,12 and heads01100. Thus a death and a quiet step replenish
the amount spent at its birth. Both controls are nonsingleton; neither
refutes an origin-specific potential or proves its coverage.

The response-window fallback compares the two equal heads guaranteed
at a birth b against the exact q=1 requirement of b+C+1 heads, where
C=floor((r+7)/4). The legal 01100 control shows why the reset alone
does not supply the missing interval. General q retains the full
all-phase endpoints of Section9; coverage remains unproved.

`check_defect_budget.py` verifies the targeted examples using the existing
independent original-rule truth table and complete zero-exterior updates.
`defect_budget_checks.json` retains 73 physical rows. The unproved
singleton inference is a bound on cumulative replenishment, or adequate
window coverage, from complete H_r and the exact coupled evolution.
This is deliverable3, a substantive unsuccessful proof attempt; no
all-onset0011 exclusion or new singleton progress lemma is claimed.

## 37. Complete balance audit and fixed singleton-edge insufficiency

Section 8 of `constraint_relaxations_strengthening.md` states both exact
balance laws, with separate birth, death, quiet-step, and exterior terms.
The unsigned count has a bulk template-switch gain; the signed count
retains physical gains, positive death-switch gains, and no proved
time-independent lower bound. Equation (29) gives the precise sufficient
telescoping condition with a bounded total gain, without requiring local
nonincrease. That bound is not established.

The examined origin predicate is exact symmetric support together with
the singleton's first q moving-left-edge bits at the absolute clock.
The triangular recurrence proves it initially and preserves it under
every actual update. In particular the outer prefix is110 from time2,
excluding both archived initial seeds structurally. This exclusion is
not used as a progress lemma.

For every fixed q>=3, a disjoint-cone construction preserving this
predicate and lawful finite coupled evolution still permits unbounded
unsigned birth gains, and another permits unbounded signed quiet-step
gains. The latter adds separated isolated ones at indices44+14i, each
contributing exactly+3 to D0 in four steps; a prescribed singleton top
strip contributes at most2q+8 in absolute value. These are all-width
proofs of insufficiency of the selected origin predicate, not claims of
singleton reachability or infinite compatibility. No replacement count
is proposed and no full-origin impossibility conclusion is drawn.

The window gap is now expressed spatially: the reset supplies the first
eight P1 bits, whereas the q=1 bridge at birth b needs the first
4(b+floor((r+7)/4)+1) bits. This exceeds singleton width r+4b by
8,11,10,9 for r modulo4 equal to0,1,2,3. Section 38 strengthens the
conclusion: finite support forbids that amplification under compatibility.
An independent right theorem forcing the window would still finish the
bridge contradiction. General-period coverage also remains unproved.

**Outcome C accepted and archived: no finishing mechanism.** The failed inference is that the
proved singleton exterior/front facts control interior replenishment or
amplify a two-head reset to the onset-dependent bridge endpoint. Full
singleton history could impose additional interior constraints, but no
such constraint with the required quantitative effect is obtained here.

`check_origin_balance.py` independently checks1024 balance identities,
the four archived transition decompositions,81 singleton physical rows,
and12 controls for each separated-component construction. It records
`origin_balance_checks.json`; these finite checks supplement, rather than
replace, the induction and arbitrary-width proofs.

## 38. Compatibility forbids amplification; independent right direction unresolved

N and D are retired, and the fixed moving-edge strip is not enlarged.
Sections 8.3 and 9 of
[constraint_relaxations_strengthening.md](constraint_relaxations_strengthening.md)
give the proof and independent investigation.

Fix an integer onset r>=0 with complete singleton history H_r, a birth
block b>=1 after A0 entry, and C=floor((r+7)/4). Assume 0011 coupled
compatibility at every integer time from r through r+4(2b+C+1),
inclusive, as follows in particular from infinite
compatibility. The actual complete left row A_b has width w=r+4b and
zero exterior. The proposed constant-head bridge window has
L=b+C+1 heads equal to one, hence masked response (1100)^L. Boundary
coding forces d_1(A_b)>=4L+1. Since P1=(1111110)^infinity has a one
at distance w+1 or w+2, zero exterior forces d_1(A_b)<=w+2.
The lower bound exceeds the upper bound by 7,10,9,8 for r modulo4
equal to0,1,2,3. Thus left-reset amplification cannot supply this window
while preserving compatibility.

This is a necessary left constraint forbidding the window under
compatibility. It is not failure of the bridge: an independently
established right constraint forcing an adequate window from the exact
singleton-derived onset row would contradict compatibility. General
periodic windows retain the all-phase endpoints of Section 9.

The independent check uses complete H_r and the exact whole-row map
G_c(R)=((R<<1) OR c) XOR (R OR (R>>1)), with imposed drive0011.
It neither filters by left guards nor substitutes a free incoming stream.
For each r=0,...,64, it finds a finite constant window; r=3,16,26,56
also have certified nonconstant windows within the declared search.
For r=56, a period-seven head window has t0=56,U=168, whereas the
best constant window in the same search has t0=429,U=866. This origin
already mismatches the imposed center at r; the certificates do not
assert compatible singleton futures. Other origins, including r=6 and
r=20, match initially but fail before the certified horizon.

`check_right_windows.py` records complete origin rows and certificate
endpoints in `right_windows_checks.json`. It checks64 original singleton
updates,7,942 independent scalar right updates, and48 endpoint mutation
rejections. Search bounds are r<=64,257 evolved blocks,a<=96,q<=32,
all four phase offsets, starts after observed A0 entry, and complete
available endpoints. Finite certificates establish no settling claim.

**No new all-onset right-dynamical implication forcing an adequate window
has been obtained.** Neither finiteness of the initial right row nor
the complete-origin construction currently gives the needed induction:
right support grows, onset drive phases restart, and the existing exact
rewrite retains the unbounded tail. No theorem that every finite right
row eventually settles is assumed or proved. No right-side counterexample
is proved either. The existing certificate test is not promoted as a new
coverage lemma. Outcome C remains archived.

## 39. Escape audit: recurrent gaps of at least nine are necessary

The [finite escape audit](ESCAPE-AUDIT.md) proves a new conditional
right-dynamical obstruction for all finite or infinite tails: infinitely
many births with eventually all birth gaps at most eight force eventual
head period seven or eight. Its complete eleven-cell birth-return graph
has 105 vertices and 785 labelled edges, with an independently verified
component-rank certificate. The singleton bridge therefore requires
infinitely many gaps of at least nine for every hypothetical escape.

The audit specifies the surviving bounded and unbounded gap classes and
attempts seven/nine and doubling clocks with single finite right rows.
Both examples fail exact singleton origin and later their prescribed
clocks. Those failures are not generalized to the surviving classes.
This is a new outcome C, not an all-onset exclusion or construction.
