# Exact boundary control does not erase the right half-line's memory

Date: 2026-09-27. Written all-length proofs and independently checked
finite return certificates. P1, P2, and P3 remain open.

## 1. The ancestry bridge and the domain being tested

The [finite-ancestry theorem](../finite-ancestry-tail/RESULTS.md) recovers
the singleton row from a sufficiently long finite past **and its entire
known right half**. It does not recover that right half from the center
trace. The [trace-tail quotient](../p1-period2-invariant/RESULTS-TRACE-LEFT-EDGE.md#7-scope-audit-the-singleton-orbit-is-already-irreducible)
also supplies no additional constraint on singleton iterates, which are
already irreducible. The
[mask scope audit](../local-manifold-coordinates/RESULTS-MASK-DEGREE-AND-EDGE-SCOPE.md#7-a-singleton-fiber-at-time-zero-does-not-cover-eventual-periodicity)
retains the unknown onset, fixed time lag, and actual origin needed for P1.

A proposed intermediate bridge is that a long common center history
should determine a small right window when both right halves started at
zero. The result below refutes this bridge if the preceding center drive
is otherwise arbitrary. It identifies exactly where the actual singleton
restriction is lost: zero initialization plus an arbitrary finite boundary
prefix can produce **every finite right row**.

The [older half-line report](../../../docs/rule30/RESULTS-other/RESULTS-lock-driven-halfline.md)
already measures the zero-initialized response to the fixed drive `01`.
Its long nonlocking samples are not an infinite aperiodicity theorem.
The exact [periodic-cylinder report](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-cylinders.md)
supplies the two shields reused here. The
[isolated-pulse prehistory](../isolated-pulse-bound/RESULTS.md#a-finite-prehistory-for-the-canonical-maximum)
solves a specified two-step inverse problem, rather than the all-length
boundary-to-row bijection below. The claim card and duplicate-search scope
are in [SCOPE.md](SCOPE.md).

## 2. Boundary prefixes biject to finite right rows

Write `R^b_i(t)` for the driven half-line

```text
R_i(0)=0,                         i>=1,
R_0(t)=b_t,
R_i(t+1)=R_(i-1)(t) XOR (R_i(t) OR R_(i+1)(t)),   i>=1.
```

No equation is imposed at site zero. By finite propagation,
`R_i(T)=0` for `i>T`.

**Boundary controllability theorem.** For every `T>=0`, the map

```text
(b_0,...,b_(T-1)) -> (R_1(T),...,R_T(T))                    (1)
```

is a bijection from `{0,1}^T` to `{0,1}^T`. If two boundary words first
differ at index j, their final rows have rightmost difference exactly
at site `T-j`. Consequently fixing the first K boundary bits, `0<=K<=T`,
fixes exactly the rightmost K final cells; the other `T-K` cells are free.

**Proof by explicit inverse.** Given any target `w_1,...,w_T`, put
`z_T=z_(T+1)=0` and solve, successively for `i=T,...,1`,

```text
z_(i-1)=w_i XOR (z_i OR z_(i+1)).                          (2)
```

The recovered boundary `z_0` is `b_(T-1)`, and `z_1,...,z_(T-1)` is the
unique previous right row supported in `1,...,T-1`. All further outputs
are zero. Repeat (2) at lengths `T-1,...,1`. The last row is empty, giving
the zero initialization and exactly T recovered boundary bits. Every
step is forced, proving existence and uniqueness, including `T=0`.

For the difference statement, the rows agree until the first differing
boundary bit at time j. Their next rows differ only at site one. If the
rightmost current difference is at d>=1, left permutivity forces a
difference at d+1 at the next step and none farther right. Any later
boundary difference can enter only at site one. Thus the rightmost
difference reaches `T-j` at time T. Equivalently, the cells can be written

```text
R_i(T)=b_(T-i) XOR G_i(b_0,...,b_(T-i-1)).                 (3)
```

Two final rows agree at sites `T-K+1,...,T` if and only if their boundary
words agree at indices `0,...,K-1`. Bijection (1) then leaves every
assignment to the other cells possible. QED.

**Domain equivalence.** A right half initialized at zero, driven through
an arbitrary finite prefix, and then given a fixed periodic boundary
has exactly the same possible post-onset evolutions as that periodic
boundary started from an arbitrary finite right row. One direction is
finite propagation; the other is (1), padding any finite row by zeros.
Period phase can be specified at the onset. This equivalence does not
hold if the whole preceding boundary prefix is required to equal the
actual singleton center prefix.

## 3. The retained shields and their complete all-time argument

Let `G_a` be one right-half update with boundary a and `B=G_1 o G_0`.
For a word u, `[u]` is its right-prefix cylinder, with arbitrary infinite
continuation. The retained prefixes, printed site one first, are

```text
u_124 = 1110011000001100100101010000010000101111111010001011000100101001010110110110010000010001010100011101011101000100110010101010
u_104 = 10001100101111001011000111001001000111010100100100111110000100100001111011110000011111011000001010101100
```

Their exact return and observation assertions are

```text
B^5([u_124]) subseteq [u_124],   r_0...r_9  = 1101000100;
B^7([u_104]) subseteq [u_104],   r_0...r_13 = 11001101000100.       (4)
```

These are reused results, not newly discovered cylinders. The retained
certificate is
[`torus_prefix_cuts.json`](../r1-isolated-column/torus_prefix_cuts.json).
The independent checker here reads only the two successful prefixes
and checks all 1,024 and 16,384 relevant exterior words, respectively.

For completeness, the finite-to-infinite implication is as follows.
After L radius-one steps, the returned first N cells depend only on the
initial first `N+L` cells and the boundary word. All `2^L` exterior
assignments to those cells are checked, together with the site-one
observations through time `L-1`. Cells beyond `N+L` cannot affect these
outputs. At time L the actual half-line is again in the same cylinder,
and the boundary phase is the original phase because L is even.
Induction applies (4) at every block, using the actual new tail each
time. This proves the infinite periodic observations, without treating
the exterior bits as independently refreshed controls.

The words in (4) have minimal periods 10 and 14. In particular their
bits at relative time `4+70m`, `m>=0`, are always respectively zero and
one. The common alternating boundary is zero at those times, so the
gated masks `(1+C)r` also differ. This discrepancy progression is
sufficient below.

## 4. Persistent memory with any common initial boundary prefix

**Persistent-memory theorem.** Let d be any binary word of length K.
There are two boundary words b and b' of the same length `T=K+124`,
both beginning with d, such that the two drives

```text
b (01)^infinity,                 b' (01)^infinity               (5)
```

from the identical zero right row have site-one outputs, from time T,
exactly the two periodic words in (4). Hence their outputs and gated
masks `(1+C)r` differ at every time `T+4+70m`, despite identical boundary
drives at every time from T onward.

**Proof.** First apply the control word `d 0^124` and call its final
right row a. Prescribe two target rows supported in `1,...,T`. Both
agree with a at the rightmost K cells. At sites `1,...,124`, prescribe
`u_124` for the first target and `u_104` followed by twenty zeros for
the second. The fixed-prefix conclusion of (1) supplies a unique control
word for each target and guarantees that both begin with d. Append the
same alternating drive, with value zero at time T. The two target rows
belong to their respective cylinders, so (4) supplies the claimed full
future traces and discrepancy progression. QED.

For any requested common-history length H, choose m with `4+70m>=H`
and compare the two systems at `S=T+4+70m`. Their boundary histories
agree on the entire interval `[S-H,infinity)`, but their present site-one
bits and gated masks differ. Both still have the exact zero-initialized
driven past.
The same fixed pair supplies these arbitrarily late comparisons.

There is no requirement that d be free: it may be any fixed initial
segment of the actual singleton center. The theorem does not permit
the independently chosen intervening controller bits to be called actual
singleton bits. A fixed initial prefix is weaker than retaining the
whole actual prefix through the periodic onset.

The construction controls in [controllers.json](controllers.json) give
explicit equal-length words for `K=0,T=124`, and for `K=8,T=132` with
the actual first eight center bits `d=11011100`. Both entire finite
target rows and every controller bit are recorded. These four words
illustrate the uniform inverse, rather than establish its quantifiers.

## 5. What this resolves, and what remains open

The counterexample rules out fading-memory synchronization, including
eventual agreement of the gated mask, from common boundary history on
zero-initialized right halves with arbitrary finite boundary prehistories.
It also rules out any fixed amount of agreement
with the actual initial center prefix as a repair: d was arbitrary.
It does **not** refute eventual periodic response, because both exhibited
responses are periodic. Nor does it prove that the unchanged zero-initial
drive `01` is aperiodic; the old finite sweep decides neither possibility.

The driven initialization is not full finite-row ancestry. The equations
at zero and to its left are absent. Indeed, after the periodic onset the
two adjacent prescribed columns are periodic, so the retained
[finite-left cylinder deadlines](../../../docs/rule30/RESULTS-r1/RESULTS-r1-cylinder-deadlines.md)
exclude a compatible finite-left row maintaining them forever. These
controls therefore cannot be promoted to equal-center pairs with `J=0`
or to the actual same-orbit pair `F^T(delta_0),F^(T+p)(delta_0)`.

There are exact simple locking controls. With a constant zero boundary,
`r_(t+1)=r_t OR R_2(t)` is monotone. With a constant one boundary, the
first-two-cell possibilities, allowing either exterior bit, are

```text
00 -> 10 or 11;   01 -> 01;   10 -> 00 or 01;   11 -> 00.       (6)
```

If 01 is ever reached, r stays zero. Otherwise the states alternate
between 00 and {10,11}, so r is eventually alternating. Thus either
constant boundary makes site one eventually periodic for every initial
right half, finite or infinite. In the zero-initial constant-one case,
the first two cells reach 01 after two steps. These controls verify the
direction of the proposed response mechanism but do not extend it to
nonconstant periodic boundaries.

For the first nonconstant drive, the retained periodic-cylinder source
already proves that no finite prefix-cylinder cycle is preserved at
**every two-step update**. Its 10/14-step shields demonstrate recovery
after intermediate loss of a determined prefix. Therefore a new
two-step blocking-pair census would duplicate a closed obstruction.
Whether the unmodified zero-initial `01` orbit eventually enters a
periodic-output basin remains open. For P1, the sharper obligation is
to exploit the full actual boundary/left-half compatibility; neither
common boundary history nor right zero-origin alone supplies it.

## 6. Independent verification

The constructor uses the explicit reverse recurrence (2). The checker
imports neither constructor nor prior simulation engines. It computes
the numbered Rule 30 truth table on scalar rows and, for the complete
shield cones, on Boolean bit planes representing all exterior words.
Each cone shrinks its computed right extent by one cell per step, so
no artificial exterior boundary reaches a checked output.

The [receipt](verification.json) records 127 complete small controllers
at lengths zero through six, 2,667 first-difference checks, the 17,408
complete shield cones, and four full controller replays. It independently
checks the actual eight-bit prefix, both minimal periods, the discrepancy
residue, and the constant-boundary table. Negative controls reject an
altered controller, cylinder prefix, and observation word. The all-length
and infinite-time conclusions are the written proofs above.

```sh
uv run --no-project python -B experiments/rule30/boundary-prefix-control/build_controllers.py
uv run --no-project python -B experiments/rule30/boundary-prefix-control/verify.py
```
