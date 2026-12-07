# Finite-origin drive codes and a nonregular exact observable decoder

Date: 2026-10-09. Status: the finite-origin coding and decoder obstruction
below are proved; the all-period response theorem and P1 remain unresolved.
These statements cover arbitrary finite widths and do not specialize the
mathematical domain to period four.

## Target and load-bearing interface

The assigned target is

    for every p>=1 and T>=0, some t>=T has c(t+p)!=c(t),
    c(t)=F^t(delta_0)(0),
    F(x)(i)=x(i-1) XOR (x(i) OR x(i+1)).

Coordinates increase to the right. In a driven right row, integer bit
`j-1` is cell `x_j`, and the imposed boundary is `x_0(t)=w(t)`.
Its exact untruncated update is

    U_b(y)=((y<<1)|b) XOR (y|(y>>1)).

The supplied masked-response bridge is used in its original strength:
if the actual center were eventually periodic and its actual finite-origin
masked right response `h(t)=(1+c(t))*x_1(t)` were eventually periodic,
then `x_-1(t)=c(t+1)+c(t)+h(t)` would be eventually periodic. Inverse
left reconstruction propagates their common period and onset to every
left column, contradicting the moving nonzero left edge. See
[`RIGHT_RESPONSE_TARGET.md` sections 1–2](../../right-response-target/RIGHT_RESPONSE_TARGET.md)
and the exact masked reconstruction in
[`RESULTS-PROJECTION-AUDIT.md` section 1](../../local-manifold-coordinates/RESULTS-PROJECTION-AUDIT.md).
This is an available reduction, not a newly proved P1 statement.

The main mechanism retains finite-origin ancestry through an exact
chronological code; an independent language mechanism retains the same
physical clock while testing a pushdown interface. Their open steps are
different: nonlinear response closure versus exact compressed-history
recognition. Neither accepts independently resampled spatial tails.

## 1. Exact finite-row ancestry

**Finite ancestry theorem.** The map

    (y,b) -> U_b(y), from N x {0,1} to N,

is a bijection. For every nonzero output of width W, its unique parent
has width W-1. Thus every nonzero finite right row y has a unique
chronological drive code alpha(y) of length W=bit_length(y), beginning
with 1, such that evolution from zero along alpha(y) ends at y.
Set alpha(0) to the empty word. For each W>=1 the codes of length W
beginning with 1 biject with the rows of width W.

Proof. Above the top output bit, the parent is zero. Reconstruct the
parent from right to left by solving

    y_(j-1)=z_j XOR (y_j OR y_(j+1))                 (1)

for successive integer bit indices j. At j=0 the reconstructed left
bit is the boundary b, rather than another seed bit. Every equation
is then satisfied, including the all-zero equations above the scanned
range. This constructs a finite parent and boundary for every z and
proves uniqueness. If z has top bit W-1, equation (1) there sets the
parent bit W-2 to one when W>=2; higher parent bits are zero.
For W=1 the parent is zero and b=1. The only parent of zero is (0,0):
a nonzero parent would produce a new highest one. These facts prove
the bijection and strict width decrease. Recursing reaches zero after
exactly W steps; reverse the recovered boundary bits. Its first bit is
1. Conversely a first input 1 creates width one, and every later update
of a nonzero row increases width by one, proving the claimed code length
and width-by-width bijection. This is an induction of unbounded length.

Padding alpha(y) with leading zeros also bijects the length-n drive
words with all rows `0<=y<2^n`, for every n>=0. Consequently K in (3)
has exactly `2^(n-1)` words of length n>=1. This counting statement
does not prove that K is regular or context-free.

**Same-orbit specialization.** For the actual singleton let y_t encode
its cells at positions 1,2,... at time t. Then

    alpha(y_t)=c(0)c(1)...c(t-1),                   (2)

including the empty word at t=0. Indeed y_0=0, c(0)=1, and the exact
right restriction updates by U_(c(t)); its width is t for t>=1.
Uniqueness of the length-t code proves (2). This preserves one actual
history. Equation (2) alone does not express the additional condition
that the center and left half originate from delta_0.

**Clock-preserving reduction.** The stronger all-finite-seed periodic
masked-response theorem is equivalent to the following zero-seed
statement: every ultimately periodic boundary sequence has ultimately
periodic masked response. To represent seed y and periodic drive w,
prepend alpha(y), then start w at time W, where W is the code length.
The state at time W is exactly y; subsequent states and observations
are exactly the original driven history shifted by W. Conversely, an
ultimately periodic boundary has a finite prefix followed by a periodic
tail. The right row after that prefix is finite, so the all-finite-seed
theorem applies from that time. The observable, phase and update clock
are preserved; eventual periods and settling times may depend on y.

This equivalence is not a closure claim. The zero-seed statement remains
unproved and is stronger than the actual singleton P1 target.

## 2. A lossy exact chronological decoder still cannot be finite-state

For a finite boundary word v let Y(v) be the row reached from zero after
exactly |v| updates. Consider the exact binary-word language

    K={v in {0,1}*: Y(v) mod 2 = 1}.                (3)

**Observable decoder theorem.** K is not regular. Consequently there is
no uniform finite-state machine whose state after reading a drive prefix
determines the current first-cell bit for every finite-origin history.
The conclusion concerns the observable alone, not lossless row storage.

Proof. For every m>=0 let alpha_m=alpha(2^m). By the finite ancestry
theorem, alpha_m is an actual finite drive word producing an isolated
one at right cell m+1 from the same zero initial right row. Append
zero boundary bits. The first-cell samples obey the exact all-time law

    Y(alpha_m 0^k) mod 2 = [k>=m], for all k>=0.    (4)

Before time m the radius-one causal cone of cell 1 excludes the initial
one, and zero boundary cannot create one in that cone. At time m the
leftmost one has moved from m+1 to 1: at each new leftmost site the
neighborhood is (0,0,1), whose Rule-30 value is one. After this first
arrival, zero drive gives `x_1'=x_1 OR x_2`, so x_1 stays one.
This proves both directions and the full tail of (4).

For m<n the common continuation 0^m accepts alpha_m and rejects alpha_n.
If a deterministic finite automaton recognized K, all states after
alpha_0,alpha_1,... would therefore have to be distinct: equality of
two states would force equal acceptance under every common suffix.
There are infinitely many such prefixes, a contradiction.

Every continuation used here is eventually constant zero; no complicated
drive or unreachable abstract seed is needed. The same argument forbids
a uniform finite exact phase/observable quotient covering the transients
of all finite seeds at the fixed drive zero. It does not forbid a
seed-dependent time before entry into a finite quotient, nor a stack,
parameterized grammar, or other unbounded summary.

In particular, this theorem does not prove any individual unary event
language nonregular. For every witness in (4), that language is exactly
`{a^k:k>=m}`, which is regular and has constant eventual response. A
single global language in which the drive prefix varies is a strictly
different quantifier from fixed (w,y,r) event times. It cannot replace
the required exact unary language.

## 3. Nonlinear inverse resets: a precise repair and its limit

The existing numbered-rule inverse checker supplies the pair maps in
(1), with state s=2*y_j+y_(j+1):

    T_0=(0,2,3,3),   T_1=(2,0,1,1).               (5)

Here an output word is read spatially from high index to low index.
These symbols are output-row bits, not chronological drive bits.
The maps, including their cyclic lifts, are established in
`RESULTS-PROJECTION-AUDIT.md` section 7.1; they are reused here.

**Reset composition lemma.** The shortest output words that merge all
four possible inverse states are 0100 and 0101. They give, respectively,

    T_0 T_0 T_1 T_0(s)=3,
    T_1 T_0 T_1 T_0(s)=1, for all s.              (6)

Consequently any longer spatial inverse word containing one of these
factors merges its entering states permanently for the remaining scan.
Proof: apply the two complete maps (5) to the four states. Enumeration
of words of length at most three has no singleton image, and length four
has exactly the two stated singleton images. This is a universal local
semigroup calculation, not a finite-horizon CA claim: the pair state
contains all predecessor information needed by (1). Once two states
coincide, every subsequent deterministic composition preserves equality,
so the suffix claim has no bound on length.

The nonlinear term is essential here. For Rule 90 the corresponding
maps are (0,2,1,3) and (2,0,3,1); both are permutations. Their compositions
cannot merge distinct states, and no reset word exists.

**Finite-origin long-memory control.** Resets do not occur in every
long finite-origin row. Under input 1 the states 0,2,1 cycle, so every
positive power T_1^n has image of size three. Every finite all-one
output z=2^W-1 is admissible by section 1. Scanning it from the fixed
outer zero state gives a parent whose high-to-low bits repeat 100,
truncated to W-1 bits. Hence

    parent(2^W-1) mod 2 = [W mod 3 = 2].           (7)

For any fixed window length B, choose W,W'>B in residue classes 2 and
0 modulo 3. These outputs agree on the entire lowest B bits but their
parents' first bits differ. Their finite ancestry is real, not an
arbitrary-tail inverse witness. Thus the genuinely nonlinear reset law
does not supply a uniform low-prefix decoder or a bound on synchronization
depth over all finite seeds. It remains usable if one proves an additional
reachable-history reset condition; no such all-time condition is asserted.

## 4. Proof state and adversarial audit

Claim: every fixed periodic drive and finite right seed has eventually
periodic masked response; the actual-orbit specialization would close P1
through the supplied bridge. Premises: exact update and masked bridge
above; existing inverse pair maps (5). Proved delta: exact finite drive
ancestry at all widths, the same-orbit code identity (2), the nonregular
observable decoder (3)–(4), and the unbounded reset composition (6) with
finite-origin obstruction (7).

The first unresolved implication is rationality preservation of the
masked response under one fixed ultimately periodic chronological drive.
Finite row ancestry does not prove this: it removes no nonlinear evolving
suffix. A finite decoder reading arbitrary prefixes is refuted by (4);
replacing it by a parameterized stack requires initialization, an exact
transition/observation law, and an all-scale eventual-period argument.
The independent [history-language result](independent/HISTORY_LANGUAGE_OBSTRUCTION.md)
also rules out a PDA interface retaining complete explicit histories;
it leaves observation-preserving lossy stack compression open.

A precisely stated sufficient repair is developed in
[`EXACT_CFL_TRANSFER.md`](independent/EXACT_CFL_TRANSFER.md): if K is
context-free, its exact restriction `alpha(y) w^k w[:r]` yields a unary
context-free language for each fixed seed, word and phase. Unary
regularity assembles into response periodicity with a common
`p*lcm` period and closes the supplied P1 bridge. Context-freeness of K
is unproved; this hypothesis is stronger than fixed-ray regularity.
The same transfer and the established log-parity control prove K_90
non-context-free, so a generic CA-to-PDA argument is false.

The exact reversed-input alternating one-counter recognizer is proved
in that source and checked by `check_alternating_decoder.py`. Its
counter-one boundary query uses the current letter directly; every
remaining obligation uses the identical remaining input. The missing
recognition step is Rule-30-specific elimination or single-stack storage
of simultaneous earlier-time obligations. Finite-state row inversion
and the reset factors in (6) do not establish that step. The corrected
constant-one control proves actual period-defect termination while
permitting perpetual harmless alternation; arbitrary drive interleaving
can regenerate the unresolved obligations.

The subsequent [correlated-frontier construction](independent/CORRELATED_FRONTIER.md)
stores those simultaneous obligations as one complete spatial block and
removes alternation using an unambiguous FIFO queue. A block has exactly
four complete inverse candidates before the boundary test; adjacent zero
obligations admit four explicit nonlinear predecessor forms. The queue
uses linear storage and preserves every shared physical cell and clock.
It has not been converted to a stack. Its Rule-90 version is also exact
and unambiguous, so no CFL or unary-regularity closure follows. This
narrows the remaining representation question to correlated spatial
block storage; it does not close the all-period response theorem.

The subsequent [run/reset compression audit](independent/RUN_RESET_COMPRESSION.md)
proves the complete synchronizing-factor criterion
`0 1^(3k+1) 0 b`, exact single-pass run emissions, and an unbounded
obstruction to bounded-piece storage over any fixed finite spatial
template dictionary. Its witnesses are successful queue branches with
finite physical seeds and clock-faithful drive prefixes; they do not
refute arbitrary LIFO storage or any fixed-drive unary language. The
weaker route now has an exact unary period-defect queue interface and
the paired transport identity (D), whose first defect front moves left
only through a common zero. Rule 90 has no such blocking gate. The
first unresolved implication on that route is eventual absence of
masked first-cell defects for some same-orbit pair `(y,G^q(y))`, with
q depending on the fixed seed and drive. Arbitrary-pair seed forgetting
is not required and remains false. No defect-termination proof is given.

Controls: the ancestry bijection and earliest arrival before time m also
hold for Rule 90, using Rule 90's own ancestry codes. Its first bit need
not latch after arrival; nonetheless the suffix 0^m still distinguishes
its alpha_m from alpha_n for m<n.
Thus nonregularity of a global decoder also survives Rule 90. The actual
Rule-90 singleton has c(t)=0 for t>=1, so neither result can imply P1.
The reset law (6) distinguishes Rule 30 from Rule 90, but the necessary
transfer from inverse spatial resets to periodic response is absent.
No formal polynomial nonvanishing, solver UNSAT extrapolation, seed
synchronization, eventual-zero requirement or changed clock is used.

The finite-seed witnesses are not claimed to be right restrictions of
the singleton at any onset. Their role is to refute stronger uniform
decoder hypotheses. Only (2) is specialized to the singleton. An actual
P1 counterexample would require an all-time eventual period of c(t),
which these witnesses do not provide.

## Verification and source-level publication delta

Run from the repository root:

    uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/track-b/check_chronological_decoder.py

The checker imports existing numbered-rule updates, inverse pair maps,
and the packed singleton oracle. The finite receipt contains 4096
ancestry/code checks across Rules 30 and 90, 693 delay observations,
136 separating pairs, 49 actual singleton prefix identities, and the
complete length-at-most-four reset check. The universal claims come
from the inductions and causal argument above. No Lean proof or solver
certificate is claimed. Receipt: `chronological_decoder_checks.json`.

For the designated shared-atlas publisher, three narrowly scoped source
deltas are suitable; none changes P1's open status:

* `r30-finite-origin-chronological-drive-code`: section 1, proved finite
  ancestry and exact clock-preserving reduction, with singleton identity.
* `r30-global-drive-observable-decoder-nonregular`: section 2, proved
  obstruction to a uniform finite-state exact observable decoder, with
  explicit eventually-zero continuation witnesses; no individual unary
  event-language nonregularity claimed.
* `r30-inverse-spatial-reset-composition-scope`: section 3, proved
  all-length reset-factor composition and finite-origin memory control;
  references the existing inverse pair maps rather than republishes them.

No catalog applier or competing shared rebuild is run here.

A seventh source-level delta is available for publication:
`r30-correlated-frontier-queue-recognition`, proved in
`independent/CORRELATED_FRONTIER.md` and checked by
`independent/check_correlated_frontier.py`. Its scope is exact unambiguous
queue recognition and nonlinear adjacent-zero compression, explicitly
excluding ordinary PDA recognition, fixed-ray regularity, and P1 closure.

An eighth source-level delta is available for publication:
`r30-complete-inverse-reset-and-defect-interface`, proved in
`independent/RUN_RESET_COMPRESSION.md` and checked by
`independent/check_run_reset_compression.py`, with durable receipt
`independent/run_reset_compression_checks.json`. Scope: complete spatial
reset language, exact run emissions, bounded finite-template obstruction,
clock-faithful unary period-defect recognition, and nonlinear paired-front
gate. Neither unrestricted stack impossibility nor defect termination,
fixed-drive regularity, or P1 closure is asserted. Claude alone publishes
the shared atlas; no applier or shared rebuild is run here.

Independent source deltas for the same publisher are
`r30-physical-history-language-non-cfl` (the actual singleton full-history
language and driven extension, proved),
`r30-run-stack-interface-unbounded-suffix` (universal valuation formulas,
all-repeat source composition, and exact descriptor refutation, proved),
and `r30-exact-cfl-drive-transfer` (conditional all-period closing transfer
and faithful alternating recognition, with the ordinary-PDA hypothesis
open). Their source sections distinguish the proved statements from the
unresolved recognition and collision obligations. The nonlinear
constant-one relative-event control is a supporting lemma, not an
all-period prize theorem.
