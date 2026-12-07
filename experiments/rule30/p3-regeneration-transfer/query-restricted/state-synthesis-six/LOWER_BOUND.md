# P3 consumer bounds: SAT synthesis and proof scope

With the authorized decoder inputs (state, n,m,j,phase, scaled-start
bits and full directory/stack), the six-state problem is **SAT**.
A second six-label search fits every certified context using only four
labels. These witnesses therefore do not establish six-state necessity
in that expanded model. An exact six-state recursive consumer was also
implemented from SAT-generated labels; its eager constructor requires
at least n/2 distinct central state leaves on every dyadic query n>=4.

There is a valid six-state lower bound in the narrower model below.
It does not prove a time lower bound for all consumers with the expanded
inputs. The three earlier kills remain preserved, and none of their
transport functions was retried.

## 1. Four-state deferred-product obstruction

At n=1024,m=16,j=0,a mod32=0, starts 512,544,608,640,672 have five
distinct required (E,Q,R) profiles. Here E=D(a,m,0),
Q=D(a,m,-m)D(a,m,m), and R=D(a,m,-m) XOR D(a,m,m).
Any four labels recovering E,Q and returning R from the label and these
common metadata merge two incompatible profiles. In particular 512
and672 have (E,Q)=(1,0) but require R=1 and0.

This excludes the specified four-state phase-decoder class. It does not
cover extra scaled-start bits or full directory/stack inputs. The
original-singleton values were independently checked as data in
cases.json, without executing the killed decoder.

Evidence: ../four-state-deferred-product/blocking_witnesses.json and
gates.json.

## 2. Fixed scale-dependent five-state obstruction

The frozen formula fails at n=1024,a=704,m=32,j=0:
(E,U,V,Q)=(1,1,0,0), state4, nu=0,chi=1,kappa=0. It predicts R=0
while the actual R=1. With the other terms exact, its center at768
would be1 instead of0. The passing 512->544 and512,width32 cases were
both included in the new synthesis.

This is a refutation of that specified encoding and formula, not an
exhaustive exclusion of five-state decoders with arbitrary metadata.

Evidence: ../scale-dependent-five-state/blocking_witnesses.json,
first_child_verification.json and scale_lift_verification.json.

## 3. Nonlocal linear closure obstruction

On the preregistered pending-first cold schedule, both 704->768 and
512->544 are UNRESOLVED before product-leaf initialization. The
completed directory contains five source facts; prospective outer-XOR
and completed-parent entries are missing. The stack supplies
P XOR E XOR U XOR V XOR T=0 and every suspended ancestor relation.
The saved null vector fixes all completed entries, stack equations,
E,Q and late correction T, but changes R from1 to0. The actual
singleton requires1 in both contexts.

This proves insufficiency of that linear equation closure, even with
E,T granted. The alternate is an algebraic completion, not a second
singleton orbit. It does not exclude arbitrary nonlinear computations
on the full exact metadata. Starts 512 and672 have different full
observations, including their scaled bits and absolute stack keys.

Evidence: ../nonlocal-directory-stack/blocking_witnesses.json and
both isolated receipts. New structural observations match these
snapshots exactly; no killed linear-closure transport was called.

## 4. Six-state lower bound for the phase-only model

**Model.** A label s has state-only decoders e(s),q(s). The XOR
decoder is g(n,m,j,a mod(2m),s). Encoding labels is unrestricted on the
certified cases. Extra scaled-start bits, directory/stack information
and absolute-start computation are not decoder inputs.

**Theorem.** Every correct consumer in this model needs at least six
labels. In particular every o(n) consumer in this model needs at least
six labels. This is a necessary state condition; it does not rule out
an o(n) algorithm with six or more labels.

All these actual witnesses have n=1024,j=0,phase0:

| Start a | Width m | E | Q | R |
|---:|---:|---:|---:|---:|
| 512 | 16 | 1 | 0 | 1 |
| 544 | 16 | 0 | 0 | 1 |
| 608 | 16 | 0 | 0 | 0 |
| 640 | 16 | 0 | 1 | 0 |
| 672 | 16 | 1 | 0 | 0 |
| 512 | 32 | 1 | 1 | 0 |

**Proof.** The five width16 cases are pairwise incompatible: different
(E,Q) cannot share a label, and the repeated (E,Q) pairs require
different R with identical decoder metadata. The width32 (1,1) case
is incompatible with every width16 case because none has that (E,Q).
This is a six-vertex incompatibility clique. Therefore six labels are
necessary. The five-label CNF is UNSAT; its DRUP proof was independently
checked by reverse unit propagation. The six-label CNF is SAT, with
every clause and observed profile checked. QED.

Artifacts: five_state_capacity.cnf/.drup/.json, six_state.cnf/.model,
synthesis_verification.json. Labels and all decoder entries were SAT
variables; the earlier fixed five-state formula was not executed.

## 5. Expanded full-input synthesis: six labels SAT, four used

The authorized decoder reads state+n,m,j,phase+nu,chi,kappa+the entire
completed directory and suspended stack. All nine supplied physical
contexts have distinct complete observations. The six-label CNF is
SAT. A second search constraining at most four labels to be used is
also SAT; the solver chooses which labels and their E,Q values.

All four (E,Q) pairs occur, requiring at least four labels, and this
model supplies four. Four is therefore the exact minimum for this
expanded **finite labeling problem**. This is not the killed
four-state decoder: its permitted inputs were different, and its rule
was never run. Every passing and blocking certified case is satisfied.

A finite table indexed by distinct complete inputs does not provide
an all-n cold initializer. Conversely, failed linear closure does not
make an arbitrary nonlinear XOR table UNSAT. The phase-only six-state
theorem does not transfer to this expanded model.

Artifacts: extended_six_state.cnf/.model/.json,
extended_six_four_used.cnf/.model/.json, extended_verification.json.

## 6. Exact six-state consumer with an all-dyadic linear bound

The uniform summary encoding was separately synthesized by SAT on all
eight binary (E,U,V) inputs, preserving E,U*V,U XOR V:

| SAT label | E | Q | R |
|---:|---:|---:|---:|
| 0 | 1 | 1 | 0 |
| 1 | 1 | 0 | 1 |
| 2 | 1 | 0 | 0 |
| 3 | 0 | 1 | 0 |
| 4 | 0 | 0 | 1 |
| 5 | 0 | 0 | 0 |

The labels and all encoding entries are read from uniform_summary.model
and summary_table.json, not manually selected.

**Construction and correctness.** S(a,m,j) summarizes the defects at
j,j-m,j+m. For m=1 their values come from the four source cells at
j-1,j,j+1,j+2. For m=2h, request early and late S records of width h
at centers j-m,j,j+m and starts a,a+h. Equation(46) gives each
corresponding parent defect as early.E XOR early.R XOR late.E.
The synthesized encoding then supplies the parent label. Source-support
zeros are discharged before creating children.

A cell uses its greatest dyadic jump, three earlier cells, and the
central E of its S record. Equations(45)--(47), the four-cell leaf
formula and the SAT-checked semantic table prove correctness by
induction. Dependencies decrease ending clock, then kind (cell above
state), then width, so the explicit stack terminates at every finite
clock. The consumer constructs no complete physical rows.

**All costs.** Put N=1+retained cell/state records+bitlength(n) and
B=O(log(n+N+2)). Initialization pays for binary input and14 constant
table entries. Every cell creates at most4 children, every nonleaf
state at most6, and every product-state leaf4 cell children. Charge
each child creation, arithmetic operation, O(B)-bit key copy, table
read, directory traversal, stack update and final readout. Metrics
make three paid scans through retained records.

Paid balanced directories give O(N log(N+1)+bitlength(n)) word work
on a logarithmic-word RAM. Sequential directories give
O(N^2 B+bitlength(n)^2) bit work and O(NB) stored bits. Clocks are
<=n, positions are O(n), and widths are dyadic, giving
O(n^2 log(n+2)) possible keys and hence B=O(log(n+2)).
Python dictionary timings do not prove these deterministic envelopes.

**Theorem for this eager constructor.** Every dyadic n>=4 initializes
at least n/2 distinct central product-state leaves, excluding both
fewer-than-n/2 descriptors and total o(n) work for this constructor.

**Proof.** The root requests S(0,n,0), then its late central child
S(n/2,n/2,0). Each nonsource central state requests both early and late
central children. Repeated halving reaches every S(t,1,0),
n/2<=t<n. None passes the source-support zero test, and t>=2 excludes
the initial singleton product-zero case. All are initialized before
combination. Exact clock keys distinguish every t, so sharing cannot
remove them. There are n/2 such charged records. QED.

Independent checks cover2312 actual record queries,1221 cell queries,
68 cold centers through129, both support boundaries, and a2^80 source
control:

| Dyadic n | Mandatory central leaves | All records |
|---:|---:|---:|
| 4 | 2 | 86 |
| 8 | 4 | 427 |
| 16 | 8 | 2064 |
| 32 | 16 | 9607 |
| 64 | 32 | 43410 |
| 128 | 64 | 192229 |

Artifacts: consumer.py, check_consumer.py, consumer_verification.json.
This theorem does not cover every possible initializer, nonlinear
decoder or cancellation schedule.

## 7. Remaining universal dependency obligation

No certificate here proves that every full-input decoder must
initialize both outer children on the actual singleton. That claim
needs an additional argument excluding all alternative computations
and charging their costs. Finite SAT compatibility is not an all-n
initializer; a null vector for linear equations is not an obstruction
to every nonlinear computation. P3 and total o(n) in the expanded
class remain unresolved.

The phrase 784/768 has not been supplied with exact(n,a,m,j) values or
a usable certificate path. The newest download,
Designing-IDW-brand-assets.txt, contains only four redacted
cat [STRIPPED ...].json commands and no JSON witness data. No
unsupported witness or universal P3 conclusion is entered in the atlas.

## 8. Reproduction and preservation

From /Volumes/A/researchpapers/13-rule30, run synthesize.py,
synthesize_extended.py and check_consumer.py in this directory with
uv run --offline --no-project python. The SAT code uses
[PySAT's documented solver API](https://pysathq.github.io/docs/html/api/solvers.html).

The final preservation gate runs the original seven checkers and
git diff --check; its receipt is final_verification.json. D1 must retain
3c37c9b1dfb23e13bd2a467cf1f249c8d0802dec00d25a24da48e3f82a180cb5.
All41 protected files and their compact sorted-map Guard
b613b1940b8f7e4b8a979a4f9993d173a1f3ef7481542d573b6be74abd6eae18
must remain byte-identical.
