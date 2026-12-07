# The dyadic autocorrelation mass of the shells is 2/sqrt(pi) N^(3/2), at every k and indistinguishable from random signs

Date 2026-09-20. Script `dyadic_autocorrelation.py`, record
`dyadic-autocorrelation.json`, log `dyadic-autocorrelation.log`. Source is the
same 10^9-bit centre column the other runs in this directory read, with the same
29-bit witness check.

**Exploratory, not pre-registered.** The constant below was identified after the
numbers were seen, and the iid control was run afterwards to test it. Nothing
here is a registered screen and no kill condition was fixed in advance. The
sibling `PREREGISTRATION-aligned-block-seam.md` in `shell-maximum-o-n/` is what a
registered run looks like in this repository; this is not one.

## 0. What was not already recorded

`docs/rule30/RESULTS-p2/RESULTS-p2-time-index-walsh.md` tabulates
`max |C_k(h)|` and `sum_h |C_k(h)|` at **even `k` = 8, 10, ..., 20** and says the
mass is "consistent with `N^(3/2)`". It quotes no constant, has no odd shell, and
stops at 20. It carries no control: nothing there distinguishes the measured mass
from what an arbitrary word would give.

This run fills every odd shell, extends to `k = 28`, names the constant, derives
it, and adds two controls. The seven published values are asserted by the script
and the run aborts if any fails; all seven reproduce.

## 1. Why this quantity

`C_k(h) = sum_r z_k(r) z_k(r XOR h)`. Record `0949665f0ff8cb31` gives the closed
form

```text
H_k = (k+1) N + sum_(h=1..N-1) (k - floor(log2 h)) C_k(h),
```

so `|H_k - (k+1)N| <= k * sum_h |C_k(h)|`, and `H_k = o(N^2)` is equivalent to P2
by the integrated-energy lemma. A **proved** bound `sum_h |C_k(h)| = O(N^(2-eps))`
would therefore close the `ordered_energy` node. The repository already carries
that implication as `r30-sdc-dyadic-hypothesis-suffices` (conditional). This run
measures the quantity; it proves no bound.

## 2. An exact lemma, true for every signed word

For `h != 0` the map `r -> r XOR h` is a fixed-point-free involution on
`{0, ..., N-1}`, so it partitions the indices into `N/2` pairs, and the two terms
of each pair are equal. Hence for every `+-1` word and every `h != 0`

```text
C(h) = 2 S(h),   S(h) = sum over the N/2 pairs of z(r) z(r XOR h),
```

and since `S(h)` is a sum of `N/2` terms of `+-1`, `S(h) ≡ N/2 (mod 2)`, so

```text
C(h) is even,  and  C(h) ≡ N (mod 4).
```

Checked exhaustively over all `h != 0` for 6 random words at each length
`N = 2..1024`, 12,216 (word, lag) pairs, 0 violations. This is a property of the
XOR structure, not of Rule 30, and it is what fixes the constant in section 3:
`Var(C(h)) = 4 * (N/2) = 2N` for independent signs, not `N`.

## 3. Result

With `c_k = sum_h |C_k(h)| / N^(3/2)`:

| `k` | `max \|C_k(h)\|`, `h != 0` | `sum_h \|C_k(h)\|` | `c_k` | iid control mean | iid range |
|---:|---:|---:|---:|---:|---|
| 12 | 368 | 300,416 | 1.1460 | 1.1499 | 1.1385..1.1573 |
| 16 | 1,568 | 19,151,408 | 1.1415 | 1.1335 | 1.1235..1.1396 |
| 20 | 6,792 | 1,213,086,912 | 1.1298 | 1.1281 | 1.1271..1.1286 |
| 21 | 9,900 | 3,429,806,780 | 1.1293 | 1.1297 | 1.1293..1.1303 |
| 22 | 14,552 | 9,693,648,352 | 1.1285 | 1.1292 | 1.1286..1.1297 |
| 23 | 20,820 | 27,422,561,940 | 1.1287 | 1.1290 | 1.1286..1.1295 |
| 24 | 31,744 | 77,539,207,712 | 1.1283 | 1.1284 | 1.1282..1.1287 |
| 25 | 47,476 | 219,332,962,372 | 1.1284 | 1.1286 | 1.1284..1.1288 |
| 26 | 65,036 | 620,511,807,196 | 1.1287 | 1.1285 | 1.1283..1.1286 |
| 27 | 91,052 | 1,754,789,168,236 | 1.1285 | 1.1285 | 1.1284..1.1285 |
| 28 | 135,040 | 4,963,105,814,112 | 1.1285 | 1.1284 | 1.1283..1.1285 |

Four facts over `k = 8..28`, the full range the 10^9-bit cache allows.

- **The constant is `2/sqrt(pi) = 1.1283792`.** By section 2, for independent
  signs `C(h) = 2 S(h)` with `Var(S) = N/2`, so `Var(C) = 2N` and
  `E|C| = 2 sqrt(N/pi)`; summing over the `N-1` nonzero lags and adding
  `C(0) = N` gives `sum_h |C_k(h)| ~ (2/sqrt(pi)) N^(3/2)`. The measured `c_k`
  is 1.1283 at `k = 24` and 1.1285 at `k = 28`, and never leaves
  [1.1283, 1.1287] over `k = 20..28`.
- **Rule 30 is inside the random range at every shell.** At `k = 28` the shell
  gives 1.1285 against an iid mean of 1.1284 over three draws spanning
  1.1283..1.1285; at `k = 27` the two agree to four decimals. A separate
  six-draw iid run at `k = 24` gives 1.12843 with sd 0.00039.
- **The `log_N` form hid the constant, and its decline is exactly the constant.**
  `log_N(l1)` falls strictly from `k = 16` to `k = 28`, 1.5119 down to 1.5062,
  which reads as a drifting exponent. It is not drift. If `l1 = c N^(3/2)` then
  `log_N(l1) = 3/2 + log2(c)/k`, so the decline is forced and
  `(log_N(l1) - 3/2) * k` must converge to `log2(c)`. Measured, that product is
  0.1744, 0.1746, 0.1742, 0.1743, 0.1747, 0.1744, 0.1744 at `k = 22..28`, and
  `log2(2/sqrt(pi)) = 0.17418`. The apparent trend is the constant, seen through
  a logarithm.
- **`c_k` itself is not monotone and no trend should be read into it.** It runs
  1.1341, 1.1342, 1.1276, 1.1298 over `k = 17..20` and settles inside
  [1.1283, 1.1287] from `k = 22` on. An earlier draft of this file claimed `c_k`
  decreased monotonically from `k = 17` to `k = 24`; that was false, and it came
  from reading the monotone `log_N` column and attributing it to `c_k`.

Controls. The all-ones word gives `c_k = sqrt(N)` exactly (1024 at `k = 20`,
4096 at `k = 24`, 16384 at `k = 28`), diverging, so the screen is not one any word passes. The iid
control passes. A control that fails is what makes the Rule 30 value mean
something.

## 4. What it does not buy

`sum_h |C_k(h)|` measured at `N^(3/2)` over `k <= 28` does not bound `H_k` for
any `k > 28`, and P2 needs every `k`. The gap is not size: the criterion admits
any exponent below 2 and the data sits at 1.5, so a very lossy proof would
suffice. The gap is uniformity, and nothing here supplies it.

Nor is agreement with the iid control evidence for P2. It is evidence that this
statistic does not separate the Rule 30 centre column from random signs, which
is the same thing every other statistic in this repository reports, and is the
reason the problem is hard rather than a step toward closing it.

No ladder statement changed. `Ordered energy o(N^2)` stays conjectured.

## 5. Range and cost

`k = 8..28`. Shell 28 is the last complete shell the 10^9-bit centre-column
cache holds, so this is the full available range. The arithmetic is exact
throughout: `WHT(z)^2` is entrywise nonnegative, so every partial transform is
bounded by its total `N^2 <= 2^56`, inside int64.

Cost is the binding constraint and it was badly underestimated when `k <= 24`
was written up. Measured with `/usr/bin/time -l` over `k = 8..28`: 274.13 s
real, peak resident **14,315,601,920 bytes**. The earlier note in this file put
`k = 28` at "about 4 GB" from counting two int64 arrays of `2^k`; the transform
also copies each butterfly half per pass, and the true figure is 3.5x that
estimate. Running it while the depth-23 census held 6.8 GB would have been an
out-of-memory kill, not a slowdown. The `k = 8..24` range costs 17.95 s and
1,387,298,816 bytes if the full range is not needed.

```sh
uv run --no-project --script dyadic_autocorrelation.py --kmin 8 --kmax 28
```

`*.log` is globally gitignored; committing the log needs `git add -f`.
