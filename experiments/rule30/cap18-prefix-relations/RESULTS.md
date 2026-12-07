# The family-34 prefix does not repair its seam transfer

Status: **exact counterexample in the original guarded domain**. The proposed
transfer from `(a,b+1)` to `(a+1,b)` fails already at `a=b=0` in the full
capacity-18 family

```text
E(a,b) = 30322 (2)^a 100 (0)^b 32,       a,b >= 0.
```

Every endpoint retains initial original tape `01`. This result rejects one
specific reduction to `a+b`; it does not decide family mortality, repeat
budgets, period-two exclusion, or P1.

## 1. Exact original-domain counterexample

**The actual-prefix transfer is false.** The endpoints

```text
E(0,1) = 30322100032,
E(1,0) = 30322210032
```

have different complete guarded histories. The former accepts one further
scalar `0` and fails the following guard; the latter fails its first further
guard. Including the shared original two scalars, their complete successful
tapes are therefore `010` and `01`.

For a row of symbols `2a_i+b_i`, the frozen legal update starts at
`u=v=p=0` and scans

```text
v <- v XOR (p OR b_i),
u <- u XOR (v OR a_i),
p <- a_i.
```

The emitted bulk symbol is `2u+v`. The terminal guard is `u=v`; only a
successful update appends `3-v`. Direct calculation gives:

| Input endpoint | Emitted bulk | Terminal `(u,v)` | Guard |
|---|---|---|---|
| `30322100032` | `32121000030` | `(0,0)` | passes, appends `3` |
| `321210000303` | `303100000321` | `(0,1)` | fails |
| `30322210032` | `32121213121` | `(0,1)` | fails |

Thus the discrepancy occurs before any question of later boundary
compatibility. The two endpoints have the same length, the same fixed
prefix and suffix, the prescribed initial tape, and legitimate chronological
ancestry. Neither is an arbitrary relaxed temporal input column.

**Both original fibers have exactly 18 members.** Their original length is
nine. The retained
[all-length capacity-18 classification](../../../docs/rule30/RESULTS-other/RESULTS-capacity18-joint-mortality.md#1-complete-language-coverage-and-the-new-finite-bound)
already labels every family-34 endpoint with its exact capacity and both
original guards. The accompanying artifact additionally lists every member
of these two concrete fibers. A primary constrained column enumeration
finds 18 distinct originals for each endpoint; an independent capped-count
evaluation returns exactly `(first scalar, second scalar, count)=(0,1,18)`.
All 36 listed originals are replayed through the unchanged frozen row
oracle, retaining both original guards and the actual births.

## 2. Relation to the retained obstruction

The [seam-intertwining report](../../../docs/rule30/RESULTS-other/RESULTS-column-seam-intertwining.md#3-the-harder-seam-does-not-satisfy-the-same-global-identity)
already refutes `Phi_1000=Phi_2100` on the whole entering-high-bit-one slice.
That report expressly distinguishes a global input-column obstruction from
a prefix-dependent one. The present counterexample closes that distinction
for the specific family-34 transfer: the failure persists after the actual
prefix `30322`, the actual suffix `32`, and all applicable guards.

It does not exclude other parameter substitutions, transfer relations with
additional state, or identities conditional on a surviving history. In
particular, a relation only on endpoints surviving several additional
updates has different hypotheses and is not refuted by this pair.

The stronger unguarded full-column equality also fails at temporal depth
one: the final packed columns are `1` and `3`, respectively, using the
established encoding `A_0 + 2(2A_1+B_1)`. The differing temporal pairs are
`00` and `01`.

## 3. Verification and controls

Reproduction uses Python through `uv`:

```sh
uv run --no-project python experiments/rule30/cap18-prefix-relations/build_counterexample.py
uv run --no-project python experiments/rule30/cap18-prefix-relations/verify_counterexample.py
```

[counterexample.json](counterexample.json) records all input rows, emitted
bulks, terminal pairs, successful births, first failures, and the two
complete original fibers. [verification.json](verification.json) records
source fingerprints and the independent checks. These are exact finite
certificates, not Lean proofs.

The positive control is the established family-5 transfer between parameters
`(0,2)` and `(2,0)`. Both endpoints have the same further successful tape
`10000` and fail the next guard. The prior global `1000/2100` depth-one
failure remains a negative control. A deliberately corrupted successful
guard is rejected by the independent checker.

The auxiliary inverse-memory checks in the artifact concern a separate
algebraic investigation. They are not used to establish this counterexample
or to infer mortality from a finite parameter sample.

## 4. Exact remaining obligation

The family-34 node still requires an argument uniform in both independent
parameters. Simple transfer of one `0` repeat across `100` into one `2`
repeat cannot supply that argument, even with the actual prefix retained.
A different relation would have to carry an additional defect or impose
and prove a stronger surviving-history condition. No larger survivor layer
is needed to reach the present conclusion.
