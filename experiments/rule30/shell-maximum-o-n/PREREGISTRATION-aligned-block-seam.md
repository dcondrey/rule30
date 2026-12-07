# Pre-registration: the aligned-block profile and the shell seam

Date 2026-09-20. Written before `seam_profile.py` existed. Registers what is
measured, against which controls, and which screen dies on which number.

## 0. Why this and not the shell maxima again

`RESULTS-shell-maximum-o-n.md` already records, exactly, `M_k`, `D_k` and `I_k`
for the complete shells `k = 10..28` and the partial shell `k = 29`. Nothing
here re-measures those. Three quantities the cross-review's route-1 reduction
needs are recorded at no `k` anywhere in the repository:

- `A`, the prefix area (sum of prefix sums). `shell_stats` in `shell_screen.py`
  returns `length, M, u_star, D, I` and no area; `p2_dyadic_shell_probe.py` has
  the exact four-coordinate law but its `ShellRecord` carries no area field and
  its `main()` stops at `--max-k 18`, so no `A` is serialized at any `k`.
- the seam decomposition of `I` at the half boundary of a shell.
- the aligned-block profile `L(K, j)`.

The last is the quantity record
`r30-p2-route1-reduces-to-adjacent-block-cross-term` says route 1 must control.

## 1. Objects

`c_t` is the lone-seed Rule 30 centre bit, `x_t = 2 c_t - 1`. Shell `k` is
`t` in `[2^k, 2^(k+1))`, of length `N = 2^k`. Inside shell `k`,

```text
S_k(u) = sum_(0 <= r < u) x_(2^k + r),   u = 0..N
M_k = max_u |S_k(u)|,  D_k = S_k(N),  A_k = sum_(u=1..N) S_k(u),
I_k = sum_(u=1..N) S_k(u)^2
```

Taken from the repository, re-verified here, not re-derived:

- P2 `<=>` `M_k = o(2^k)` (dyadic-shell lemma) `<=>` `I_k = o(2^(3k))`
  (integrated-energy lemma, cross-review section 2.1).
- The four-coordinate law, record `fd93d20dcb359bfa`:

```text
n(uv) = n_u + n_v
D(uv) = D_u + D_v
A(uv) = A_u + n_v D_u + A_v
I(uv) = I_u + n_v D_u^2 + 2 D_u A_v + I_v
```

  Checked exhaustively over all 3969 pairs of signed words of lengths 0..5
  before use, 0 violations. The script re-runs that check and aborts on a
  violation.
- For the two halves `u`, `v` of shell `k+1`, each of length `2^k`,

```text
X_k := I_(k+1) - I_u - I_v = 2^k D_u^2 + 2 D_u A_v
```

  is the adjacent-block cross term of record
  `r30-p2-route1-reduces-to-adjacent-block-cross-term`, the only place Rule 30
  can enter route 1. Its first summand depends on `u` alone. The only genuine
  coupling between the halves is `Y_k := 2 D_u A_v`.
- Bounding `X_k` from the halves' own bounds is the triangle inequality over
  aligned blocks and needs, at depth `j`,

```text
L(K, j) := sum over the 2^(K-j) aligned blocks B of length 2^j in shell K of |D(B)|
```

  to be `o(2^K)`.

## 2. Measured

Exactly, in integers, from the same 10^9-bit source `shell_screen.py` uses
(`wdr_billion.bin`, offset 239), with the same 29-bit witness check:

- `A_k` for every complete shell `k = 10..28`.
- `X_k`, `Y_k`, `D_u`, `A_v`, `I_u`, `I_v` at the half seam of every complete
  shell `k+1 = 11..28`.
- `L(K, j)` for every complete shell `K = 10..28` and every `j = 0..K`.

## 3. Controls, fixed before running

- **C1** iid uniform `+-1`, seed 20260920, same lengths as each shell.
- **C2** the all-ones word. The concatenation law is an identity on arbitrary
  signed words, so any screen C2 passes cannot be evidence about Rule 30 and is
  reported void.
- **C3** iid with `P(+1) = 1/2 + 1/k`, the control `shell_screen.py` already
  uses. It satisfies P2 and still kills the uniform sqrt screens, so a screen
  C3 fails is measuring bias, not P2.

## 4. Registered screens

Statements about the measured range only. Nothing is extrapolated past `K = 28`.
Refuted means at least one measured pair violates the clause.

### S1 Aligned-block square-root law

Normalize by the **exact** mean absolute displacement of a simple random walk of
`n = 2^j` steps, `m_j = n C(n, n/2) / 2^n` with `m_0 = 1`, not by the asymptotic
`sqrt(2n/pi)`: the asymptotic is wrong by 25.3% at `j = 0` and 6.0% at `j = 1`,
and that error would be read as a Rule 30 effect.

```text
r(K, j) := L(K, j) / (2^(K-j) * m_j)
```

REGISTERED: `|r(K, j) - 1| <= 0.10` for every measured `K` and every `j` with at
least 4096 blocks, that is `j <= K - 12`.

KILL: one measured pair in that range with `|r - 1| > 0.10`.

C2 closed form: `D(B) = 2^j` for every block, so `r = 2^j / m_j ~ sqrt(pi 2^j / 2)`,
outside the band at every `j >= 1`. C2 fails S1.

### S2 The seam coupling changes sign

REGISTERED: the sign of `Y_k` is not constant over the measured `k >= 10`.

KILL: one constant sign across every measured `k >= 10`.

A constant sign means the two halves couple coherently at every measured scale,
which is the shape a route-1 bound would have to defeat. C2 closed form:
`D_u = 2^k > 0` and `A_v = 2^k(2^k+1)/2 > 0`, so `Y_k > 0` at every `k`; C2
fails S2.

### Reported without a screen

`s_k := X_k / I_(k+1)` and `a_k := A_k / 2^(3k/2)`. The iid control shows
neither concentrates (section 5), so a band on either would fire on the null.
They are measurements, not tests.

`q_k := I_k / 2^(2k)` is **not** re-measured: it is the `I_over_N2` column of
`shell-screen.json`, already recorded at 0.047 to 1.455 over `k = 10..28`.

## 5. Calibration of the bands against the null, before any Rule 30 number

A first draft registered `|s_k - 1/2| <= 0.15` and `0.02 <= q_k <= 3.0`, reasoning
from `E[X_k] = 2^(2k)` and `E[I_(k+1)] ~ 2^(2k+1)`. That is a ratio of
expectations, not the expectation of a ratio. Measured on C1 over 5 trials and
`k = 10..20`: `max |s_k - 1/2| = 3.03`, `max q_k = 3.28`. Both clauses fire on the
null. They were discarded, not widened.

S1's band was set from C1 over 8 independent `K = 22` trials with the exact
normalizer. Observed `max |r - 1|` by block count:

| blocks | 2^17 | 4096 | 1024 | 256 | 1 |
|---|---|---|---|---|---|
| max `\|r-1\|` | 0.0023 | 0.0228 | 0.0440 | 0.1119 | 1.3438 |

The registered cut at 4096 blocks with a 0.10 band leaves a factor of about 4
over the observed null maximum.

S2's discriminating power: the sign of `Y_k` was not constant in any of 5 C1
trials over 11 shells; a constant sign has null probability about `2^-10`.

## 6. What a result here can and cannot be

Neither screen can prove or refute P2: each is a finite statement over
`k <= 28`, and P2 is asymptotic. Refuting S1 removes the triangle-inequality
branch of route 1 on the measured shells. Refuting S2 removes the reading in
which the seam cancels. Survival of either is not evidence past `K = 28`, by the
standard `RESULTS-shell-maximum-o-n.md` section 0.2 already records.

## 7. Reproduction

`RESULTS-aligned-block-seam.md` section 6 carries the command, the measured
runtime and the determinism check. This file was not edited after the first
number was read, except for this pointer.
