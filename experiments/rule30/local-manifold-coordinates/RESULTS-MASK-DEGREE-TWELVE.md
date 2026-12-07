# Depth-twelve quartic audit

Date: 2026-09-26.

## 1. Registered test and scope

Test the specified center `C0...C11=011001001001`, completing it with
`C12=0`, and the sixteen masks

```text
Z0...Z11 = (a,0,0,b,1,0,0,c,0,0,d,0).
```

For each corner, solve for a finite right seed in positions `1..12`.
Replay every satisfying witness as a full finite row with the numerical
Rule 30 truth table. Compute the formal inverse-reconstruction value
at all sixteen corners as a separate diagnostic. Only when all corners
are realized does their odd output parity certify an essential quartic.
The value of `C12` changes only the additive constant in `A12(0)`, so it
cannot change four-cube parity.

This is a new fixed-cube realizability test, not a census or a rerun of a
retained test. A missing corner or even parity on this cube does not
give a uniform cubic bound at twelve. A successful cube would establish
the first quartic depth using the retained bound through eleven, but
would not determine the delay at every higher degree.

The product rule for Boolean polynomials must include overlaps: a cubic
times a quadratic or another cubic can have mask degree four after
idempotence and compatibility reductions. A displayed quartic cannot
be inferred from only the linear-times-cubic and quadratic-times-quadratic
parts. Nor does a depth-nine cubic coefficient necessarily persist
unchanged at depth ten.

**Registered adaptive query.** If the specified cube is not a certificate,
make one general affine four-cube query at depth twelve: sixteen
driven-right cones share thirteen free center bits; their twelve-bit masks
must form an affine image of `{0,1}^4`; their reconstructed outputs must
have odd XOR. Limit the solver to 60 seconds. Replay any SAT witness and
check every mask feature of degree at most three has even parity. An
UNSAT or timeout outcome does not establish a uniform cubic bound on
arbitrary realizable mask sets. Do not enumerate further centers or
repeat the fixed-cube queries.

## 2. The specified cube has two impossible corners

Formal inverse reconstruction on all sixteen binary assignments gives

```text
A12(0) = d + b*d + a*b*c*d.                         (1)
```

The formal sixteen-corner parity is one. However, only fourteen corners
are right-realizable. Exactly these two are impossible:

```text
(a,b,c,d) = (0,0,0,1), (1,0,0,1).                  (2)
```

The other fourteen have explicit finite right seeds in
`mask_degree_twelve_cube.json`. Each was extended by inverse columns to
a finite full row and replayed through time twelve using the numerical
Rule 30 truth table. The thirteen center bits and twelve mask bits agree
in every replay. No output parity over a realized sixteen-corner cube
exists for this candidate: the missing corners cannot be counted.

## 3. A direct boundary proof of the missing corners

Write `r=x_1`, `s=x_2`, `u=x_3`, and `v=x_4` in the driven right half.
Assume the selected center and mask family, with `b=c=0`. In particular,
`r3=0`, `r4=1`, and `r7=0`. From the right-half Rule 30 equations:

```text
r_(t+1) = C_t + (r_t OR s_t),
s_(t+1) = r_t + (s_t OR u_t),
u_(t+1) = s_t + (u_t OR v_t).
```

The forced values are

| Time | r | s | u | Reason |
|---|---|---|---|---|
| 3 | 0 | 1 | free | `C3=0` and `r4=1` force `s3=1` |
| 4 | 1 | 1 | free | `s4=0+(1 OR u3)=1` |
| 5 | 1 | 0 | 1 | `C4=0`; `s5=1+(1 OR u4)=0`; `u5=1` follows below |
| 6 | 0 | 0 | 1 | `C5=1`; `r7=0,C6=0` force `s6=0`, hence `u5=1` and `u6=1` |
| 7 | 0 | 1 | free | `s7=0+(0 OR 1)=1` |
| 8 | 1 | 1 | free | `C7=0` |
| 9 | 0 | 0 | free | `C8=1` |
| 10 | 0 | free | free | `C9=0` |

Since `C10=0`, the last line proves `d=Z10=0`. This is independent of
`a` and of the remaining right context, so it proves both impossibilities
in (2) without relying on an UNSAT solver result.

Consequently the actual masks in the selected family satisfy

```text
(1+b)*(1+c)*d = 0,
abcd = ad + abd + acd.                             (3)
```

The formal quartic in (1) therefore admits the cubic replacement

```text
A12(0) = d + bd + ad + abd + acd                    (4)
```

on this family. Equation (4) is a restricted-family identity, not a
uniform degree bound at twelve. In particular, failure of this proposed
certificate neither proves the quartic delay grows nor excludes a
different depth-twelve quartic witness.

**Uniform gated version.** The proof uses only the center bits from
time 3 through time 10, the anchor `Z4=1`, and the hypotheses `Z3=Z7=0`.
It therefore proves, at every time shift, the actual-mask identity

```text
G_t = (1+C_t)*(1+C_(t+1))*C_(t+2)*(1+C_(t+3))
      *(1+C_(t+4))*C_(t+5)*(1+C_(t+6))*(1+C_(t+7)),

G_t*Z_(t+1)*(1+Z_t)*(1+Z_(t+4))*Z_(t+7) = 0.       (5)
```

The center selector `G_t` specifies the block `00100100`. Earlier
center bits, the remaining right context, and finite origin are
irrelevant to the proof. Taking `t=3` recovers (3) because the selected
cube fixes `Z4=1`. This is a uniform *gated compatibility identity*;
it is not a uniform cubic representation theorem for `A12`.

## 4. General query outcome and remaining scope

The single registered general affine four-cube query returned `unknown`
with reason `timeout` at its 60-second limit. It supplies neither an
essential quartic witness nor a uniform cubic bound. The initial receipt
remains preserved and supplies no negative degree evidence. A separately
registered longer-budget check is below.

The established first-degree depths are still `d2=5`, `d3=9`, and
`d4>=12` if a first quartic exists. The proposed support `03710` is not
excluded at other centers or in other mask families. A degree-four
certificate at twelve, if later found, would determine only `delta4=1`;
it would not prove `delta_j=1` for every `j>=3`.

Artifacts are `mask_degree_twelve_cube.py` and its JSON certificate,
`mask_degree_twelve_general.py` and its timeout receipt, and
`verify_mask_degree_twelve.py` with `mask_degree_twelve_verification.json`.
The last checker independently reconstructs the selected polynomial in
the Boolean ring on `a,b,c,d` and checks its cubic replacement on the
fourteen retained realizable corners, without another solver query.
The written boundary argument proves the impossible corners uniformly
over all right contexts. `mask_degree_twelve_phase_identity.py` and its
JSON receipt cross-check the new gated form (5) on a generic eight-step
cone, returning UNSAT for a violation. No exported solver proof is
claimed. No retained census or earlier established test was rerun.

This refutes the specific sixteen-corner realizability prediction and
provides a new restricted-family compatibility identity. It does not
settle the first essential quartic depth, the finite-origin intersection,
LE, R1, P1, or PSI/BWH+. Spatial mask degree and seed-variable temporal
degree remain separate quantities without an established reduction.

## 5. Extended general-query budget

Retain the initial 60-second receipt unchanged. The same general
depth-twelve affine four-cube formula is assigned a longer 600-second
solver budget, with its result written separately to
`mask_degree_twelve_general_extended.json`. This is an explicitly
authorized continuation of the timed-out query, not a new center census
or a rerun of any established certificate. A timeout remains inconclusive.

**Outcome.** The 600-second query also returned `unknown`, with reason
`timeout`. Both the original and extended receipts are retained. This
does not increase the mathematical lower bound on a first quartic.

## 6. Registered removal of cube-label symmetry

An equivalent query can use a canonical affine origin and ordered
row-reduced basis for the four-dimensional direction space of the mask
cube. The four pivot coordinates are zero in the origin; basis row `j`
is one at pivot `j`, zero at the other pivots, and zero before its own
pivot. Every affine four-dimensional binary subspace has such a labeling.
Relabeling is a bijection of its sixteen masks and preserves output XOR.

The odd-output constraint already excludes lower-rank affine images:
each repeated mask would occur an even number of times and, at a fixed
center, would have the same reconstructed output. Thus canonicalization
loses no possible witness. It removes the `16*15*14*12*8 = 322560`
equivalent choices of origin and ordered basis per full-rank cube.

One 120-second query with this canonical encoding is registered as a
solver improvement for the same existential question, not a new center
search or new mathematical assumption. Save its result separately as
`mask_degree_twelve_general_canonical.json`. A timeout is still
inconclusive; even UNSAT would exclude this affine-cube witness class,
not by itself establish a cubic representation on every realizable mask.

**Outcome.** The canonical query returned `unsat` within its assigned
budget. The equivalence argument above justifies the removal of labeling
symmetries; the solver result is a reported UNSAT result for the affine
four-cube witness class. No exported solver proof or proof-assistant
verification is claimed.

The new encoding was checked against two positive controls, both SAT:
the retained essential cubic cube, relabeled into its canonical form,
and a synthetic full-rank affine four-cube. The synthetic control checks
the labeling constraints only and does not assert Rule 30 realizability.
No old cube search was rerun. `verify_mask_cube_canonical.py` and
`mask_cube_canonical_verification.json` retain these controls.

Absence of an affine four-cube with odd output is weaker than existence
of a cubic formula on an arbitrary restricted set of realizable masks.
A degree obstruction on such a set may need a parity dependency not
supported on an affine cube. Consequently the first essential quartic
depth and a uniform cubic bound at twelve remain unresolved despite
this stronger negative search result.

## 7. Subsequent complete cubic-span certificate

The [exact cubic-span calculation](RESULTS-MASK-CUBIC-SPAN.md) closes the
remaining degree question at depth twelve. It checks all 4096 relevant
center prefixes against all 4096 right seed prefixes and supplies a cubic
formula for every center. An independent numerical-Rule-30 checker
verifies the complete certificate, including all 51,886 distinct local
mask cases. Thus no essential quartic occurs at twelve, whether or not
its hypothetical witness is an affine cube. A first essential quartic,
if one exists, must occur at thirteen or later. The solver outcomes above
are retained as earlier, strictly weaker results.
