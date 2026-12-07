# One comoving map behind the P1, P2 and P3 2-adic machines

Date: 2026-09-29. Scope and pre-registered criteria: [SCOPE.md](SCOPE.md).
Computation: [compare_machines.py](compare_machines.py) writes
[machines.json](machines.json); the independent
[verify_machines.py](verify_machines.py) writes
[verification.json](verification.json).

Notation. `sigma(x)=x>>1` deletes the low bit, also on infinite 2-adic
bit strings. `G(x)=x XOR ((x<<1) OR (x<<2))`; `A0=G`, `B0=G XOR 1`,
`C0=G XOR (3-2 low x)` are the P3 generators; `H(x)=(x>>2) XOR ((x>>1) OR x)`
is the P3 core and `Phi(x)=sum_t (H^t x mod 4) 4^t` its itinerary
([itinerary conjugacy](../../../docs/rule30/RESULTS-p3/RESULTS-p3-itinerary-conjugacy.md)).
`H_c(x)=(x>>1) XOR (x OR (x<<1)) XOR c(1-low x)` is the P1 signature map
([core duality](../tp3-image-rank/RESULTS-CORE-DUALITY.md)) and
`(RE)_j=E_j XOR (E_(j-1) OR E_(j-2))` the P2 right-front map
([quarter-wave](../quarter-wave-global-energy/RESULTS.md) section 2).
In the P3 documents `R` denotes `x>>1`; here `R` is the P2 map.

## 1. Proved exact identities

**Three-frame identity.** On all of Z_2,

```
R = G = A0,        H_0 = sigma G,        H = sigma H_0 = sigma^2 G,
H_0(x) = A0(sigma x) for even x,   C0(sigma x) for odd x,
H_1(x) = B0(sigma x) for even x,   C0(sigma x) for odd x.
```

Proof. `(Gx)_j = x_j XOR (x_(j-1) OR x_(j-2))` with zero bits below 0 is the
coordinate definition of `R`. `(sigma G x)_j = x_(j+1) XOR (x_j OR x_(j-1))`
with `x_(-1)=0`, which is `(H_0 x)_j`; one more deletion gives `H`. For the
sections put `s=sigma x`. For `j>=2`, `G(s)_j = x_(j+1) XOR (x_j OR x_(j-1))
= (H_0 x)_j`. At `j=0,1`, `G(s)` has `x_1` and `x_2 XOR x_1` while `H_0 x`
has `x_1 XOR x_0` and `x_2 XOR (x_1 OR x_0)`. The two differ by
`x_0(1+2(1-x_1))`, zero for even x and `3-2 low(s)` for odd x, which is the
`C0` correction. `H_1` adds 1 at even x, turning `A0` into `B0`. QED.

In Rule 30 terms `G` is the rule in the frame moving right with the light
cone, `H_0` is the same rule in the stationary frame with a zero wall,
and `H` is the frame moving left at unit speed. Every component is already
in the tree and is labelled validation here: `R=G` is
r30-ana-comoving-lipschitz-frame; `H=G>>2` is stated in section 1 of the
itinerary document; the section rule is equations (5)-(7) of
[signature-wall-audit](../signature-wall-audit/RESULTS.md), whose carry
generators are `g_0=G`, `g_1=G XOR 1`, `g_2=G XOR 1 XOR 2(1-low z)`, i.e.
literally `A0`, `B0`, `C0` (r30-carry-signature-driven-rule30-identity);
and the two-sided `sigma G` appears in the S3 note
[refute-knot-theory.md](../p1-period2-invariant/r-structure/theory-s3/refute-knot-theory.md).
What the section adds is only the joint statement: the P1 controlled step
`x_(t+1)=g_(b_t)(x_t>>1)`, the P3 generators and core, and the P2
right-front map are one map `G` under three boundary and frame
decorations, with the P1 letters 0, 1, 2 equal to the P3 generators
A0, B0, C0. Checked bit by bit on 4000 random 96-bit samples, with
zero failures (`machines.json`, `identities`).

**Subsystem chain.** For every z in Z_2,

```
G(2z) = 2 G(z),     G(1+2z) = 1 + 2 C0(z),     C0(F z) = F(B0 z),  F(z)=2z+low z.
```

So `G` on the even half is `G`, `G` on the odd half is `C0`, and `B0` is
`C0` restricted to the invariant set `{x_0=x_1}`. Proof: the first is
immediate; for the second, the low bit of `1+2z` is fixed and the bits above
it are `z_(j-1) XOR (z_(j-2) OR z_(j-3))` with `z_(-1)=1`, which is
`C0(z)` shifted up by one (the `3-2 low z` term is exactly the effect of
the extra one below bit 0). The third is P3 identity (2). As a consequence
`G^t(1) = 1 + 2 C0^t(0) = 1 + 2(t mod 2) + 4 B0^t(0)`, so the P2 singleton
orbit `R^t delta_0` and the P3 B zero orbit are the same orbit with the two
edge cells removed; the P3 bound `P_m>=m+1` (r30-p3-autonomous-profile-bound-period)
is a lower bound on the depth-(2m+2) prefix period of the P2 singleton
orbit, whose upper bound `2^(2m+1)` is the P2 divisor fact (the
prefix through depth `j=2m+1`). This is a
restatement of the P3 document's equation (3), not a new theorem.

## 2. Computed and verified: cycle structure of the three bijections

Only `G`, `B0`, `C0` are 1-Lipschitz bijections of Z_2 and induce
permutations of Z/2^m. `H_0` and `H` do not: bit j of `H_0` reads
`x_(j+1)`, bit j of `H` reads `x_(j+2)`, so their residues mod 2^m are not
functions of residues mod 2^m. No cycle type is claimed for them.

**Cycle census of G, B0, C0.** Number of cycles mod 2^m, m=1..20 (full cycle types and orbit-tree hashes in
`machines.json`):

| map | m=1..10 | m=11..20 |
|---|---|---|
| G  | 2 3 5 8 12 18 26 36 50 70 | 102 154 232 346 516 768 1144 1722 2624 4020 |
| B0 | 1 1 1 2 2 2 4 6 12 20 | 26 36 56 82 124 202 324 494 784 1214 |
| C0 | 1 2 3 4 6 8 10 14 20 32 | 52 78 114 170 252 376 578 902 1396 2180 |

The `G` row satisfies `cyc_G(m) = cyc_G(m-1) + cyc_C0(m-1)` at every m<=20,
as the subsystem chain requires. `G` has 768 cycles at m=16, never a single
cycle, consistent with r30-ana-not-anashin-ergodic. The `B0` zero-orbit
periods mod 4^m are 4, 8, 32, 64, 64, 64, 128, 256, 256, 256 for m=1..10,
matching the P3 controls (4, 8, 32) and `P_m>=m+1`.

**Pairwise non-conjugacy.** `G`, `B0`, `C0` are pairwise not topologically
conjugate on Z_2, and in particular admit no 1-Lipschitz bijective
conjugacy. Proof by periodic points, a topological invariant: `G(0)=0`;
`C0` has no fixed point (it flips bit 0) but swaps `-1/3` and `-2/3`
(bit strings `(10)^infinity` and `(01)^infinity`, low bit first; direct
bitwise evaluation); `B0` is a single 8-cycle mod 8, so `B0^n x = x` forces
`8 | n` and `B0` has no point of period 1 or 2. As plain permutations of
Z/2^m the three cycle types also differ pairwise at every m in 2..20
(`B0` and `C0` agree only at m=1, both a 2-cycle); agreement at finite m
would have certified nothing, and none occurs.

The same invariant excludes semiconjugacies. Any map `pi` with
`pi f = g pi` sends a point of period n to a point whose period divides n,
so there is no map, surjective or not, continuous or not, with
`pi G = B0 pi` or `pi G = C0 pi` (image of the fixed point 0) or
`pi C0 = B0 pi` (image of the 2-cycle). In the other direction the
subsystem chain supplies the equivariant injections `B0 -> C0 -> G`.

## 3. Proved: the P1 and P3 expanding maps are conjugate, but never on finite integers

**Itinerary conjugacy of H_0^2 with H.** Let
`Psi_0(x)=sum_t low(H_0^t x) 2^t`. Then `Psi_0` is a bijective isometry of
Z_2 with `Psi_0 H_0 = sigma Psi_0`, and `Theta = Phi^(-1) Psi_0` is an
isometric conjugacy `Theta H_0^2 = H Theta`, `Theta(0)=0`.

Proof. If `x = y mod 2` and their first differing bit is `d>=1`, the first
differing bit of `H_0 x, H_0 y` is `d-1`: that output reads `x_d` exactly
once through XOR and its other inputs agree. Iterating as in equation (4) of
the itinerary document gives `v_2(Psi_0 x - Psi_0 y) = v_2(x-y)`; bijectivity
follows from compatible bijective prefix maps, and `Psi_0 H_0 = sigma Psi_0`
is read off the definition. Since `Phi H = sigma^2 Phi`,
`Theta H_0^2 = Phi^(-1) sigma^2 Psi_0 = H Theta`. QED. The conjugacy is the
generic one for any two expanding maps coded by full shifts (Pivato,
Proposition 2D.1, as cited in the itinerary document); `H_0` itself is not
conjugate to `H` (2-to-1 against 4-to-1). Checked on eight small integers
to 156 bits (`machines.json`, `theta`). The trace conjugacy
`Psi_0 H_0 = sigma Psi_0` on the whole space, and the remark that the
conjugacy class of `H_0` does not determine the countable set
`Psi_0(finite integers)`, are item 1 of the S3 note
[refute-knot-theory.md](../p1-period2-invariant/r-structure/theory-s3/refute-knot-theory.md);
the conjugacy to the P3 core and the following theorem sharpen that remark.

**No conjugacy carries a nonzero finite integer to a finite integer.** For every
homeomorphism `K` of Z_2 with `K H_0^2 = H K`, and every finite integer
`x>0`, `K(x)` is not a finite integer.

Proof. `kappa = Phi K Psi_0^(-1)` is a homeomorphism commuting with
`sigma^2`, so it and its inverse map eventually periodic points to eventually
periodic points. `H` never lengthens a finite integer (bit j of `H x` reads
bits j..j+2), so every finite `H` orbit is eventually periodic and `Phi(N)`
consists of eventually periodic digit strings. If `K(x)` were finite,
`Psi_0(x) = kappa^(-1) Phi(K x)` would be eventually periodic. But
`Psi_0(x)` is column -1 of the zero-wall driven left half-plane with
initial row x, and `x>0` gives the nondegeneracy (ND); Theorem 1 of
c6667219e870b37c (Jen's theorem transferred to the driven half-plane) says
that column is not eventually periodic. QED.

Consequently every P3 statement about finite-width `H` cycles
(r30-p3-triangular-core-power-no-global-period, the `Phi(N)` side) lives on a
set that no conjugacy meets with the image of the AP-zero domain.

## 4. Transfer of P2/P3 prefix-period facts to the AP-zero lemma: refuted as a mechanism

The AP-zero lemma (statement (2) of the CORE-DUALITY appendix) asks, for every
finite `x>=0`, `p>=2`, `0<=r<p`, for some `m` with `low(H_0^(mp+r) x)=0`.

**Diagonal form of the AP-zero samples.** With `E(0)=2x` and
`E(t+1) = G(E(t))` with bits `0..t+1` cleared,
`H_0^t(x) = E(t) >> (t+1)` and `low(H_0^t x) = bit_(t+1)(E(t))`. The AP-zero
samples are therefore diagonal digits of a non-autonomous sequence of
1-Lipschitz maps (`G` followed by a moving mask), exactly the reading that
r30-ana-odometer-diagonal-counterexample shows is not controlled by
fixed-depth orbit data. Proof: the frame moves right with `G` and the zero
wall sits at comoving index `t`; clearing it and everything to its right
changes nothing to its left because Rule 30 reads only one cell to the
right. Checked for all `x<2^10`, `t<60` with zero failures.

**No pointwise or conjugacy transfer carries a P2/P3 prefix-period fact to AP-zero.**
While AP-zero is open no statement can be shown not to imply it in the
logical sense (a true AP-zero is implied by everything). What is proved is
that each available transfer route fails, for three separate reasons:

1. AP-zero is false on Z_2: `Psi_0` is surjective, so `x* = Psi_0^(-1)(-1)`
   has `low(H_0^t x*) = 1` for all t. Every statement valid for all 2-adic
   inputs, including the P2 uniform divisor `2^j` at depth j, the bijectivity
   and prefix periods of `G`, and both itinerary conjugacies, holds for `x*`
   and cannot imply AP-zero. The lemma depends on finiteness of x.
2. The facts that do use finiteness are about `Phi(N)` (finite `H` widths),
   which by section 3 no conjugacy relates to the finite `H_0` inputs.
3. `P_m >= m+1` and the P2 singleton periods concern the single orbit of
   `G^t(1)` at fixed depths; the AP-zero samples are zero-wall diagonal
   digits over all finite inputs. By the odometer counterexample, unbounded
   power-of-two fixed-depth periods are compatible with a diagonal that is
   constantly one (`x -> x-1` from `-1` gives `bit_t(-1-t)=1` for all t).

Kill check (pre-registered). The finite truncations `a_N` of (A3) keep the
odd progression all-one through `j=R` with bit length about `2R+2`; measured,
the first zero on that progression is at `j = 42` for bit length 80 and
between `R+1` and `R+6` throughout `R<=40`. Any transferred conclusion bounding
the first zero uniformly in x is therefore false; a surviving transfer
would have to depend on bit length. None of the P2/P3 facts carries such a
dependence.

**Measured, not evidence of the lemma.** For all `x<2^14`, `2<=p<=5` and every
residue r, a zero sample occurs within horizon 400; the largest first-zero
index `m` over this range is 16 (`p=2,r=0`). The (A3) family shows this
maximum must grow with bit length.

## 5. The bridge lemma of Task D: equivalent to P1 or disconnected from the exclusions

The proposed lemma is: `c` eventually periodic implies that the digits
`digit_(h-1)(B^(h+1+e)(0))` admit a bounded summary, which together with the
P3 finite-state exclusions would convert them into P1.

**Digit-cell identity.** For `h>=1`, the two bits of
`digit_(h-1)(B^(h+1)(0))` are `(c_(2h), s(2h,-1))`, and the two bits of
`digit_(h-1)(B^(h+2)(0))` are `(s(2h+1,+1), c_(2h+1))` (low bit first), where
`s(t,i)` is the singleton cell at position i, time t, and the rule is
`s(t+1,i)=s(t,i-1) XOR (s(t,i) OR s(t,i+1))`.

Proof. `B^L(0)=Phi(B0^L 0)` and `digit_k(Phi y) = H^k(y) mod 4`. By section 1,
`B0^L(0) = sigma^2 G^L(1)`, whose bit j is `s(L, L-2-j)`. `H = sigma^2 G`: the
comoving step `G` is exact at bits `>=2` of a truncated row, and `sigma^2`
deletes the two inexact bits, so if bit j of y is `s(tau, a-j)` then bit j
of `H y` is `s(tau+1, a-1-j)`. After `h-1` steps from `L=h+1+e`, bit j is
`s(2h+e, e-j)`; bits 0 and 1 are cells `e` and `e-1`. QED. This also
reproves r30-p3-actual-b-query-center. Checked against an independent
Rule 30 row engine for all `h<=300` (all 600 digits).

What the four P3 exclusions exclude:

- r30-p3-autonomous-profile-bound-profile: a finite autonomous state,
  uniformly bounded over depth j, reproducing `digit_(j-1)(B^t 0)` for
  **every time t** at that depth. The document's section 3 excludes the
  coupled pairs `t=j+1+e` from its scope.
- r30-p3-finite-dimensional-transport-actual: fixed-dimensional product
  transport reading the last digit of **every actual seed prefix**, again all
  times at each depth.
- r30-p3-itinerary-conjugacy-finite-state: a fixed synchronous finite-state
  transducer computing `Phi` on **all eventually zero inputs**.
- r30-p3-heisenberg-column-profiles-finite-group: a finite-group homomorphic
  annotation obeying one **spatially homogeneous** update/readout contract on
  all actual columns.

All four are unconditional theorems about whole-orbit or whole-map objects;
none concerns the diagonal readout alone.

**Classification of the bridge lemma.** Under each precise reading:

- (a) "bounded summary" = a uniformly bounded autonomous or product or
  group summary of the kind the four records exclude. Its conclusion is
  false unconditionally (for example by `P_m>=m+1`). The lemma then reads
  "c eventually periodic implies a false statement", which is exactly P1.
  Equivalent to P1; proves nothing and converts nothing.
- (b) "bounded summary" = the coupled digit sequence
  `h -> (digit_(h-1)(B^(h+1)0), digit_(h-1)(B^(h+2)0))` is eventually
  periodic. By the digit-cell identity this makes `c`, `s(2h,-1)` and
  `s(2h+1,+1)` eventually periodic. The rule at cell 0,
  `s(t,-1) = c_(t+1) XOR (c_t OR s(t,1))`, then makes `s(t,-1)` eventually
  periodic at odd t as well, so columns 0 and -1 of the singleton diagram
  are both eventually periodic, contradicting Jen's theorem
  (r30-prs-left-finite-adjacent-period-obstruction, c6667219e870b37c). The
  conclusion is again false unconditionally; the lemma is equivalent to P1.
- (c) "bounded summary" = a finite automaton reading `h` (or n) that outputs the
  coupled digit. The read bit is `c` itself, so for that bit the lemma is
  0024705143bb96cf (eventual periodicity implies automaticity), which is
  trivial. The unread bit is the mixed neighbour sequence
  `s(2h,-1), s(2h+1,+1)`; whether eventual periodicity of `c` forces it to be
  automatic is open and not addressed here. Either way the conclusion is
  a statement about the coupled readout, which by the scopes above none of
  the four exclusions covers, so reading (c) cannot convert them into P1.

It is not r30-ana-bounded-index-encoding-iff-p1-false verbatim: that record
concerns a bounded-index 1-Lipschitz encoding of `c` itself, while readings
(a) and (b) concern summaries of the B orbit or of the adjacent-cell pair.
Readings (a) and (b) share its logical shape, an existence statement whose
only content is the negation of P1. The lemma is neither proved nor refuted:
under (a) and (b) it is P1 restated, and under (c) it is disconnected from the
exclusions it was meant to use.

## 6. Status summary

| claim | status |
|---|---|
| Three-frame identity, section rule matching P1 letters to A0/B0/C0 | proved; every component existing (validation) |
| Subsystem chain `G|even ~ G`, `G|odd ~ C0`, `B0 ~ C0|{x0=x1}` | proved (third part existing) |
| Cycle counts and types of G, B0, C0 mod 2^m, m<=20 | computed and verified |
| G, B0, C0 pairwise non-conjugate, no semiconjugacy toward fewer periodic points | proved |
| `Theta` conjugates `H_0^2` to `H` isometrically | proved (generic) |
| No conjugacy maps a nonzero finite integer to a finite integer | proved, depends on c6667219e870b37c |
| Diagonal form of AP-zero samples | proved |
| No pointwise or conjugacy transfer of P2/P3 prefix-period facts to AP-zero | proved (three route obstructions) |
| AP-zero for `x<2^14`, `p<=5` | measured only |
| Digit-cell identity for `digit_(h-1)(B^(h+1+e)0)` | proved |
| Bridge lemma, readings (a), (b) | equivalent to P1 |
| Bridge lemma, reading (c) | open, and does not engage the P3 exclusions |

None of these results proves P1, P2 or P3 or refutes the AP-zero lemma.

```sh
uv run --no-project --with numpy python experiments/rule30/two-adic-machine-comparison/compare_machines.py 20
uv run --no-project --with numpy python experiments/rule30/two-adic-machine-comparison/verify_machines.py
```
