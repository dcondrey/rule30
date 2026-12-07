# Automaticity signatures of the Rule 30 centre column (2026-10-04)

Control direction. Eventually periodic sequences are 2-automatic, so a proof that the
lone-seed centre column c is not 2-automatic would be strictly stronger than P1; a
measured signature at finite N is therefore a control measurement and nothing here is
an all-n statement. Sources for the two signatures: Merai-Winterhof, J. Number Theory
187 (2018) 415-429, arXiv:1711.10764 (Nth linear complexity of automatic sequences;
Thue-Morse L_N = 2 floor((N+2)/4)); Diem, LMS J. Comput. Math. 15 (2012) 326-340
(Nth expansion complexity E_N; sup_N E_N < infinity iff the sequence is automatic,
by Christol). Local reading notes: docs/references/literature-2026-10-04/nt-hankel-smith.md
and nt-transcendence.md.

## Pre-registration (written before any computation)

Task. For c = (c_n), c_n the centre cell at time n of the lone-seed Rule 30 evolution,
compute (B) the linear complexity profile L_N, N <= 2^16, and (C) the expansion
complexity E_N, N = 2^k, k = 4..13 as far as tractable.

Controls. Automatic: Thue-Morse, Rudin-Shapiro, regular paperfolding, and the
characteristic sequence of the powers of two (u_n = 1 iff n = 2^k; G^2 + G + t = 0).
The fourth is included deliberately: it is 2-automatic with E_N <= 2 for every N but
its generating series has partial quotients of degree 2^k, hence linear-complexity
jumps that are unbounded. Null: i.i.d. fair-coin sequences, 20 seeds for (B) and 3
seeds for (C).

Metrics. (B) jump multiset {L_N - L_{N-1}}, maximum jump and the N of its first
occurrence, nonzero-jump histogram against the Niederreiter geometric null
P(jump = k) = 2^-k (8-bin chi-square, bins 1..7 and >= 8), max and mean |L_N - N/2|.
Rule 30 against the null by rank among the 20 seeds. (C) E_N by increasing total
degree d; the count bound d_count(N) = least d with (d+1)(d+2)/2 > N is the degree at
which a dependency is forced for any sequence.

Readings fixed in advance.
- Jump test. "Random-like": Rule 30's chi-square rank-p among the 20 seeds is above
  0.05 and its maximum jump lies in the seeds' min..max range or above it. "Bounded":
  the maximum jump over N <= 2^16 equals the maximum over N <= 2^10. A bounded reading
  is only a flag, since the powers-of-two control shows unbounded jumps are compatible
  with automaticity; the converse (bounded jumps forcing automaticity) is not a theorem
  either. Neither reading bears on P1.
- Expansion test. "Random-like": E_N(c) is within 3 of the count bound at every N
  measured and never below the minimum over the 3 random seeds by more than 3. The
  automatic controls must give E_N constant from some N on with an explicit h that
  re-evaluates to zero mod t^(2^16); this is a correctness check of the pipeline, not a
  finding. "Stabilised" (the kill condition for the control reading): E_N(c) equal at
  three consecutive N = 2^k, 2^(k+1), 2^(k+2) with the same h; the h would then be
  re-evaluated mod t^(2^16) and, if it survives, re-derived by an independent method
  before being written as a finding. Any stabilisation that fails the 2^16 re-evaluation
  is a truncation artefact and is reported as such.
- Implementation gates. The first 16 terms of c equal 1101110010110100; the first 4096
  terms agree with an independent dict-of-live-cells implementation (the method of
  experiments/rule30/hankel-lift/lift_check.py); Berlekamp-Massey reproduces
  L_N = 2 floor((N+2)/4) for Thue-Morse at every N <= 2^16 and L = 5 for the LFSR
  x^5 + x^2 + 1; every h found re-evaluates to zero by a separate routine.

Prior measurement in this tree. experiments/rule30/billion-bm/bm_harvest.json records
L, the jump count J and the mean jump height Hbar of c at depth 2^25 inside the
fair-coin null band (J = 8386513, Hbar = 2.0005 at N = 2^25); it records neither the
maximum jump nor the jump histogram, and no expansion complexity has been computed in
this tree (catalog search for "expansion complexity", "Diem": no record).

## Method

Column. c_0..c_{65535} from the lone seed, s_{t+1}(j) = s_t(j-1) XOR (s_t(j) OR s_t(j+1)),
numpy uint8 rows restricted to the light cone (1.4 s). The first 64 terms equal
1101110011000101100100111010111001110101011000011001010110101011 (A051023; the first 29
digits also occur in docs/rule30/RESULTS-other/RESULTS-billion-distinguisher-battery.md),
and the first 4096 terms agree with the dict-of-live-cells implementation. The initial
registered 16-digit prefix 1101110010110100 was mistyped and failed the gate on the first
smoke run; the gate was corrected to the 64-digit reference, and the rule implementation
was not changed. Density of ones in 2^16 terms: 0.50166.

Linear complexity. Berlekamp-Massey over GF(2) with big-integer bit vectors, L_N for
every N <= 2^16. Gates passed: Thue-Morse L_N = 2 floor((N+2)/4) at every N in 1..2^16;
LFSR x^5 + x^2 + 1 gives L = 5 from N = 10. Jumps are L_N - L_{N-1}; "nonzero jumps" are
the multiset used for the histogram. The N of the maximum is the first occurrence.

Expansion complexity. For each N = 2^k, k = 4..13, monomials s^i t^j are inserted in
order of total degree into an incremental GF(2) elimination of the vectors G^i t^j mod
t^N (bit-packed integers); the first dependent monomial fixes E_N and yields h. Each h
is re-evaluated by a separate routine mod t^N and mod t^(2^16). Runtime for all of
(C): 577 s; whole script 591 s (single core).

## Results

### B. Linear complexity profile, N <= 2^16 = 65536

| sequence | L_N (N=2^16) | max jump | N of first max | mean nonzero jump | jump histogram | max abs(L_N - N/2) |
|---|---|---|---|---|---|---|
| Rule 30 | 32771 | 14 | 46594 | 2.0056 | see below | 7.0 |
| Thue-Morse | 32768 | 2 | 2 | 2.0 | {2: 16384} | 1.0 |
| Rudin-Shapiro | 32770 | 4 | 4 | 3.0001 | {2: 5461, 4: 5462} | 2.0 |
| paperfolding | 32768 | 3 | 7 | 1.667 | {1: 13106, 3: 6554} | 1.5 |
| powers of two | 32768 | 2 | 2 | 2.0 | {2: 16384} | 1.0 |
| random, 20 seeds | | 13..20 (median 16) | per-seed values in JSON | 1.979..2.024 | geometric | 6.5..10.0 |

Rule 30 nonzero-jump histogram (observed / expected under P(k) = 2^-k with 16340 jumps):
k=1 8148/8170; 2 4129/4085; 3 2040/2042; 4 996/1021; 5 494/511; 6 240/255; 7 148/128;
8 63/64; 9 41/32; 10 26/16; 11 6/8; 12 3/4; 13 4/2; 14 2/1. Shares of k=1..4: 0.4987,
0.2527, 0.1248, 0.0610 against 0.5, 0.25, 0.125, 0.0625. Eight-bin chi-square against the
geometric null: Rule 30 8.22; the 20 random sequences 2.22..15.77, so Rule 30 lies at
rank-p 0.43 (21 sequences incl. Rule 30). Maximum jump rank-p (fraction of null with
max jump <= Rule 30's, plus itself) 0.38; |L_N - N/2| rank-p 0.38. Every automatic control
has chi-square of order 10^4 (all jumps concentrated on one or two values), as expected.

Running maximum jump of Rule 30 by prefix length N: 3 (16), 4 (32), 5 (64), 9 (128 through
2048), 10 (4096, 8192), 12 (16384), 13 (32768), 14 (65536). The maximum over N <= 2^10 is 9
and over N <= 2^16 is 14, so the registered "bounded" reading (equal maxima) does not hold.
The largest jump, 14, first occurs at N = 46594.
Automatic controls have constant running maxima 2, 4, 3, 2 over the same range.

Reading, per the pre-registered rule: the Rule 30 jumps are geometric-like and unbounded
over the measured range (growing roughly like log2 N, as the fair-coin null does), not
bounded-like. The profile stays within 7 of N/2 at every N <= 2^16, inside the null range.

### C. Expansion complexity E_N

Count bound d_count(N) = least d with (d+1)(d+2)/2 > N.

| N | 16 | 32 | 64 | 128 | 256 | 512 | 1024 | 2048 | 4096 | 8192 |
|---|---|---|---|---|---|---|---|---|---|---|
| d_count | 5 | 7 | 10 | 15 | 22 | 31 | 44 | 63 | 90 | 127 |
| Rule 30 | 4 | 7 | 10 | 15 | 22 | 31 | 44 | 63 | 89 | 127 |
| random seed 0 | 4 | 7 | 10 | 15 | 22 | 31 | 44 | 63 | 89 | 127 |
| random seed 1 | 4 | 7 | 10 | 15 | 21 | 31 | 44 | 63 | 90 | 127 |
| random seed 2 | 4 | 6 | 10 | 15 | 22 | 31 | 44 | 63 | 90 | 127 |
| Thue-Morse | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| Rudin-Shapiro | 4 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| paperfolding | 5 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| powers of two | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |

E_N(Rule 30) tracks the monomial-count bound to within 1 at every N and equals the
fair-coin values within 1; it does not stabilise (increments 3, 3, 5, 7, 9, 13, 19, 26, 38
between consecutive N). The registered "stabilised" kill condition did not fire. Each
Rule 30 h found vanishes mod t^N under the independent evaluator, and fails mod t^(2^16)
at every N, as a generic dependency of the first N coefficients does. The automatic
controls stabilise from N = 32 (Thue-Morse E = 5, Rudin-Shapiro and paperfolding 7,
powers of two 2) with h that vanishes mod t^(2^16); Thue-Morse h = t + s + s^2 + s t^2 +
s^2 t + s^2 t^2 + s^2 t^3, a degree-5 relation in a different basis from the paper's
s(t+1)^2 + s^2(t+1)^3 + t. These controls validate the pipeline and are not findings.

## Erratum to the pre-registration

The registered rationale for including the powers-of-two sequence said its partial
quotients have degree 2^k and so its linear-complexity jumps are unbounded. The
measurement contradicts this: over N <= 2^16 its profile is L_N = 2 floor((N+2)/4)
and every jump is exactly 2, identical to Thue-Morse. The claim was unchecked and
wrong for this sequence; it is withdrawn. The sequence remains a valid automatic control
(E_N = 2) but does not demonstrate unbounded jumps for an automatic sequence, and the
remark in the "Jump test" reading that unbounded jumps are compatible with automaticity
is unsupported by this experiment. Whether it holds for some other automatic sequence is
left to the literature (Merai-Winterhof bound the jumps by deg h, which would argue
against it for fixed h).

## Scope

Measurements at N <= 2^16 (B) and N <= 2^13 (C), for one sequence, one seed (the lone
seed has none), compared with controls. Established: at these N the Rule 30 centre
column has a random-like linear-complexity profile (geometric jump histogram,
logarithmically growing maximum jump 14 at N = 46594, deviation from N/2 at most 7) and
an expansion complexity at the information-theoretic count bound, in contrast to four
automatic controls whose jumps and E_N are constant. These are measured values of finite
prefixes. They do not establish that c is not 2-automatic: an automatic sequence with
algebraic degree larger than the d reached here (d <= 127 at N = 8192; any h of total degree above 127) or with a jump bound above 14 would be invisible
to them. They do not establish non-periodicity (a period beyond 2^16 or a preperiod
would show up as bounded L_N, which was not observed up to 2^16 but is a prefix
statement), do not bear on P1 as a theorem, and do not extend to N > 2^16. A bounded-jump
or stabilised-E_N outcome would have been informative; the observed outcome is the one
a generic sequence gives, so it adds a control datum and no progress on P1. The
Merai-Winterhof statement is a one-way implication (automatic and non-periodic implies
linear-order L_N with jumps bounded by the equation's degree); the log-growth of the
Rule 30 maximum jump is therefore only consistent with, and at these N not even
distinguishing from, a sequence of large algebraic degree.

## Files

automaticity_signatures.py (usage line in its docstring), automaticity_signatures.json
(every number above plus per-seed values and every h), run.log (stderr of the run).
