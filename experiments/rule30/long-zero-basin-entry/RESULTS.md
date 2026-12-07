# Long zero runs force a periodic right-neighbor response

A periodic Rule 30 boundary whose cyclic zero runs all have length at least
22 forces the fixed first right neighbor to become periodic, for **every
initial infinite right row**. No preceding long run of ones, finite-support
hypothesis, or basin-entry assumption is needed. Consequently such words
cannot be eventual center periods of a nonzero left-finite Rule 30 diagram.
The period length and onset are unrestricted within this family. P1 as a
whole remains open.

The proof combines eight complete finite-cone certificates with a uniform
reduction covering all run lengths, followed by a five-cell return argument.
Every certificate addition is independently checked by reverse unit
propagation; no solver verdict alone is used as a proof.

## 1. Half-line domain and the finite entry theorem

Write `G_b` for a right-half-line Rule 30 update with prescribed boundary
`x_0=b`:

```text
(G_b x)_i=x_(i-1) XOR (x_i OR x_(i+1)),  i>=1.
```

No equation is imposed at site zero. Inputs range over all infinite binary
right rows. Let `[u]` be the cylinder with initial prefix `u`, printed site
one first, and let `C=[10101]`.

**Finite entry theorem.** For every `L` in `{1,...,8}`,

```text
G_0^22(G_1^L(G_0^22(x))) belongs to C for every x.          (1)
```

Here composition is displayed in the usual right-to-left order: the wall
word is `0^22 1^L 0^22`. Its horizon is `H=44+L`. The first five final
cells depend only on the first `H+5` initial cells. A shrinking cone
retains only cells whose entire right dependency cone is supplied; no
artificial right boundary is imposed and no tail is refreshed between steps.

For each local update, the CNF contains every truth-table implication from
its input assignment to its output. The prescribed wall replaces the left
input at site one. The initial row has no restrictions. A final clause
requires at least one of the five output bits to differ from `10101`.
Thus a satisfying assignment would be exactly a genuine counterexample
on the complete cone; any infinite extension of its initial row would
retain that five-bit counterexample.

| One-run length `L` | Initial width | Variables | Clauses | Checked RUP additions |
|---:|---:|---:|---:|---:|
| 1 | 50 | 1,265 | 9,541 | 1,370 |
| 2 | 51 | 1,316 | 9,937 | 1,313 |
| 3 | 52 | 1,368 | 10,341 | 1,978 |
| 4 | 53 | 1,421 | 10,753 | 2,386 |
| 5 | 54 | 1,475 | 11,173 | 4,449 |
| 6 | 55 | 1,530 | 11,601 | 7,892 |
| 7 | 56 | 1,586 | 12,037 | 1,967 |
| 8 | 57 | 1,643 | 12,481 | 1,453 |

Each saved proof derives the empty clause. The standard-library-only
[checker](verify_entry.py) independently constructs the local CNFs and
checks every addition: assuming the negation of that clause, unit
propagation from the current clause database must produce a conflict.
Deletions are permitted but establish nothing. The final empty clause is
mandatory. Soundness of unit propagation makes every added clause a
consequence of the original formula, so deriving the empty clause proves
(1) on its full stated domain.

The separate [independent controls](independent_controls.py) construct the
endpoint cases `L=1,8` from the numbered elementary-rule truth table and a
closed-form variable indexing scheme, solve them with a different solver,
and replay their certificates with a separately implemented unit-propagation
checker. They import neither the producer nor the main checker.

## 2. Uniform extension to arbitrary positive one runs

The retained [constant-one capture theorem](../one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md#2-uniform-capture-by-a-constant-one-wall)
proves that any right row reaches prefix `01` within nine consecutive
boundary-one updates. This pair remains fixed while the wall stays one.
Under a zero boundary, `x_1'=x_1 OR x_2`. Starting from `01`, the first
zero update makes `x_1=1` permanently. Applying two successive nine-update
captures with site one as the new constant-one boundary fixes the next
four cells as `0101`. Therefore

```text
G_0^19(G_1^L(x)) belongs to C for every x and every L>=9.    (2)
```

The prefix `10101` is fixed by `G_0`, independently of its exterior bit.
Consequently (1) and (2) give the all-length statement

```text
G_0^B(G_1^L(G_0^A(x))) belongs to C
for every x, A>=22, B>=22, and L>=1.                       (3)
```

For `1<=L<=8`, write the first zero block as `A-22` updates followed by
22 updates. Its earlier image is simply another arbitrary right row, to
which (1) applies. The final `B-22` zero updates preserve `C`. For `L>=9`,
(2) applies irrespective of the first zero block. This supplies a valid
uniform reduction from infinitely many run lengths to the eight certified
cases. It does not extrapolate a finite simulation.

## 3. A five-cell return determines the entire neighbor trace

For either exterior bit at each step, five consecutive boundary-one updates
have the exact prefix evolution

```text
10101 -> 00101 -> 11101 -> 00001 -> 10011 -> 01110.        (4)
```

The fifth input bit is one on each of these five steps, so its update is
independent of the exterior. The other four updates are internal. At time
five, prefix `01` is captured and stays fixed as long as the boundary is
one.

Starting from `10101`, the least occupied right site after a one run of
length `L` is therefore at distance `d(L)+1`, where

```text
L:       1  2  3  4  >=5
 d(L):   2  0  4  0    1.                               (5)
```

Under a zero boundary, this leftmost one reaches site one after exactly
`d(L)` updates and remains there. After eighteen more zero updates, the
next four cells are captured. Since `d(L)<=4`, every zero block of length
at least 22 restores `10101`.

In particular, the whole first-neighbor trace during a run pair is fixed,
not just its endpoint. During a one run, at offsets `i=0,...,L-1`,

```text
x_1=1 exactly when i is 0, 2, or 4; otherwise x_1=0.      (6)
```

During the following zero run, at offsets `j=0,...,J-1`,

```text
x_1=0 for j<d(L), and x_1=1 for j>=d(L).                 (7)
```

The zero-run samples are taken before the corresponding update. Thus a
captured `01` at its first zero time has neighbor zero at that time and
neighbor one only at the next time. Equations (5)--(7) retain this phase
convention.

## 4. Periodic response and exclusion of a center-period family

**Periodic response theorem.** Let a prescribed eventually periodic wall
have a nonconstant period word whose cyclic zero runs all have length at
least 22. For every initial infinite right row, its fixed first-neighbor
trace is eventually periodic with the same period, possibly nonminimal.
For a fixed wall word and phase, the eventual trace is the same for all
initial right rows.

Choose a zero-run start after the periodic onset. The next two zero runs,
with their intervening positive one run, satisfy (3). Therefore their
second endpoint, which is the next one-run start, has prefix `10101`.
Every subsequent run pair returns that prefix by section 3. Equations
(6)--(7) determine every intervening neighbor bit and repeat whenever the
wall phase repeats. This proves the theorem for arbitrary input rows.

If the wall is periodic with period `P` from time `T_0`, the first selected
zero-run start can be chosen before `T_0+P`; the second endpoint occurs
within two further periods. Thus `T_0+3P` is a sufficient, unoptimized
uniform onset bound. No finite-support parameter occurs.

**Center-period exclusion.** No nonzero left-finite Rule 30 diagram has an
eventual center period satisfying this zero-run condition. Indeed, the
actual right row at any proposed onset is among the rows covered above.
The center and its first right neighbor would both become periodic,
contradicting the retained [adjacent-column obstruction](../one-way-rise-wave/RESULTS-MOVING-OBSERVERS.md).
Equivalently, the periodic gated mask `Z=(1+c)x_1` and the exact identity
`x_(-1)=c_next XOR c XOR Z` would make the center and its first left neighbor
periodic. This exclusion is uniform in onset and arbitrarily large period.
It includes every word `10^J` with `J>=22`; no long-one startup is required.

The theorem does not cover periods with shorter cyclic zero runs in general.
It does not solve all-period P1, P2, or P3. The constants are sufficient
bounds, not asserted sharp.

Combining this result with the [long-one-run exclusion](../one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md)
reduces the special family having exactly one cyclic one run and one cyclic
zero run to `1^a0^b` with `1<=a<=8` and `1<=b<=21`. Thus only 168 such
necklaces, of periods at most 29, remain in that family. Their arbitrarily
late onsets remain unresolved; even `a=b=1` is not settled by these results.
This is a finite word-family reduction, not a solution of those 168 cases.

## 5. Scope controls and nonextensions

The verifier rejects a premature empty clause, a missing empty clause,
substitution of Rule 90 for Rule 30, and replacement of target `10101` by
`10100`. The independent model controls retain explicit satisfying finite
rows for the changed-rule and changed-target problems and replay those
witnesses by scalar evolution. These controls distinguish a genuine
certificate from a solver status or an overconstrained model.

The first zero block alone is insufficient: the zero right row stays zero.
More generally, agreement on the first `m` input cells determines the first
neighbor only through time `m-1`. A single one at site `m+1` under wall zero
first differs from the all-zero input at time `m`. The checker retains this
endpoint control.

The middle block must be a single run of ones. It cannot be replaced by an
arbitrary nonzero wall word, even if the outer zero blocks are made
arbitrarily long. Fix any `K>=0` and put `T=K+6`. The retained
[boundary-prefix controllability theorem](../boundary-prefix-control/RESULTS.md#2-boundary-prefixes-biject-to-finite-right-rows)
supplies a length-`T` word `v` sending the zero right row to the singleton
at site `T`; its first bit is one. An initial `0^K` leaves the zero row
unchanged. After `v`, a final `0^K` moves the least occupied site from
`T` to six, so the first five cells remain `00000`. Thus for every `K`
there is an actual finite-row counterexample to the generalized reset
`0^K v 0^K`. This does not contradict (3), whose middle word is `1^L`.

## 6. Reproduction and evidence status

From the repository root, the certificate-only verification uses no solver:

```sh
uv run --no-project python experiments/rule30/long-zero-basin-entry/verify_entry.py
```

The second model and unit-propagation implementation can be replayed with:

```sh
uv run --no-project python experiments/rule30/long-zero-basin-entry/independent_controls.py
```

Optional regeneration of the eight proof traces uses the installed PySAT
CaDiCaL backend:

```sh
uv run --no-project python experiments/rule30/long-zero-basin-entry/build_certificates.py
```

The eight finite instances are complete certificates. Sections 2--4 are
written all-length proofs using those certificates and the retained capture
lemma. No Lean proof of this new theorem is claimed. The exact comparison
and duplicate-work gate are in [SCOPE.md](SCOPE.md).
