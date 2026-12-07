# Pre-registration: transient law of the left-moving edge diagonals, with and without the pin

Date: 2026-09-16, written before the run. Script `forward-boundary/diagonal_transients.py`,
log `forward-boundary/diagonal_transients.log`. Report `RESULTS-DIAGONAL-TRANSIENTS.md`.

## Objects

For a configuration with leftmost 1 at `-w_L` at time 0, the left edge is at `-w_L - t` and
the left-moving diagonal at distance `d` from it is `D_d(t) = s(t, -w_L - t + d)`. From the
rule, `D_d(t+1) = D_{d-2}(t) XOR (D_{d-1}(t) OR D_d(t))` with `D_{-1} = D_{-2} = 0`, so
`D_0 = 1` and each `D_d` is a one-bit automaton driven by `D_{d-1}, D_{d-2}`: reset when
`D_{d-1} = 1`, toggle by `D_{d-2}` otherwise. By induction every `D_d` is eventually periodic;
`P_d` is its minimal eventual period and `tau_d` the least `T` with `D_d(t) = D_d(t + P_d)`
for all `t >= T`. The centre column samples `D_d` at its crossing time `t_d = d - w_L`. The
pin `c_t = t mod 2` says `D_d(t_d) = t_d mod 2` for every `d >= w_L`, and `l_t = 1` at odd `t`
says `D_d(t_d + 1) = 1` for `t_d` even.

Two systems: (A) the single-cell seed, two-sided, `w_L = 0`, simulated to `T = 8192`, diagonals
`d <= 2000`; (B) the pinned left half-line (boundary `s(t,0) = t mod 2`) from width-40 seeds,
`T = 4096`, diagonals `d <= 1500`: the eleven hard-core argmax seeds of
`forward-boundary/forward_survivor_plateau_w2-40.log` Table 2 (`w = 30..40`, pin kept for
`M_hc = 19..26` even steps), the (L1)-only argmax seeds of the same widths, and 20 random
seeds of width 40 (fail within a few even steps).

## Gate

In (A) the first depths with `P_d = 2, 4, 8, 16` are `3, 8, 29, 400` (NKS p. 871 as cited in
`docs/rule30/RESULTS-other/RESULTS-ordered-wedge-glide.md` section 3). A different first depth means the
diagonal extraction is wrong; stop.

## Hypotheses and kills

(H1) In (A), `tau_d > t_d = d` for all but finitely many `d <= 2000`: the centre samples every
diagonal inside its transient. Expected: `tau_d ~ c d` with `c > 1`. Kill of the ROUTE: if
instead `tau_d <= d` for all large `d`, the centre column of the single seed is a read-out of
the periodic blocks and the doubling law becomes a proof tool; report the slope either way.

(H2) In (B), the pin does not shorten transients: over the pinned range `w_L <= d <= w_L + 2M`
the excess `tau_d - t_d` for the survivor seeds is not systematically below that of the
random seeds (compare medians and the fraction of `d` with `tau_d <= t_d`). Kill of H2 (which
would keep the route alive): survivors have `tau_d <= t_d` on a majority of their pinned range
while random seeds do not.

Verdict rule: H1 holds and H2 holds means generator 1
is dead as stated (the pin acts on diagonals in their chaotic transient) and the report says
so. Only `tau_d <= t_d` on the pinned range keeps it alive.

## Cost

(A) `8192 x 16400` cells, seconds; (B) 40-odd seeds of `4096 x 2100`, seconds each.
