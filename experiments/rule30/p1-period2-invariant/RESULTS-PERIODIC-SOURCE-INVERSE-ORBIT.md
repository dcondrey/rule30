# Inverse-orbit certificates, one surviving length class, and the right-trace filter

Date: 2026-09-24.

Status: **uniform restricted-family results. P1, PT2, and unrestricted RW
remain open.** The unfiltered sixteen-cell conjecture is false. The
additional proved right-trace constraint closes all the registered periodic
source templates, without increasing the sixteen-cell cutoff.

For each cyclically hard-core periodic source template of period at most
four, every nonempty prefix W, and either constant target c=2,3, a binary
continuation Q avoiding both `11` and `22222` has fewer than sixteen constant
cut cells in `P^|W|(I(WQ))`. The finite remainder excludes RW under these
conditions for every source length. Q is not required to repeat W's template.

The unfiltered conclusion is weaker: nine of the ten rotations have a
uniform constant-cut bound below sixteen. For the tenth, `(221)^infinity`
with tail 3, the only sixteen-cell survivors have

    n = 53221 mod 2752512,
    Q[:16] = 1212222212222212.                          (1)

The suffix in (1) contains `22222` at offsets 3 and 9. State 2 encodes rho=0,
so the existing five-zero theorem excludes this suffix from any actual
alternating-center right trace. The corollary is post hoc to the registered
unfiltered experiment; it does not change that experiment's failed verdict.

## 1. Invert the cut instead of enumerating continuations

The full-path identity of `RESULTS-PERIODIC-SOURCE-CERTIFICATE.md` gives

    P^n(I(WQ)) = J_path I(Q),                          (2)

where path has length 2n and

    J_z(x)_0 = phi(z,x_0),
    J_z(x)_i = phi(x_(i-1),x_i), i>0.

All right-hand-side x coordinates are old coordinates. Since each row of
phi is a permutation, J_z is a triangular bijection: reconstruct x_0 from
the first output and z, then x_1 from the next output and x_0, and so on.
I is triangular and bijective as well. Thus the **sole four-state suffix**
that makes m cut cells equal c is

    Q_m(n,c) = I^(-1) J_path^(-1)(c^m).               (3)

Every binary candidate is already included in (3). The first nonbinary
symbol, or first `11` across the source seam, ends the maximal admissible
constant prefix. The construction is prefix-compatible, so a failure cannot
be repaired by extending Q.

I^(-1) is the original `terminal_cone`: feed terminal 3 at starts
0,1,...,m-1. Inverting a path letter uses the already reconstructed left
symbol, unlike the forward simultaneous update. The generator derives the
inverse table from the Boolean carry formula; the replay finds each inverse
symbol by testing all four candidates against the independently stated
phi table.

## 2. An orbit certificate covers an arithmetic progression of lengths

For a fixed source phase, the finite driver state is

    (Z_(ell-1), Z_ell, ell mod 2p).

Its exact first return gives an eventual period L divisible by 2p. For each
compatible read position beyond the driver transient, choose the least
representative n0. The whole path then has the form

    path(n0 + k L/2) = A B^k,  |A|=2n0, |B|=L.

Let M=J_B^(-1). Equation (3) becomes

    Q_m(n0+k L/2,c) = I^(-1) J_A^(-1) M^k(c^m).     (4)

M is a permutation on the finite set of m-symbol words, so the orbit from
c^m is purely periodic. Returning to that exact state supplies a complete
certificate. No sampled source horizon is involved. Finite read positions
before the driver transient are checked separately.

The generated decomposition has 558 `(progression,tail)` tasks, including
the finite transient tasks. All depth-eight orbits close. Only 26 tasks
admit eight legal symbols, so only those need depth sixteen. All of their
depth-sixteen orbits close too; the longest return period is 65,536 block
iterations. The bounds below are maxima over complete returning orbits.

## 3. Uniform unfiltered bounds

Each row covers every positive prefix length of the displayed infinite
periodic source, including partial final periods and all source phases.
The hard-core condition applies across the junction with Q.

| Source template | c=2 bound | c=3 bound |
|---|---:|---:|
| `2` | 4 | 1 |
| `12` | 3 | 11 |
| `21` | 4 | 12 |
| `122` | 9 | 11 |
| `221` | 7 | **at least 16; no bound established here** |
| `212` | 7 | 10 |
| `1222` | 3 | 6 |
| `2221` | 10 | 10 |
| `2212` | 3 | 11 |
| `2122` | 10 | 11 |

For entries below sixteen these are exact maximal admissible prefix lengths,
not merely observations below a cap: if an arbitrarily long continuation
existed, its unique sixteen-symbol prefix would occur in the complete orbit.
The entire orbit excludes it. An attained prefix shorter than sixteen can
be extended as an unconstrained word, so recording only complete sixteen-cell
preimages does not lose a shorter admissible run.

For these nineteen template/tail pairs, all n>=14 are excluded from RW
because RW needs n+r+2>=16 constant cells. For n=1..13, the original
inverse-cone/Peel evaluator checks the complete predicate, including the
terminal `12a`: 780 `(template,n,r,c)` checks, zero witnesses. Therefore
unfiltered RW is excluded on nine entire source templates and on tail 2
of the remaining template. It is not excluded here on tail 3 of `221`.

## 4. The exceptional progression is exact

The one remaining task has

    template=221, c=3, n0=7, L/2=42,
    A=21200303212031,
    B=230032112303031203120312123030303030321123212123211203112121112030300321200303212031.

At depth sixteen, M's orbit of 3^16 has exact period 65,536. Exactly one
orbit index has a legal decoded suffix: k=1267. Hence (1), since

    7 + 42*1267 = 53221,
    42*65536 = 2752512.

This is an if-and-only-if description of sixteen-cell survival across
**all ten templates and both tails**: every other class has been excluded.
The endpoint prefix at that residue is exactly the one in (1).

The registered statement that sixteen cells always fail is therefore false.
The witness has far fewer than n+2 constant cells and says nothing against
RW. It is also not an actual-right witness, as section 6 establishes.

## 5. Coordinate lifts preserve the growing-length information

A separately registered follow-up, `PREREGISTRATION-PERIODIC-SOURCE-RESIDUE-LIFT.md`,
examines only the exceptional progression. It does not overwrite the failed
sixteen-cell target.

Let P_m be M's exact return period on 3^m. During one lower-coordinate
cycle, the extra coordinate is acted on by a four-point permutation F_m.
This is an exact consequence of triangularity: the lower orbit determines
every left input to the extra coordinate. Composition gives F_m. If d is
the cycle length of 3 under F_m, then

    P_(m+1) = d P_m.                                  (5)

Minimality follows because any return must first return the lower m
coordinates, hence occur at a multiple of P_m.

For each surviving k mod P_m, compute G_k, the four-point map from the
extra initial coordinate to the next endpoint symbol after M^k, J_A^(-1),
and I^(-1). The children are exactly k+j P_m, 0<=j<d, whose extra symbol
G_k(F_m^j(3)) is binary and does not create `11`. This lists every child;
it is not a search over selected larger source lengths.

The replayed levels are:

| Surviving suffix length | Exact k period | Sole surviving k residue |
|---:|---:|---:|
| 16 | 65,536 | 1,267 |
| 17 | 131,072 | 66,803 |
| 18 | 262,144 | 66,803 |
| 19 | 524,288 | 328,947 |
| 20 | 1,048,576 | 853,235 |
| 21 | 2,097,152 | 1,901,811 |

Thus at depth 21 the surviving source lengths are exactly

    n = 79876069 mod 88080384.                         (6)

The lower-coordinate orbit limit of 2^20 block steps was reached, so the
registered run stops there. No claim is made that the branch survives at
every depth, that it eventually dies, or that a natural-number n lies in
all future residue classes. Consecutive period doublings at these five
levels are exact finite facts, not an all-level doubling theorem. The
whole hard-core-only `221`, tail-3 family remains unresolved by this method.

## 6. The actual-right five-zero theorem removes the branch

`RESULTS-RIGHT-FILTERED-MORTALITY.md` proves that an actual right trace under
center drive `0101...` has no `00000`. Endpoint symbol 2 encodes rho=0.
The sole sixteen-cell survivor in (1) contains `22222` at zero-based offsets
3 and 9, so it is forbidden by that uniform theorem. Every deeper survivor
has the same sixteen-symbol prefix and is forbidden as well.

Consequently, under `11` and `22222` avoidance in Q, **all ten templates
have constant-cut run length at most fifteen for every n**. The 780 finite
RW checks in section 3 close the small cases. This is the claimed
restricted-family RW exclusion with a genuine right-boundary constraint.

The consequence was derived after the unfiltered run. It is verified in
`right_filter_consequence`: every complete depth-sixteen survivor must
contain the forbidden factor. The existing ANF five-zero identity and all
512 right light cones are replayed; the Rule 90 control has a five-zero
witness at initial mask 0x114. The OR-dependent right-trace condition is
therefore load-bearing for this corollary.

**Application scope.** Rank descent may prepend a finite artificial endpoint
prefix. The filter applies to the scale blocks chosen beyond that prefix,
as proved in `RESULTS-EVENTUAL-CONSTANT-TAIL.md`, section 11. It must not be
imposed on every coordinate of an arbitrary reduced endpoint. This result
handles such a late block only when its source W has one of the listed
periodic-template forms. No theorem reduces an arbitrary actual-right source
to these ten templates, so PT2 and P1 remain open.

## 7. Verification and artifacts

`periodic_source_inverse_orbit.py`, its C++ engine, and the matching JSON
contain the progressions, inverse orbits, bounds, and all complete survivors.
Controls include 640 original inverse-cone/Peel comparisons, sixty direct
native-versus-Python cases at the actual depth sixteen, every one of the
previous sixty phase/tail bounds, and all sixteen earlier eight-cell
witnesses. The scalar replay checks complete orbits with four-candidate
inverse lookup, the finite RW remainder, and the right-filter corollary.
An altered return length or recorded bound is rejected.

`periodic_source_residue_lift.py` and its JSON contain all five fiber maps,
decoded endpoint sections, periods, and child residues. Six small widths
and 68 section-input cases are checked against independent full extended
state evolution in Python. Packed and scalar implementations replay every
lower-coordinate orbit. Altered fiber maps and child lists are rejected.
Neither computation depends on a statistical fit or an unverified orbit
period.

```sh
uv run --no-project python -B experiments/rule30/p1-period2-invariant/periodic_source_inverse_orbit.py --output experiments/rule30/p1-period2-invariant/periodic_source_inverse_orbit.json
uv run --no-project python -B experiments/rule30/p1-period2-invariant/periodic_source_inverse_orbit.py --verify experiments/rule30/p1-period2-invariant/periodic_source_inverse_orbit.json
uv run --no-project python -B experiments/rule30/p1-period2-invariant/periodic_source_residue_lift.py --output experiments/rule30/p1-period2-invariant/periodic_source_residue_lift.json
uv run --no-project python -B experiments/rule30/p1-period2-invariant/periodic_source_residue_lift.py --verify experiments/rule30/p1-period2-invariant/periodic_source_residue_lift.json
```

The scripts compile the local C++ engine in a temporary directory using
`clang++`; no external Python packages or solver are required.

## 8. Remaining proof task

The inverse formula (3) holds for an arbitrary source word. What the periodic
assumption supplies is the repeated driver block B, allowing a finite orbit
to quantify over unbounded n. For arbitrary W the full driver still grows
and changes, so this certificate is not a bounded summary of that process.

The substantive next question is whether genuine right-trace constraints
force an inadmissible endpoint symbol or forbidden factor before the
required scale length for **every** source, while retaining the full driver
and its phase. Increasing the maximum source period only enumerates more
restricted families; it does not supply that argument.
