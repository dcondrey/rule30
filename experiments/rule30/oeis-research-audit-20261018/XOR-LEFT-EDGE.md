# A327972: proof of the leading-discrepancy conjecture

Date: 2026-10-18. **An all-time leading-bit formula, not a center-column theorem.**

The live [official A327972 record](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A327/A327972.seq)
defines `a(n)=A110240(n) XOR A038184(n)`, comparing aligned complete rows
of Rules 30 and 150 from the singleton. Its formula, attributed to Alan
Michael Gómez Calderón on March 2, 2023, is marked conjectural. The
following closed six-cell edge calculation proves it for every `n>=2`.
The underlying edge recurrences are standard; the explicit connection to
this OEIS conjecture was not located in the existing catalog or inspected
repository reports. No claim of priority beyond this repository is made.

## Theorem

Let

```text
d(n) = (1,2,1,4,1,2,1,5)[n mod 8].
```

Then, for every `n>=2`,

```text
floor(log2(A327972(n))) = 2*n-d(n).
```

Equivalently, `2^(2n-d(n)) <= A327972(n) < 2^(2n-d(n)+1)`.
At `n=0,1` the XOR is zero, so the logarithm is not defined.

## Proof by a closed moving-edge prefix

Use the physical convention
`x_i(t+1)=x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t))` for Rule 30;
Rule 150 replaces OR by XOR. Both singleton rows have occupied endpoints
`-t,t`. Encode a complete row left to right, with the leftmost cell the
most significant bit. Thus the cell at inward depth `j`, position `-t+j`,
has integer exponent `2t-j` in both row encodings.

For inward depths `j>=0`, put

```text
A_j(t)=x^30_(-t+j)(t),    B_j(t)=x^150_(-t+j)(t),
```

and set negative-depth entries to zero. Substitution into the local rules
gives

```text
A_j(t+1)=A_(j-2)(t) XOR (A_(j-1)(t) OR A_j(t)),
B_j(t+1)=B_(j-2)(t) XOR B_(j-1)(t) XOR B_j(t).
```

Each first-six-cell prefix is autonomous: it reads no depth greater than
five. Pack these prefixes with bit `j` equal to inward cell `j`, so the
edge cell is now the *least* significant bit. On integers modulo 64 their
maps are exactly

```text
T30(p)  = ((p<<2) XOR ((p<<1) OR p)) AND 63,
T150(p) = ((p<<2) XOR (p<<1) XOR p) AND 63.
```

Both prefixes start at 1. Their joint orbit is the following exact table:

| Time | Rule 30 prefix | Rule 150 prefix | First differing inward depth |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | none |
| 1 | 7 | 7 | none |
| 2 | 19 | 21 | 1 |
| 3 | 59 | 43 | 4 |
| 4 | 19 | 17 | 1 |
| 5 | 59 | 55 | 2 |
| 6 | 19 | 5 | 1 |
| 7 | 59 | 27 | 5 |
| 8 | 19 | 1 | 1 |
| 9 | 59 | 7 | 2 |
| 10 | 19 | 21 | 1 |

The pair at time ten is exactly the pair at time two. Since the displayed
prefix dynamics are deterministic and closed, induction repeats this
eight-step cycle for every later time. This is a cycle certificate, not
an extrapolation from an observed full-row prefix.

At every time `n>=2`, the first mismatch occurs at depth at most five;
therefore no unobserved deeper cell can precede it. Reading the table by
`n mod 8` gives exactly `d(n)`. The most significant nonzero XOR bit is
consequently the cell of exponent `2n-d(n)`. This proves the theorem. QED.

## Reproduction and possible OEIS attachment

```sh
uv run --no-project python experiments/rule30/oeis-research-audit-20261018/verify_xor_left_edge.py
```

The checker verifies the prefix maps against the numbered truth tables,
checks each certificate transition including the closing transition, and
independently checks orientation against scalar full-row evolution and
all listed A327972 terms. It also compares the listed short prefixes of
the five sibling records: A327971 (Rule 30 XOR its mirror), A327973
(successive centrally aligned Rule 30 rows), A327976 (one-step-delayed
mirror comparison), A328103 (Rule 30 XOR Rule 124), and A328104
(OR of a Rule 30 row with its one-bit shift). These definitions are
distinct and supply no additional conjecture used by this proof.

[xor-sources.json](xor-sources.json) preserves the six live source versions.
[xor-left-edge-verification.json](xor-left-edge-verification.json) contains
the exact cycle, independent finite checks and source hashes.
[a327972.txt](a327972.txt) is a concise proof attachment draft; no upload or
OEIS edit has been made. A possible FORMULA update is to remove the word
“Conjecture” and link the proof while retaining the original attribution.

The result locates a discrepancy a bounded distance from the moving left
edge. The center has inward depth `n`, which eventually leaves this
six-cell subsystem. Thus this formula proves no fixed-center
nonperiodicity, density estimate, or query-complexity bound.
