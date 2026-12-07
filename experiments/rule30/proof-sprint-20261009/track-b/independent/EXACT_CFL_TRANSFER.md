# A context-free drive-observable language would close the response bridge

Status: exact sufficient transfer proved; its Rule-30 hypothesis is open.
This is the changed compressed-history hypothesis after the complete-history
presentation failed. No PDA/CFG for the language below is established.

Let `Y(v)` be the exact finite right row obtained from zero by applying
the boundary bits of the finite chronological word `v`, in order. Define

    K_30={v in {0,1}*: Y(v) mod 2 = 1}.

The main `CHRONOLOGICAL_DECODER.md` proves this language nonregular; it
does not prove it non-context-free. It also proves the unique finite
ancestry code `alpha(y)` generating each finite seed `y` from zero.

**Sufficient transfer theorem.** If `K_30` is context-free, then every
periodic boundary drive and finite right seed has eventually periodic
masked response. Therefore P1 follows through the supplied adjacent-column
bridge for the actual singleton.

Fix a drive word `w` of length `p>=1`, with its stated phase at time zero,
a finite seed `y`, and `0<=r<p`. Write `alpha=alpha(y)` and `beta=w[:r]`.
Determinism and the ancestry identity give, for every `k>=0`,

    x_1^y(pk+r)=1 iff alpha w^k beta belongs to K_30.

The right state after reading `alpha` is exactly `y`; all subsequent
states follow the same chronological drive and its actual evolving
suffix. In particular the observation is at time `pk+r` *before*
applying boundary bit `w[r]`, not after that update.

Suppose a PDA accepts `K_30`. Construct a unary PDA as follows. Initially
feed the fixed word `alpha` to the simulated PDA, using epsilon moves.
On each unary input `a`, simulate exactly the `p` input symbols of `w`,
using finite control to track the position inside this word. At EOF,
simulate the fixed word `beta`, then apply the original acceptance test.
The usual nondeterministic epsilon moves of the original PDA remain
available between simulated symbols. EOF can be guessed nondeterministically:
after entering this last stage the unary PDA consumes no further input,
so acceptance still requires that no input remains. Hence the constructed
PDA accepts exactly

    L_(w,y,r)={a^k:x_1^y(pk+r)=1}.

This is a recognizer construction, preserving seed, phase, and elapsed
physical time; it is not an inclusion or a downward-closure argument.
Equivalently one can use fixed-word left/right quotients and the inverse
homomorphism `a -> w`, all of which preserve context-freeness.

Every unary context-free language is regular. One precise available
route is [Anand et al., sections 3.4 and 4.3.1, Lemma 4.3](https://arxiv.org/html/2405.10296v2):
context-free derivation trees form an amalgamation system and every unary
language of such a system is regular. The physical histories need not
embed into their tree model; once a genuine exact CFG exists, its own
production-labelled derivation trees supply the model. The unproved
hypothesis here is the CFG, not a new history-embedding assertion.

Thus each phase sequence is eventually periodic in `k`. If `w[r]=1`,
the corresponding masked sequence is identically zero; if `w[r]=0`,
it equals the phase sequence just recognized. Choose a positive common
multiple `q` of the finitely many phase periods and a threshold `k_0`
past every phase's threshold. The full masked response then satisfies

    h(t+pq)=h(t), for all t>=p*k_0.

The period and onset can depend on both `w` and `y`. This is precisely
the supplied stronger all-finite-seed response theorem, not seed
synchronization, eventual zero, or a prescribed period. Under a
hypothetically periodic actual center, its finite right row at the
onset and actual phased drive instantiate this result. The existing
masked identity and adjacent-column theorem then contradict that center
period. The implication covers every proposed period and onset.

## Rule-90 control: this is a substantive hypothesis

Define `K_90` using Rule 90's own driven evolution from zero. The same
extraction construction applies without change to that rule. The exact
fixed drive `0111`, seed zero, phase zero has

    x_1^(90)(4k)=floor(log2 k) mod 2, k>=1,

proved in `RIGHT_RESPONSE_TARGET.md` section 9.1. This sequence is not
eventually periodic: for any positive alleged period `d`, choose
arbitrarily large `m` with `2^(m-1)>d` and compare `k=2^m-d` with `k+d`.
Their log parities differ. Therefore its exact unary phase language is
nonregular. The transfer above consequently proves **K_90 is not
context-free**. This is an all-time fixed-seed control, not a varying-seed
union. Any proposed generic grammar shared with Rule 90 must fail an
actual recognition/closure obligation. The missing nonlinear inference
is context-freeness of `K_30` itself.

## First recognition obligation

Context-freeness of `K_30` is a sufficient stronger statement, not an
established necessary condition for P1 or response periodicity. A future
non-context-freeness proof for `K_30` would refute this architecture's
hypothesis without resolving either target negatively; global varying
drive words and one fixed unary phase ray have different quantifiers.

One stronger-observable control can be closed without a termination
claim. Under the constant boundary one, every first-cell sequence is
eventually periodic, including for arbitrary infinite right rows. Its
three exact cases are: first cell one gives next first cell zero;
initial first two cells `00` give next first cell one; initial prefix
`01` remains `01` forever. The last assertion follows because the new
first cell is `1 XOR (0 OR 1)=0` and the new second cell is
`0 XOR (1 OR x_3)=1`. Hence the first bit alternates until the first
`01` encounter, then stays zero; if there is no encounter, it alternates
forever. Eventual period two suffices in either case. This does not
prove finite entry or a uniform settling time. In fact seed 8 has
successive boundary-one rows

    8,29,36,127,128,449,610,

and its first cell at time five is still one. A proposed universal
zero-settling bound five is false. The exceptional valuation-three
transition produces prefix `101`, not `100`; it can regenerate the
valuation-two/three branch. This control illustrates why harmless
period-two regeneration should not be required to terminate.
More precisely, the two-step period defect
`D(t)=x_1(t) XOR x_1(t+2)` is nonzero at most once: if the first cap
entry is at time `s>=1`, only `t=s-1` can differ. Before entry the
sequence alternates, after entry it is zero, and `t=s-2` compares two
zeros. With no entry, or entry at time zero, every defect is zero.
This is an exact relative-termination claim about obstructing defects,
not about the full evolution or periodic first-cell firings.

There is an exact alternating one-counter recognizer for the reversal of
`K_30`. Write `Q_(j,z)(v)` for acceptance with counter `j>=1`, desired
cell bit `z`, and reversed input `v`; `|v|` is the physical time being
evaluated. For empty input, `Q_(j,z)(epsilon)` is true exactly when `z=0`,
because the initial right row is zero. For a current letter `d` and
remaining reversed input `v`, the exact recurrences are

    Q_(1,z)(dv) = OR_(f(d,c,r)=z) (Q_(1,c)(v) AND Q_(2,r)(v)),
    Q_(j,z)(dv) = OR_(f(a,c,r)=z)
                   (Q_(j-1,a)(v) AND Q_(j,c)(v) AND Q_(j+1,r)(v)), j>=2.

Here `f` is the actual Rule-30 truth function, and each disjunction is
over Boolean local inputs. The counter changes by at most one; desired
bit and the counter-one boundary test use finite control. Each conjunct
receives the identical remaining reversed word, hence the same earlier
clock. At counter one, `d` supplies boundary time `|v|` directly. A
counter-zero child evaluated *after* consuming `d` would read the next
boundary letter and be off by one; the displayed recurrence avoids that.

Induction on input length proves `Q_(j,z)(v)` exactly when the physical
cell at position `j`, after reading the reverse of `v` from zero, equals
`z`. The base fixes every initial cell; the step is precisely the actual
local equation. Overlapping occurrences of a physical cell in different
branches are therefore consistent: their truth values are determined
by the same initial row and same earlier input word. Accept from
`Q_(1,1)`. This is an exact recognizer, without relaxed source choices.

An alternating one-counter machine is not thereby an ordinary PDA.
For Rule 30 the local equality may be written

    Q_(j-1,z)(v) AND Q_(j,0)(v) AND Q_(j+1,0)(v)
    OR
    Q_(j-1,1-z)(v) AND (Q_(j,1)(v) OR Q_(j+1,1)(v)),

with the boundary case handled directly. The OR-one branch can use one
witness, whereas the OR-zero branch genuinely needs both neighboring
zeros. The left XOR relation still supplies a shared earlier-time
constraint. Replacing these conjunctions by nondeterministic choices
does not preserve the language. The recognizer also exists for Rule 90,
whose language is proved non-context-free above. Thus generic
alternation removal would be false. The missing Rule-30-specific step
is a sound elimination or compressed storage of these simultaneous
physical obligations using its nonlinear OR structure.

A stack containing the full current row does not immediately provide
a PDA transition: during a scan, pushing newly computed row bits places
them above unread old bits. A second independent stack would permit a
faithful scan/copy, but its language is not constrained to be context-free.
Likewise an unrolled Boolean computation tree needs its repeated physical
cells and input-time indices synchronized across branches; a grammar
which chooses them independently recognizes a relaxation. Neither
construction establishes the hypothesis.

The next mathematical action is to construct and verify a genuinely
observation-preserving single-stack representation with correlated
nonlinear dependencies, or test a specified alternative recognizer.
The subsequent [correlated-frontier result](CORRELATED_FRONTIER.md)
eliminates time alternation using one unambiguous spatial queue: each
whole-block inverse has four outer-pair candidates, and a zero block
has the four explicit Rule-30 predecessor forms proved there. It retains
every physical overlap and boundary clock. FIFO storage is essential
to that construction; neither unambiguity nor linear queue space implies
ordinary pushdown recognition or fixed-drive unary regularity. Both
recognition hypotheses remain open.
Unary regularity of a standard trellis on homogeneous initial input
does not discharge this: fixed seed prefixes, end markers, and quiescent
spatial-origin data must be retained under the coding. The Rule-90
counterexample forbids silently applying a unary closure theorem that
would erase those data. No trellis/PDA recognition claim is made here.

The subsequent [complete run/reset audit](RUN_RESET_COMPRESSION.md)
does not decide whether K_30 is context-free. It refutes bounded-piece
storage with a fixed finite spatial-template dictionary and proves a
clock-faithful unary period-defect queue interface. The weaker sufficient
target is now explicit: for each fixed seed and drive, some q makes every
zero-phase defect language finite. Its nonlinear same-orbit transport
law distinguishes Rule 30 from Rule 90 but does not prove finiteness.
