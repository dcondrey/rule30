# A fixed-origin obstruction to a subsequence repeat rank

**Status: exact finite counterexamples, with complete guarded replay.**
Repeat endpoints can be comparable by subsequence even when their actual
prefix-accepted ancestor classes are identical and their complete
current-cell functions agree under the embedding. Section 6 gives this
stronger control on one original of length seven. The earlier length-five
control uses shrinking ancestor classes and separately demonstrates that a
strip deletable through two complete guarded updates fails at the third.
Neither control preserves the complete intermediate histories. No mortality
or repeat-budget theorem is proved or refuted.

## 1. Claim card and the specific proof mechanism

The proposed mechanism applies Higman's lemma to current frontier words,
possibly annotated by functions of the original inputs. To bound repeats,
one would need the sequence of repeat endpoints to be a **bad sequence**:
no earlier endpoint embeds in a later one in the proposed order. Higman's
lemma then precludes infinitely many repeats; finiteness of the legal
originals at each fixed length would provide a finite budget at that length.

The question tested here is whether the required bad-sequence assertion
holds even on one original trajectory, retaining its previous scalar. The
domain is the legal auxiliary Z-frontier system, not asserted singleton
reachability. The exact original lengths are five and seven; both successful
tapes were already retained. The complete catalog search covered Higman,
Dickson, Kruskal, well-quasi-orders, subsequences, original-coordinate
deletion, guarded pumping and ancestry embeddings.

The closest established results are the
[exact-labelled simulation antichain](../../../docs/rule30/RESULTS-other/RESULTS-history-locality-obstruction.md#31-exact-labelled-simulation-cannot-be-a-well-quasi-order),
which allows original lengths to grow, the
[phase-rank refill law](../../../docs/rule30/RESULTS-other/RESULTS-repeat-budget-phase-reset.md#2-switches-reset-the-height-exactly),
and the
[fixed-source deletion rank](../p1-period2-invariant/RESULTS-HOLONOMY-DEFECT-CLOSURE.md#5-rank-scope-nondeterministic-projections-remain-available).
None supplies the fixed-origin bad-sequence assertion tested here.

The first decisive test is the two repeat endpoints of the already
retained original `20001`. The same-class repair is tested on the previously
certified length-seven plateau with tape `0001101011`; it does not require
a new lifetime census. Positive controls retain every scalar guard and
all original assignments when a formal function is compared. Negative
controls corrupt the embeddings and drop one terminal guard. No larger
survival census is used.

## 2. Literal transition and one legal history

Quaternary symbols are `x=2a+b`. A legal nonempty original starts with `2`
or `3`. The scan memory begins at `(u,v,p)=(0,0,0)`. Reading one symbol gives

```text
v' = v XOR (p OR b),
u' = u XOR (v' OR a),
p' = a,
emitted symbol = 2u'+v'.
```

A successful transition requires terminal `u=v`. Its scalar is `s=u=v`,
and its output appends `3-s` to the emitted word. In particular, there is
no choice among accepted scalar successors.

**Fixed-origin comparable repeat endpoints.** The following is a complete
legal history from one original of length five:

| Time | Frontier | Last scalar | Repeat at this update? |
|---:|:---|:---:|:---:|
| 0 | `20001` | — | — |
| 1 | `213103` | 0 | — |
| 2 | `2121303` | 0 | yes |
| 3 | `21321032` | 1 | no |
| 4 | `212100303` | 0 | no |
| 5 | `2132221032` | 1 | no |
| 6 | `21212100303` | 0 | no |
| 7 | `213203130303` | 0 | yes |

The next update rejects. At times two and seven the previous scalar is
zero and the just-completed update is a repeat. With zero-based indices,

```text
2121303 embeds in 213203130303
at positions (0,1,3,6,7,8,9).                              (1)
```

Reading those seven symbols proves (1) directly. Thus the repeat endpoints
need not be a bad sequence under subsequence, even with the original word,
original length, sector, and previous scalar fixed. This finite example
does not exhibit an infinite comparable sequence or an immortal frontier.

## 3. What exact original-function annotations retain

Let `alpha=0010100`, and let `C_5(alpha)` be the legal length-five originals
whose first seven updates pass **both** terminal guards with exactly this
scalar tape. The complete original universe has `2*4^4=512` members.

**Common accepted-class function control.** Exhaustive evaluation of this
finite universe gives exactly

```text
C_5(0010100) = {20020,21020,20001,21001,20021,21021}.          (2)
```

All six originals coalesce at time two to `2121303`. They subsequently have
the same rows through time seven. If a current cell is labelled by its
entire function from the common domain (2) to `{0,1,2,3}`, the embedding
(1) therefore preserves those labels exactly. This is equality of all six
values, rather than equality of a sample or of a support count. Coalescence
explains the limitation: current-cell functions on the common class no
longer distinguish the erased early history.

The common domain is important. The numbers of accepted originals after
the successive prefixes of `alpha`, and the numbers of their distinct
current frontiers, are

| Tape length | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Accepted originals | 512 | 128 | 56 | 6 | 6 | 6 | 6 | 6 |
| Distinct endpoints | 512 | 12 | 5 | 1 | 1 | 1 | 1 | 1 |

In particular, `C_5(00)` has 56 members. Restricting the earlier cell
functions to (2) uses later guards. This common-domain comparison does
**not** assert equality of the full prefix ancestor classes at times two
and seven. This length-five control alone leaves a class-equality repair;
Section 6 refutes its repeat-state badness assertion. Retaining the ordered
early rows is a different hypothesis, not tested by either comparison.

There is an intrinsic order using the actual ancestor class at each time,
without choosing the later common class in advance. Fix an original length
`r`, its finite original universe `U_r`, and the previous scalar. Represent
a state by `(C,f_1...f_m)`, where the nonempty `C` is its prefix-accepted
original class and each `f_i:C->{0,1,2,3}` is its current cell function.
Define

```text
(C,f) <= (D,g)  iff  D is a subset of C
                       and f restricted to D embeds in g
                       by equality of cell functions.       (3)
```

**The finite-domain restriction order is a well-quasi-order, but its repeat
states need not form a bad sequence.** Reflexivity is immediate. For
transitivity, restrict two composing embeddings to the smaller third
domain and compose their increasing index maps. To prove the well-quasi-order
property, any infinite sequence has an infinite subsequence with one fixed
domain `C`, since `U_r` is finite. On this subsequence the functions form a
finite alphabet of size `4^|C|`; the ordinary finite-alphabet subsequence
lemma applies ([Higman, 1952](https://doi.org/10.1112/plms/s3-2.1.326)).
Requiring that a fixed original belongs to every class, and attaching its
fixed sector or previous scalar, preserves this argument.

The states at times two and seven are comparable in (3), using their own
classes of sizes 56 and six. Restricting the time-two functions to the
time-seven class gives exactly the function embedding above. Hence the
bad-sequence claim fails even for this genuine fixed-length well-quasi-order.
The order deliberately allows shrinking ancestor domains. It does not
preserve equality of the two domains, individual original-cell indices,
birth-time tags, or the full intermediate spacetime history. In (1), some
original cells are matched to cells born later. A bad-sequence assertion
using additional consequences of an infinite survivor is not refuted by
this finite history, which rejects at its next update.

Two different formal function domains are also checked. Encode the original
free bits as `(b_0,a_1,b_1,...,a_4,b_4)`, with the first high bit fixed at one.
On all 512 assignments one can continue the scan after failed guards by
either appending the prescribed `3-alpha_t`, or appending `3-u` from that
assignment's actual terminal high value. These are different formal maps;
neither continuation is a legal history when a guard fails. For **both**
conventions there is no subsequence embedding of the time-two word of
full cell functions into the time-seven word of functions. Even requiring
only equality of their essential-variable support sets blocks every
symbol-preserving embedding in this example.

Ordering those support sets by inclusion instead of equality permits (1)
for the autonomous `3-u` continuation. This supplementary control is about
that explicitly defined formal map. It is not a statement that a successful
guard may be discarded or that all ancestry annotations have been excluded.

## 4. Exact finite strip deletion does not propagate automatically

Deleting a contiguous input interval of a single scan preserves the emitted
word outside that interval whenever the scan memories immediately before
and after it agree. The untouched suffix then starts with the same memory,
so it has the same emitted symbols and terminal guard. Applying this fact
row by row gives a valid strip deletion for as long as the two cut memories
continue to agree. The retained
[complete chronological column signatures](../../../docs/rule30/RESULTS-other/RESULTS-cumulative-history-transfer.md#2-one-common-spatial-graph-for-every-tape-of-a-given-length)
and their [accepting states](../../../docs/rule30/RESULTS-other/RESULTS-cumulative-history-transfer.md#3-a-tape-specifies-exactly-two-accepting-column-states)
encode this finite-history loop criterion with every intermediate guard.
The control below preserves that valid finite-horizon deletion statement.

**Two updates admit deletion; the third does not.** For the same original,
delete positions `[2,4)` from every current row. The full and deleted rows
through time two are

```text
20001   -> 213103 -> 2121303,
201     -> 2103   -> 21303.                              (4)
```

Both updates in each line emit scalar zero. Before each of those two scans,
the full-row memories at cuts two and four are both `(0,1,0)`. Thus (4)
retains the complete intermediate rows and guards; it is stronger than
merely finding equal terminal labels.

On the time-two row `2121303`, however, those memories are respectively
`(0,1,0)` and `(1,0,0)`. The full row has terminal pair `(1,1)` and emits
scalar one. The deleted row `21303` has terminal pair `(1,0)` and rejects.
Hence an exact strip loop at two successive times need not persist at the
next time, even on one actual legal history.

An all-time neutral strip in an infinite survivor would validly produce a
shorter infinite survivor. A minimal-original-length argument could then
use that shortening. The missing statement is existence of such a strip
with one fixed pair of cuts and all chronological interfaces aligned.
Neither current-word comparability nor the finite loop in (4) provides
that statement. These controls do not refute a proof restricted to infinite
survivors or a richer ancestry tree retaining the necessary interfaces.

## 5. Verification and consequence

[`verify.py`](verify.py) compares the Boolean scan with a separately written
eight-memory transition table. It verifies the seven-update history and
its next rejection; all 512 originals with the prescribed guards; the
common-domain function embedding; the distinct off-guard conventions;
support equality and inclusion controls; and all rows and cut memories in
(4). A corrupted embedding and a weakened one-sided terminal guard are
rejected. The receipt is [`verification.json`](verification.json).

```sh
uv run --offline --no-project python experiments/rule30/history-wqo-control/verify.py
```

The checker runs read-only by default. `--write --report-sha SHA256` updates
the receipt only when the supplied source fingerprint matches.

The failed step is precise: Higman's lemma cannot turn these current-cell
annotations into a repeat bound by asserting that every legal repeat-state
sequence is bad, even after requiring class equality as in Section 6.
These fixed-origin controls are narrower than the retained variable-original-
length simulation antichain and do not exclude ordinal ranks or all
well-quasi-order arguments. Any finite repeat bound `B(r)` is still sufficient
for mortality through the retained survival inequality; its existence,
auxiliary mortality, and period-two exclusion remain open.

## 6. The same-class repair also has comparable repeat states

The retained [fixed-origin count report](../../../docs/rule30/RESULTS-other/RESULTS-fixed-origin-history-count.md)
and its [saved finite artifact](../fixed-origin-history-count.json) already
give a length-seven plateau. In that artifact, the four tape prefixes
`0001`, `00011`, `000110101`, and `0001101011` each have 60 accepted originals.
Nestedness implies equality of all intermediate classes. This is a selected
existing witness, not a new longer-lifetime search.

**Same-class comparable repeat endpoints.** Let `alpha=0001101011`. Among
the `2*4^6=8192` legal length-seven originals, the complete prefix counts are

```text
prefix length:       0     1    2   3  4  5  6  7  8  9 10
accepted originals: 8192  2048  674 60 60 60 60 60 60 60 60.
```

Consequently the actual prefix-accepted class is the same 60-member set at
every time from three through ten. All of its originals have coalesced by
time three. One member, `2000001`, has the complete history

| Time | Frontier | Last scalar | Repeat at this update? |
|---:|:---|:---:|:---:|
| 0 | `2000001` | — | — |
| 1 | `21313103` | 0 | — |
| 2 | `212121303` | 0 | yes |
| 3 | `2132030303` | 0 | yes |
| 4 | `21210321032` | 1 | no |
| 5 | `213221213032` | 1 | yes |
| 6 | `2121213210303` | 0 | no |
| 7 | `21320303221032` | 1 | no |
| 8 | `212103212100303` | 0 | no |
| 9 | `2132212132221032` | 1 | no |
| 10 | `21212132121213032` | 1 | yes |

The next scan has terminal memory `(1,0,1)` and rejects. Both times five
and ten are phase-one repeat endpoints. Their increasing zero-based map is

```text
213221213032 embeds in 21212132121213032
at positions (0,1,6,7,9,10,11,12,13,14,15,16).              (5)
```

At both times the domain is **exactly the same actual ancestor class**,

```text
C_7(00011) = C_7(0001101011).                              (6)
```

Coalescence makes each current-cell function constant on that entire class.
Reading (5) therefore proves equality of the full functions, not only their
values on `2000001`. No later-domain restriction or off-guard continuation
is used in (6). The checker lists all 60 originals, independently computes
both prefix classes and their equality, and verifies every displayed row
with both scan implementations. Its receipt records the inherited witness
artifact's fingerprint; the new class and embedding checks are recomputed,
not accepted from that artifact.

**Equality-domain WQO and the failed bad-sequence lemma.** Define
`(C,f) <=_eq (D,g)` to mean `C=D` and that `f` embeds in `g` by equality of
cell functions, with previous scalar fixed. This is also a well-quasi-order
at every fixed original length: take an infinite subsequence with one
domain and phase, then apply the finite-alphabet subsequence lemma.
Equations (5)-(6) refute the assertion that every legal repeat-state
sequence is bad for this order. Thus requiring identical current ancestor
classes does not repair this particular proof mechanism.

The class has already stabilized before either comparison time. The
earlier comparison time is five, below the original length seven; no
additional claim imposing time at least the original length is made.
Neither this mortal trajectory nor the earlier one refutes a bad-sequence
argument using extra consequences of an immortal run. Full chronological
causal data are also not retained by these current-cell function words.
Those distinctions prevent an impossibility claim about all WQO or
ordinal arguments, but the tested current-cell mechanism is closed: neither
ancestor restriction nor exact ancestor-domain equality supplies its needed
bad-sequence assertion.
