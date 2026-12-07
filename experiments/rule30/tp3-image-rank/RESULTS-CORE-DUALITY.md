# Constructive signature-image entry and exact finite-core duality

Date: 2026-09-27. **Written all-length proof with complete local controls.**
Every finite nonnegative integer in the controlled signature dynamics
enters the finite-core signature image after at most its initial binary
length, under every boundary history. Thus all-integer and all-finite-core
mortality are equivalent for each periodic drive and starting phase.
The strict time-zero signature-image restriction does not provide an
immortal out-of-image exception.

Reversing a finite generator word also conjugates the zero-tail dual to three
successive quotient-core steps for the `011` schedule, with both pins
retained. This identifies their domains and complete-macro lifetimes.
It does not identify arbitrary finite cores with cores reachable at an
actual finite-left knee, and does not prove period-three exclusion.

## Definitions and statement

Words use the alphabet `{0,1,2}`. Quotient cores are read deep to shallow,
as in the [active-core reduction](../../../docs/rule30/RESULTS-other/RESULTS-period3-active-core.md).
Write `J` for word reversal. Let `E` be the boundary-free core scan:
starting with carry zero, on letter `a` emit `2` if the carry is one,
and otherwise emit `[a=2]`; then toggle the carry iff `a!=0`.
Write `p(w)` for the parity of the number of nonzero letters.

An unnormalized core step with center bit `c` appends

```text
Q_c(w) = E(w) b,          b=2 if p(w)=1, otherwise b=c.
```

At a center-one phase, the step is allowed only when
`p(w)=1 XOR c_next`. Let `M` be the partial composition of the three raw
steps for `011`, starting at phase zero. Its first step is free; its
second and third steps require parity zero and one respectively.

The inverse carry generators are denoted `h_0,h_1,h_2`. A word acts
chronologically, so `h_(uv)=h_v o h_u`. The dual accepts branch `d` iff
its three-bit action takes `B_d` to zero, where

```text
B_0=000, B_1=111,          P_0=200, P_1=202,
D(u)=P_d (u|B_d).
```

Here `u|B_d` is the section word in the retained
[`period3_011_zero_tail_dual.py`](../period3_011_zero_tail_dual.py).
At most one branch accepts because the action permutes three-bit words.

**Theorem.** For every finite word `u`, including the empty word,

```text
D(u) is defined  iff  M(J(u)) is defined,
J(D(u)) = M(J(u)) whenever defined.                         (1)
```

Let `N_R` delete trailing dual zeros and `N_L` delete leading core zeros.
Reversal also conjugates `N_R o D` to the three-step core map with
normalization after each step. Thus the number of successful dual steps
equals the number of complete successful `011` macros, including an
infinite lifetime.

## The inverse cascade reads the reversed word

Let `g_a=h_a^(-1)` be the forward carry generator. On one input carry bit
`x`, it emits `x XOR [a!=0]`, and its next letter is `2` if `x=1`,
otherwise `[a=2]`. Hence the forward and inverse generators have sections

| Letter | Forward sections at inputs 0,1 | Inverse sections at inputs 0,1 |
| --- | --- | --- |
| 0 | `(0,2)` | `(0,2)` |
| 1 | `(0,2)` | `(2,0)` |
| 2 | `(1,2)` | `(2,1)` |

Their root flips are respectively `0,1,1`. The inverse sections are taken
at the corresponding output bit, so the table proves `h_a=g_a^(-1)`.
At three-bit depth, if `g_a` takes carry vector `q` to `q'` with section
letter `s`, then `h_a` takes `q'` back to `q` with the same section label
`s`, now denoting the inverse generator.

For `w=a_1...a_m`, run the three-layer carry cascade from `000` through
these letters. Its final vector is

```text
(p(w), p(E(w)), p(E²(w))),
```

and its section word is exactly `E³(w)`. This is just the three coupled
interior scans: the carry at layer `j` records the parity of the first
`j`-times-transformed word, and the final emitted letters form the next
interior transform.

Starting at that final vector, the inverse cascade through
`u=J(w)` retraces every letter transition in reverse order. It returns to
`000` and emits `J(E³(w))`. The argument covers every finite word length;
it does not use a finite-prefix agreement hypothesis.

## Both pins force the exact branch cylinder

Put `p=p(w)`, `r=p(E(w))`, and `s=p(E²(w))`. The first, free step
appends `2p`. The parity at the next step is `r XOR p`, so the phase-one
pin is equivalent to `r=p`.

Under that equality, processing the first boundary letter in the next
scan emits `2p`. The second step appends `1`. The resulting phase-two
parity is `s XOR p XOR 1`; its required value one is equivalent to `s=p`.
Consequently the complete macro is defined exactly when

```text
(p,r,s)=(d,d,d),          d in {0,1}.                       (2)
```

During the final scan, the first appended boundary emits `2d` and leaves
carry zero; the second boundary emits zero and leaves carry one; the last
boundary is therefore `2`. Thus

```text
M(w)=E³(w) (2d,0,2).                                      (3)
```

By the inverse-cascade identity, condition (2) holds iff `h_u` takes
`B_d` to `000`, precisely the dual guard. Its section is `J(E³(w))`,
and `J(P_d)=(2d,0,2)`. Reversing the dual successor proves (1).

Leading core zeros remain zero under `E`, do not change any parity, and
leave boundary appends unchanged. Removing them after each step therefore
has the same result and domain as removing them only after the complete
macro. Reversal takes those leading zeros to trailing dual zeros. This
proves the normalized conjugacy, including empty-word cases. Iteration
then proves the asserted lifetime equality.

## The signature identity has no additional finite-core relaxation

The retained signature is
`S(w)=sum_(j>=0) p(E^j(w))*2^j`. Its finite support and its carry-cascade
interpretation are already proved in the active-core reduction. Since
appending letter `a` acts by `g_a`, chronological composition gives

```text
S(J(u)) = h_u^(-1)(0) =: I(u).                            (4)
```

In particular `I(u)` is a nonnegative integer for every finite inverse
word, and every finite quotient-core signature occurs this way. This is
not a claim that every nonnegative integer is a signature: the retained
[signature-wall audit](../signature-wall-audit/RESULTS.md) excludes `2`
and exhibits noninjectivity of the signature map on words.

The integer macro is defined exactly on the two cylinders
`x mod 8 in {0,7}`. On the cylinder `B_d`, it is

```text
M_S(x) = h_(P_d)^(-1)((x-B_d)/8).
```

Equation (1), or cancellation in the section identity, yields

```text
I(D(u)) = M_S(I(u)),                                      (5)
```

with equality of domains. There is no need to assume that an inverse
generator preserves arbitrary nonnegative integers; the particular
inverse-word value in (4) is finite because it is a finite core signature.
The word conjugacy is stronger than (5), since signatures need not identify
their representing words uniquely.

## Every finite integer enters the signature image

**Finite-entry theorem.** Let `x_0` be any nonnegative integer and let
`c_0,c_1,...` be any boundary-bit history. Define the free controlled orbit
by `x_(t+1)=H_(c_t)(x_t)`, using the exact map from the
[signature-wall audit](../signature-wall-audit/RESULTS.md):

```text
H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR (c*(1-(x AND 1))).
```

For every `t>=bit_length(x_0)`, there is an explicitly constructed
inverse-generator word `u_t` of length `t` such that

```text
x_t = h_(u_t)^(-1)(0) = S(J(u_t)).                         (6)
```

For `x_0=0`, the entry statement already holds at `t=0`, with the empty
word. Normalizing `J(u_t)` gives a core of length at most `t`.

**Direct finite-integer proof.** For a forward-generator word `w`, let
`g_w` act chronologically. Construct `w_0=empty` while maintaining

```text
x_t=g_(w_t)(x_0>>t),          |w_t|=t.
```

Let `a_t=(x_0>>t) AND 1`, and let `(p_t,s_t)` be the one-bit output
and section word of `g_(w_t)` on input `a_t`. Then

```text
x_t=p_t+2g_(s_t)(x_0>>(t+1)).
```

Taking `b_t=2` if `p_t=1`, otherwise `b_t=c_t`, the exact controlled
update gives `x_(t+1)=g_(b_t)(x_t>>1)`. Therefore the induction continues
with `w_(t+1)=s_t b_t`. Sections preserve length. Once
`t>=bit_length(x_0)`, the remaining input is zero and
`x_t=g_(w_t)(0)=S(w_t)`, proving finite entry using ordinary integers
alone. The inverse word in (6) is `u_t=J(w_t)`.

**Constructive inverse form.** Put `p_t=x_t AND 1`, and let `b_t=2` if
`p_t=1`, otherwise `b_t=c_t`. The retained generator formula gives

```text
x_(t+1)=g_(b_t)(x_t>>1),
x_t=p_t+2h_(b_t)(x_(t+1)).                                (7)
```

The inverse generators act on 2-adic integers; they need not preserve
ordinary nonnegative integers. All subsequent equalities are exact in
the 2-adic integers, and each `x_t` is an ordinary nonnegative integer.

Construct `u_0=empty` and `r_0=0`. Suppose `u_t` is constructed. Let
`q_t` be the one-bit output of `h_(u_t)` at input `p_t`, and let
`v_t=u_t|p_t` be its one-bit section word. Set

```text
u_(t+1)=b_t v_t,
r_(t+1)=r_t+2^t q_t.                                     (8)
```

Sections preserve word length, so `|u_t|=t` and `0<=r_t<2^t`.
The section identity and chronological convention give

```text
h_(u_t)(p_t+2h_(b_t)(z))
    =q_t+2h_(v_t)(h_(b_t)(z))
    =q_t+2h_(b_t v_t)(z).
```

Induction in (7) therefore proves the exact invariant

```text
x_0=r_t+2^t h_(u_t)(x_t).                                 (9)
```

If `t>=bit_length(x_0)`, then `0<=x_0<2^t`. Reducing (9) modulo `2^t`
and using the same bound on `r_t` gives the ordinary integer equality
`r_t=x_0`. Subtracting it from (9) gives `h_(u_t)(x_t)=0`. Inverting
the automorphism and using (4) proves (6). No finite-prefix agreement is
substituted for equality: the residual inverse action is exactly zero.

The finite-core signature image is invariant under both maps `H_0,H_1`,
by the retained core semiconjugacy. The theorem hence gives constructive
entry and permanence. With pins imposed, either a pin fails before the
entry time or the surviving orbit obeys precisely the same proof.

**Periodic mortality corollary.** Fix any periodic boundary schedule of
period `p>=1`, with the Rule 30 parity pins defined above, and any starting
phase. Every nonnegative integer dies
under this schedule if and only if every finite-core signature dies under
the same schedule and phase. One direction follows from inclusion. In
the other direction, advance a putative immortal integer orbit by

```text
n=p*ceil(bit_length(x_0)/p)
```

steps. Its phase is unchanged and its state is a finite-core signature
by (6), contradicting finite-core mortality. The same argument works
for all phases at once. It does not assert a uniform lifetime bound or
identify the two initial domains at time zero.

In particular, the retained exclusion of integer `2` from the initial
signature image remains correct, but cannot supply an immortal integer
orbit outside all finite-core orbits. This corrects the earlier domain
comparison in the signature-wall report. Actual finite-left knee
reachability is a further restriction and is not established here.

## Exact reduction to full coding-origin words for 011

The same composition argument supplies a sharper `011` statement. Define
the total, unguarded maps

```text
Theta_d(u)=P_d (u|B_d),
Psi_d(z)=B_d+8h_(P_d)(z).
```

For a branch word `v=(v_0,...,v_(K-1))`, start with the empty word and
apply the `Theta` maps in that chronological order; denote the result
by `R(v)`. Its length is `3K`. If `q_j` is the three-bit output at the
`j`th step, put `r(v)=sum_j q_j 8^j`. Repeated section composition gives
the identity on all 2-adic integers

```text
Psi_(v_0) o ... o Psi_(v_(K-1))(z)
    =r(v)+8^K h_(R(v))(z),          0<=r(v)<8^K.           (10)
```

This construction does not impose zero-output guards on `R(v)`.
Let `u` be any finite dual word, and choose `K` with `I(u)<8^K`.
If `u` survives `K` accepted transitions with branch history `v`, the
inverse macro identities and (10) give

```text
I(u)=r(v)+8^K h_(R(v))(I(D^K(u))).
```

Reduction modulo `8^K` gives `r(v)=I(u)`, and exact cancellation gives

```text
I(D^K(u))=I(R(v)).                                       (11)
```

The signature determines the complete macro domain, branch and next
signature. Thus (11) identifies every later accepted branch and the
rejection time, not merely a bounded prefix. Writing `tau` for the
number of successful transitions, including infinity, yields

```text
tau(u)=K+tau(R(v)) if u survives K transitions;
tau(u)<K otherwise.                                     (12)
```

A word of length `L` has `I(u)<2^(2L)`, so
`K=ceil(2L/3)` suffices; a sharper choice is
`ceil(bit_length(I(u))/3)`. At zero signature `K=0` is allowed.
Consequently, with `R_K={R(v):v in {0,1}^K}`,

```text
tau(u)<=K+max_(w in R_K) tau(w),   |R_K|<=2^K.             (13)
```

Mortality on all finite dual words is therefore equivalent to mortality
on the union of these full coding-origin sets. These sets are generated
without zero guards and are not asserted to be actual knee-reachable.
The theorem leaves mortality for arbitrary `K` open.

**Control against a constant-two bound.** The full coding-origin word
`R(1^7)=202221021200202221021` has exactly three successful dual
transitions, with branches `101`. The next two branch-input action
outputs are `(2,1)`, so the fourth transition fails. The self-contained
[checker](origin_b2_control.py) and its
[receipt](origin_b2_control_verification.json) verify the construction,
all four guard pairs and the independent integer signature evolution.
This refutes `tau(R(v))<=2`; it does not refute the existence of some
larger finite uniform bound or a depth-dependent bound. No such bound
follows from (11)--(13).

## Transferred results and the remaining domain distinction

Mortality of every finite zero-tail-dual word is equivalent to mortality
of every finite quotient core under phase-zero `011` macros. The other
two starting phases reduce to phase zero after at most two successful
steps. This is an equivalence of the two finite-word mortality problems,
not an equivalence with period-three exclusion in Rule 30.

The [unconditional image theorem](../tp3-ordered-language/RESULTS.md)
states `D(W) subset L_P`, where `W` is the set of all finite words.
Hence every raw core surviving one macro lies in `J(L_P)`. If
`X_0=L_P` and `X_(k+1)=D(X_k)`, a raw core surviving `k+1` macros lies
in `J(X_k)`. These statements retain raw zero padding; normalized cores
have the corresponding representatives. This is exact finite-word
information, not a truncation or a signature-image approximation.

The retained realization of every finite dual branch history, including
exact finite termination, transfers to finite quotient cores with the
same complete-macro history and lifetime. It still supplies different
initial cores for different histories, not one immortal finite core.

Actual knee reachability remains separate. The active-core model permits
arbitrary finite quotient words; it does not assert that each such word
occurs at the knee of a valid finite-left Rule 30 diagram with the proposed
center trace. Therefore mortality of all these cores remains sufficient
for the relevant period-three exclusion, while an immortal arbitrary core
would require a reachability argument before contradicting that exclusion.
The theorems remove the distinctions between inverse-word,
arbitrary-core, and all-integer mortality, and reduce the first two to
full coding-origin mortality. They do not remove knee reachability or
prove any of these mortality claims.

## Verification

The [checker](verify_core_duality.py) verifies all 24 single-letter
three-bit inverse/section identities and all eight boundary-flush states.
These complete local checks support the all-length written proof. It also
compares the literal retained dual with the raw and retained normalized
core implementations on 121 short words, of which 31 accept a macro.
Those word checks are implementation controls, not the source of the
unbounded quantifier. Wrong reversal, a changed branch prefix, and omission
of the final pin are each rejected. The
[receipt](core_duality_verification.json) includes the local tables,
dependency hashes, controls and checker hash.

The separately implemented
[coding and entry checker](verify_coding_origin_independent.py) checks the
constructive recurrences, exact tail-signature equality and both empty
cases, with explicit wrong-orientation and time-zero-image controls.
Its [receipt](coding_origin_independent_verification.json) records the
finite control counts and source hashes. The arbitrary-time and
arbitrary-boundary quantifiers come from the written inductions (9) and
(10), not from these finite controls. The coding-origin and inverse proofs remain written;
the direct finite-entry proof is now Lean-checked as recorded below.

```sh
uv run --no-project python experiments/rule30/tp3-image-rank/verify_core_duality.py
uv run --no-project python experiments/rule30/tp3-image-rank/verify_coding_origin_independent.py
```

## Appendix: pin forcing and arithmetic-progression zeros

**Pin-conditioned forcing identity.** Let `low(x)=x mod 2`, let
`x_(t+1)=H_(c_t)(x_t)`, and retain the pin
`c_t=1 => low(x_t)=1-c_(t+1)`. Every accepted step satisfies

```text
x_(t+1)=H_0(x_t) XOR (c_t c_(t+1)).                     (A1)
```

Indeed, the boundary correction in `H_(c_t)` is
`c_t(1-low(x_t))`. It is zero when `c_t=0`; when `c_t=1`,
the pin makes it `c_(t+1)`. Conversely, evolution by (A1) together
with the same pins gives exactly the original controlled evolution.
The pins cannot be omitted: at `x=0,c_t=1,c_(t+1)=0`, the actual
next state is one whereas the right side of (A1) is zero.

Thus a schedule with no adjacent ones has accepted dynamics given by
the single autonomous map `H_0`. Its one positions only test whether
the current state is odd. Schedules containing `11` retain the
prescribed periodic forcing `c_t c_(t+1)` in (A1).

**Arithmetic-progression equivalence.** The following statements are
equivalent:

1. Every finite initial integer has finite pin lifetime under every
   nonzero periodic boundary word with no adjacent ones, at every phase.
2. For every `x>=0`, `p>=2` and `0<=r<p`, there is `m>=0` such that
   `low(H_0^(mp+r)(x))=0`.
3. For every such `x,p,r`, there are infinitely many such `m`.

For (1) implies (2), prescribe the isolated-one schedule
`c_t=1` exactly when `t=r mod p`. It has no adjacent ones. If all
the indicated samples were one, (A1) and the pins would give an
infinite accepted trajectory. For (2) implies (1), choose any one
residue of the prescribed periodic word. At the zero sample supplied
by (2), its pin fails. For (2) implies (3), apply (2) to the finite
integer `H_0^(Mp)(x)` for every `M>=0`. The resulting zero has index
`(M+m)p+r` in the original trajectory. The converse is immediate.

An arbitrary onset is absorbed into the finite state at that onset.
The finite-image-entry theorem above permits the same mortality target
to be restricted to finite-core signatures; it does not prove any of
these equivalent statements. One zero in each progression suffices:
normality, a positive zero density, and long consecutive zero runs are
unnecessary stronger targets. The period-two case is already the
retained [forward boundary obligation](../p1-period2-invariant/RESULTS-FORWARD-BOUNDARY-CENSUS.md),
whose uniform mortality is open. The equivalence does not handle a
periodic word containing `11`, nor does it establish full right-half
compatibility for a surviving pin trajectory.

### Why the right-half sample decoder does not supply this bridge

**Scope corollary of the retained triangular trace bijection.** No
fixed finite anticipation recovers the time-zero parity of a finite
`H_0` input from its odd-time samples. The
[retained full-shift conjugacy](../p1-period2-invariant/r-structure/theory-s3/refute-knot-theory.md)
proves this directly. In the present bit convention,

```text
low(H_0^t(x))=bit_t(x) XOR f_t(bit_0(x),...,bit_(t-1)(x)). (A2)
```

The extreme initial bit enters along the unique left-permutive
characteristic. Hence the first `N` trace bits are a triangular
bijection of the first `N` initial bits. Two length-`N` trace words
with identical odd positions and opposite first bits are realized by
two finite integers after setting all higher initial bits to zero.
This is a consequence of the retained theorem, not a new independent
obstruction or an infinite-trace collision between finite inputs.

**Explicit all-length control from the retained torus.** The
[seven-site, four-time torus](../../../docs/rule30/RESULTS-other/RESULTS-ladder-rung2-periodic-realizability.md)
has center `0101`, right neighbor `1100` and left neighbor `0111`.
Its columns, starting at zero and proceeding leftward, are

```text
0101, 0111, 1001, 1100, 0100, 0100, 1100.
```

All 28 cells obey Rule 30 cyclically. Its left rows at times zero
and two, written nearest cell first, are

```text
a=(0110010)^infinity,       b=(1000000)^infinity.
```

Both left halves also evolve under the constant-zero boundary: the
alternating boundary differs from zero only at odd times, when the
adjacent left cell is one and the OR erases that difference. Their
adjacent traces under `H_0` are respectively `(0111)^infinity` and
`(1101)^infinity`. Thus both have every odd sample one and their
time-zero bits differ. These periodic left rows are infinite.

For any `R>=0`, truncate each row after `N=2R+2` cells and fill the
remaining cells with zeros, obtaining finite integers `a_N,b_N`.
Radius-one causality preserves their adjacent traces through time
`N-1`. Consequently

```text
low(a_N)=0,                 low(b_N)=1,
low(H_0^(2j+1)(a_N))=low(H_0^(2j+1)(b_N))=1,  0<=j<=R.  (A3)
```

The original torus also has lag-two left-column defect `1010`:
the defect vanishes at every pinned one phase but persists at every
zero phase. Thus phase-only zero propagation cannot force the whole
left column to inherit the center period. The finite truncations
preserve any specified finite observation window; they do not supply
one fixed finite immortal input.

The [anticipation-three decoder](../sampled-trace-reconstruction/RESULTS.md)
and the [odd/even period-preservation theorem](../odd-sample-gap-rank/RESULTS-PERIOD-PRESERVATION.md)
concern the driven **right** half-line. Their orientation and local
OR identities differ from those of `H_0` on the left. Equations
(A2)--(A3) prevent transplanting a finite-anticipation decoder to this
domain. They leave open a nonlocal argument using finite initial
support. Ordinary aperiodicity of the entire left-column trace does
not imply the arithmetic-progression zero property.

### Appendix verification and remaining obligation

The [independent checker](verify_pin_forcing_appendix.py) compares the
packed kernel with the numerical Rule 30 table, checks all admitted
local feedback cases and the failing unpinned control, verifies the
complete torus and its zero-wall realization, and checks four finite
truncation examples and small triangular-prefix bijections. The
[receipt](pin_forcing_appendix_verification.json) records the exact
counts, source hashes and checker hash. The arbitrary-period
equivalence and all-`R` statement (A3) follow from the written proofs,
not from the finite control horizons.

```sh
uv run --no-project python experiments/rule30/tp3-image-rank/verify_pin_forcing_appendix.py
```

The precise open lemma is statement (2): every arithmetic progression
of every finite `H_0` orbit's parity contains a zero. A proof would
exclude all periodic no-11 pin schedules, including alternating
schedules. No such zero theorem, original-width rank, or mortality
bound is established here. Periods containing `11` additionally require
control of the forcing in (A1). None of these statements closes P1,
P2, P3, or a period-three mortality node.

## Lean verification of constructive finite entry

The direct finite-entry theorem is kernel-checked in
[FiniteSignatureEntry.lean](FiniteSignatureEntry.lean), using the unchanged
[SignatureWall.lean](../signature-wall-audit/SignatureWall.lean) dependency.
`orbit_factorization` proves the exact word action on the unconsumed initial
stream for every boundary history. `signature_is_cascade` identifies that
word's action on zero with the successive interior-scan parity signature.
`finite_stream_entry` proves entry at every time at least a supplied zero-tail
bound. `finite_integer_entry` instantiates the result with `Nat.testBit x`
and the canonical binary length, including the empty input at time zero.
The conclusions are equalities of whole streams and construct a word of
length exactly the elapsed time.

The [replay checker](verify_finite_signature_entry.py) compiles the dependency
in an isolated temporary directory, checks the new file with Lean 4.33.1,
and rejects a mutation reversing the core update. The
[receipt](finite_signature_entry_lean_verification.json) records the hashes,
theorem output and absence of admissions. The main theorems use only
`propext` and `Quot.sound`. Explicit checked controls reject wrong word
order and the particular constructed core identity before the bit-length bound.

The formal orbit uses the exact Rule 30 wall map on bit streams. Its
separate packed natural-number bitwise formula remains a written identity.
The periodic mortality corollary, 011 reversal and coding-origin reductions,
and pin-forcing/AP-zero appendix remain written proofs. No mortality premise
or prize conclusion is formalized by this entry theorem.

```sh
uv run --no-project python experiments/rule30/tp3-image-rank/verify_finite_signature_entry.py
```
