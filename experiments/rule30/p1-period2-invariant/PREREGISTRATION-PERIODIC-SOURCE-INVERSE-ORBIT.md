# Inverse-orbit certificates beyond the eight-cell failures

Date: 2026-09-24.

Continuation of `RESULTS-PERIODIC-SOURCE-CERTIFICATE.md`. Its eight-cell
failures remain failures; this is a separately registered stronger-depth
test and a different exact representation.

## Target

For each cyclically hard-core primitive source necklace of period at most
four (`2`, `12`, `122`, `1222`), every rotation, and every source-length
phase, determine whether every hard-core constant-cut run has length less
than sixteen, for each tail c=2,3. Source length remains unbounded.

Depth sixteen is fixed before the run. A surviving sixteen-cell endpoint
refutes this proposed cap, not RW. Do not increase the cap within this
experiment. A missing return within 200,000 period-block iterations is an
unresolved case. A successful exclusion also requires the finite RW
remainder n=1..13, r=0,1,2 to be checked literally.

## Exact representation to justify

The previous report shows that the cut of WQ is J_path I(Q), with path
the complete 2n-letter source read path. Since every J_z is a triangular
bijection, the sole four-state continuation yielding c^m is

    Q = I^(-1) J_path^(-1)(c^m).

Thus all binary candidates can be tested by decoding one word, rather than
enumerating them. A nonbinary symbol or `11` kills its prefix permanently.

At a fixed phase of an eventually periodic driver, path=A B^k for source
lengths n=n0+k|B|/2. Then

    Q(k) = I^(-1) J_A^(-1) (J_B^(-1))^k(c^m).

The middle iterate is the orbit of one state under a finite permutation.
Returning to c^m proves a complete cycle, with no source-horizon inference.
Decompose the driver with source-length phase included so all n are covered;
retain the finite transient separately. Depth-eight cycles may discard
classes with no surviving eight-symbol word. Only surviving classes need
the depth-sixteen orbit.

## Controls

Prove the factorization before interpreting a return. Check direct inverse
decoding against the original inverse-cone/Peel evaluator on small words,
and recover all previous depth-eight bounds and failure witnesses. Verify
the inverse map by both a packed lookup implementation and scalar forward
search on the four possible input states. A certificate must replay a
complete orbit and reject altered periods or bounds.

The result concerns periodic templates for the free source W; continuations
Q need not repeat that template. Even a complete success on these families
leaves arbitrary-source RW, PT2, and P1 open. If sixteen cells survive,
record the exact length residue and endpoint prefix for a subsequent
scale-dependent argument.
