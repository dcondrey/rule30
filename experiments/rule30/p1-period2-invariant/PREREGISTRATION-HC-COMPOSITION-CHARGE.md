# Pre-registration: composition charge (12) on hard-core sources, lengths 23 to 30

Date: 2026-09-16, written before the run. Script: `seam_history_hc_charge.py`.

## Statement under test

`RESULTS-EVENTUAL-CONSTANT-TAIL.md` (12), exact through `|W| = 22`, random
controls only beyond:

```text
s_2(W) <= #2(W) + [22 occurs in W],
s_3(W) <= #2(W) + 3,        W hard-core (no factor 11), |W| = n.
```

`s_c(W)` is the initial hard-core length of the forced block. The driver
takes it as `rho_c(W)` from `seam_history_inheritance.run` over the wide
grammar (maxrows `2n+2`), enumerating hard-core sources through the same
trie with the no-`11` clause only. That identification is not proved here.

## Gate, before any new length is trusted

At every `n = 1..22` and both `c`: `max_W rho_c(W)` equals the recorded row
(`RESULTS-EVENTUAL-CONSTANT-TAIL.md` 271-275), `rho` equals the recorded
sharp values on `121` (`c=3`, 4), `12212121212121212` (`c=2`, 10) and
`122212222222221212122` (`c=2`, 12), and the minimum slack is `>= 0`. A gate
failure means the driver measures a different object than (12); the run then
stops with exit 2 and no extension is reported.

## Kill

Any hard-core `W` with `n` in `23..30` and `slack_c(W) < 0`, where
`slack_2 = #2(W) + [22 in W] - rho_2(W)` and `slack_3 = #2(W) + 3 - rho_3(W)`.
A negative is plausible: the first inequality was violated in its original
form at `n = 17` and is tight at `n = 17` and `n = 21`.

## Expected outputs

True: minimum slack `>= 0` at every `n = 23..30`, both `c`; `D_n^HC(c)` and
the minimum-slack words with their forced continuation, cut, seam status of
both prepends, and slack histogram are reported as data. This does not prove
(12); it extends the falsifier range from 22 to 30.

False: one word and its slack, which kills (12) as stated and with it the
`alpha < 1` bound it would have implied.

## Cost

Hard-core words of length `n` number `F(n+2)`; `n = 23..30` is 5.6 M words,
at the narrow driver's measured 65 k words/s per `c` about 3 min for both `c`,
single core, no SAT.
