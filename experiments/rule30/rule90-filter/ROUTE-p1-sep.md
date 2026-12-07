# Control-rule filter: route `p1-sep` (nodes `sep`, `rw`)

Date: 2026-09-29. Protocol: `PROTOCOL.md` in this directory. Target: route `p1-sep`
in `data/research-metadata/research_routes.json` (target `O_c ∩ I(HC_ω) = ∅` for
`c ∈ {2,3}`; chain RW/DLP -> SEP -> nonconstant period-two exclusion). Classified: the
19 `route_support["p1-sep"]` ids of `targets.json`, the route's `known` claims, the
node records the `next_action` relies on, and the encoding steps of the
diagram-to-endpoint dictionary. Replay script: `sep_control_replay.py`, output
`sep_control_replay.json`, log `sep_control_replay.log`.

## 1. The encoding: which part is generic and which is Rule 30

The route's coordinates are the four-symbol pair alphabet `D(t,i) = 2 x_i(t) + x_(i-1)(t)`
with the backward table `phi`, the boundary map `B(q) = 3 - q`, the inverse cone `I`,
the Peel operator `P(x)_i = phi(x_i, x_(i+1))`, `F = T P I`, and the guards
"binary" (`e_j ∈ {1,2}`), "hard-core" (no `11`), and the terminal pull `12a`
(`Rule30WedgeBridge.lean:16-32,177-183`).

For any rule `x_i(t+1) = x_(i-1)(t) XOR g(x_i(t), x_(i+1)(t))` the pair recurrence

    phi_g( D(t,i), D(t+1,i-1) ) = D(t,i-2),   phi_g(enc(a,b), enc(c XOR g(b,a), d XOR g(c,b))) = enc(c,d)

is a bijection in its second argument for every first argument, so `I`, `P`, `T` and `F`
exist for every left-permutive rule. That is the generic content of
`Rule30WedgeBridge.lean:25-27 pair_inverse_table` and `pair_backward`
(`Rule30SEPToPeriodTwo.lean:34-41`). `sep_control_replay.py` builds `phi_g` from
this formula; the Rule 30 instance equals the Lean table
(`phi_matches_lean: true`) and reproduces the published strings
`F^4(22122Q)=11230303`, `F^4(22222Q)=21230303`, `F^5(222122Q)=01333210`,
`F^5(222222Q)=20333210`, `I(2^8)=(12)^4`. The control tables:

| rule | phi rows (a=0..3, b=0..3) | phi(2,1), phi(1,2) | I(2^8) |
|---|---|---|---|
| 30 | 0132 / 3210 / 3201 / 3210 | 2, 1 | 12121212 |
| 90 | 0123 / 1032 / 2301 / 3210 | 3, 3 | 13213213 |
| 150 | 0132 / 2310 / 3201 / 1023 | 2, 1 | 12121212 |
| 210 | 0123 / 1023 / 2301 / 1023 | 3, 2 | 13333333 |

Everything that turns an actual Rule 30 diagram into a word in these coordinates is
Rule 30 specific, and each piece fails for the controls in a different way:

- **Pin** (`Rule30AlternatingTraceBridge.lean:191`, proved at `:249`): "D2 (pin).
  c_t = 1 and c_(t+1) = 0 force x(t,-1) = 1, since c_(t+1) = x(t,-1) XOR (c_t OR x(t,1))."
  This is absorption `g(1,r) = 1`. For Rule 210, `g(1,r) = 0`, so the same two centre
  values force `x(t,-1) = 0`, the opposite pin. For Rules 90 and 150, `g(1,r) = r` or
  `1 XOR r`, so the centre transition does not determine `x(t,-1)` at all.
- **Boundary** `B(q) = 3-q` (`actual_boundary`, `Rule30SEPToPeriodTwo.lean:52-75`): both
  bits of the pair at `(-2,-3)` are complements of the pair at `(-1,-2)` one step later,
  using absorption twice. Under Rule 210 the analogous derivation gives `B_210(q) = q XOR 2`
  (only the high bit flips). Under 90/150 no boundary map exists, because there is no
  pin: the endpoint column does not determine the cone. The chart itself is therefore
  HOLDS-FOR-SOME (210, with a different table and boundary) and fails for 90/150.
- **Binary guard** (`actual_endpoint_binary`, `:121-136`): `xor(x_(-2), x_(-1) OR x_0) = 1`
  with `x_0 = 0` gives `x_(-2) XOR x_(-1) = 1`, i.e. `e_j ∈ {1,2}`. It rests on the pin.
  Under Rule 210 the pin is `x_(-1)(t+1) = 0`, giving `x_(-2)(t) = x_(-1)(t)`: the Rule 210
  endpoint lies in `{0,3}`, the complement of the Rule 30 source alphabet.
- **Hard-core guard** (`right_no11`, `:146-158`): `x_1(t+1) = x_0(t) XOR (x_1(t) OR x_2(t))`
  with `x_0(t)=0, x_1(t)=1` is closed by `simp [hc0,hr0]`, i.e. `1 OR x_2 = 1`; then
  `x_1(t+2) = 1 XOR (1 OR ...) = 0`. Absorption twice. Under 210, `g(1,x_2) = 0` and
  `x_1(t+2) = 1 XOR x_2(t+1)` is unconstrained; under 90/150 neither step is forced.
  `pair_one_requires_right` (`:138-144`) uses only `g(0,0)=0, g(0,1)=1` and is column-blind.
- **Finite rank** (`actual_endpoint_finite_rank`, `:180-193`, via `front`): cells left of
  the light cone are zero. Uses only the quiescent background and radius one. Column-blind.

So the *encoding scheme* (pair symbols, backward table, cone, Peel, `F`) is generic
for every left-permutive radius-one rule; the *dictionary* that makes an actual
alternating-centre diagram land in the binary hard-core language with boundary
`3-q` is where the OR is spent, and it is spent in the sep -> pt2 bridge, not in the
route's open obligation.

## 2. Classification table

Replay columns refer to `sep_control_replay.json`. "Identity replay" means the stated
`F`-identity was checked on the control table (with the Lean boundary `3-q`, and for
210 also with the derived boundary `q XOR 2`, column "210d") for every suffix `v ∈
{0,1,2,3}^≤6`. "RW replay" is the RW witness predicate (binary `f`, hard-core from
`n`, `f[-3:-1]=12`, `P^n I(f) = c^(n+r+2)`) brute-forced on each table for
`n ≤ 6, r ≤ 2, c ∈ {2,3}` (36 cells).

| id / step | class | where the OR enters, or why it does not | control replay |
|---|---|---|---|
| encoding: pair recurrence `pair_backward` | HOLDS-VERBATIM | bijection for every `g`; `pair_inverse_table` is the generic formula instantiated | tables built for 90/150/210 |
| encoding: pin `x(t,-1)=1` | USES-OR | `Rule30AlternatingTraceBridge.lean:191`: "since c_(t+1) = x(t,-1) XOR (c_t OR x(t,1))"; absorption `1 OR r = 1` | 210 pins to 0; 90/150 no pin (derivation, §1) |
| encoding: boundary `B(q)=3-q` | USES-OR | `actual_boundary` applies `pin` twice | 210 gives `q XOR 2`; 90/150 none |
| encoding: binary guard | USES-OR | `actual_endpoint_binary` rewrites `xor (x_(-2)) (x_(-1) \|\| x_0)` using the pin | 210 endpoint in `{0,3}` |
| encoding: hard-core (no `11`) | USES-OR | `right_no11`: `simp [hc0,hr0]` closes `xor 0 (1 \|\| x_2) = 1` | none of 90/150/210 forces it |
| encoding: finite rank via `front` | HOLDS-VERBATIM | quiescent background only | n/a |
| `r30-sep-open` | UNCLEAR (open target) | statement in table coordinates; its Rule 30 truth is the obligation. The same statement on `phi_g` is not refuted by the replay | RW replay: 0 witnesses on every table, n ≤ 6 |
| `r30-rw-open` | UNCLEAR (open target) | as above | 0 witnesses, all five tables, 36 cells each |
| `d7df0fbadc984af5` (PSI parity integrals) | USES-OR | `RESULTS-PSI-ANCESTRY-LAW.md:66`: `H_u(d) = H(e_u) + (d+u+1) + #{d' : T[u-1][d'] == 0}`; the indicator `[symbol = 0]` is `NOT(hi OR lo)`, the OR's complement; for Rule 90 the flip term would be `[hi = 0]` | not run |
| `r30-formalization-ledger` | HOLDS-VERBATIM (meta) | prioritisation record; no dynamics | n/a |
| `r30-closure-certificate-program` | HOLDS-VERBATIM (meta) | programme statement; no dynamics | n/a |
| `r30-rw-defect-exact-correction` | USES-OR (via table) | `RESULTS-rw-defect-cocycle.md:108-111`: "These follow from the finite symbolic section identities `J(22122)=22101`, `M_22122=BC⁴`, ..., `M_02=BC`"; these are Rule 30 section-machine constants | `02R_2^3` correction fails on 90, 150, 210, 210d at `v = ""` |
| `r30-rw-run-erasure-padding` | HOLDS-FOR-SOME | `:41-43`: "each state has section `C` after reading `222`, and `C` fixes the infinite all-`2` word"; a table property | `2212222~2222222@F7`, `22212222~22222222@F8`: hold on 210 (boundary `3-q`), fail on 90, 150, 210d |
| `r30-rw-short-erasure-refuted` | FINITE-ONLY | counterexample `Q=1212121`; reproduced exactly | `22122~22222@F3` fails on every table (empty suffix already separates) |
| `r30-rw-interrupted-defect-absorption` | HOLDS-FOR-SOME | `RESULTS-rw-interrupted-defect-absorption.md:15`: "the pure-2 background is a fixed point of the morph (BOUNDARY[2]=1, PHI[2][1]=2, PHI[1][2]=1 form a 2-cycle)"; table facts shared by 150 but not by 90/210 | `1 2^k 1 ~ 2^(k+1) 1` at k=2,3: holds on 210 and 210d, fails on 90 and 150 |
| `r30-rw-guarded-erasure-sharp-depth` | FINITE-ONLY | bisimulation depths of Rule 30 sections | not run; the underlying identities are classified above |
| `r30-rw-fixed-depth-hankel-c3` | FINITE-ONLY | Hankel ranks of Rule 30 survival | not run (rank census, no all-n claim) |
| `r30-backward-profile-unbounded-periods` | HOLDS-FOR-SOME | `RESULTS-BACKWARD-TAIL-PROFILES.md:46`: "The local table gives `B_P(0)=0` and `B_P(c)=0` for both constants `c=2,3`"; `phi(2,2)=0` on every table, `phi(3,3)=0` on 30 and 90 only | table check: holds for 90; fails at c=3 for 150, 210 |
| `r30-rw-periodic-source-return-certificates` | FINITE-ONLY | eventual-periodicity certificate on Rule 30 sections | not run |
| `r30-rw-small-period-source-filtered-exclusion` | USES-OR | `RESULTS-PERIODIC-SOURCE-INVERSE-ORBIT.md:188-189`: "an actual right trace under center drive `0101...` has no `00000`"; `RESULTS-RIGHT-FILTERED-MORTALITY.md:5-6` proves it for Rule 30 from the local rule; the no-`11` half is `right_no11` above | not run |
| `r30-rw-221-exceptional-inverse-orbit-class` | FINITE-ONLY | exact residue classes of Rule 30 lifts | not run |
| `r30-carry-signature-driven-rule30-identity` | USES-OR | `signature-wall-audit/RESULTS.md:10`: `H_c(S) = (S >> 1) XOR (S OR (S << 1))`; the OR is the rule itself | n/a |
| `r30-lean-rw-implies-sep` | USES-OR (via guard + table) | `RESULTS-formalize-the-reduction-chain.md:306-310`: "Since an occurrence of `1` in a hard-core word must be followed by `2`, the endpoint is all twos ... But `I(2^infinity)=(12)^infinity`"; the no-`11` guard is `right_no11` and `I(2^ω)=(12)^ω` needs `phi(2,1)=2, phi(1,2)=1` | `I(2^8)`: 30 and 150 give `(12)^4`; 90 gives `13213213`; 210 gives `13333333` |
| `r30-lean-separator-equivalence` | HOLDS-FOR-SOME | uses `unphi` (row bijection, generic) and the normalisation `3 -> 1` of the specific table; `RESULTS...:327-330` | not run; row bijectivity holds on all tables |
| `r30-lean-sep-implies-pt2` | USES-OR | this is the dictionary: `pin`, `actual_boundary`, `actual_endpoint_binary`, `actual_endpoint_hardcore` (§1) | derivation only; no control admits an alternating-centre row to test on (PT2 replay below) |
| `r30-rw-leading-flip-lemma` (`122r ~ 222r`) | HOLDS-FOR-SOME | `keep-the-real-constraints...:54-55`: "The local fact `B.22 = C.22 = C`" (Rule 30 section constants) | `122~222@F3`: holds on 210, fails on 90, 150, 210d |
| `sess-rewrite-122` | HOLDS-FOR-SOME | same identity | as above |
| `sess-rewrite-2122` | USES-OR (via table) | `RESULTS-ENDPOINT-SECTION-MACHINE.md:11`, section-machine proof | `2122~2222@F3` fails on 90, 150, 210, 210d at `v = ""` |
| `sess-rewrite-22122-fails` | FINITE-ONLY | counterexample | fails on every table |
| `r30-rw-interrupted-runs-open` | UNCLEAR (open) | open sub-obligation | n/a |
| `r30-lean-bwh-implies-rw` | HOLDS-VERBATIM | a case split on `n < 7` between two hypotheses; `Rule30WedgeBridge.lean:196-201` uses no table entry | n/a |
| `r30-rw-hardcore-no-witness-n21` | FINITE-ONLY | Rule 30 census | RW replay 0 witnesses on every control, n ≤ 6 |
| `r30-rw-periodic-source-unfiltered-control` | FINITE-ONLY | counterexamples to a broader conjecture | not run |
| `c3950204cbe085dc` (scale-placement) | HOLDS-FOR-SOME | uses `P^n I(σ^n e) = σ^(2n) I(e)` (`rotated_peel`, generic) and the `12` pull as the witness shape (table-specific) | not run |
| route `known`: `F^3(22122v)=02R_2^3(v)` etc. | as `r30-rw-defect-exact-correction`, `r30-rw-run-erasure-padding` | | |
| route `known`: `1 2^k 1 v ~ 2^(k+1) 1 v` for `k ≥ 2` | as `r30-rw-interrupted-defect-absorption` | | |

Counts over the 34 rows: HOLDS-VERBATIM 5, HOLDS-FOR-SOME 7, USES-OR 11, FINITE-ONLY 8,
UNCLEAR (open targets) 3; the two `known` rows are aliases and are not counted.

## 3. Control replays run

1. Identity replay (`sep_control_replay.py`, `identity_replays`): eight identities from the
   defect-cocycle, section-machine and interrupted-absorption reports on tables 30, 90,
   150, 210, 210d, all suffixes of length ≤ 6. Rule 30: every published identity holds
   and the published refutation fails, as documented. Rule 90 and 150: every identity
   fails, most already at the empty or one-symbol suffix. Rule 210 with boundary `3-q`:
   `122~222`, the `F^7`/`F^8` padded erasures and the `k ≥ 2` absorptions hold;
   `2122~2222` and the `02R_2^3` correction fail. Rule 210 with its own derived boundary:
   only the `k ≥ 2` absorptions hold.
2. RW replay (`rw_replays`): 0 witnesses in all 36 cells on all five tables (n ≤ 6).
   Runtime 390 s total, single process.
3. PT2 replay (`pt2`): finite rows of support width ≤ 14, every offset, checked for a
   nonconstant period-two centre over 64 steps under Rules 90, 150, 210 and 30: 0 survivors
   on each rule. For Rule 90 this is also a proof: the singleton row at time `2^k` is two
   ones at `±2^k`, so `c(2^k) = c(2^k + 1) = 0` once `2^k` exceeds the support radius.

## 4. OR entry point

The first step of the route's intended chain (PT2 counterexample => hard-core endpoint
=> ... => `O_c ∩ I(HC_ω) ≠ ∅`) that is USES-OR is the very first arrow: the
diagram-to-endpoint dictionary, record `r30-lean-sep-implies-pt2`, at the pin lemma
`Rule30AlternatingTraceBridge.lean:191` ("c_(t+1) = x(t,-1) XOR (c_t OR x(t,1))") and its
consequences `actual_boundary`, `actual_endpoint_binary`, `actual_endpoint_hardcore` in
`Rule30SEPToPeriodTwo.lean`. Every object the open obligation is stated in (the source
alphabet `{1,2}`, the no-`11` language, the boundary `3-q`, the table `phi`) is fixed there.

Downstream of that dictionary, the chain RW -> SEP and the rewrite identities are
computations inside the Rule 30 table. They are not column-blind in the literal sense
(most fail on the control tables), but the failures are table mismatches, not a second
use of the OR: the same argument shape (section machine, `J`-coordinates, bisimulation)
applies to any `phi_g`, with different constants and different surviving identities.

Two cautions on the filter's leverage for this route:

- The RW predicate transported to the control tables has no witness to `n = 6` on any of
  them. Nothing in the replay shows that SEP or RW *fails* for a control table, so a
  proof of RW/SEP that used only the section-machine structure and no further property
  of `phi_30` would not be excluded by this filter. The OR has already been spent in the
  dictionary; the abstract separator may be true for every `g`.
- The rung this route unlocks, nonconstant period-two exclusion, is not itself false for
  the controls: the replay finds no alternating-centre finite row under 90, 150 or 210,
  and for Rule 90 it is provably impossible. The controls' P1 fails at the *constant*
  trace (the singleton's centre is constant from time 1 under 90 and 210, from time 0
  under 150), which the capsule (`PROOF-STATE-CAPSULE.md:29`) records as already excluded
  for Rule 30. That constant-trace exclusion, not this route, is the rung the filter
  bites on for P1, and its Rule 30 proof is where the OR must appear for the periodic
  programme as a whole.

## 5. Verdict

OR ENTERS AT the diagram-to-endpoint dictionary (`r30-lean-sep-implies-pt2`, pin lemma
`Rule30AlternatingTraceBridge.lean:191`, guards `right_no11` / `actual_endpoint_binary` /
`actual_boundary` in `Rule30SEPToPeriodTwo.lean`). Everything the route lists as support
is either column-blind (pair recurrence, finite rank, the `n < 7` case split), a finite
Rule 30 census, or a computation inside the Rule 30 table whose control analogue simply
has different constants. The open obligation SEP/RW sits entirely after the entry point
and is stated in coordinates already specialised to Rule 30; the filter cannot tell
whether a candidate SEP argument is "using the OR" because the OR is baked into the
alphabet, the boundary and the guards before SEP is even stated. A candidate for SEP
therefore need not exhibit a second OR step; what it must do is use at least one
property of `phi_30` or of the `{1,2}`/no-`11` language that a generic left-permutive
table lacks, and the replay identifies which published identities are of that kind
(`2122~2222`, the `02R_2^3` correction, `I(2^ω) = (12)^ω` jointly with no-`11`) and
which survive on Rule 210 (`122~222`, the `F^7`/`F^8` erasures, the `k ≥ 2` absorption).
