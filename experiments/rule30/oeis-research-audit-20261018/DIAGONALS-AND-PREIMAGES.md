# OEIS audit: diagonal periods and finite preimages

Date: 2026-10-18. Sources: thirteen official OEIS records, preserved with
URLs and hashes in [diagonal-sources.json](diagonal-sources.json).
The [main audit](RESULTS.md) covers the center-column and finite-ring families.

## An all-width finite-preimage identity

The September survey matched a finite-preimage census with A078044 but left
the interpretation independently unverified. A transfer-matrix certificate
now proves the identity for every width. This is a counting result for a
zero-wall half-line, not a nonperiodicity theorem for the center column.

Write a half-line row as `x=(x_1,x_2,...)`, with `x_0=0`, and define

```text
F(x)_m = x_(m+1) XOR (x_m OR x_(m-1)),  m >= 1.
```

Let `C_L` count rows `y` whose last one is at position `L`, and which have
exactly one eventually-zero preimage under `F`. Then, for every `L>=2`,

```text
C_L = |A078044(L-2)|,
sum_(L>=2) C_L z^(L-2) = (1+z)/(1-z-2z^3).
```

Consequently `C_2,C_3,C_4=1,2,2` and
`C_(L+3)=C_(L+2)+2*C_L`. For `L>=3`, this also equals
`A077949(L-2)+A077949(L-3)`.

**Proof.** Each output `y` has two candidate preimages, selected by
`x_1=0` or `1`; subsequent cells are forced by
`x_(m+1)=y_m XOR (x_m OR x_(m-1))`.
Because `y_L=1` and `y_m=0` for `m>L`, such a candidate is eventually zero
if and only if `(x_(L-1),x_L)=(1,0)`. In that case `x_(L+1)=0` and all
following cells vanish. For the other three pairs, the tail becomes all
ones: `(0,0)` gives `x_(L+1)=1`; either pair with `x_L=1` gives
`x_(L+1)=0,x_(L+2)=1`, and the zero-output recurrence then fills with ones.

Track the two candidates together as `(p,q,r,s)`, initially `(0,0,0,1)`.
Reading the common output bit `b` sends this state to

```text
(q, b XOR (p OR q), s, b XOR (r OR s)).
```

There are fourteen reachable paired states, including merged states. Let
`M` be their integer transition matrix, counting both possible input bits;
let `t` be one exactly when precisely one component pair is `(1,0)`.
Writing `q=e_initial*M`, the count is `C_L=q*M^(L-2)*t`: the `L-1`
freely chosen bits `y_1,...,y_(L-1)` have been read, while `y_L=1` is fixed.

The [certificate](diagonal-preimage-verification.json) supplies `M,q,t`
and checks the following column identity in exact integer arithmetic:

```text
(M^3-M^2-2I)*t = 0.
```

Multiplying by `q*M^j` proves the recurrence for every `j>=0`, hence at
every width. The first three values give the generating
function above. Substituting `z -> -z` in the generating function of
[A078044](https://oeis.org/A078044) proves the stated identification.
This is a finite linear-algebra certificate of an infinite identity; it
does not enumerate initial rows or rely on a fitted recurrence.

The already-known relation with [A077949](https://oeis.org/A077949) follows
from `(1+z)/(1-z-2z^3)=(1+z)*sum A077949(n)z^n`. Nonnegative coefficients
prove the alternating sign of A078044 at every index; a finite sign check
is not needed. This sharpens the proof wording of the September survey.

**Remaining research gap.** The transfer matrix counts one-step inverse
fibers. It does not impose the entire alternating-wall history, provide a
survival bound, or force an exit of any finite forward orbit. In particular,
it does not close the near-range all-buffer claim.

## Two corrections worth reporting to OEIS

- [A077949](https://oeis.org/A077949) describes compositions using parts
  `1` and two colors of `2`. At `n=2`, that interpretation gives three
  compositions, while the entry has one. Replacing `2` by `3` gives the
  stated generating function exactly. This is a comment correction.
- [A094604](https://oeis.org/A094604)'s C++ uses `1ULL << j` while allowing
  `j` up to 127 in its 128-bit branch. On implementations with 64-bit
  `unsigned long long`, shifting by 64 is undefined before assignment to
  the wider type. A wider receiving variable does not widen the expression.
  Use a correctly typed left operand and a limit below that type's width;
  the MSVC branch needs its own 64-bit bound. This changes neither the
  sequence's data nor its mathematical definition. No edit was submitted.

## Diagonal records: useful data, unchanged observation-path gap

The inspected family is A094603–A094606, A363343, A363345, A363346,
A364238, A364773 and A364774. A094604 concerns right-edge ON-run records;
A094605 gives right-diagonal periods, and A094606 their binary logarithms.
A364238 gives indices of period records. A363345 and A363346 concern
left-diagonal eventual periods and transients, respectively. None is a
fixed-center temporal sequence.

[A364773](https://oeis.org/A364773) stores the periodic words as decimal
strings of binary digits; [A364774](https://oeis.org/A364774) stores their
base-ten values. Their eleven shared displayed words have the stated
lengths and, at all six displayed period doublings, opposite half-blocks.
Those checks confirm encodings, not a new general doubling theorem.

The linked [Brunnbauer note](https://brunni.de/findings30/) describes
period doubling through parity of the OR of two preceding diagonals.
Its cumulative-parity mechanism was already recorded in the October
literature review. The center samples diagonals of increasing index, so
periodicity of each fixed diagonal supplies no uniform statement along
that moving selection. No new center-column invariant emerged here.

Reproduce the exact matrix certificate and small encoding checks with:

```sh
uv run --offline --no-project python -B experiments/rule30/oeis-research-audit-20261018/verify_diagonals_preimages.py
```
