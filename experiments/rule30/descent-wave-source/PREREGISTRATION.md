# Run-boundary sources in the Rule 90 wave decomposition

Date: 2026-09-24.

The proof atlas and live catalog were searched across all problems for
Rule 90 sources, Duhamel formulas, run boundaries, oriented sources,
hard-core sources, wave currents, and manifold reductions. The existing
Rule 150 decomposition, its Thue-Morse edge response, the corrected-kernel
audit, and the geometric column-overwrite scope correction were read.
No catalog entry identifying the Rule 90 run-boundary source or its exact
right-edge response was found by those searches. This is not a claim of
literature priority or an exhaustive audit of every archived file.

The question is whether the extra source constraint in

    F30(x)_i = x_(i-1) XOR x_(i+1) XOR a_i(x),
    a_i(x) = x_i(1 XOR x_(i+1)),

can support an estimate on the singleton center. Unlike the Rule 150
source, these sources cannot occupy adjacent sites.

The proposed steps are analytical:

1. Derive the exact propagator and mandatory right-edge response, retaining
   the injection-time shift and arithmetic over F_2.
2. Determine the effect of removing that response on the center density.
3. Test the sufficiency of nonadjacent sources, the singleton initial row,
   and fixed outer boundary strips by an all-length construction, before
   attempting an asymptotic estimate using only those properties.

If those constraints admit arbitrary eventual center traces after the
source closure is relaxed, stop that proposed sufficiency argument and
state precisely which closure condition is missing. Such a construction
is not a Rule 30 counterexample and does not forbid an argument using the
full closure.

Verification is limited to the new local algebra, finite controls for the
closed-form wave identity, and finite controls for an all-length source
construction. Do not extend or repeat center-column scans, spectral scans,
diagonal-period scans, or previous quarter-wave experiments. Exact finite
checks supplement the written proofs; they do not establish asymptotics.
