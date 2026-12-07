# Minimum mass for full quarter-wave coherence: exact values to n=201 and a three-one theorem

Dated 2026-09-29. Scope and pre-registered readings are in [SCOPE.md](SCOPE.md).
Definitions follow
[RESULTS-quarter-wave-sparse-coherence.md](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-sparse-coherence.md):
for n = 1 mod 4, M(n) is the least Hamming weight of an initial row supported on
[1-n, 0] with a one at 0 whose time-n positive half-row has x_i = 1 at odd
i = 1 mod 4 and x_i = 0 at odd i = 3 mod 4, i.e. P_n = (n+3)/4. Right-front
coordinates E_j(t) = x_(t-j)^(t), with depth j = 0 the rightmost one, satisfy
E_j(t+1) = E_j(t) XOR (E_(j-1)(t) OR E_(j-2)(t)). Coherence at time n prescribes
E_j(n) = [j = 0 mod 4] at every even depth j < n.

Nothing here proves or refutes the global estimate P(F^t a)^2 <= C t mass(a), P1,
P2 or P3.

## 1. Methods

**Depth-ordered exact branch-and-bound.** Column j over times 0..n satisfies
E_j(t) = a_j XOR (parity of E_(j-1)(s) OR E_(j-2)(s) over s < t), where a_j is the
initial bit at depth j. The column therefore depends only on a_0..a_j. At even j
the target E_j(n) forces a_j given a_0..a_(j-1); at odd j the output bit is free and
a_j branches over {0,1}. The partial weight a_0+...+a_j never decreases along a
branch, so pruning every branch whose partial weight exceeds k is exact: the search
enumerates every coherent initial row of weight at most k. M(n) = k exactly when the
count at k-1 is zero and the count at k is positive; the count at k = M(n) is the
number of minimizers. The implementation (`bnb.c`, 256-bit time columns, n <= 255)
and a Python prototype (`bnb_proto.py`) use the same algorithm.

**Independent SAT formulation.** `sat_min_mass.py` encodes the n-step circuit
over (n+1) x n variables with Tseitin OR/XOR gates, the even-depth targets at time
n as units, and an incremental totalizer bound sum_j E_j(0) <= k tested by CaDiCaL
1.9.5 under assumptions for k = 1, 2, ... . UNSAT answers are solver-reported; no
DRAT proof was checked.

**Independent lower-bound re-proof.** `lower_bound_check.py` (used only by the
verifier) branches on every initial bit, computes columns with a separate
sequential parity scan, and counts coherent rows of weight <= k.

## 2. Exact values

**Exact minimum coherent mass for every n = 1 mod 4 through 201.** Each M(n) below
is bracketed by a zero count at mass M(n)-1 and a positive count at M(n) in the
branch-and-bound, and each has a forward-verified minimizing seed. The n = 193, 197
and 201 runs are the only ones that use the fourth 64-bit time word of `bnb.c`; the
third word (n >= 129) is covered by the Python prototype through 161.

| n | M(n) | minimizers | n/M(n) | C_req(n) | n <= 8M(n)-7 |
|---:|---:|---:|---:|---:|:---:|
| 1 | 1 | 1 | 1.00 | 1.000 | yes |
| 5 | 2 | 1 | 2.50 | 0.400 | yes |
| 9 | 2 | 1 | 4.50 | 0.500 | yes |
| 13 | 3 | 1 | 4.33 | 0.410 | yes |
| 17 | 3 | 1 | 5.67 | 0.490 | yes |
| 21 | 5 | 2 | 4.20 | 0.343 | yes |
| 25 | 5 | 1 | 5.00 | 0.392 | yes |
| 29 | 7 | 9 | 4.14 | 0.315 | yes |
| 33 | 7 | 10 | 4.71 | 0.351 | yes |
| 37 | 6 | 1 | 6.17 | 0.450 | yes |
| 41 | 6 | 1 | 6.83 | 0.492 | yes |
| 45 | 7 | 1 | 6.43 | 0.457 | yes |
| 49 | 9 | 8 | 5.44 | 0.383 | yes |
| 53 | 9 | 3 | 5.89 | 0.411 | yes |
| 57 | 10 | 3 | 5.70 | 0.395 | yes |
| 61 | 10 | 3 | 6.10 | 0.420 | yes |
| 65 | 10 | 1 | 6.50 | 0.445 | yes |
| 69 | 11 | 6 | 6.27 | 0.427 | yes |
| 73 | 10 | 2 | 7.30 | 0.495 | yes |
| 77 | 12 | 5 | 6.42 | 0.433 | yes |
| 81 | 11 | 3 | 7.36 | 0.495 | yes |
| 85 | 11 | 1 | 7.73 | 0.518 | **no** |
| 89 | 14 | 2 | 6.36 | 0.425 | yes |
| 93 | 15 | 14 | 6.20 | 0.413 | yes |
| 97 | 15 | 2 | 6.47 | 0.430 | yes |
| 101 | 14 | 1 | 7.21 | 0.478 | yes |
| 105 | 15 | 2 | 7.00 | 0.463 | yes |
| 109 | 17 | 2 | 6.41 | 0.423 | yes |
| 113 | 16 | 2 | 7.06 | 0.465 | yes |
| 117 | 17 | 3 | 6.88 | 0.452 | yes |
| 121 | 16 | 3 | 7.56 | 0.496 | yes |
| 125 | 16 | 1 | 7.81 | 0.512 | **no** |
| 129 | 19 | 10 | 6.79 | 0.444 | yes |
| 133 | 18 | 3 | 7.39 | 0.483 | yes |
| 137 | 17 | 1 | 8.06 | 0.526 | **no** |
| 141 | 19 | 1 | 7.42 | 0.484 | yes |
| 145 | 19 | 4 | 7.63 | 0.497 | yes |
| 149 | 20 | 5 | 7.45 | 0.485 | yes |
| 153 | 20 | 1 | 7.65 | 0.497 | yes |
| 157 | 19 | 1 | 8.26 | 0.536 | **no** |
| 161 | 21 | 1 | 7.67 | 0.497 | yes |
| 165 | 21 | 1 | 7.86 | 0.509 | **no** |
| 169 | 21 | 4 | 8.05 | 0.521 | **no** |
| 173 | 23 | 1 | 7.52 | 0.487 | yes |
| 177 | 23 | 2 | 7.70 | 0.497 | yes |
| 181 | 22 | 1 | 8.23 | 0.531 | **no** |
| 185 | 25 | 4 | 7.40 | 0.478 | yes |
| 189 | 26 | 10 | 7.27 | 0.469 | yes |
| 193 | 25 | 7 | 7.72 | 0.498 | yes |
| 197 | 25 | 1 | 7.88 | 0.508 | **no** |
| 201 | 26 | 2 | 7.73 | 0.498 | yes |

C_req(n) = ((n+3)/4)^2/(n M(n)). The C search at n=201, k=26 visited 2.4e10 nodes in 380 s; each unit of k multiplies the node count by about 2.4.

**Validation against the exhaustive table.** For every n <= 53 the
branch-and-bound reproduces both M(n) and the number of minimizers of the
2^(n//2)-completion exhaustive search in
`experiments/rule30/quarter-wave-phase/sparse-coherent-origins.json`.
The SAT formulation reproduces M(n) for every n <= 85, with every smaller bound
reported UNSAT. The independent lower-bound routine reproduces the count zero at
M(n)-1 and the minimizer count at M(n) for every n <= 101. Every listed
minimizing seed is forward-checked in physical coordinates.

Status: computed and verified. Coverage by n: n <= 53 exhaustive search of
the exhaustive 2^(n//2) search of the source report, C branch-and-bound, Python prototype, SAT, independent
lower bound; 57..85 C, prototype, SAT, independent lower bound; 89..101 C,
prototype, independent lower bound; 105..161 C and prototype (same algorithm,
independent code, no fixed word boundaries); above 161 the C branch-and-bound
alone. Upper bounds rest on forward-checked witnesses at every n; lower bounds above
101 are computations by the branch-and-bound algorithm only.

## 3. Refutation of the n <= 8M(n)-7 conjecture

**The conjecture n <= 8M(n)-7 fails at n=85.** The eleven-one initial row with
ones at physical sites

    0, -2, -6, -9, -16, -22, -26, -40, -44, -54, -64

is fully coherent at time 85: x_i^(85) = 1 at every odd i = 1 mod 4 and 0 at every
odd i = 3 mod 4 in [1,85]. Hence M(85) <= 11 < 11.5 = (85+7)/8, contradicting
n <= 8M(n)-7 (catalog record baf4e18abf089ade). The witness alone suffices for the
refutation; M(85) = 11 exactly is also computed by all three methods.

Status: refuted (by explicit, forward-verified witness). Among computed values the inequality fails at n = 85, 125, 137, 157, 165, 169, 181 and 197; every failure has a forward-verified witness.

## 4. Growth of M(n) against the global mass-energy bound

**Minimum coherent mass shows no plateau through n=201.**
At a fully coherent time the global estimate G: P(F^t a)^2 <= C t mass(a) requires
C >= C_req(n) = ((n+3)/4)^2 / (n M(n)). Over the computed range:

| running maximum of n/M(n) at | 41 | 73 | 85 | 125 | 137 | 157 |
|---|---:|---:|---:|---:|---:|---:|
| n/M(n) | 6.83 | 7.30 | 7.73 | 7.81 | 8.06 | 8.26 |
| C_req(n) | 0.492 | 0.495 | 0.518 | 0.512 | 0.526 | 0.536 |

The pre-registered "against" trigger, M(n) flat while n doubles from 53, did not
fire: M(53) = 9, M(105) = 15, M(201) = 26. The pre-registered "support" criterion,
C_req bounded, is not shown either: its running maximum rises slowly (0.492 at n=41,
0.518 at 85, 0.536 at 157) and failures of n <= 8M(n)-7 become more frequent above
n=120. No computed n has n/M(n) above 8.26 and no computed n has C_req above 0.536
beyond n=1. An affine envelope such as M(n) >= (n+13)/9 fits every computed n >= 21;
it was fitted after seeing the data and is not a conjecture of this report.

Both readings are evidence only: finite n neither establishes nor refutes
G, and perfect coherence is a special case of the rows G constrains.

Status: measured; inconclusive for G.

## 5. All-time classification for at most three initial ones

**An initial row with at most three ones, all in [1-n,0], is fully coherent at time n = 1 mod 4 only for n in {1,5,9,13,17}.**
Consequently M(n) >= 4 for every n >= 21 with n = 1 mod 4. Ones outside [1-n,0]
cannot reach a positive site by time n, so the restriction loses nothing.

Proof. E_0(t) = 1 for all t, so E_2(t+1) = E_2(t) XOR 1 and E_2(n) = E_2(0) XOR 1
at odd n. Coherence at n >= 5 requires E_2(n) = 0, so E_2(0) = 1: every seed
coherent at some n >= 5 contains depths 0 and 2. Masses one and two are the
classification of record a45cad612e9e685f. For mass three the seed is {0,2,d}.

Closed prefixes. For width W the map on the first W right-front bits is a
permutation (triangular inverse) and does not read deeper bits. If the orbit of the
seed's W-prefix returns after L steps and at every phase t < L with t = 1 mod 4 some
even depth j < W differs from its target, then every n = 1 mod 4 with n >= W fails
coherence at depth j < n. Call W a closing width.

The seed {0,2} has closing width 15 with L = 64 (record a45cad612e9e685f uses width 16). If
d >= 15, the seed {0,2,d} agrees with {0,2} at depths 0..14, so it fails at every
n >= 15. The remaining thirteen seeds d in {1,3,...,14} all close:

| seed depths | closing width W | cycle length checked | coherent n < W (direct) |
|---|---:|---:|---|
| {0,2} | 15 | 64 | 1, 5, 9 |
| {0,1,2} | 11 | 64 | 1 |
| {0,2,3} | 19 | 256 | 1, 5, 9, 13 |
| {0,2,4} | 5 | 4 | 1 |
| {0,2,5} | 11 | 32 | 1, 5 |
| {0,2,6} | 75 | 2147483648 | 1, 5 |
| {0,2,7} | 27 | 4096 | 1, 5, 17 |
| {0,2,8} | 25 | 2048 | 1, 5 |
| {0,2,9} | 39 | 131072 | 1, 5, 9 |
| {0,2,10} | 53 | 8388608 | 1, 5, 9 |
| {0,2,11} | 15 | 64 | 1, 5, 9 |
| {0,2,12} | 61 | 33554432 | 1, 5, 9 |
| {0,2,13} | 17 | 64 | 1, 5, 9 |
| {0,2,14} | 23 | 512 | 1, 5, 9 |

Times below the closing width were checked by direct physical evolution. The seed
{0,2,6} needs width 75 and a cycle of length 2^31; it has one or two surviving phase
classes at every width below 75 (at width 74: t = 450544389 and 1255850757 modulo
2^31) before closing at 75. The widths 3..61 were run as `prefix_orbit 3 61 0 2 6` and 62..75 as
`prefix_orbit 62 100 0 2 6` (logged in `prefix-orbit-d6.txt`). A coherent time counted as mass three
requires all three ones inside [1-n,0], i.e. d <= n-1: this leaves n = 13 ({0,2,3})
and n = 17 ({0,2,7}); the other listed small times use at most two ones inside the
light cone.

Status: proved, with finite certificates computed by `prefix_orbit.c` and
re-checked by the independent byte-per-depth checker `verify_orbit.c`.

This is a constant lower bound on M(n), not growth. It sharpens a45cad612e9e685f from
M(n) >= 3 to M(n) >= 4 eventually. The branch-and-bound gives M(n) >= 5 for every
computed n in [21, 201].

**Mass four reduces to a finite seed list.** By the same reductions, a four-one
seed coherent at some n >= 15 is {0,2,d1,d2} with d1 in {1,3,...,14} and
d1 < d2 < W(d1), where W(d1) is the closing width of {0,2,d1} in the table above:
if d2 >= W(d1) the seed agrees with {0,2,d1} through depth W(d1)-1, and if d1 >= 15
it agrees with {0,2} through depth 14. This leaves 264 seeds. They were not
classified; the {0,2,6,d2} family alone has 68 members and its parent needed width
75. Whether M(n) >= 5 holds eventually is open. Next command:
`uv run --no-project python closed_prefix.py closed-prefix-mass4.jsonl --mass4 --wmax 127 --timeout 1800`
(writes the three-one records again, then one record per four-one seed; a record
with closing_width null lists its surviving phase classes).

## 6. Measured walls

**The CNF formulation stops at n=85 under a 900 s budget.** CaDiCaL 1.9.5
settled every n <= 85 (at most 190 s, at n=77) and did not finish n=89 within 900 s.
The branch-and-bound settled n=89 in under 0.1 s and n=201 in about 10 minutes.
The forced even-depth bits turn the triangular inverse into a search whose
surviving prefixes are few; CDCL does not recover that structure from the XOR/OR
clauses.

The closed-prefix orbit for {0,2,6} at width 75 has 2^31 states; widths near 100
would need about 2^40 steps per seed under the observed growth of the cycle length.

The fractional variant (minimum mass for P_n >= alpha n) was not computed: with the
even-depth targets relaxed every depth branches and the forced-bit pruning of
Section 1 is lost.

## 7. Reproduction and verification

```bash
cd experiments/rule30/quarter-wave-min-mass
cc -O3 -o bnb bnb.c && cc -O3 -o prefix_orbit prefix_orbit.c
uv run --no-project python run_bnb.py 1 201 bnb-results.jsonl
./run_sat.sh 89 900                     # SAT sweep, writes sat-results.jsonl
uv run --no-project python bnb_proto.py 1 161 > bnb-proto.txt
./prefix_orbit 62 100 0 2 6 > prefix-orbit-d6.txt
uv run --no-project python closed_prefix.py closed-prefix.jsonl
uv run --no-project python verify.py --lb-max 101
```

`verify.py` re-checks from the saved artifacts: forward physical evolution of every
witness, agreement with the n <= 53 exhaustive JSON, bracketing of M(n) by the run
logs, SAT agreement, the independent lower bound for n <= 101, every closed-prefix
certificate with `verify_orbit.c`, and direct small-time checks. Corrupted-input
controls (a flipped witness bit, a witness with one one removed, a claim M(53) = 8,
closure of {0,2} at width 14, closure of {0,2,6} at width 74) must all be rejected.
It writes `verification.json` with sha256 of this document and every artifact.
