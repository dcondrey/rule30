# Even-time samples determine the full driven first column

Date: 2026-09-24. **Exact local theorem; P1, P2, and P3 remain open.**

For Rule 30 on the right half-line with prescribed boundary
`s(t,0) = t mod 2`, put

```text
rho_k = s(2k,1),       q_k = s(2k+1,1).
```

Then, for every initial right half-row and every `k >= 0`,

```text
q_k = rho_k OR NOT(rho_(k+1) OR rho_(k+3)).                 (1)
```

In particular, eventual periodicity of the sampled trace is equivalent
to eventual periodicity of the full first column. A genuinely aperiodic
full first column cannot conceal an eventually periodic even-time trace
under this drive.

This result reuses the existing no-five-zeros lemma. It does not prove
that an unresolved right seed has a periodic trace.

## 1. Proof by alternating values between consecutive ones

The rule is `f(l,c,r) = l XOR (c OR r)`. At an even time with
first right cells `(a,b,c,d,...)`, one step gives

```text
u_1 = a OR b,
u_2 = a XOR (b OR c),
u_3 = b XOR (c OR d).
```

Thus `rho_k = 1` implies `q_k = 1`. If `rho_k = a = 0`,
the next even row has

```text
v_1 = NOT(b OR c),
v_2 = b XOR ((b OR c) OR (b XOR (c OR d))).
```

For `b = 1`, both `v_1` and `v_2` are zero. For `b = 0`,
they are `NOT c` and `c OR d`, so their OR is one. Since
`q_(k+1) = v_1 OR v_2` and `q_k = b`, this proves

```text
rho_k = 0  ==>  q_(k+1) = 1 - q_k.                       (2)
```

The [existing actual-right lemma](../../../docs/rule30/RESULTS-other/RESULTS-ladder-rung3-io-and-aperiodicity-audit.md)
gives `rho_k rho_(k+1) != 11` and forbids five consecutive zeros.
Its zero-first-bit triple transitions are

```text
000 -> first bit 1,
001 -> 010,
010 -> 000,
011 -> 000 or 001.
```

Consequently, when `rho_k = 0`, the distance `d` to the next one
belongs to `{1,2,3,4}`. At that next one, `q_(k+d) = 1`.
Applying (2) backwards through the zero run gives

```text
d          1  2  3  4
q_k        0  1  0  1.
```

For `d = 1`, `rho_(k+1) = 1`; for `d = 3`,
`rho_(k+3) = 1`. For `d = 2`, those two samples are zero
(the latter by no-11); for `d = 4`, both are zero by definition.
This is precisely (1). The case `rho_k = 1` was already established.
No finiteness or periodicity assumption on the initial right row is used.

## 2. Anticipation three is necessary

The finite right rows below are listed cell 1 first and continued by zeros:

| Initial prefix | `rho_0 rho_1 rho_2 rho_3` | `q_0` |
|---|---|---:|
| `0010000` | `0001` | 0 |
| `0111000` | `0000` | 1 |

Their first three samples agree and the omitted value differs. Therefore
no universal decoder depending only on `rho_k,...,rho_(k+2)` exists.
Equation (1) has optimal anticipation among decoders using a forward
consecutive window. It need not read the sample at offset two.

## 3. Exact periodicity and observation equivalence

If `rho` has period `p` from index `K`, equation (1) makes `q`
`p`-periodic from the same index. Hence the full first column has
period `2p` from time `2K`.

Conversely, an eventual period of the full column yields an eventual
period of its even samples. In fact, every eventual period of the full
column is even. The no-five-zeros lemma ensures infinitely many indices
with `rho_k = 1`, and each supplies a pair `s(2k,1)s(2k+1,1) = 11`.
No such pair starts at an odd time: if `s(2k+1,1) = 1`, the boundary
value one forces `s(2k+2,1) = 0`. An odd eventual period would translate
a sufficiently late `11` pair to an odd starting time, a contradiction.
It follows that a sampled trace of minimal eventual period `p` has a
full trace of minimal eventual period exactly `2p`.

Let `Y` be the set of sampled traces of all infinite right rows, and
let `X` be their full first-column traces with the boundary phase fixed.
Even-time sampling is a bijection `X -> Y`, with continuous inverse (1).
It conjugates the two-step shift on `X` to the one-step shift on `Y`.
This is a conjugacy of observation spaces, not a reconstruction of the
entire initial right row.

For a quantitative finite-word statement, let `A_m` count sampled prefixes
of length `m`, and `B_(2m)` count full prefixes of length `2m`. Then

```text
A_m <= B_(2m) <= A_(m+3).                                (3)
```

The first inequality is decimation; the second follows because `m+3`
samples determine all `m` omitted values. Thus the two observations have
the same topological entropy per two updates. Equation (3) supplies no
new bound on that entropy.

## 4. Consequence for shielding certificates

The [existing shield checker](../p1-period2-invariant/forward-boundary/shield_certificate.py)
requires a whole observed periodic block of columns `1..j*` to remain
fixed at each temporal phase under arbitrary exterior inputs.

For any fixed strip width `J >= 4`, the same local proof applies when
column `J+1` is an arbitrary input at each update: the first three
two-step outputs use the actual update at column 4, which is inside the
strip. Thus a certificate fixing a periodic sampled trace is equivalent
to a certificate fixing the full first column to its reconstruction (1).
No larger buffer is needed for this equivalence.

This does **not** make the requirement on all columns `1..j*` equivalent
to checking only column 1. Dropping constraints on columns 2 and farther
could still weaken a particular certificate. What is unavailable is the
proposed mechanism of periodic even samples with an aperiodic full column 1.

The [stored tail spot-check](../p1-period2-invariant/PREREGISTRATION-TAIL-SPOTCHECK.md)
fits the sampled tail again at the longer horizon; it does not assert
that the original fitted period persists from its original onset.
The full-column test also limits its accepted onset to `2*pre+2` from
the earlier fit. Therefore its records of a late periodic sampled suffix
and no accepted periodic near-wall column do not contradict this theorem.
They are finite fits with different windows and onset requirements.

## 5. A four-coordinate readout is not a closed evolution

The four-coordinate delay projection

```text
z_k = (rho_k, rho_(k+1), rho_(k+2), rho_(k+3))
```

determines the full temporal pair `(s(2k,1),s(2k+1,1))` exactly.
It does not determine `z_(k+1)` over all driven right rows.

This follows directly from the already certified
[period-5 and period-7 cylinders](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-cylinders.md),
without rerunning their certificates. Their sampled traces are
`(10000)^infinity` and `(1010000)^infinity`. Starting the first at sample
3 and the second at sample 5 gives

```text
period-5 trace:  00100...
period-7 trace:  00101...
```

Both have `z = (0,0,1,0)`, with different successors
`(0,1,0,0)` and `(0,1,0,1)`. Zero continuation of either cylinder, followed
by the indicated finite evolution, gives finite right seeds witnessing
this ambiguity.

The conclusion concerns this specific four-bit delay projection. It
does not exclude other geometric embeddings, other coordinates, or
a theorem restricted to the singleton orbit. In particular, the exact
readout (1) is not an autonomous four-dimensional model of Rule 30.

## 6. Verification and remaining obligation

[`verify_reconstruction.py`](verify_reconstruction.py) checks the new
identity on all 128 assignments to its complete seven-cell cone, through
time 6. This is an exhaustive local verification valid for every right
tail, not a statistical sample. It independently obtains all eight
realizable four-sample words and the unique omitted value for each.
It also checks the two anticipation witnesses. Replacing offset 3 by
offset 2 fails on 36 cones; omitting the current-sample disjunct fails on
12 cones. Results and the verifier hash are in
[`verification.json`](verification.json).

```sh
uv run --no-project python -B experiments/rule30/sampled-trace-reconstruction/verify_reconstruction.py --output experiments/rule30/sampled-trace-reconstruction/verification.json
```

The old no-five-zeros, periodic-cylinder, shield, and seed-census tests
were not rerun. The proof uses their recorded results where identified.

The [eventually-periodic-traces lemma](../p1-period2-invariant/RESULTS-RIGHT-SEED-MARGIN.md)
already excludes a finite left partner for every finite right seed with
an eventually periodic sampled trace. The decoder clarifies that this
condition is also eventual periodicity of its full first column.
No proof that all finite right seeds satisfy the condition is supplied.
The general period-two problem, and the official P1/P2/P3 targets,
remain unresolved.
