# Exact cubic-span test at depth twelve

Date: 2026-09-26.

## 1. Registered calculation

For fixed `C0...C11`, set `C12=0` and enumerate the 4096 possible right
seed prefixes in positions `1..12`. This covers every actual twelve-bit
right-mask prefix by radius-one dependence. Compute `A12(0)` from each
distinct mask by the exact inverse-column recurrence. Form the evaluation
matrix of all 299 square-free mask monomials of degrees zero through three.

Use exact elimination over `F2` to decide whether the output vector is in
the column span. If consistent, save an explicit cubic representation and
verify it on the complete realizable mask set. If inconsistent, retain a
row dependency whose feature XORs vanish and whose output XOR is one.
Replay every row in such an obstruction using the numerical Rule 30 truth
table. A certificate need not be an affine cube.

Begin with `C0...C12=0110010010010`. If this center fits, test the remaining
4095 twelve-bit center prefixes in increasing binary-integer order, with
time zero as the least significant bit. Stop at the first obstruction or
completion. The finite budget is at most `4096*4096 = 16777216`
center/right-seed pairs, all at the single new depth twelve. No old cube
search, retained census, or PSI degree experiment is to be rerun.

The value of `C12` enters `A12(0)` additively and does not affect its
realizable mask set. Thus either a representation or an obstruction for
`C12=0` transfers to `C12=1` by adding the constant one. Full success for
all prefixes would establish a degree-at-most-three representation at
depth twelve for every actual mask. It would be a finite exhaustive
certificate for that local statement, not an all-depth theorem or a trace
theorem. Stop after this registered depth; do not increase depth merely
because every tested center fits.

## 2. Complete result and independent certificate verification

**Theorem, by exhaustive finite certificate.** For every actual Rule 30
mask and every time `t`, the reconstructed bit `A12(t)` admits a polynomial
representation of mask degree at most three, with coefficients depending
on the center prefix. Thus no essential quartic occurs at depth twelve.
Combined with the retained bound through eleven, any first essential
quartic depth is at least thirteen.

The exact span test completed every registered center without an obstruction:

| Quantity | Exact count |
|---|---:|
| Center prefixes `C0...C11` | 4,096 |
| Right seed prefixes per center | 4,096 |
| Center/right-seed pairs | 16,777,216 |
| Distinct center/mask pairs | 51,886 |
| Constant/linear/quadratic/cubic features | 299 |
| Saved cubic formulas | 4,096 |
| Centers failing the span test | 0 |
| Maximum realizable-mask count at one center | 31 |
| Maximum terms in a saved formula | 18 |

The generator `mask_cubic_span.py` uses packed integer rows and exact
binary Gaussian elimination. The separate C++ checker
`verify_mask_cubic_span.cpp` does not run that elimination or import the
generator. It uses scalar cells and the numeric truth table
`(30 >> (4*left+2*center+right)) & 1` to enumerate every right seed prefix.
For each distinct realizable mask it checks the supplied cubic formula
against scalar inverse-column reconstruction and replays the corresponding
full finite row through time twelve. It verifies coverage, degree, mask
image counts, center bits, and mask bits. All 51,886 full-row replays pass.
As a negative control, toggling the constant term in one saved formula
makes the checker fail with `cubic formula mismatch`. Artifact hashes and
this rejection are retained in `mask_cubic_span_certificate_metadata.json`.

The verifier prints

```json
{"verified":true,"center_prefixes":4096,"center_seed_pairs":16777216,"distinct_center_mask_pairs":51886,"full_finite_row_replays":51886,"maximum_allowed_mask_degree":3}
```

This is a complete finite certificate for the stated local theorem, not a
sample, fitted trend, or failed search for a special witness shape. It is
independently checked by a second implementation, without a claimed
proof-assistant kernel verification.

## 3. Why the finite certificate covers every actual mask

Fix any space-time point and shift its time to zero. Its twelve mask bits
depend only on `C0...C11` and the twelve initial right bits in positions
`1..12`. Cells farther right cannot enter this cone in time. All 4096
right seed prefixes are checked for every one of the 4096 center prefixes;
finite zero extensions suffice to represent the entire local mask image.

The inverse-column recurrence determines `A12(0)` from `C0...C12` and
`Z0...Z11`. Induction on column depth shows that the newest center bit
enters alone: `A_k(t)=C_(t+k)+H_k`, where `H_k` uses earlier center bits
and the relevant masks. Thus changing only `C12` toggles `A12(0)` and
does not change the mask set. It is sufficient to certify `C12=0`, then
add `C12` to each formula.

More explicitly, let `P_c(Z)` be the saved cubic formula for a twelve-bit
center prefix `c`, and let

```text
I_c(C) = product_(0<=i<12) [C_i if c_i=1 else (1+C_i)].
```

The following single finite expression is valid on every actual mask:

```text
A12(t) = C_(t+12)
         + sum_(c in {0,1}^12) I_c(C_t,...,C_(t+11))
                                  * P_c(Z_t,...,Z_(t+11)).           (1)
```

Exactly one selector equals one for any center prefix. The independent
checker verifies its selected formula for every possible right context
in the cone. Equation (1) has mask degree at most three, uniformly in
the center and in time. No assumption on finite initial left support,
eventual periodicity, or the lone-seed orbit is needed.

## 4. Explicit formula at the proposed center

At `C0...C12=0110010010010`, the complete right-realizable mask set has
19 elements, rather than only the 14 corners from the earlier restricted
family. The saved formula, valid on all 19 masks, is

```text
A12(0) = 1 + Z4 + Z6*Z7 + Z7*Z10
         + Z0*Z3*Z10 + Z0*Z4*Z10 + Z0*Z7*Z10 + Z3*Z7*Z10.         (2)
```

For `C12=1`, add one to (2). The span at this center has rank 19.

As a diagnostic, 4089 centers have feature rank equal to the number of
realizable masks. Seven centers have a rank deficit of one:

| Center `C0...C12` | Masks | Rank |
|---|---:|---:|
| 1011010001000 | 24 | 23 |
| 0110111001000 | 22 | 21 |
| 0110100011000 | 24 | 23 |
| 1011010001100 | 21 | 20 |
| 0110111001100 | 18 | 17 |
| 0110100010010 | 24 | 23 |
| 0110100011010 | 21 | 20 |

The actual reconstructed output satisfies the required consistency
relation at all seven. Full rank alone is therefore not assumed as a
reason for the universal result; the formulas are checked directly.

## 5. Artifacts, reproduction, and scope

The generator and its retained data are `mask_cubic_span.py` and
`mask_cubic_span.json`. `export_mask_cubic_span.py` exports the saved
formulas to `mask_cubic_span_certificates.txt` without refitting them.
The standalone checker and verification receipt are
`verify_mask_cubic_span.cpp` and `mask_cubic_span_verification.json`.
To check the retained certificate without rerunning the search:

```sh
clang++ -O2 -std=c++17 experiments/rule30/local-manifold-coordinates/verify_mask_cubic_span.cpp -o /tmp/verify_mask_cubic_span
/tmp/verify_mask_cubic_span experiments/rule30/local-manifold-coordinates/mask_cubic_span_certificates.txt
```

The text certificate's SHA-256 is
`a3e7cc689291b5a13832b7ffb3fa09ece45f4c37fd9045a801e71e7cc3446d09`.

This closes the depth-twelve quartic question negatively, including
obstructions not supported on affine cubes. If a first essential quartic
exists, `d4>=13`, so `delta4=d4-11>=2`. In particular the proposed
constant delay one for all degrees at least three is false. Existence
at thirteen or any higher depth, an all-depth degree bound, and unbounded
degree are not established here.

The LE and R1 reduction nodes remain conjectured. Spatial mask degree
has not been connected by a proved reduction to the PSI/BWH+ seed-variable
degree. No prize problem or finite-origin trace obligation is solved.
The registered computation stops at depth twelve.

The subsequent [depth-thirteen certificate](RESULTS-MASK-DEGREE-THIRTEEN.md)
attains this lower bound: a realizable sixteen-mask cube with free indices
`(0,3,8,11)` has odd output parity and zero parity on every cubic feature.
Thus `d4=13` and `delta4=2`. That new witness is a separate calculation;
the depth-twelve certificate remains the lower-bound input.
