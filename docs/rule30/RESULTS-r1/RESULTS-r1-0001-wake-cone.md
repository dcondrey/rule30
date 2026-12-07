# Driven 0001: finite prefix-closure and masked-cone measurements

Date: 2026-09-15; scope corrected 2026-09-28. **Status: finite measurements
and exact failures of specified candidate prefix sets. `e_k = 0`
(equivalently the period-four lock of the right neighbour) remains observed,
not proved. Existence of a bounded-width prefix certificate is open.
No prize result.**

Setting as in [the boundary certificate](RESULTS-r1-0001-boundary-certificate.md):
Rule 30 on sites `i >= 1`, zero initial row, boundary `c_t = s(t,0)`,
`c = (0001)^infinity`. The certificate proves
`(r_(4k), r_(4k+1), r_(4k+2), r_(4k+3)) = (0, e_k, 1, 1)` with `e_k = 1`
exactly when the four-cell prefix at time `4k` is `C = 0111`, i.e.

    e_k = s(4k, 2).

The observed lock is `e_k = 0` for all `k >= 2` (to `t = 60,000` in the
certificate's own check; to `t = 4096` in every run here). This note asks
what kind of proof that statement can have.

## 1. Finite column-period measurements and the characteristic front

`r1_0001_wake_probe.py` (numpy, `T = 2048`) detects period 4 for
`x = 1, 2, 3`, period 8 for `x = 4, ..., 11`, and no period
`<= 1024` for the tested `x >= 12` on `[x+64, T-x]` (re-checked at
`T = 4096`). These finite-window tests do not prove eventual periods. The
density of ones on `[1, t]` is `0.488, 0.477, 0.488, 0.503` at
`t = 256, 512, 1024, 2047`. The rightmost one sits at `t - 3`. In the
comoving frame `s(t, t-d)` the front is nested rather than periodic: periods
`1, 1, 1, 1, 2, 2, 2, 2, 4, 8, 8, 16, 32, 32, 64, 64, 64` for `d = 0..16`
and none `<= 64` beyond. The nested front is not new: in the comoving frame
`f(t,d) = s(t, t-d)` Rule 30 is the triangular system
`f(t+1,d) = f(t,d) XOR (f(t,d-1) OR f(t,d-2))`, so every right diagonal is
purely periodic with a power-of-two period, the known right-cone
periodicity of `PATH.md` row 34 (Rowland 2006 Lemma 2). The characteristic
recurrence applies while the observed sites lie in the driven half-plane.
Fixed-depth characteristic periodicity does not establish periodicity of
a fixed physical column, whose characteristic depth grows with time.
The finite column measurements do not prove a permanent layer of width
eleven or exclude a space-time periodic continuation.

## 2. Observed four-step prefix sets at widths 4 to 22 do not close

`r1_0001_closure_probe.py` (`T = 4096`). Let `R_L` be the set of width-`L`
prefixes `s(4k, 1..L)` seen at block times `8 <= 4k < T - 8`. The
certificate's construction generalises to: `R_L` is an invariant if the
four-step driven map returns every `p in R_L` into `R_L` for every one of
the 16 exterior words on cells `L+1..L+4`. That fails at every tested width:

| `L` | `|R_L|` | escaping (prefix, exterior) pairs / total | distinct escapes |
|---|---|---|---|
| 4 | 1 | 4 / 16 | 1 |
| 8 | 2 | 16 / 32 | 3 |
| 11 | 4 | 20 / 64 | 4 |
| 12 | 6 | 25 / 96 | 5 |
| 16 | 27 | 15 / 432 | 5 |
| 19 | 104 | 139 / 1664 | 25 |
| 22 | 275 | 930 / 4400 | 155 |

Each displayed failure is exact for the finite set `R_L` constructed from
the stated time window: a listed prefix and an exterior word leave that
set after four steps. No completeness assertion about the infinite orbit
is needed for this finite conclusion. In particular, the period-eight
measurements in section 1 do not establish that the observed sets at
`L <= 10` are complete; the table also has `|R_4| = 1`.
Every prefix in every observed `R_L` has `s(4k, 2) = 0`.
Failure of these candidate sets does not exclude a larger safe prefix
set at the same width, a phase-dependent family, a longer return time,
or a certificate at an untested width.

### An eight-step cylinder control

The zero-initial orbit has width-eleven prefix `u = 00101000001` at
time 64, hence at drive phase zero. Prescribing the next eight cells
as `11101000` gives width-eleven prefix `v = 00101000011` after eight
updates. Thus the cylinder `[u]` is not invariant under this eight-step
return. Enlarging it to `[u] union [v]` also fails: initial prefix
`v 00000000` returns to `00101001011`, outside both cylinders.
Here words list sites from left to right, and the update uses successive
boundary values `00010001`. All cells beyond the nineteen prescribed
ones are irrelevant by the eight-step light cone.

These are two exact finite-cone counterexamples, not an exclusion of
every eight-step prefix family. The following numbered-rule replay also
checks the actual time-64 prefix; discarding the last cell each step
retains precisely the part determined by the supplied cone.

```python
def cone(word, steps):
    row = list(map(int, word))
    for t in range(steps):
        wall = int(t % 4 == 3)
        row = [
            (30 >> (4 * (wall if i == 0 else row[i - 1])
                    + 2 * row[i] + row[i + 1])) & 1
            for i in range(len(row) - 1)
        ]
    return ''.join(map(str, row))

u, v = '00101000001', '00101000011'
assert cone('0' * 75, 64) == u
assert cone(u + '11101000', 8) == v
assert cone(v + '00000000', 8) == '00101001011'
```

## 3. Finite masked dependency-cone measurements

`r1_0001_cone_probe.py` traces the backward dependency of `s(4k, 2)`
through the actual orbit with the OR mask applied exactly: `s(t+1, x)` reads
`(t, x-1)` and `(t, x)` always and `(t, x+1)` only when `s(t, x) = 0`.

| `k` | `t = 4k` | max width of masked cone | cells in cone |
|---|---|---|---|
| 16 | 64 | 41 | 1,093 |
| 64 | 256 | 173 | 18,723 |
| 256 | 1024 | 693 | 296,072 |
| 512 | 2048 | 1369 | 1,168,818 |
| 1000 | 4000 | 2657 | 4,443,945 |

At these five times the measured widths and sizes are approximately
`0.66 t` and `0.28 t^2`. These values do not establish an asymptotic
`Theta(t^2)` law. The traced graph records reads retained by this masking
procedure, rather than essential Boolean dependence after all
cancellations. Its size therefore does not give a lower bound on every
exact computation or exclude an invariant prefix certificate.

## 4. Consequence

The reduction `M_(4q)(N) = sum 1{e_(k+q) != e_k}` of the boundary
certificate stands. Neither the observed lock `e_k = 0` for all `k >= 2`
nor its impossibility of proof by a bounded-width invariant is established.
The computations reject the specified four-step prefix sets at widths
4 through 22, the two eight-step cylinder candidates above, and measure
the specified masked cones at five times.
They do not compare the difficulty of the residual-bit target with P1.

**Scope amendment.** Earlier wording asserted an all-width impossibility,
infinite-orbit completeness of the small observed prefix sets, and a
quadratic asymptotic dependency lower bound. None follows from the finite
tests above. A finite-seed-specific prefix family returning after a
multiple of the drive period remains a possible proof mechanism; its
existence or eventual capture by the zero-initial orbit is not asserted.

Reproduction (numpy required, `T` as the single argument):

```sh
uv run --no-project --with numpy python experiments/rule30/r1_0001_wake_probe.py 2048
uv run --no-project --with numpy python experiments/rule30/r1_0001_closure_probe.py 4096
uv run --no-project --with numpy python experiments/rule30/r1_0001_cone_probe.py 4096
```
