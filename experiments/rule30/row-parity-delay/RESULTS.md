# Arbitrary finite row-parity words from separated Rule 30 seeds

Date: 2026-09-26. Written uniform proof with finite implementation controls.
No solution to P1, P2, P3, LE, R1, or BWH+ / PSI follows.

Every finite binary word is the initial row-parity word of some finite
Rule 30 seed. Consequently no universal finite-state autonomous factor can
output row parity, even if its state encoding is nonlinear and nonlocal.
This strengthens the scope of the existing additive linear-closure
obstruction for this particular observable. It is a statement over the
class of finite seeds, not a complexity claim about the singleton orbit.

## 1. Parity, adjacent pairs, and the summation domain

Write F for Rule 30 on finite binary rows and use addition over F_2. Define

    sigma(x) = sum_i x_i,
    pi(x) = sum_i x_i x_(i+1).

All sums run over the integer line and are finite. The local polynomial
gives the exact identity

    sigma(Fx) = sigma(x) + pi(x).                         (1)

For a set S of occupied positions, pi is therefore computed by

    sum((i+1) in S for i in S) & 1.

The number of occupied sites does not bound their coordinates. In
particular S={5,6} has sigma=0, pi=1, and F(S)={4,5,7}, with next parity
one. Summing adjacent pairs over range(-len(S),len(S)) incorrectly gives
pi=0 for this example.

If r(x) is the number of maximal runs of ones, their lengths give
pi(x)=sigma(x)+r(x) modulo two. Thus sigma(Fx)=r(x) modulo two as well.
Neither identity is a conservation law or a closed recurrence in sigma.
Equation (1) is not an identity between ordinary integer population counts.

## 2. A two-one seed with an arbitrary first parity-change time

**Delayed parity lemma.** For every integer n>=1, the seed

    s_n = {0, 2n-1}

satisfies

    sigma(F^t(s_n)) = 0 for 0<=t<n,
    sigma(F^n(s_n)) = 1.                                 (2)

Let a(t)=F^t({0}) and let b(t) be its translate by d=2n-1. The two
extreme cells of a(t) are at -t and t and have value one; those of b(t)
are at d-t and d+t. For arbitrary binary rows a,b, the Rule 30 polynomial
gives the exact discrepancy formula

    F(a+b)_i + F(a)_i + F(b)_i
       = a_i b_(i+1) + b_i a_(i+1).                     (3)

At every time t<n-1 the support intervals have a gap of at least three
between their nearest occupied endpoints. Both cross terms in (3)
vanish. Thus through time n-1 the combined orbit is a(t)+b(t), and its
parity is zero since the two translated rows have equal parity.

At time n-1 the nearest endpoints are n-1 and n. The cross term in (3)
is now exactly the singleton at site n-1: both endpoint cells are one,
and no other adjacent cross pair exists. Therefore

    F^n(s_n) = a(n) + b(n) + {n-1}.

The first two terms again cancel in total parity, proving (2). The proof
uses support edges and one local interaction, not the interior singleton
pattern. The statement specifies only the first n+1 parities; subsequent
parities need not be zero.

The offset 2n-1 is essential. For the offset 2n, the nearest endpoints at
time n-1 are two sites apart, so the cross term is still zero and the
parity at time n is zero.

## 3. Every finite parity word is realizable

**Finite-word theorem.** For N>=1 and any word w_0,...,w_N, there is a
finite seed supported in [0,4N^2+2N-1], with at most 2N+1 ones, whose
row parities at times 0,...,N are exactly that word.

Set s_0={0}, and use s_n from (2) for 1<=n<=N. Put

    v_n(t) = sigma(F^t(s_n)),      0<=t<=N.

The matrix v_n(t) is triangular: v_n(t)=0 for t<n and v_n(n)=1.
Consequently there are unique coefficients b_0,...,b_N in F_2 with

    w_t = sum_(n=0)^N b_n v_n(t),   0<=t<=N.             (4)

They are obtained successively by b_t=w_t+sum_(n<t) b_n v_n(t).
Realize their sum by a union of translated seeds:

    S = union_(n: b_n=1) (4N*n + s_n).                   (5)

Every seed block has diameter at most 2N-1. Distinct blocks have initial
separation at least 2N+1 between their nearest support positions. Their
radius-N cones therefore remain disjoint through time N, and no cross
term in (3) occurs in an update before that time. Parity of the union is
the sum of the individual parities, giving (4). The support and population
bounds follow directly from (5). For N=0, use the empty row or {0}.

If a nonzero seed is required when w is the all-zero word, s_(N+1)
has that prefix by (2). No assertion is made that every infinite binary
word is realizable by a finite seed.

## 4. Exact obstructions to proposed parity closures

**No universal finite-state autonomous factor.** Suppose a map h from
finite rows into a finite set Q, an autonomous map g:Q->Q, and a readout
r:Q->{0,1} satisfy h(Fx)=g(h(x)) and r(h(x))=sigma(x) for every finite x.
Each state supplies one output word of any fixed length, so at most |Q|
such words are possible. Section 3 supplies 2^(N+1) words of length N+1
for every N. This is impossible. The argument does not require h to be
local, linear, additive, or injective. A finite phase clock can be
adjoined to Q and does not change the conclusion.

More quantitatively, any deterministic autonomous state model that
reproduces the first N+1 row parities of every finite seed requires at
least 2^(N+1) distinguishable initial states. This is a bound for this
model, not a computational lower bound for P3. A transducer receiving
fresh external input, a growing state, or a finite-dimensional real
state with infinitely many possible values is not excluded.

**No universal finite-memory recurrence for parity.** For any proposed
memory length q>=1, the two nonzero seeds s_q and s_(q+1) have the same
q-bit all-zero parity prefix and opposite next bits. Thus no Boolean
function of the preceding q parities predicts the next one for every
finite seed. A fixed warm-up T or finite phase clock also fails: the
finite-word theorem realizes words agreeing through time T+q-1 and
disagreeing at time T+q.

**Temporal linear independence.** The functions E_n(x)=sigma(F^n x)
are linearly independent over F_2. In any finite proposed relation,
evaluate at s_m, where m is its highest nonzero index. Every earlier
term is zero and E_m(s_m)=1 (use s_0 when m=0). Thus no nonzero constant-
coefficient linear recurrence, including one starting at a fixed later
time, holds universally over finite seeds. This also follows from the
strict widths 1,2,4,6,... of these functions in the retained
[interaction-width theorem](../additive-width-growth/RESULTS.md).

## 5. Relation to the proposed projections and to the prize problems

The [left-edge frame](../one-way-rise-wave/RESULTS-MOVING-OBSERVERS.md)
already gives the exact integer update

    W_(t+1) = (W_t << 2) XOR ((W_t << 1) OR W_t),
    c_t = bit_t(W_t),        W_0=1.

The fixed-prefix power-of-two period theorem is already proved in the
[directed-wave report](../one-way-rise-wave/RESULTS.md), section 3.
A unary map applied over a driver period P gives period dividing 2P,
not period at most two in physical time. The previous
[401-column audit](../p1-period2-invariant/RESULTS-A12-COMOVING-COLUMNS-AUDIT.md)
retains the measured periods and transients. No such census is repeated
here. The boundary-transfer report supplies an
[actual compatible rational-limit control](../one-way-rise-wave/RESULTS-POLAR-TRANSFER.md)
against inferring center nonperiodicity from growing strip periods.

The row-parity construction adds an exact obstruction for another
projection. Arbitrarily complex finite parity words can be prescribed by
choosing the seed. This is not randomness, entropy, or aperiodicity of
the singleton's parity sequence, and row parity is not the center bit.
The two-one controls themselves can be placed entirely to the right of
the center. Their parity can change before the center receives any
signal. The result therefore supplies no missing transfer to LE or R1.

## 6. Verification

The [checker](verify_row_parity_words.py) expands the local Boolean
polynomial, constructs the parity-word basis through N=8, and checks
several prescribed words after assembling separated finite seeds. An
independent bit-packed simulator checks the constructed set-based
trajectories. The shifted-pair summation bug, the wrong gap 2n, and the
parity-conserving Rule 150 serve as controls. The
[saved certificate](verification.json) records the actual seeds, their
parity words, and input fingerprints.

The all-n and all-word statements are the written proofs above. The
finite controls test the implementation and do not establish those
unbounded quantifiers by enumeration. No old trajectory census,
conservation-rank search, mask-degree witness, or diagonal-period search
is rerun.
