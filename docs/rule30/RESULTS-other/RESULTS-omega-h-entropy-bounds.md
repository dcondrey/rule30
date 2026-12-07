# The Omega_h entropy limit exists, and its kill condition is one-sided

Date: 2026-09-24.

**`Omega_h` is submultiplicative in `h`, so `L = lim (1/h) log2 |Omega_h|`
exists and equals `inf_h (1/h) log2 |Omega_h|`.  Every computed term is
therefore a rigorous upper bound on `L` with no extrapolation, and a separate
uniform argument gives `L >= 1`.  The bracket `1 <= L <= 1.336972` contains
exactly one integer.  Both facts are one-sided in the same direction: the terms
bound `L` from above and nothing from below, so no term of the sequence, at any
`h`, can decide whether `L = 1`.  What remains is a density, not a count:
deleting the last row is onto `Omega_(h-1)` with every fibre of size `2` or `4`,
and `L = 1` holds exactly when the size-`4` density tends to `0`.  The
experiment pre-registered in
[RESULTS-second-order-reversible-lift.md](RESULTS-second-order-reversible-lift.md)
section 6 cannot answer its own kill condition, and the obstruction is in the
design rather than in the reachable `h`.  Under this repository's primary
filter the accounting is blunt: the same construction on Rule 90 gives
`|Omega_h| = 4^h` and `L = 2`, so Theorems 1 and 2 prove nothing about Rule 30
and only the density statements, Theorems 3 and 4, do (section 5).**

| Finding | Level |
|---|---|
| Every `a` in `{0,1}^h` is the first column of a right-infinite height-`h` strip, so `|Omega_h| >= 2^h` and `L >= 1` | `U`, Theorem 1 |
| `|Omega_(h1+h2)| <= |Omega_h1| * |Omega_h2|`, so `L` exists and equals `inf_h (1/h) log2 |Omega_h|` | `U`, Theorem 2 |
| `L <= 1.336972`, from `h=15` through Fekete | `U/C`, exhaustive census plus Theorem 2 |
| The only integer in the bracket is `1`; integers `>= 2` were already excluded by the source doc's `|Omega_h| <= 4*3^(h-1)` | `U` |
| Fekete is one-sided, so the finite terms admit no lower bound on `L`; the pre-registered protocol cannot fire or spare its own kill condition | `K`, obstruction to the stated protocol |
| Deleting the last row is onto `Omega_(h-1)` with every fibre of size `2` or `4`, so `L = 1` exactly when the size-`4` density `p_k` tends to `0` in Cesaro mean | `U`, Theorem 3 |
| `(a,b) -> (a XOR 2^(h-2), b XOR 2^(h-1))` is an involution of `Omega_h`, so `b[h-1]` is exactly balanced and `p_k <= 1/2` | `U`, Theorem 4 |
| The `h <= 15` terms do not identify `L`: the fitted growth rate drifts monotonically across sliding windows and the best-fitting model returns an `L` that Theorem 1 forbids | `M`, five sliding 8-term windows |
| Under `PATH.md`'s Rule 90 filter only Theorems 3 and 4 are about Rule 30: the same construction on Rule 90 gives `\|Omega_h\| = 4^h`, `L = 2`, `p_k = 1` | `C`, measured h=1..8 |
| Pruning reaches its fixed point in exactly `h-2` rounds for `6 <= h <= 15` | `C`, exhaustive; two independent implementations agree over `6 <= h <= 11` |

## 1. The object, and the parameterization all four theorems run on

`Omega_h` is the fixed point of the pruning pre-registered in section 6 of the
source doc: vertices are pairs `(a,b)` of height-`h` columns, the rightward edge
`(a,b) -> (b,c)` exists when `b[t] OR c[t] = a[t] XOR b[t+1]` for all `t < h-1`,
and vertices with no outgoing edge to a survivor are deleted until nothing
changes.  The graph is finite, so the fixed point is exactly the set of vertices
admitting an infinite forward path.

Read that path as geometry.  Writing `c_x[t] = s(t,x)`, the edge relation is
Rule 30 itself,

```text
s(t+1, x+1) = s(t, x) XOR (s(t, x+1) OR s(t, x+2)),
```

so an infinite forward path from `(a,b)` is exactly a **right-infinite
height-`h` strip**: an assignment `s(t,x)` for `0 <= t < h` and `x >= 0`
satisfying Rule 30, whose first two columns are `a` and `b`.  `Omega_h` is the
set of first-two-column pairs of such strips.

**Lemma (free parameterization).**  Rule 30 at cell `(t+1, y)` reads
`s(t, y-1)`, so inside a strip it is imposed only for `y >= 1`.  Row `0` over
`x >= 0` and the left boundary `s(t,0)` for `t = 1..h-1` are therefore free
parameters, and every other cell is determined from them by induction on `t`.
Every choice yields a strip, and every strip arises from exactly one choice.

The lemma is what makes both theorems short, and it is the piece that is easy to
get wrong: the strip is *not* the set of pairs reachable from a finite seed, and
it is not constrained at `x = 0` at all.

## 2. Theorem 1: the first column is free, hence `L >= 1`

**Theorem 1.**  For every `h`, every `a` in `{0,1}^h` occurs as the first column
of a right-infinite height-`h` strip.  Hence `|Omega_h| >= 2^h`, and
`(1/h) log2 |Omega_h| >= 1` for every `h`.

*Proof.*  `col_0 = (s(0,0), s(1,0), ..., s(h-1,0))` consists of one row-`0` cell
and the `h-1` left-boundary cells, all free by the lemma.  Set `s(0,0) = a[0]`
and `s(t,0) = a[t]`, extend row `0` arbitrarily to `x >= 1`, and the lemma
completes the strip.  Its pair `(a, col_1)` lies in `Omega_h`.  `QED`

This bound does **not** come from a convenient `b`.  Taking `b = 0^h` fails:
`(a, 0^h)` forces `c[t] = a[t]` for `t < h-1`, and `(0^h, c)` survives only when
`c[t] = 1` implies `c[t+1] = 1`, so `(a, 0^h)` lies in `Omega_h` exactly when
`a[0] <= a[1] <= ... <= a[h-2]`, which is `2h` of the `2^h` columns (verified
for `2 <= h <= 9`).  The free parameter that carries the theorem is the left
boundary, not the second column.

## 3. Theorem 2: submultiplicativity, hence the limit exists

**Theorem 2.**  `|Omega_(h1+h2)| <= |Omega_h1| * |Omega_h2|` for all
`h1, h2 >= 1`.

*Proof.*  Let `(a,b)` be in `Omega_(h1+h2)` and fix a strip realizing it.
Restricting that strip to rows `[0, h1)` and to rows `[h1, h1+h2)` leaves, in
each case, an assignment satisfying a subset of the equations it already
satisfies, which is a right-infinite strip of that height.  So
`(a[0:h1], b[0:h1])` is in `Omega_h1` and `(a[h1:], b[h1:])` is in `Omega_h2`.
The pair `(a,b)` is recovered from the two restrictions by concatenation, so the
map into `Omega_h1 x Omega_h2` is injective.  `QED`

By Fekete's subadditive lemma applied to `log2 |Omega_h|`,

```text
L := lim_{h->oo} (1/h) log2 |Omega_h|   exists and equals   inf_h (1/h) log2 |Omega_h|.
```

Two consequences, and the second is the one that matters.

1. **Every computed `h` is a rigorous upper bound on `L`.**  The source doc
   ruled a negative resting on extrapolation from small `h` inadmissible; for
   upper bounds that restriction is now unnecessary, because an infimum needs no
   extrapolation.  From `h=15`, `L <= 1.336972`.
2. **No computed `h` is ever a lower bound on `L`.**  An infimum over all `h` is
   not constrained from below by any finite prefix.  Whatever the terms do, they
   cannot exclude the possibility that `(1/h) log2 |Omega_h|` continues down to
   `1`.

## 4. What this does to the kill condition

The pre-registered kill condition fires if `(1/h) log2 |Omega_h|` is not
converging to an integer.  Convergence is now settled: it converges, to `L`.
Which integers remain:

- `L >= 1` by Theorem 1, which excludes `0`.
- `L <= log2 3 = 1.58496` directly from the image count of the source document
  (its own Theorem 3): `|Omega_h| <= |S_0| = 4*3^(h-1)`.  That excludes every
  integer `>= 2`.  Theorem 2 with `h=15` sharpens it to `L <= 1.336972` but
  does not change which integers survive.

Theorem numbers from here on are this document's own, not the source
document's.

So the kill condition is exactly the question **`L = 1`, or `L > 1`?**  Each
answer is a one-sided asymptotic statement:

| To conclude | It suffices to prove | Verdict on the route |
|---|---|---|
| `L = 1` (an integer; kill does not fire) | `\|Omega_h\| <= 2^h * exp(o(h))`, for instance `2^h * poly(h)` or `2^h * exp(O(sqrt h))` | survives |
| `L > 1` (no integer in range; kill fires) | `\|Omega_h\| >= c * lambda^h` for some fixed `lambda > 2` | abandoned |

Neither follows from any finite set of terms, and Theorem 2 supplies only the
upper direction.

**Theorem 3 (fibres of the row-restriction).**  Deleting the last row is a
surjection `Omega_h -> Omega_(h-1)`, and every fibre has size `2` or `4`.

*Proof.*  Surjective because a height-`(h-1)` strip extends by one more Rule 30
step, with `s(h-1,0)` free.  Over `(a',b')`, the new `a[h-1] = s(h-1,0)` is
exactly that free cell and contributes a factor `2` independent of everything
else, while the new
`b[h-1] = s(h-1,1) = a'[h-2] XOR (b'[h-2] OR s(h-2,2))` takes one value when
`b'[h-2] = 1` and at most two when `b'[h-2] = 0`.  `QED`

Writing `p_k` for the fraction of size-`4` fibres over `Omega_k`,

```text
|Omega_h| = 2 |Omega_(h-1)| (1 + p_(h-1)),   so   L = 1 + lim_h (1/h) sum_{k<h} log2(1 + p_k).
```

Every fibre has at least two elements, which re-proves `L >= 1` without
Theorem 1, and at most four, which bounds `L <= 2` without the `4*3^(h-1)`
count.  More usefully, `p_k` is the density of height-`k` strip pairs whose next
row admits two different second-column bits, so the kill condition becomes a
statement about a density rather than about a growth rate:

```text
L = 1   exactly when   p_k -> 0 in Cesaro mean.
```

Measured, for `k = 1..14`:

```text
0.500000  0.333333  0.250000  0.250000  0.240000  0.217742  0.206954
0.194102  0.182941  0.171886  0.163300  0.155024  0.148181  0.142477
```

non-increasing throughout and strictly decreasing from `k = 4` on, and whether
the limit is `0` or positive is the entire remaining question.  `k <= 10` is a
direct fibre census; `k = 11..14` is derived from the terms through the identity
above, and the two agree wherever they overlap.  Theorem 3 itself, surjectivity
and fibre sizes both, is verified exhaustively for `2 <= h <= 11`.

**Theorem 4 (top-bit involution).**  For `h >= 2`,
`sigma(a,b) = (a XOR 2^(h-2), b XOR 2^(h-1))` is an involution of `Omega_h`.

*Proof.*  Membership in `Omega_h` depends on `b[h-1]` only through
`r_(h-2) = a[h-2] XOR b[h-1]`, because `b[h-1]` appears nowhere else: the pair
condition reads `b[t+1]` only for `t < h-1`; the successor set of `(a,b)` is
pinned by `r` on `Z(b)`, and `Z(b)` depends on `b[0..h-2]`; and the condition on
`(b,c)`, and everything beyond it, reads `b[t]` only for `t < h-1`.  Flipping
`a[h-2]` and `b[h-1]` together leaves `r_(h-2)` fixed, hence leaves the whole
forward cone fixed.  `QED`

So `b[h-1]` is exactly balanced over `Omega_h`: precisely half of it has
`b[h-1] = 0`, verified to the digit for `2 <= h <= 11`.  A size-`4` fibre
requires `b'[h-2] = 0`, so `p_k <= 1/2` for every `k`, which recovers
`L <= 1 + log2(3/2) = log2 3` by a second and independent route, and caps how
much the density can carry.  The measured `p_k` is well inside that cap and falling, and the
conditional density `2 p_k` (the chance the next column's top bit is free, given
`b`'s top bit is `0`) runs `1.000, 0.667, 0.500, 0.500, 0.480, 0.435, 0.414,
0.388, 0.366, 0.344` for `k = 1..10`.  Whether that conditional density has a
positive limit is the same open question in its sharpest form.

**The experiment as pre-registered is closed: it has reported its terms, the
limit it asks about exists and is bracketed, and it cannot reach the remaining
question.**  The route's status turns on one of the two inequalities above, or
on the density in Theorem 3, not on more compute.

## 5. The Rule 90 control: which of these theorems are about Rule 30

`PATH.md` section 0 sets this repository's primary filter: *"Does this argument
fail for Rule 90?  An argument that would also apply to Rule 90 proves nothing,
whatever else it does."*  Applied here, and measured rather than argued.

Rule 90 is `s(t+1,y) = s(t,y-1) XOR s(t,y+1)`, so the edge relation loses its OR
and becomes `c[t] = a[t] XOR b[t+1]`.  `c` is then pinned at every `t < h-1` and
a successor always exists, so nothing is ever pruned.  Running the same
construction with that relation gives `|Omega_h^90| = 4^h` exactly for
`h = 1..8`, hence `L_90 = 2`, every fibre of size `4`, and `p_k^90 = 1`.

| | Rule 30 | Rule 90 | passes the filter |
|---|---|---|---|
| Theorem 1, `L >= 1` | holds | holds | **no** |
| Theorem 2, submultiplicativity | holds | holds | **no** |
| Theorem 3, every fibre `2` or `4` | holds, `p_k < 1/2` | every fibre `4`, `p_k = 1` | yes |
| Theorem 4, `p_k <= 1/2` | holds | false | yes |

Theorems 1 and 2 use only that row `t+1` reads row `t`, and that the constraint
is row-local.  Neither proof touches the OR.  They are correct, and they are
what settles the protocol question of section 4, but they are not statements
about Rule 30, and nothing built on them alone can be.  Theorems 3 and 4 are
Rule-30-specific: the size-`2` fibre exists only because the OR saturates, and
`p_k <= 1/2` is plainly false for Rule 90.

What does pass the filter is the *combination*, and it is worth stating because
it is easy to mistake for a theorem.  Theorem 2 is rule-generic, but applied to
Rule 30's computed `h=15` term it gives `L <= 1.336972`, while the same
machinery on Rule 90 gives `L = 2`.  The bracket separates the two rules; the
theorem does not.

Consequence for the pre-registered condition, which is the reason this section
is not an aside: the kill condition would **not** fire for Rule 90, whose `L`
is the integer `2`.  So "does `(1/h) log2 |Omega_h|` converge to an integer" is
not by itself a Rule-30-specific question.  Under this repository's own filter,
the only part of this document that is about Rule 30 is the density: Theorem 3,
Theorem 4, and the open limit of `p_k`.

## 6. The terms do not identify `L`, and they look like they do

This section exists because the measured sequence is convincing in a way that
does not survive being refit.  `a_h = |Omega_h|` for `h = 1..15`:

```text
4, 12, 32, 80, 200, 496, 1208, 2916, 6964, 16476, 38616, 89844, 207544, 476596, 1089000
```

`a_h / h` has a strikingly stable successive ratio over `h = 11..15`
(`2.13070, 2.13272, 2.13235, 2.13234, 2.13262`), which reads as
`a_h ~ C * h * mu^h` with `mu = 2.1326`, hence `L = log2 mu = 1.0925` and a kill.
Refitting the same model on sliding 8-term windows shows the stability is an
artifact of the window:

| window | fitted `mu` | `L = log2 mu` | max abs log residual |
|---|---|---|---|
| `h=4..11` | 2.24026 | 1.16367 | 5.7e-03 |
| `h=5..12` | 2.20468 | 1.14057 | 3.1e-03 |
| `h=6..13` | 2.18276 | 1.12615 | 3.0e-03 |
| `h=7..14` | 2.15834 | 1.10993 | 1.4e-03 |
| `h=8..15` | 2.14509 | 1.10104 | 9.2e-04 |

`mu` falls monotonically, by about `0.009` in `L` per window, with no sign of
settling; the residuals shrink because the window is moving into the smoother
tail, not because the parameter is converging.

The three-parameter family `a_h = C * exp(c*sqrt h) * mu^h` fits strictly better
on every window, and it is the diagnostic that settles the matter:

| window | fitted `mu` | `L = log2 mu` | max abs log residual |
|---|---|---|---|
| `h=4..11` | 2.06989 | 1.04955 | 4.2e-03 |
| `h=5..12` | 2.02760 | 1.01977 | 2.1e-03 |
| `h=6..13` | 2.00784 | 1.00564 | 2.1e-03 |
| `h=7..14` | 1.98109 | 0.98629 | 6.8e-04 |
| `h=8..15` | 1.97299 | 0.98038 | 3.6e-04 |

The best-fitting member of the family, on the best-resolved window, returns
`L = 0.980`, which **Theorem 1 forbids**.  A fit that violates a proved bound by
`0.02` is not resolving the `0.10` gap between `L = 1` and `L = 1.10`; it is
absorbing the sequence's shape into whichever subexponential factor it is
offered.  Constraining `mu = 2` exactly, so that `L = 1` by construction, costs
almost nothing: `C * exp(1.02515*sqrt h) * 2^h` fits `h=8..15` with max log
residual `2.0e-03`, against `9.2e-04` for the unconstrained power-law model.
(The one model this does reject is `C * h^beta * 2^h`, at `2.3e-02`, an order of
magnitude worse; a pure polynomial correction on `2^h` is not the shape.)

Where the surviving models separate, in `(1/h) log2 a_h`:

| `h` | `C h^0.926 * 2.145^h` (`L=1.101`) | `C e^{1.025 sqrt h} 2^h` (`L=1`) | difference |
|---|---|---|---|
| 15 | 1.337025 | 1.337167 | 0.00014 |
| 30 | 1.249884 | 1.247672 | 0.0022 |
| 100 | 1.161767 | 1.141193 | 0.021 |
| 1000 | 1.110183 | 1.046099 | 0.064 |

They are indistinguishable until roughly `h = 30`, and `|Omega_h|` is computed
over `4^h` vertices.  This is a separate and weaker point than section 4's: even
if Fekete gave two-sided information, the arithmetic would not reach.  Section 4
holds regardless of any future machine.

A corollary worth recording, because it closes a loose end rather than leaving
it: if the `exp(c*sqrt h)` shape is the right one, then `a_h` satisfies no
linear recurrence of any finite order, which explains the failed search for one
of order `<= 6` rather than leaving that search inconclusive.

## 7. The fixed-point regularity, and what it is good for

Pruning reaches its fixed point in exactly `h-2` rounds for every `6 <= h <= 15`
(both implementations agree over `6 <= h <= 11`; `12 <= h <= 15` is
`omega_h_entropy.py` alone, re-run end to end for this document).  Survivors after `k` rounds are exactly the vertices
with a forward path of `k` edges, so the measurement says: at these `h`,
right-extendability is decided by a path of `h-3` edges, that is, by a window of
`h-1` consecutive columns.  It is a bounded, decidable criterion, and it is the
natural handle for either inequality in section 4.

It is a census over `6 <= h <= 15`, not a theorem.  Nothing here proves the
pattern continues, and the exact-formula route it suggests is untaken: the
inductive step from height `h` to `h+1` has not been written down.

## 8. What was checked

`experiments/rule30/column-transpose/omega_h_structure.py` recomputes `Omega_h`
by a code path that shares nothing with `omega_h_entropy.py` (closed-form `S_0`
initialisation plus projected-key pruning, against forward bitmask propagation
over the successor's free bits) and checks all three theorems exhaustively over
every pair in `Omega_h`, `h <= 11`:

- The counts agree with `omega_h_entropy.py` at every `h <= 11`, against a
  round-`0` set `|S_0| = 4*3^(h-1)` from which `197580` of `236196` vertices are
  removed at `h=11`, so the fixed point is far from trivial.
- Theorem 1, both as a projection (`{a : exists b}` is all `2^h`) and as the
  literal construction (build the strip from `a`, read `col_1`, confirm the pair
  is in `Omega_h`) for three different row-`0` extensions.
- Theorem 2, on every pair in `Omega_h` and every split `h1 + h2 = h`, checking
  that both restrictions land in `Omega_h1` and `Omega_h2` and that the combined
  map is injective.
- Theorem 3, by building the fibre of every pair in `Omega_(h-1)` and checking
  that the census is onto, that no fibre has a size other than `2` or `4`, and
  that the resulting `2 |Omega_(h-1)| (1 + p)` reproduces `|Omega_h|` exactly.
- Theorem 4, by applying `sigma` to every pair and checking the image set equals
  `Omega_h` and that `b[h-1] = 0` on exactly half of it.

Theorems 1 and 2 each carry a disconfirming control, because both are of the
shape that passes vacuously if the object is undiscriminating:

- Running Theorem 1's construction with the left boundary shifted by one row
  must leave `Omega_h`, and does for `3962` of the `4088` pairs it produces
  over `3 <= h <= 11`.  A
  construction that landed inside for any boundary assignment would prove
  nothing.
- Restricting to a non-contiguous row set must break Theorem 2, and does:
  `15024` even-row restrictions land outside `Omega_(h/2)` over
  `h = 4, 6, 8, 10`.  Theorem 2 is a
  statement about *consecutive* rows, and this is what makes that content.
- Theorem 4's involution must need both flips.  Flipping `b[h-1]` alone does not
  preserve `Omega_h` at any `2 <= h <= 11`, leaving `27288` pairs outside at
  `h=11`, so the balance is not a symmetry `Omega_h` would have anyway.

## 9. Reproduction

```bash
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python \
  experiments/rule30/column-transpose/omega_h_structure.py --max-height 11
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python \
  experiments/rule30/column-transpose/omega_h_entropy.py --max-height 15
```

The first is three seconds.  The second is about eighteen minutes and peaks
near 550 MB resident, `h=15` alone accounting for 823 s of it; `--max-height 12`
reproduces everything but the last three terms in under ten seconds.  Both were
run end to end on 2026-09-24 and every number quoted above is from those runs.

## 10. Scope

This does not decide whether the transposed Rule 30 spacetime subshift is
conjugate to the spacetime subshift of some cellular automaton, and does not
revisit the source doc's disqualification of `G'` itself.  It settles the status
of one pre-registered experiment: the limit it asks about exists, lies in
`[1, 1.336972]`, and is not reachable by the protocol that was registered.

`L` here is the limit of `(1/h) log2 |Omega_h|` over fixed-height strips.  The
source doc's own caution stands unchanged: the entropy of a fixed-width strip is
not a conjugacy invariant of a two-dimensional subshift, so even a decided `L`
settles nothing about conjugacy on its own.
