# D1 query-restricted rectangle continuation

The source conventions and selected-center bridge are retained in [D1 section 8.5](../../../../docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md#85-counterfactual-completion-and-a-completed-prefix-power-construction).

### 8.6 A query-restricted rectangle constructor, with every demanded boundary charged

Continuation from the supplied snapshot. **An exact constructor is established;
no total sublinear work bound, all-k gate, or prize statement is established.**
This section uses the actual center representation (28) and seam law (31)--(33)
without assuming G. It does not replace the P1/C4 frontier. All changes described
here are in an extracted copy of the supplied archive, not the canonical volume.

The new implementation is
[restricted_rectangle.py](restricted_rectangle.py).
Its separate verifier and receipt are
[check_restricted_rectangle.py](check_restricted_rectangle.py)
and [restricted_verification.json](restricted_verification.json).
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
