# First essential quartic at depth thirteen

Date: 2026-09-26.

## 1. Registered calculation

The retained complete depth-twelve certificate proves mask degree at most
three for every actual mask. The next test is restricted to depth thirteen;
none of the retained depth-twelve searches or certificates is regenerated.

For each of the 8192 center prefixes `C0...C12` in increasing integer order
(time zero is the least significant bit), normalize `C13=0`. Enumerate the
8192 initial right prefixes at positions `1..13`. For every distinct
realizable thirteen-bit mask, reconstruct `A13(0)` and test the exact span
of the 378 square-free mask monomials of degrees zero through three over
`F2`. Stop at the first inconsistent center or after all 67,108,864
center/right-seed pairs. No restriction on the shape of a parity witness
is imposed.

An inconsistency must supply a collection of actual masks whose parity is
zero on every degree-at-most-three feature and one on the reconstructed
output. Retain one right seed and a full finite initial row for every
mask in that collection. Independently replay those rows with the numeric
Rule 30 truth table and verify all 378 parity conditions. Such a witness,
together with the packing upper bound of four and the retained bounds
through twelve, would certify first essential quartic depth `d4=13`.

If every center fits, retain explicit cubic formulas for all 8192 center
prefixes and independently verify the complete certificate before claiming
a uniform bound. The newest center bit `C13` enters alone and additively,
so a result normalized at zero transfers to one by adding a constant.
There is no automatic extension of this registered calculation to depth
fourteen.

The top-index lemma excludes `Z12` from nonlinear terms. The fifteen
three-separated quadruples in indices `0..11` are the potential reduced
quartic supports; restricting to indices `0..10` would omit ten candidates.
Support counting does not establish essential degree: the test concerns
the function on the complete realizable mask set.

The implementation reuses the exact packed-row, inverse-column, and
binary-elimination functions of `mask_cubic_span.py`, with depth and feature
parameters changed in memory. The retained depth-twelve source and data
are not edited. The new output is `mask_degree_thirteen.json`.

## 2. Certified first essential quartic

**Theorem.** The first essential quartic depth is `d4=13`, and its delay
from the packing threshold eleven is `delta4=2`.

For the fixed center prefix

```text
C0...C13 = 01101110010000,
```

all sixteen masks

```text
Z0...Z12 = (a,0,0,b,0,0,0,0,c,0,0,d,1),   a,b,c,d in {0,1},       (1)
```

occur from finite initial rows. Their reconstructed outputs are

```text
A13(0) = c + ac + bc + abc + bd + acd + abcd.                       (2)
```

Every mask monomial of degree at most three restricts on (1) to a
polynomial of degree at most three in the four free parameters. Its XOR
over all sixteen corners is zero. Equation (2) has XOR one, since its
`abcd` coefficient is one. Therefore no cubic mask polynomial can
represent `A13(0)` on this actual mask set. This proof remains valid
under any additional right-compatibility identities: all sixteen inputs
are realizable, so such identities cannot change their output parity.

The retained [complete depth-twelve certificate](RESULTS-MASK-CUBIC-SPAN.md)
and earlier bounds exclude essential quartics at every smaller depth.
The [packing bound](RESULTS-MASK-AFFINITY.md) gives mask degree at most
`floor((13+1)/3)=4` at thirteen. These upper and lower bounds establish
the stated first depth. No solver-completeness assumption is used in
the new lower bound.

The decisive free support is `(0,3,8,11)`, with gaps `(3,5,3)`. The fifteen
permitted depth-thirteen supports are

```text
(0,3,6,9)   (0,3,6,10)  (0,3,6,11)  (0,3,7,10)  (0,3,7,11)
(0,3,8,11)  (0,4,7,10)  (0,4,7,11)  (0,4,8,11)  (0,5,8,11)
(1,4,7,10)  (1,4,7,11)  (1,4,8,11)  (1,5,8,11)  (2,5,8,11).
```

The center has a triple-one block at times `4,5,6`; the free coordinates
span four zero runs. Finding this witness does not classify which other
supports can also carry an essential quartic.

## 3. Sixteen explicit finite rows

Each row below sets `x0(0)=0`, lists right bits at positions `1..13` and
left bits at positions `-1..-13` in that order, and sets all other initial
cells to zero. The final left bit is the output. All rows have the center
prefix and masks in (1).

| abcd | Right initial bits | Left initial bits | A13(0) |
|---|---|---|---:|
| 0000 | `0000000000000` | `1111111110110` | 0 |
| 0001 | `0010001000000` | `1111111110100` | 0 |
| 0010 | `0000000010000` | `1111111100111` | 1 |
| 0011 | `0000100000000` | `1111111100101` | 1 |
| 0100 | `0100111000000` | `1110101001010` | 0 |
| 0101 | `0100000000000` | `1110101001001` | 1 |
| 0110 | `0111000000000` | `1110101010000` | 0 |
| 0111 | `0111100000000` | `1110101010011` | 1 |
| 1000 | `1111000000000` | `0000000001110` | 0 |
| 1001 | `1111110000000` | `0000000001100` | 0 |
| 1010 | `1110000000000` | `0000000010000` | 0 |
| 1011 | `1110010000000` | `0000000010011` | 1 |
| 1100 | `1001000000000` | `0001101001010` | 0 |
| 1101 | `1000111000000` | `0001101001001` | 1 |
| 1110 | `1000010000000` | `0001101010000` | 0 |
| 1111 | `1000000000000` | `0001101010011` | 1 |

The registered scan stopped at center integer code 630 after 631 center
prefixes and 5,169,152 center/right-seed pairs. The witnessing center has
23 realizable masks. Exact elimination found a dependency supported on
the sixteen masks above; its partial elimination rank at discovery was
17. This is not a claim that 17 is the final rank of the full 23-row
evaluation matrix. The parity dependency and explicit rows alone prove
the lower bound; no inference from the preceding centers is necessary.

## 4. Independent verification and full driven-mask extension

`verify_mask_degree_thirteen.py` imports no generator or reconstruction
code. It evolves the saved full finite rows using the literal numeric
Rule 30 table `(0,1,1,1,1,0,0,0)`, indexed by `4*left+2*center+right`.
It verifies all fourteen center bits, all thirteen mask bits, all 378
degree-zero-through-three feature parities, and output parity one. An
independent four-variable Boolean Moebius transform recovers exactly
the seven terms in (2). Toggling one saved output causes rejection with
`initial output mismatch`.

There is also a common complete prescribed-center version. Keep
`C0...C12=0110111001000` and prescribe `C_t=1` for every `t>=13`.
The same sixteen finite right seeds still produce the mask prefixes in
(1); all later masks are zero because of their center factor. Changing
`C13` from zero to one changes `A13(0)` by one and changes no earlier
reconstructed initial left bit. Thus the full driven masks have output
`1+c+ac+bc+abc+bd+acd+abcd` and still exclude every cubic polynomial,
even one allowed to use later mask coordinates. The checker replays the
sixteen finite prefixes with `x_-13(0)` toggled, totaling 32 full-row
replays, to verify this boundary change.

The full prescribed-center completion follows the retained inverse-column
construction. Its initial left half need not have finite support. The
sixteen finite rows in section 3 share fourteen center bits, not a proved
common infinite center trace. Neither construction is an LE counterexample.

The receipt `mask_degree_thirteen_certificate.json` records successful
verification and both artifact hashes. To check this certificate without
repeating the search:

```sh
uv run --no-project python experiments/rule30/local-manifold-coordinates/verify_mask_degree_thirteen.py
```

The source-data SHA-256 is
`4c54e344d4e4a2dd05ede734270f0a914f64b2aca2516f224bca23749ce4a73e`.

## 5. Updated degree sequence and scope

| Essential degree j | Packing threshold 3j-1 | First essential depth d_j | Delay delta_j |
|---|---:|---:|---:|
| 2 | 5 | 5 | 0 |
| 3 | 8 | 9 | 1 |
| 4 | 11 | 13 | 2 |

The all-depth cubic reconstruction class on unrestricted driven masks is
refuted. Three exact entries do not prove a delay law, unbounded mask
degree, or existence of an essential quintic. The witnessing supports
`(0,3)`, `(0,3,7)`, and `(0,3,8,11)` also do not establish a uniform
support pattern.

LE, R1, P1 and the finite-origin intersection remain open. Spatial mask
degree has no proved transfer to the PSI/BWH+ seed-variable degree.
The registered computation stopped at its first depth-thirteen witness;
no depth-fourteen search or retained census was run.
