# All-length RW certificates for periodic source prefixes

Date: 2026-09-24.

Status: **a uniform restricted-family exclusion, with exact finite return
certificates. RW for arbitrary sources, PT2, and P1 remain open.**

For every nonempty prefix W of `122212221222...`, let n be its length.
A binary continuation that avoids `11`, including the junction with W,
can keep `P^n(I(WQ))` equal to `2` for at most **three** cells, or equal to
`3` for at most **six** cells. These are bounds for every n, obtained from
returning states of a finite machine, not extrapolated from a length census.
Only the free source W follows the periodic template; Q need not follow it.
Checking the finite remainder proves RW for this entire source family.
The same construction gives bounds four and one for W=`2^n`.

The broader preregistered claim, eight cells excluded for every rotation of
every cyclically hard-core source period at most four, is **false**. Its
failure is preserved: 16 of 60 phase/tail cases admit eight cells; the other
44 have uniform bounds below eight. None of the failures is an RW
counterexample, which would require n+r+2 constant cells and a terminal
`12a`.

Artifacts:

- `PREREGISTRATION-PERIODIC-SOURCE-CERTIFICATE.md`: frozen depth eight,
  families, controls, and stopping rule, written before the run.
- `periodic_source_certificate.py`: generator, scalar replay checker, and
  controls against the original inverse-cone/Peel implementation.
- `periodic_source_certificate.json`: all 30 returning product states,
  intervals, bounds, and first eight-cell witnesses.

## 1. The full dependency path has an exact periodic-source formula

Use `phi=CONE`, `B=BOUNDARY`, and the triangle of `psi_kernel.Endpoint`:

    T[u][-u-1] = e_u
    T[u][-u]   = B(e_u)
    T[u][d]    = phi(T[u-1][d-1], T[u][d-1]),  -u < d <= u.

Extend a periodic endpoint e to all integer indices. Define the p-vectors
from `RESULTS-DYADIC-PERIODICITY.md`, section 3:

    Z_0[k] = B(e_k)
    Z_1[k] = phi(e_k, B(e_(k+1)))
    Z_(t+2)[k] = phi(Z_t[k+1], Z_(t+1)[k+1]).          (1)

All k indices are modulo the source period p. The useful identity is

    T[u][d] = Z_(u+d)[-d],  -u <= d <= u.            (2)

**Proof.** At d=-u this is the boundary formula. At d=-u+1 it is the Z_1
formula, using the previous endpoint e_(u-1). At u+d>=2, substitute (2)
for the two parents in the triangle recurrence; (1) gives precisely (2).
The induction uses only parents inside the triangle, so the artificial
negative-index extension of e does not change any source cell. This also
justifies the positive-depth diagonal half of (2), which does not follow
from periodicity of the depth-zero cut alone.

After n source symbols, the simultaneous-append scan reads the old column
from its endpoint to depth -1, then the old diagonal from depth 0 to n-1.
Equation (2) identifies this complete path, of length 2n, as

    e_(n-1), Z_0[n-1], Z_1[n-2], ..., Z_(2n-2)[1-n]. (3)

For a fixed residue q=(n-1) mod p, this is the length-2n prefix of a single
infinite driver. Its state is the pair of p-vectors `(Z_t,Z_(t+1))` and the
phase of t. The driver is eventually periodic because this state space is
finite. No growing part of the column or diagonal has been discarded.

## 2. A returning product state covers every source length

Fix an appended binary word S of length m. Its initial simultaneous-append
state is the column triangle formed by S alone (`append_initial` in the
script). Reading one old-path letter z updates it by

    J_z(x_1,...,x_m) =
      (phi(z,x_1), phi(x_1,x_2), ..., phi(x_(m-1),x_m)).           (4)

The right-hand side uses the old x values throughout. This follows directly
by running the m column recurrences in parallel; the same recurrence runs
along the diagonal. Consequently, scanning (3) yields exactly the m cells
of `P^n(I(WS))`. This extends the lockstep construction used in
`RESULTS-PSI-ALTERNATING-PROOF.md`; it does not assume its special period-28
closed form for other source words.

For each source phase q, enumerate **every** length-eight binary S with no
`11` across `(e_q,S)`. There are 34 or 55 such words. Store their complete
eight-cell images under the scan. After ell path letters the product state is

    (Z_(ell-1), Z_ell, ell mod (2p), images of every S).          (5)

The first letter e_q has already been read at ell=1. From (1), the next
letter is `Z_(ell-1)[q-(ell-1)]`, so (5) determines its successor exactly.
The length residue is necessary: source lengths of the current phase are
read only when ell=2n and `(n-1) mod p=q`.

**Return lemma.** If (5) repeats at ell=a and ell=b>a, its subsequent
trajectory repeats with period b-a. Checking all eligible read points before
b therefore covers every positive source length in this phase.

This is ordinary deterministic induction from equality of the complete
state. It does not infer state equality from matching outputs. The JSON
stores the full repeated state; the checker recomputes both endpoints and
every intervening read point.

All 30 phases close. For periods one to three the recorded a is 1; for
period four it is 8. The longest recorded b is 21,505, well below the
preregistered limit. The 43,276 source-length representatives are a complete
set of read points before verified returns, not a chosen source horizon.

An associated general conclusion is now explicit: **for any fixed periodic
source and fixed append depth m, the vector of m-append responses is
eventually periodic as a function of source length n.** The finite driver
and finite product argument prove this for every p and m. Their state counts
and periods may grow with m. It gives no bounded-state description when
m=n+2, and does not conflict with the existing growing Nerode-class results.

## 3. Uniform bounds and the finite RW remainder

For W a prefix of `(1222)^infinity`, the certificate gives:

| n mod 4 | largest initial run of 2 | largest initial run of 3 | return interval in path length ell |
|---:|---:|---:|---|
| 1 | 2 | 3 | 8 -> 3592 |
| 2 | 2 | 4 | 8 -> 3592 |
| 3 | 2 | 3 | 8 -> 7176 |
| 0 | 3 | 6 | 8 -> 7176 |

These are maxima over the admissible eight-symbol patterns and all
source-length classes in the return certificate. Since each maximum is
strictly below eight, it bounds continuations of any length: every shorter
hard-core word extends to length eight, while every longer one has an
admissible eight-symbol prefix. The first cut cells are prefix-stable.

Thus every n>=6 is excluded from RW for this source family, for both tails
and all r in {0,1,2}, since RW needs n+r+2>=8 cells. For n=1..5, the original
inverse-cone/Peel evaluator constructs the unique high-one continuation and
checks the complete RW predicate, including the terminal `12a`. No witness
exists. The saved finite remainder includes all ten source words: 300
`(word,n,r,c)` checks, zero witnesses. This closes RW **on prefixes of
`(1222)^infinity`** for every n, r, and c.

For W=`2^n`, the same reasoning uses the bounds four and one and the same
finite remainder, so RW is also excluded on that family. Other phase/tail
restrictions can be read from the JSON; they are not exclusions of a whole
rotation family unless every required phase and tail passes.

## 4. Why the broader fixed-depth conjecture fails

Two representative exact eight-cell witnesses are:

    source: first 255 symbols of (12)^infinity
    append: 21222222
    cut:    33333333

    source: first 7248 symbols of (122)^infinity
    append: 22212221
    cut:    22222222

The latter source is `(122)^2416`. Both appended words are hard-core across
the seam. The JSON records 16 such phase/tail witnesses; the checker
reconstructs them as part of the complete return replay.
Both displayed witnesses were also evaluated directly with the original
`binary_wedge_high_elimination.wedge` (`P^n o I`), independently of the
periodic driver, and returned the stated eight-cell constant cuts.

These kill only the frozen eight-cell exclusion for the respective families.
They are far shorter than n+2 and do not contradict RW. In particular,
`(12)^k` at even source length retains its previously proved six-cell bound;
the first witness above has odd source length. Source rotation and terminal
phase cannot be omitted from a family certificate.

## 5. Validation and scope

The generator passed 1,200 full source-path comparisons against Endpoint,
1,920 simultaneous-append comparisons against successive Endpoint appends,
and 960 comparisons against the original `P^n o I` evaluator. These cover
all binary period words of lengths one through four with the bounds stated
in the preregistration. At the actual certificate depth of eight, an
additional 3,896 append comparisons and 1,948 original-wedge comparisons
check all admissible patterns on the ten source words at small lengths.
It also reproduces the old adversarial control:
W=`(12)^144` has forced cut cells `3333332`, so a six-cell inspection cannot
prove the earlier claimed bound five.

The production transition uses packed high/low bit operations, checked on
all 4 * 4^8 = 262,144 letter/state pairs. The replay uses scalar transitions
and rechecks every certificate, the identity controls, and the finite RW
remainder. Mutating a returned state bit or the claimed return length is
rejected. The checker shares the local table and driver recurrence with the
generator; the original inverse-cone/Peel controls and the identities above
are the checks on those shared mathematical inputs.

The Rule 30 cone table, including its nonlinear OR-derived entries, is
essential to the numerical exclusions. The generic finite-state return
lemma alone makes no exclusion claim for Rule 30 or another rule.

The archive already records that extremal source periods grow with source
length (`RESULTS-EXTREMAL-FAMILY-PERIOD-TEST.md`). Excluding these families
therefore does not reduce arbitrary sources to finitely many periodic
cases. The remaining general obligation is still to control survival as
both source length and required continuation length grow. Fixed-depth
periodicity supplies exact family certificates, not that control.

## 6. Reproduction

From the repository root:

```sh
uv run --no-project python -B experiments/rule30/p1-period2-invariant/periodic_source_certificate.py --output experiments/rule30/p1-period2-invariant/periodic_source_certificate.json
uv run --no-project python -B experiments/rule30/p1-period2-invariant/periodic_source_certificate.py --verify experiments/rule30/p1-period2-invariant/periodic_source_certificate.json
```

The first command writes the certificate. The second verifies the complete
returns and rejection controls; neither needs a solver or an external dataset.
