# Linear-channel summaries of the iterated time-space halving

Date: 2026-10-13. Nodes: `p3_extension`, `p3_summary`, `p3_construction_bound`.
Pre-registration: [PREREGISTRATION.md](PREREGISTRATION.md) (written before any
measurement; model, controls and kill conditions unchanged).

**Status: open.** No sublinear algorithm or algorithmic lead is found. The result
is a restricted-model obstruction (linear projections, one-step three-block
update), proved by finite certificates for levels L = 1, 2, 3 only. At L = 1, 2
every context occurs on the orbit, so those two levels are statements about the
block map on all inputs; only L = 3 has orbit content, and a generic Rule 30
orbit behaves identically there. At L = 4 the method is data-limited and
undecided. Exact values r*_L = m at m = 2, 4, 8 say nothing about the growth of
r*_L with m; that growth question remains open. No P3 lower bound follows.

## 1. The summary family

Right-edge coordinate j = t - i, singleton cone 0 <= j <= 2t, Rule 30 in the form
u(t+1,j) = u(t,j) XOR (u(t,j-1) OR u(t,j-2)) (the map G of
RESULTS-p3-dyadic-sections.md; c_t = u(t,t)). The Newton strip transform
(RESULTS-p3-newton-strip-floquet.md section 6) halves time and space once. Iterating
the halving L times gives level-L channel vectors

    V_L(n,J) = ( u(2^L n, 2^L J + b) )_(b = 0..2^L-1)  in F2^(2^L),   m = 2^L.

**Proved (elementary).** V_L(n+1,J) is a fixed function of
(V_L(n,J-2), V_L(n,J-1), V_L(n,J)), because 2^L fine steps of a one-sided reach-2
rule reach 2^(L+1) cells, which is two blocks. Also c_(2^L n) = bit 0 of V_L(n,n).
So the full block is always a closed summary, with m bits per coarse site.

The question is whether a linear projection pi_L : F2^m -> F2^r with r < m closes.
Closure means that pi_L(V_L(n+1,J)) is some function, arbitrary and nonlinear, of
the three projected neighbours, and for the Newton round-2 field also of the three
driver bits A_(n,J-2..J). Decoding means that the centre bit 0 of V_L(n,n) is a
function of pi_L(V_L(n,n)). r*_L denotes the least such r. The binary-index
extension of `p3_extension` also needs pi_(L+1) to be computable from pi_L of the
two halves. Dropping that requirement only lowers r*_L, so lower bounds on r*_L
hold in the full extension model.

## 2. Positive controls: Rule 150 (Newton round 1) and Rule 90

**Proved (all L).** For Rule 150, u(t) = A_t = (1+X+X^2)^t, and Frobenius gives
A_(2^L n)(X) = A_n(X^(2^L)). Every block is therefore (A_(n,J), 0, ..., 0), and
pi = bit 0 closes with coarse update A_(n+1,J) = A_(n,J) + A_(n,J-1) + A_(n,J-2).
So r*_L = 1 at every L. The same argument with (1+X^2) covers Rule 90.
`m1_channel_span.py` asserts the identity A_(2^L n) = spread(A_n) for L <= 8 and
every n <= 4096/2^L.

The method finds this. Both independent searches (section 3) return r*_L = 1 for
both rules at L = 1, 2, 3. The kernel-closure search at L = 4 finds all 65,535
nonzero kernel vectors admissible for Rule 150, and 65,534 for Rule 90.

**Both centres are degenerate.**
- Rule 90: bit_n((1+X^2)^n) = C(n, n/2) mod 2 = 0 for n > 0, by Lucas (proved).
- Rule 150: the centre is the central trinomial coefficient T_n mod 2, and
  T_n = sum_k C(n,2k) C(2k,k) is odd for every n because C(2k,k) is even for
  k >= 1 (proved; the data show one diagonal block value through t = 4096).

So the extension control uses a non-trivial query instead: q(n,j) = [X^j](1+X+X^2)^n.

**Proved, with a computed replay.** `control_rule150_extension.py` builds the
binary-index extension directly from the one-channel closure. The state is the
parity vector of q(m, J+d) for d = -1, 0, 1. It reads (n, j) MSB-first through four
fixed 3x3 matrices over F2, chosen by the digit pair. The base state is (0,1,0).
- The offset window is closed under both extensions, which the script checks.
- Exactness follows by induction on the digits from
  A_(2m+e)(X) = (1+X+X^2)^e A_m(X^2).
- The replay agrees with direct simulation at all 361,201 cone cells with n <= 600.

Wrong-base controls:
- Base states (1,0,0) and (1,1,0) produce 42,809 and 20,328 mismatches.
- Base state (0,1,1) produces none. It changes only q(0,1), which no cone query
  reads, so that coordinate of the base state is not exercised. The other two are.

This is a log-size summary of the kind the pre-registration required the method
to recover for a linear rule: 3 bits of state and ell(n) fixed-matrix steps.

## 3. Rule 30: full channel width at L = 1, 2, 3

**Proved (finite machine certificate; two searches plus an independent
certificate checker).** Scope: linear pi, one-step update H of the three coarse
neighbours (J-2, J-1, J) at the same coarse time. Wider coarse neighbourhoods and
coarse history are not excluded.
- For L = 1, 2, 3, no linear projection of rank r < 2^L satisfies closure and
  decoding on the actual singleton Rule 30 orbit. So r*_L = 2^L, i.e. 2, 4 and 8.
- The same holds for the initialized Newton round-2 field v of
  RESULTS-p3-newton-strip-floquet.md (reference A_t, driver bits included in the
  closure key).

A failed projection is witnessed by one pair of actual transitions with equal
projected inputs and unequal projected outputs, or by two diagonal blocks with
equal projections and different centre bits. Such a witness is a finite object,
and it refutes the projection for the infinite orbit. The horizon used is
t <= 4096. The two implementations:

1. `m2_closure.c` enumerates every subspace of F2^(2^L) by reduced row echelon form
   (417,199 row spaces at L = 3) and tests each against all distinct actual
   transitions.
2. `m3_kernel_closure.c` uses a different criterion. The kernel K of any closed
   projection must be closed under "inputs differing by K^3 imply outputs differing
   by K". It therefore contains the least such closure cl(k) of each of its nonzero
   vectors k, and cl(k) itself closes. At L = 1, 2, 3, cl(k) is the whole space for
   all 3, 15 and 255 nonzero k, which leaves only pi = 0, and pi = 0 fails decoding.

The two agree on every file, including the exact counts of admissible projections
for the controls. For example, Rule 90 at L = 3 has 254 rank-7 projections in m2
and 254 dimension-1 kernels in m3. Both read the same exported transition files,
so a third check avoids that shared step: m3 emits, for each nonzero kernel
vector, the ordered witness pairs behind every vector it adds, by coarse
coordinates (n, J) ([certificates/](certificates/), 152 KB).
[check_certificates.py](check_certificates.py) recomputes every block from its
own list-based numbered-gate simulation (and the truth-table Newton
implementation), replays the pairs, and confirms that the span reaches F2^(2^L)
for all 3, 15 and 255 kernel vectors of the singleton, the random-seed orbit and
Newton round 2, and that the diagonal centre bit takes both values. Corrupting
one witness pair is detected.

**Scope of each level.** At L = 1 and L = 2 the orbit realizes every possible
context (64 = 2^6 and 4096 = 2^12 distinct transitions), so those two results
are properties of the blocked map F^(2^L) on all inputs and do not use the
singleton. At L = 3 the orbit realizes 161,080 of 2^24 contexts, so the L = 3
result is an orbit statement; the random-seed orbit gives the same result, so it
is not singleton-specific. The catalog's `r30-finite-window-autonomous-factor-no-go`
excludes a single finite-window scalar coordinate g with g(Fx) = H(g(x)); the
per-site sliding closure here is a different object (a blocked factor field with
a three-block update), so L = 1, 2 are not literal corollaries of it, but they are
all-input facts about Rule 30 rather than about the seed.

| field (t <= 4096) | r*_1 | r*_2 | r*_3 | distinct transitions at L = 3 |
|---|---|---|---|---|
| Rule 30 singleton | 2 | 4 | 8 | 161,080 |
| Newton round 2 (with driver) | 2 | 4 | 8 | 127,038 |
| Rule 30, random 64-bit seed | 2 | 4 | 8 | 161,184 |
| Rule 150 | 1 | 1 | 1 | 8 |
| Rule 90 | 1 | 1 | 1 | 5 |
| i.i.d. random field | none | none | none | 262,644 |

The i.i.d. null has no closed projection, not even the identity, because it has no
dynamics. It therefore does not discriminate. The informative comparator is the
generic Rule 30 orbit from a random seed, and it gives the same r*_L. **The L <= 3
obstruction is a property of Rule 30 dynamics, not of the singleton orbit.**

**Computed (t <= 4096, L <= 8): full channel span.** For L = 1..7 the actual level-L
channel vectors of the Rule 30 singleton span all of F2^(2^L), with F2 rank 2^L
(`m1_channel_span.json`). At L = 8 only 188 distinct blocks occur, and they are
linearly independent. Newton round 2 behaves the same through L = 7. Rule 150 and
Rule 90 have rank 1 at every L. A full span only excludes dropping channels by
linear dependence. It is not by itself a summary lower bound; section 3 is.

## 4. L = 4: data-limited, undecided

Exhaustive subspace enumeration is infeasible at m = 16. The kernel-closure test
covers all 65,535 nonzero kernel vectors:

| field | horizon t | distinct transitions | cl(k) = whole space | cl(k) proper and decoding |
|---|---|---|---|---|
| Rule 30 singleton | 4096 | 40,840 | 1,421 | 51,638 |
| Rule 30 singleton | 8192 | 163,339 | 1,711 | 36,490 |
| Rule 30 singleton | 16384 | 655,033 | 3,024 | 30,895 |
| Rule 30, random seed | 4096 | 40,841 | 5,055 | 48,508 |
| Newton round 2 | 4096 / 8192 | 32,177 / 128,807 | 71 / 103 | 65,462 / 65,430 |

**Computed.** A proper closed projection (rank 11 to 15) survives on the data
through t = 16384, and the survivor count falls as the horizon grows. These
survivors are not leads.
- A deterministic field refutes a kernel only through two actual contexts whose
  three blocks differ by kernel vectors.
- With 3 x 16 input bits, such near-pairs are rare. As a heuristic (conjectured),
  N random contexts contain about N^2 2^(-48) of them per pattern, which is far
  below one at N ~ 10^6.
- A projection that closes only because pairs are absent has an update table H that
  can be filled only from the observed contexts. Its construction cost is then the
  number of distinct contexts. Distinct contexts per coarse cell are 0.62, 0.64,
  0.66, 0.70 and 0.77 at L = 4..8 (M1). That leaves essentially no memoization
  saving, consistent with the Hashlife count `98afc5e2b6a751a5`.

**Conjectured (heuristic).** Finite certificates of this kind cannot be extended
to large L by computation, because the horizon needed to witness a kernel grows
with the context space 2^(3 x 2^L). A uniform statement needs a proof.

## 5. Relation to the catalog

**Different from section 6.1 of the Newton strip report.** That result excludes
driver-dependent projection rows on arbitrary channel inputs at one level. Here the
projection rows are fixed, the levels are 1-3, and the true field is included. At
L = 1 the initialized Newton orbit realizes all 512 contexts (with driver bits),
so that level is again an all-input statement; L = 2 (31,767 of 32,768 contexts)
and L = 3 are orbit statements.

**Different from section 6.2.** That result refutes only pointwise O = f(A,E).
Here closure may use a three-block neighbourhood and an arbitrary nonlinear update.

**Fills part of a gap in the additive-summary records.**
`r30-additive-summary-nonlinear-collision` and its history sibling exclude
periodic additive summaries over all finite rows. They explicitly leave
singleton-only domains open. Section 3 covers block-linear summaries at the
renormalized scales L <= 3 on the singleton domain.

**The structured Hashlife quotient is no help.** The Hashlife record leaves open a
"stricter centre-observational quotient". Within linear quotients of renormalized
blocks with centre decoding, none exists at L <= 3.

**Agreement with automaticity results.** `r30-p3-two-channel-bounded-renormalization-automaticity`
shows that a bounded renormalization would make c 2-automatic. The present result
says that even a growing linear family gains nothing over the full block at L <= 3.

## 6. What changes on the ladder

- `p3_summary` / `p3_extension`: add a scoped model-restricted obstruction. Linear
  channel projections of the iterated time-space halving, with an arbitrary
  nonlinear one-step update of the three coarse neighbours and centre decoding,
  need the full width r = 2^L at L = 1, 2, 3 (proved by finite certificates) for
  the true field, Newton round 2 and a generic Rule 30 orbit; L = 1, 2 hold on all
  inputs. L = 4 is undecided through t = 16384. Three exact values do not
  determine how r*_L grows with m = 2^L; no Omega(n) statement follows, and
  nonlinear quotients, wider coarse neighbourhoods and coarse history are not
  excluded.
- `p3_construction_bound`: no candidate operand smaller than the full block exists
  in this class at L <= 3, so there is nothing to bound.
- Positive control: the Rule 150 extension in section 2 is a worked instance of
  the `p3_extension` success form, with a fixed base state, induction on index
  bits, a wrong-base control and a 3-bit state, for a linear rule.

## 7. Open lemma

Two routes to a uniform statement. (a) All inputs: for every L and every nonzero
k in F2^(2^L), the closure of {k} under the blocked map F^(2^L) on all inputs is
the whole space. Each block update is triangular (bit b of the new block is the
old bit b XOR a function of lower fine indices), which is the left-permutive
structure behind the factor no-go; this route is not attempted here. (b) Orbit:
a lifting lemma. If every nonzero kernel at level L is
refuted on the actual orbit, every nonzero kernel at level L+1 should be refuted
too. One route is through blocks whose halves contain level-L witnesses, for
example near the periodic right-edge columns, where E_j has pure period dividing
2^j. Without such a lemma, L = 4 remains undecided at t <= 16384.

## Reproduction (from 13-rule30)

```
uv run python experiments/rule30/p3-newton-summary/m1_channel_span.py
uv run python experiments/rule30/p3-newton-summary/control_rule150_extension.py
uv run python experiments/rule30/p3-newton-summary/m2_export.py 4096 1 2 3 4
FIELDS=rule30,random_null,newton2 uv run python experiments/rule30/p3-newton-summary/m2_export.py 8192 4
FIELDS=rule30 uv run python experiments/rule30/p3-newton-summary/m2_export.py 16384 4
cd experiments/rule30/p3-newton-summary
cc -O2 -o m2_closure m2_closure.c && cc -O2 -o m3_kernel_closure m3_kernel_closure.c
for f in m2_data/*_L[123]_T4096.bin; do ./m2_closure $f; done   # -> m2_T4096.log
for n in rule30 newton2 rule30_randseed; do for L in 1 2 3; do
  ./m3_kernel_closure m2_data/${n}_L${L}_T4096.bin m2_data/cert_raw_${n}_L${L}.txt; done; done
./run_m3_L4.sh                                                   # L = 4 batch (about 30 min, 2 cores)
cd ../../.. && uv run python experiments/rule30/p3-newton-summary/summarize.py      # -> results.json
uv run python experiments/rule30/p3-newton-summary/check_certificates.py --convert  # coordinates + independent check
```

`check_fields.py` checks `fields.py` (t <= 96): Rule 30 against an independent standard-coordinate lookup
simulation. It checks Newton round 2 against a truth-table-derivative
implementation, and reproduces the coarse rows (A,E,O) = (7,5,2), (21,17,8) of
section 6.2. The binary transition files `m2_data/` (about 50 MB) and the compiled binaries
are regenerated by the commands above and are not kept in this directory. The raw
certificates written by m3 index transitions by file position; `--convert` rewrites
them into `certificates/` in coarse coordinates (n, J), so the stored certificates
are checked without any exported data. `results.json` records
the source hashes.
