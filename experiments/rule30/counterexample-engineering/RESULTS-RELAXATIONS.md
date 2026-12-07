# Two controlled relaxations of the period-two condition

Date 2026-10-12. Companion to `RESULTS.md` (notation, Lemmas A to H). Scripts
in `relaxations/`; `r30lib.py` fixes the conventions: a left row string lists
`y(-N..-1)` in increasing position, a right row string lists `y(1..M)`,
position 0 is the driven cell `x^t(0) = t mod 2`, and the response is `rho_t =
x^t(1)` with `e_k = 1 - rho_{2k}`. Lambda is `a_{m+1}(t) = a_m(t+1) XOR
(a_m(t) OR a_{m-1}(t))` with `a_{-1} = rho`, `a_0 = c`, `a_1 = l`.

Baseline (two-sided): a finite row `(L, 0, R)` whose orbit has `x^t(0) = t mod
2` for all `t >= 0`. Angle A drops the finiteness of `R`; Angle B drops the
finiteness of `L`. Neither says anything about singleton reachability.

## Angle B: finite right row, arbitrary left tail

**Existence statement.** For which finite `R` is there a configuration `y`
with `y(0) = 0`, `y|_{[1,M]} = R`, `y(i) = 0` for `i > M`, and `(F^t y)(0) = t
mod 2` for all `t >= 0`?

**Theorem B1 (existence and uniqueness, every `R`).** Exactly one such `y`
exists. Proof. The right half-plane `A(t,i)`, `i >= 1`, is the orbit of `R`
under the rule with boundary `c`; put `A(t,0) = c_t`; put `A(t,-1) = l_t :=
c_{t+1} XOR (c_t OR rho_t)` and `A(t,-m) = a_m(t)` by Lambda for `m >= 2`. The
rule holds at every cell `(t+1,i)`: for `i >= 1` by construction, for `i = 0`
because `l_t XOR (c_t OR rho_t) = c_{t+1}`, for `i <= -1` because Lambda is the
rule solved for `a_m(t+1)`. A space-time array obeying the rule on `t >= 0` is
the orbit of its first row, so `y := A(0,.)` works. Uniqueness: the cell
equation at `(t+1,0)` forces column `-1`, and Lambda forces every column to
its left. QED. Existence is therefore automatic once left-finiteness is
dropped; it is not progress on the two-sided problem. The left tail is
`tau(R)(m) := a_m(0)`, a function of `e(R)` alone.

**Deviation record.** By Lemmas D and G of `RESULTS.md`, `tau(R)(2j+1) = e_j
XOR g_j(e_<j)` and `tau(R)(2j) = G_j(e_<j)`: a one at odd depth `2j+1` records
that the response bit `e_j` differs from the left-generated value, a one at
even depth `2j` records a failed even check. The map `e -> (tau(R)(2j+1))_j` is
a bijection (triangular with unit diagonal). `tau(R)` is finite iff `e(R)` is
eventually left-generated and the checks eventually all pass, i.e. iff `R`
admits a two-sided solution.

**Seed `R = 1001011` (`y(1)=y(4)=y(6)=y(7)=1`).**

Measured: `rho_t = (1,1,0,0)[t mod 4]` for `t < 200000`, so `e_k = k mod 2`
(`seed_structure.py`, `right_run`).

Proved, all time. (i) `rho_0..rho_15 = 1100 1100 1100 1100` by direct
evaluation. (ii) Let `s_t = (x^t(1),...,x^t(19))`. The rule gives `s_{t+1} =
Phi(t mod 2, s_t, x^t(20))`. Replace `x^t(20)` by an arbitrary input bit. The
set of pairs `(t mod 8, state)` reachable from `(0, s_8)` under every input
sequence has 110 elements, and in each pair with phase `r` the first
coordinate of the state is `(1,1,0,0,1,1,0,0)[r]` (`strip_robust.py`; second
implementation `strip_verify2.py` agrees; the actual trajectory to `t = 4000`
stays inside the set and visits 105 of its pairs). The actual column 20 is one
input sequence, so `rho_t = (1100)^inf[t]` for all `t >= 8`. Widths 14 to 18
do not certify (the adversary reaches both values of column 1); width 19 does.
No static certificate exists: a set of cells closed under the screened
dependency `(t,i) -> (t-1,i+1)` when `x^{t-1}(i) = 0` must be a full strip with
a constant-one right column, and no column is constant under the alternating
drive. The screened dependency cone of `(t,1)` reaches column about `0.67 t` at
time 0 (`seed_dependency.py`); the response is nevertheless exact because the
strip absorbs whatever arrives.

Response word `1100`, onset 0, period 4; `e = (01)^inf`, onset 0, period 2.

Left half-row by inverse recursion. With period-4 words over `t = 0..3`:
`a_0 = c = 0101`, `a_1 = l = 0111`, `a_2 = 1001`, `a_3 = 1100`, `a_4 = 0100`,
`a_5 = 0100`, `a_6 = 1100`, `a_7 = 0101 = a_0`, `a_8 = 0111 = a_1`
(`completion_periodic.py`). Lambda is a deterministic map on pairs of
period-4 words, so `(a_8,a_7) = (a_1,a_0)` gives `a_{m+7} = a_m` for all `m >=
0`. Hence `y(-m) = a_m(0)`: `y(-1..-7) = 0,1,1,0,0,1,0`, repeated with period
7. In increasing position the configuration is

```
... 0100110 0100110 0100110 | 0 | 1001011 000...
```

(block `0100110` on positions `-7k-7..-7k-1` for every `k >= 0`, `y(0) = 0`,
`R` on `1..7`, zeros beyond). Its orbit has `x^t(0) = t mod 2` for every `t`
by Theorem B1 with the proved `rho`; a forward simulation of the configuration
truncated at depth 2000 reproduces the alternating centre through `t = 2000`
(`angleB_completion.py`), a consistency check and not the proof.

Not left-finite. Column 0 is `(01)^inf` and column 1 is `(1100)^inf`, two
adjacent periodic columns from time 0. By Lemma A no left-finite nonzero
configuration has two adjacent eventually periodic columns, so no left-finite
configuration with right part `1001011` has an alternating centre; the unique
completion is the periodic one above. Restoration of left-finiteness is
impossible for this `R`, by proof.

Temporal against spatial periodicity. Temporal: every column `i <= 1` is
4-periodic in `t` (proved: `i = 1` by the certificate, `i <= 0` by Lambda from
periodic inputs). Columns 2 to 19 stay inside the 110-pair set but are not
claimed periodic; columns 15 and beyond show no period up to 64 within horizon
4000, and the right edge advances. Spatial: the initial left tail is 7-periodic,
and the whole left half-plane satisfies `A(t+4,i) = A(t,i)` and `A(t,i-7) =
A(t,i)` for `i <= 0`; the right half-plane is not spatially periodic.

Other seeds. Among the 4096 right rows of width at most 12, 160 have an
eventually periodic `e` within horizon 3000 (`periodic_scan.py`; the periods
are 2 and 7). Those are measured; only `1001011` is proved. Every proved case
is excluded from the two-sided problem by Lemma A. For aperiodic responses the
tail has density about 0.48 with odd and even deviation densities about 0.49
each, no period, and longest zero runs at most 15 to depth 240 over all `M <=
12` (`angleB_sweep.py`), finite evidence only.

Equalities. `e('')_{k+1} = e('1')_k` for all `k`: the empty row is `1` at
position 1 after two steps, with the same drive phase (proved, two
evaluations). `rho('1') = rho('11') = rho('101')` holds to `t = 100000`
(measured). At `t = 6` all three are `0^6 R` and the strip from position 1
does not screen them: set-sequence certificates at widths 7 to 15 fail by `t
= 39` (`seed1_setseq.py`). This equality is not used.

What remains for singleton iterates: nothing from this `R` transfers, since a
singleton iterate is left-finite and Lemma A forbids any left-finite completion
of `1001011`. The two-sided problem is exactly "some finite `R` has finite
`tau(R)`"; for such an `R` the response must be aperiodic on the even times.

## Angle A: finite left row fixed, arbitrary right environment

**Existence statement.** Is there a finite nonzero `L` on `[-N,-1]`,
`y(-N) = 1`, and a configuration `Omega` on `[1, infinity)` such that the
orbit of `(L, 0, Omega)` has `x^t(0) = t mod 2` for all `t >= 0`?

**Lemma A0 (left autonomy).** While the centre alternates, the left
half-plane is the evolution of `L` under the rule with boundary `c`, so
`x^t(-1)` is a function of `L` alone, and the alternation through time `t+1`
requires the pin `x^s(-1) = 1` at odd `s <= t` (a property of `L`) and the
coupling `rho_s(Omega) = NOT x^s(-1)` at even `s <= t`. Verified by random
environments (`angleA_fixedL.py`). The zero left row fails the pin at `t = 1`
for every environment.

**Compactness (A3).** For fixed `L` let `E_H` be the set of `Omega` producing
alternation through time `H`. `E_H` depends only on `Omega|_{[1,H+1]}` (light
cone), so it is clopen in the product topology, and `E_{H+1} subset E_H`. If
every `E_H` is nonempty, the intersection of this decreasing chain of nonempty
closed subsets of the compact space `{0,1}^{[1,infinity)}` is nonempty, and any
point of it produces alternation forever with the same fixed `L`. Since `E_H`
is a finite union of cylinders, `E_H` is nonempty iff some finite right row of
width `H+1` lies in it. Consequently, for a fixed `L`, the best survival time
over finite right rows equals the best over infinite environments: right
finiteness never shortens a finite-horizon survival. Nonemptiness for all `H`
is not a finite statement, and for every `L` tested it fails at a finite `H`.

**Fixed rows (A1).** `L = 1` (`N = 1`): pin fails at `t = 7`; `E_H` nonempty for
`H <= 6` (witness `00000010`), empty from `H = 7` by the pin. `L = 10000001`:
pin fails at 17; `E_H` empty from `H = 16` because the coupling at time 16 is
realisable by no right data (witness of `E_15`: `0000010010000000`). `L =
11100111101001101010` (the longest pin survivor of width 20, pin at 37): `E_H`
empty from `H = 2`, its `e` begins `00` (Lemma C). Periodic environments of
period at most 6 reach the same best times as arbitrary environments at `N <=
10` except `N = 8` (14 against 16) (`angleA_periodic.py`).

**Attribution (A2), all rows `N <= 11`** (`angleA_attribution.py`): of the
2047 rows, 1669 die by the pin, 378 earlier by right realisability; best death
times 7, 2, 5, 3, 8, 9, 9, 16, 15, 14, 13 for `N = 1..11`. The left-generated
continuation (odd conditions only) of every surviving block becomes
unrealisable by any right half-plane at `e`-index at most 13 for `N <= 12`,
except two blocks at `N = 9` realisable through the whole generated length 19;
for most long-lived blocks the right dynamics kills before the even check
(`generated_vs_response_sat.py`, exact SAT).

Universal in this angle: Lemma A excludes every environment whose even-time
response is eventually periodic (for example `1001011 0^inf`, proved above);
Lemma C and the response language constrain `e`; the pin obstruction is a
property of `L` alone. Each observed death is specific to its `L`; the
all-`N` statement is open.

**Restoration (A4).** No environment succeeds for `N <= 20` here (left width 114
in the repository's exact runs), so restoration is conditional. If `(L,
Omega)` succeeded with response `e`, then `e` is aperiodic (Lemma A) and
right-finiteness is restored iff some finite `R` has `e(R) = e` for all time.
Truncation of `Omega` preserves `e` only through a horizon equal to the
truncation width, and a finite row's response is autonomous afterwards; no
preservation mechanism is available.

What remains for singleton iterates: a pin-passing finite `L`, which must also
be the left part of some `x^T`, with the actual right part's response matching.

## Comparison

Right-finiteness alone is compatible with the alternating centre: the
configuration above is right-finite, proved. Left-finiteness alone carries
every observed obstruction: with the right side arbitrary, and even with the
right dynamics ignored, every finite `L` tested fails the pin at a finite
time, and the pin is a property of `L` and the drive only. The right side
enters only through its dynamics (the response language), which kills some
`L` earlier, never through its finiteness at any finite horizon. No
interaction obstruction is observed. The unisolated condition is the
universality over `N` of the pin failure (`RESULTS.md`, section 6).
