# Pre-registration: demand-orbit transient of the fibre against the RW run, `n = 10..18`

Date: 2026-09-16, written before the run. Script: `demand_transient.py`.
Origin: panel rank 3 of the 2026-09-16 RW-alpha panel (proposal "Demand-orbit
transient of the fibre bounds the RW run", refuted as written because its
period-scaled kill could not fire, repaired to absolute steps).

## Objects

`psi_kernel.Endpoint` after `e_0..e_u` holds the anti-diagonal `T[u][k] =
diagonal[k]`, `k = 0..u`, with `T[u][k+1] = CONE[T[u-1][k]][T[u][k]]`
(`Endpoint.peek`). The fibre at column `u` is `F_u = (T[u][0], ..., T[u][n-1])`,
the cells below the cut. Pinning the cut `T[u][n] = c` and inverting each
`CONE` row in its second argument gives the demand map

```text
G_c(F_{u-1}) = F_u,   T[u][k] = INVCONE[T[u-1][k]][T[u][k+1]],  k = n-1, ..., 0,
```

which reads no endpoint symbol. `tau(W,c)` and `pi(W,c)` are the pre-period
and period of the `G_c` orbit from `F_{n-1}(W)`. `rho(W,c)` is the run of
`seam_history_inheritance.run` over the wide grammar with `maxrows n+4`, the
kernel of the recorded `D_n(c)`. Since `e_u -> T[u][0]` is a bijection given
the previous column, the demand dictates one 4-state symbol `e*_u` per step,
and `rho` is the length of the longest prefix of `(e*_u)` lying in `{1,2}`
with no `11` at the junction.

## Statement under test

```text
(TAU)        tau(W,c) <= beta n + C  for some beta < 1, C, every n, c, W.
(TRACK-abs)  rho(W,c) <= tau(W,c) + K  for some K independent of n.
```

Together they give `D_n(c) <= beta n + C + K`, which is `(RW-alpha)` with
`alpha = beta`. `(TRACK-abs)` replaces the panel's `rho <= tau + K pi`, which
cannot fail on this range because `pi` is a multiple of 4 and `D_n(c) <= 12`.

## Gate, before any table

For `n = 3..8`, every `W`, both `c`: feeding the dictated symbol `e*_u` (the
unique `s in 0..3` with `peek(s)` cut cell `c`) through `Endpoint.append`
reproduces `G_c` step by step for `3n + 8` steps, and `rho` equals the number
of leading dictated symbols in `{1,2}` with no `11`. For `n = 7..18`, `max_W rho`
equals the recorded wide `D_n(c)` (`RESULTS-RW-LINEAR-SLACK.md` section 3 for
`n = 7..17`, `RESULTS-SEAM-HISTORY-GUARDS.md` section 4 for `n = 18`). At every
`n >= 4` every `pi` is a multiple of 4, as the `INVCONE` rows force. Any failure
is exit 2 and no table is reported.

## Kill

- `(K1)` `max_W (rho - tau)` exceeds 6 at `n = 18` for either `c`, or its
  least-squares slope over `n = 10..18` is at least 0.3 per unit `n`. Either
  says the run outlives the transient by a growing margin: the run is a
  tracking phenomenon and `(TRACK-abs)` has no uniform constant.
- `(K2)` the least-squares slope of `max_W tau(W,c)` over `n = 10..18` is at
  least 0.9 for either `c`. The transient then keeps pace with the scale on the
  reachable set and `(TAU)` fails at every `beta < 1` on this range. A ratio
  `tau/n` at a fixed `n` is not a kill, since a large `C` inflates it.

A plausible negative: the one-seed transient of `RESULTS-PT2-PANEL-2026-09-15.md`
section 5 runs 17..26 at depths 9..39, and the maximum over the `2^n` reachable
fibres is unmeasured; per-row synchronisation down the diagonal can add a
constant per row.

Vacuity, reported and not killed: `rho <= tau` for every `W` at every `(n, c)`
makes `(TRACK-abs)` empty, and the content is `(TAU)` alone.

## Expected outputs

True: `max_W tau/n` plateaus below about 0.7 across `n = 12..18`, `max pi <= 8`,
`max_W (rho - tau)` bounded by a small constant with no trend, and every
deepest word reported with its `(rho, tau, pi)`.

False: `(K1)` or `(K2)` as above, with the words attaining the maxima. Then the
lens reading that the extremal continuations sit in a periodic orbit until a
phase slip is dead in this form.

Either way, a positive relocates the obligation onto the `O(d)` transient that
`RESULTS-PT2-PANEL-2026-09-15.md` section 5 already names as the real
obstruction; the result is a measurement the archive lacks, not a route.

## Cost

`2^n` sources at `n = 10..18` (524 k words in total), one `run` per source and
one orbit per distinct fibre, single core, about 3 min. `n = 19, 20` are run
beside it as supplementary data and are not part of the kill.
