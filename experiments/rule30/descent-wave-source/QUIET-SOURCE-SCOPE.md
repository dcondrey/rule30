# Scope: a silent run-end source at a fixed column

Date: 2026-09-24.

The catalog and source reports were searched for run-end/descent density,
absence of the spatial pattern `10`, quiet sources, and one-third bounds.
The related existing results are the exact Rule 90 split and source
decoder, the two-adjacent-column periodicity obstruction for finite-left
rows, and spatially invariant frequency bounds. The proposed statements
here concern a fixed column and its temporal run-end-source frequency.

Write `c=x_i`, `r=x_(i+1)`, `s=x_(i+2)`. The source is
`a=c(1-r)`. Retain the exact updates of `r,s` while treating the next
center bit and the farther-right input as free. This is a sound
eight-state relaxation of every actual Rule 30 trajectory.

Two algebraic targets are checked:

1. A displayed bounded potential proving
   `3 sum c <= T + 5 sum a + 3` on every temporal interval.
2. When `a=0` and the center avoids `000`, the recurrent components
   of the exact small graph force the first two columns to period three.

The second conclusion would imply that for a nonzero finite-left row,
eventual source silence requires `000` to occur infinitely often. It
would not exclude source silence without the restriction on zero runs,
nor prove P1 or P2. No old seed trajectory, rank synthesis, source
decoder test, or period-three core census is to be repeated.
