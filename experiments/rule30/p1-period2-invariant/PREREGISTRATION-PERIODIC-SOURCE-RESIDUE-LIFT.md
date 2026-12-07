# Lift the sole surviving depth-sixteen length class

Date: 2026-09-24. Written after the completed depth-sixteen experiment and
before any higher-depth evaluation.

`periodic_source_inverse_orbit.json` leaves exactly one source-length
progression with a legal sixteen-cell continuation among the registered
period-one-through-four templates:

    word 221, tail 3, n = 53221 + 2752512 j, j >= 0,
    continuation prefix 1212222212222212.

In task 147 coordinates, n=7+42k, this is k=1267 mod 65536. The other 19
template/tail pairs have uniform bounds below sixteen. This does not close
RW on this progression.

## Target and stopping rule

Resolve the progression by an exact one-coordinate lift of the return
permutation. Stop on extinction, at depth 24, or if the lower-coordinate
orbit to be replayed exceeds 2^20 block iterations. A surviving branch at
the limit is unresolved, not an RW counterexample. Do not substitute a
finite source-length scan for a returning orbit.

## Proposed section law

Let M=J_B^(-1), with B from task 147, and let P_m be the exact return period
of 3^m under M. Over a full lower m-coordinate cycle, coordinate m+1 is
acted on by a four-point permutation F_m. Thus

    P_(m+1) = P_m * |orbit_(F_m)(3)|.

For a surviving k modulo P_m, record the four-point map G_k from an extra
initial coordinate to the next decoded endpoint symbol after M^k,
J_A^(-1), and I^(-1). Its children are exactly

    k + j P_m,
    0 <= j < |orbit_(F_m)(3)|,

for which G_k(F_m^j(3)) is binary and does not make 11 with the preceding
endpoint symbol. This retains every length class; no child can be omitted.

Prove the law from triangularity and validate each section against literal
inverse decoding at small widths. Derive the fiber action in both packed
and scalar implementations, replay the full lower-coordinate orbit, and
reject corrupted fiber maps or omitted children. If the tree dies, combine
the bound with the previous finite RW remainder. If it survives, record the
exact nested residue classes for a scale-dependent proof attempt.
