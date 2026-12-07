# Exact physical histories are not a pushdown-language interface

Status: proved representation obstruction; P1 and the all-period masked-response
theorem remain unresolved. This is an independent language-theoretic branch,
not a new period-four settling calculation or an atlas rebuild.

## Claim and exact interface

Coordinates increase rightward. Rule 30 is
`F(x)(i)=x(i-1) XOR (x(i) OR x(i+1))`. A canonical finite row lists every
cell between its leftmost and rightmost one, including interior zeros.
For the singleton, let `R_t` be this word at time `t`, nearest left endpoint
first. Define the *physical full-history language*

    H_delta = { R_0 # R_1 # ... # R_n : n >= 0 }.

The separator is a distinct terminal. This is one fixed actual orbit,
with its exact initialization and clock; no tail is independently chosen.

**Theorem 1.** `H_delta` is not context-free.

At time `t` the two endpoint cells are exactly `-t,t`. The radius-one
propagation bound gives no nonzero cells outside this interval. Each
endpoint persists outward because both `f(0,0,1)` and `f(1,0,0)` are one.
Induction from the singleton proves the assertion even though cells inside
the interval can vanish. Consequently `|R_t|=2t+1`.

Apply the homomorphism mapping both binary cell symbols to `a` and `#`
to the empty word. Its image is exactly

    { a^((n+1)^2) : n >= 0 }.

This unary language is not context-free. For completeness, assume its
context-free pumping length is `N`, choose a sufficiently large square
`s^2` with `2s+1>N`, and take any allowed pumping decomposition. Pumping
once extra adds a number `d` satisfying `1<=d<=N`. Its length lies strictly
between `s^2` and `(s+1)^2`, a contradiction. Context-free languages are
closed under homomorphism (replace terminals in grammar productions by
their homomorphic images), so the assumed context-freeness of `H_delta`
would contradict this. This proves the theorem without invoking an
unproved hypothesis on the center column.

## Driven all-period extension

For the finite right half-line, bit `j-1` is cell `x_j`, the boundary is
`x_0(t)=w(t)`, and the exact update is

    U_b(y)=((y<<1)|b) XOR (y|(y>>1)).

**Theorem 2.** Fix any nonzero finite right seed of width `W>=1` and any
boundary sequence. Every infinite sublanguage of its canonical complete
row-by-row histories is not context-free. In particular this applies to
histories ending at any infinite set of accepted event times `pk+r`, for
arbitrary fixed `p>=1` and `0<=r<p`.

If `y` has width `v`, the shifted term has a one at bit `v` and no higher
bits. The other XOR operand has no bit at or above `v`. Thus `U_b(y)` has
width exactly `v+1`, independently of the boundary bit. Induction gives
row width `W+t`. The unary image of a history ending at time `m` has
length

    Q_W(m)=(m+1)W + m(m+1)/2.

Successive possible lengths differ by `W+m+1`, tending to infinity.
Every infinite subset of these lengths has eventually no pair at any
fixed positive distance `d`. Apply the same pumping argument to a word
past the point where all consecutive possible lengths differ by more
than the alleged pumping length. Pumping up by `1<=d<=N` produces a
length absent even from the containing set, hence absent from the subset.
The set of event times may be sparse; no density assertion is required.

Zero seed is excluded from this width formula. If the boundary first
injects a one at a finite time, discard the preceding finitely many zero
rows and apply the theorem from that time. A permanently zero orbit has
no growing-row obstruction.

## Benign Rule-30 witness and negative control

`RIGHT_RESPONSE_TARGET.md` section 3, with `check_targets.py`, certifies
drive `0011`, seed `1`, and its 13-cell cap Y. At time 8 the exact row is
381. All 288 combinations of cap prefixes and four exterior bits return
to Y, and the two zero-phase first-cell samples are `11`. The four-cell
guard is causally complete for four radius-one updates. Thus

    x_1(4k)=1 for every k>=2.

The exact unary event-time language is cofinite, hence regular. But
the complete histories ending at these accepted times form an infinite
non-context-free language by Theorem 2. Therefore non-context-freeness
of a physical-history presentation does **not** imply nonregularity of
the elapsed-time event language. This witness already has a genuinely
periodic visible response; no unsettled drive is needed.

Theorem 1's endpoint proof and Theorem 2's width proof also hold for
Rule 90 (`f(l,c,r)=l XOR r`). They are representation results, not
Rule-30-specific obstructions to eventual periodicity. In particular the
actual Rule-90 singleton center is eventually zero. No P1 inference is
made from the endpoint/length argument.

## External theorem and transfer direction

[Anand et al., sections 3.4 and 4.3.1](https://arxiv.org/html/2405.10296v2)
give context-free derivation trees as an amalgamation system and prove
that a unary language of an amalgamation system is regular (Lemma 4.3).
Their derivation-tree embeddings retain production labels; ordinary
symbol-labelled tree embeddings do not suffice for amalgamation. This
was checked in the primary text, not inferred from its abstract.

An exact PDA/CFG recognizing only `{a^k : x_1^y(pk+r)=1}` would still be
a valid sufficient interface: unary regularity yields eventual phase
periodicity, and the finitely many phases give masked-response
periodicity. However, a proposed PDA recognizing *complete explicit
physical histories* cannot provide that interface when there are
infinitely many accepted times, by Theorem 2. Equally, a one-stack
generative system cannot generate exactly those complete history words:
its output language is context-free after accepting-state/stack cleanup.
This excludes neither an observation-preserving lossy quotient nor a
PDA with a different compressed history representation whose output
expansion is not a finite-state transduction.

**Corollary.** There is no context-free compressed-history language `C`
and finite-state decoder whose output language is exactly `H_delta`.
The same applies to an infinite accepted driven-history language in
Theorem 2. Context-free languages are closed under finite-state
transductions: compose the finite transducer with a pushdown recognizer,
retaining its finite state alongside the pushdown control; nondeterministic
input guesses and epsilon moves implement an output-language recognizer.
The resulting output language would be context-free, contradicting the
theorems. Thus merely changing delimiters, reversing alternate rows, or
applying another finite-state coding cannot repair this specific transfer.
An admissible repair must genuinely forget bulk or use a decoder outside
finite-state transduction. This is a restriction on representation, not
an impossibility theorem for a finite proof schema.

The direction sought remains an exact observation-preserving simulation
of physical evolution into an independently proved amalgamation model.
No such simulation is established here. In particular no source/phase
compatibility predicate has been renamed as an embedding theorem.

## Proof-state checkpoint

Claim: all fixed periodic drives and finite right seeds have eventually
periodic masked response. Premises: exact dynamics and the supplied
adjacent-column bridge, as stated in `RIGHT_RESPONSE_TARGET.md` sections
1, 2 and 7.1. Proved delta: Theorems 1 and 2; exact benign cap-Y witness
showing full-history non-CFL despite regular exact event times. First
unresolved inference: construct a compressed, observation-preserving
model with a genuine all-scale pumping/amalgamation principle that uses
the nonlinear Rule-30 dynamics. Control status: both width theorems hold
for Rule 90; the ultimate response inference must use an additional
Rule-30-specific property. Next specific action: study a quotient of
the finite-state local row transducer which preserves elapsed time and
the masked first bit while discarding rightward growing bulk; prove
the quotient's transition law before applying any language theorem.
Unbounded iteration of a finite-state row transducer alone is not
context-free language closure.

## Narrow verification

On 2026-10-09, `uv run --no-project
experiments/rule30/right-response-target/check_targets.py` passed,
including cap Y's 288 arbitrary-exterior transitions and its exact
seed-1 entry at time 8. The checker supports the quoted cap witness;
the all-time closure follows from the radius-one guard argument above.
The non-context-freeness theorems are mathematical pumping proofs, not
finite-horizon solver claims. No Lean kernel claim or proof axiom is
introduced. No shared atlas rebuild was run.
