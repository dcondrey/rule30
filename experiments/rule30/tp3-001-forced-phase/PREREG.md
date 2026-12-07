# Pre-registration: the forced phase-zero pin and the 001 period-three exclusion

Date: 2026-10-07. Written before any computation in this directory.

Inputs: the 001 phase-zero forcing theorem of `../walls-period-3-4/RESULTS.md` section 2.2; the
four-branch dual of `../tp3-001-dual/`; the wall map `H_c` and census of `../tp3-termination-signature/`.

## H1 (identification)
Bit 0 of the wall-map integer is cell -1, and the dual's phase-0 branch bit `d0` is the low bit of the
phase-0 signature, hence `d0 = x_(-1)` at the time with `c(t)=c(t+1)=0`. There the pin reads
`x_(-1)(t) = x_1(t)`, forced to 0 from block 8 after the onset. Strengthened schedule from phase 0:
`(0, *, 1)`, branches `00` and `01` only.
Kill: any mismatch on genuine finite Rule 30 diagrams built by back-solving the left half (wall-map
identity, pin identity, forced values), or `x_(-1)(T0+3k) = 1` for some `k >= 8`.

## H2 (local forcing)
Question: does the left pin cascade under `(0,*,1)` close (a forced one in a periodic set of columns at
bounded time), which would give `L'(n) <= n + O(1)` and prove mortality? No outcome is expected in
advance. The cascade is computed with GF(2)-affine tracking of the free phase-1 values, not 3-valued logic.
Kill for "closes": some column has no forced one within the computed triangle.

## H3 (census)
The strengthened census `L'(n)` over `x < 2^n`, phase 0, is computed for `n <= 24`.
Outcomes: (a) `L'(n) = n + O(1)` exactly with an extremal family (corroborates H2 closing);
(b) linear with slope above one (a shrink, not a close); (c) an immortal candidate at the cap.
The comparison baseline is the unstrengthened 001 value 86 and the 011 value 37 at `n = 24`.

## H4 (dual)
The restricted dual's lifetime equals the strengthened integer macro count on `I(u)=S(J(u))` for every
`u` through length 12. Kill: one disagreement (invalidates the dual rebuild).

## H5 (cones)
011 and its rotations: no single-cell right forcing at the zero phase, checked by SAT for each depth
through a stated bound. Rule 210 under 001 and 011: the same test with the Rule 210 update. Reported as
"checked through depth D", never as absence.

## Admissibility
Rule 210 period-three exclusion is believed true (census below 2^24, proof for 011), so an argument that
ports to Rule 210 is consistent and is reported as such; any Rule 30 proof is support for P1, not a closing step.
