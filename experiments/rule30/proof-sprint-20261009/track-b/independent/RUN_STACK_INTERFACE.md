# Exact nonlinear run interface for a parameterized response model

Status: exact all-width transition interface; arbitrary-period response
closure is open. This continues the language branch after the complete
physical-history PDA presentation was refuted. It does not claim a
pushdown encoding has been completed.

Use the earlier note's integer convention and exact update
`U_b(y)=((y<<1)|b) XOR (y|(y>>1))`. For `y>0`, let `v(y)` be the number
of initial zero bits, and for odd `y` let `a(y)>=1` be the number of
initial one bits. Bit positions start at zero. Then

    v(U_0(y)) = max(v(y)-1,0).

For boundary one, the complete formula is

    v(U_1(y)) = 0                       if v(y)>=2,
                 1                       if v(y)=1,
                 a(y)+bit(y,a(y)+1)       if v(y)=0.

Also `U_0(0)=0`, `U_1(0)=1`. No finite-word truncation is used.

Proof of the zero-boundary formula: if `v>=1`, the first nonzero bit of
`y|(y>>1)` is at `v-1`, whereas the shift has its first nonzero bit at
`v+1`; they cannot cancel there. If `v=0`, output bit zero is
`y_0 OR y_1=1`.

For boundary one, output bit zero vanishes iff `y_0 OR y_1=1`. This
already proves the cases `v>=2` and `v=1`: in the second case, bit one
is `y_0 XOR (y_1 OR y_2)=1`. For every `n>=2`, a sharper exact formula is

    U_1(y) == 0 mod 2^n
    iff y_0=...=y_(n-2)=1 and (y_(n-1) OR y_n)=1.       (R)

For the forward direction, vanishing output bit `j>=1` gives
`y_(j-1)=y_j OR y_(j+1)`. If `y_0=0`, the equations for output bits
zero and one contradict each other. If the first zero is at position
`j<=n-2`, the equation at `j+1` forces the following bit zero, whereas
the equation at `j` needs that bit one because the preceding bit is one.
Hence every bit through `n-2` is one. The remaining equation is exactly
the displayed OR condition. Conversely these input conditions make all
the first `n` output bits zero. For an odd input with initial one-run
length `a`, (R) holds up to `n=a` and holds at `n=a+1` exactly when
bit `a+1` is one; it always fails at `n=a+2`. This proves the formula.
For `a=1` the baseline `n=1` follows from the separate bit-zero test.

## Changed transfer obligation

The zero-boundary countdown is a sufficient exact observation quotient
for every finite nonzero seed: under continuation `0^k`, its first-cell
response is zero for `k<v(y)` and one for `k>=v(y)`. A single unbounded
counter handles this part of the main branch's isolated-seed witness.

The boundary-one formula shows precisely what additional stack data are
needed: an arbitrarily long initial run of ones and the bit after its
following zero. The nonlinear OR is essential: under Rule 90,
`U_1(y)=(y<<1)|1 XOR (y>>1)`, input `y=7` has output `12`, with valuation
2; Rule 30 has output 8 and valuation 3. More generally a long one-run
does not cancel into a long zero-run under Rule 90. This identifies an
actual nonlinear distinction, without claiming it proves termination.

First unresolved step: update this run descriptor after arbitrarily many
driven blocks without independently replacing its deeper tail, and prove
an all-period pumping/descent law for genuinely obstructing changes of
the masked response. Knowing `v` and `a` alone does not specify that
transition, and finite counter storage is not an all-scale closure proof.
Quiet intervals may consume an arbitrarily large countdown; later input
can regenerate one. No eventual-zero or finite-total-firing target is
substituted for eventual masked periodicity.

## Exact failure of the first repaired quotient

Extend `a(y)` to even positive rows as the length of their first one-run,
after the initial `v(y)` zeros. Let `e(y)` be bit `v(y)+a(y)+1`: the bit
after the following zero. With drive `10`, maximum cyclic zero-run
`R=1`, and clip bound `B=R+2=3`, test the phase-aware descriptor

    D(y)=(min(v(y),B),min(a(y),B),e(y)).

At the phase whose boundary bit is one, seeds 1 and 9 both have raw
and clipped descriptor `(0,1,0)`. Yet

    U_1(1)=2:  raw descriptor (1,1,0), clipped (1,1,0),
    U_1(9)=30: raw descriptor (1,4,0), clipped (1,3,0).

Thus even the **unclipped** triple fails transition closure; this is
not a tail hidden merely by numerical saturation. Bit three of the
physical input changes the new first one-run although the source
descriptor includes only bits zero through two.

This failure has an exact all-scale family. For every `m>=1`, put

    y_m=(8^m-1)/7=sum_(j=0)^(m-1) 2^(3j).

Its nearest-boundary spatial bits are `(100)^m` with omitted high zeros,
and its raw descriptor is always `(0,1,0)`. Every isolated one under
boundary zero creates ones at itself and its two neighbors. The triples
from successive sources spaced three cells apart are disjoint and tile
the output interval; the first source's left-neighbor cell is outside
the right half-line. Consequently, as exact unbounded-integer identities,

    U_0(y_m)=2^(3m-1)-1,
    U_1(y_m)=2^(3m-1)-2.

The latter row has valuation one and first one-run length `3m-2`.
Hence one boundary-one update can expose arbitrarily much suffix data
as a run length while the entire unclipped input descriptor stays
constant. This is an all-`m` identity, proved by disjoint local
neighborhoods, not an extrapolation from testing repeat counts. The
smallest witness is `y_1=1,y_2=9`.

The nonlinear distinction is precise: in `l XOR c XOR r XOR c*r`, the
product vanishes on these isolated inputs, while the linear center term
supplies the third output cell that Rule 90 lacks. The valuation identity
(R) then uses Boolean OR saturation on the resulting long one-run.
It is their composition, not nonzero formal degree alone, that gives
the nonlinear run-interface distinction.

For all `m>=1`, write `A=3m-1`. The next update can also be composed
exactly for either boundary bit, retaining the full suffix:

    U_b(U_0(y_m))=2^A+(1-b),
    U_b(U_1(y_m))=2^A+(3-b),  b in {0,1}.

Indeed `U_0` maps an initial run of `A` ones to a low one and the
isolated bit at position `A`; boundary one toggles the low bit.
An initial zero followed by `A-1` ones instead maps to low bits `11`
and the same isolated far bit; boundary one again toggles the low bit.
The formulas include `m=1` where these short neighborhoods touch.

In particular any phase pair `01` produces the exact isolated row
`2^A`. Every mixed periodic binary drive has such a phase pair; this
does not assert that its actual finite seed equals a member of this
family. Starting from this isolated row, suppose the following actual
zero-run has length `r>=0` before the next boundary one. At its sample
times `k=0,...,r-1`, the first cell is `[k>=A]`. At the sample immediately
after that boundary-one update, the first cell is

    [r<=A-2].

Proof: during the zero-run the valuation is `A-r` until it reaches zero,
then the first cell latches. Just before boundary one, the first two
cells are both zero when `r<=A-2`, the second is one when `r=A-1`,
and the first is one when `r>=A`. The rule's bit-zero equation gives
the displayed answer in all three cases, without describing or replacing
the rest of the actual row.

Thus a visible arrival inside that zero-run occurs iff `r>=A+1`.
For a following phase pattern `0^r10`, the zero sample after the one
has bit zero iff `r>=A-1`; relative to a zero row initialized at the
*isolated-row phase*, then driven by the same continuation, it differs
exactly in that case. The reference zero row is not claimed to be the
row produced from seed zero by the earlier `01` pair (that row is 1).
If a mixed periodic drive has maximal zero-run `R` and `A>R+1`, this
first burst hides the isolated source from these observations. The
source has not been annihilated: the full row continues to evolve.
There is no conclusion that later bursts or background collisions
keep it hidden. Proving that all-scale source-dependent conclusion is
the remaining response obligation; a bound on `R` alone does not prove
it.

The same actual evolving suffix is retained at every step. Under `10`
repeated the respective row histories through time 5 are

    1, 2, 7, 8, 28, 39;
    9, 30, 35, 116, 150, 498.

The first masked-response difference is at time 5 (a boundary-zero
phase), with values 1 and 0. This also refutes an exact future-observable
quotient using this descriptor. Both seeds are ordinary finite right
seeds with zero exterior; there is no independently resampled tail.
It is not an actual-singleton counterexample and neither response is
claimed to be nonperiodic.

The narrow checker examines all pairs of nonnegative integer seeds up
to 9: `(1,9)` is the only same-descriptor pair with differing next
descriptors. Hence 9 is the smallest possible maximum seed for this
one-step closure counterexample, under the specified descriptor and
phase. This bounded minimality claim is not an all-width closure claim.
For the zero row only, define its clipped descriptor as `(B,0,0)`.

Changed repair obligation: retain a structured suffix capable of
updating the first run, rather than only its length and one lookahead
bit; then prove a physically faithful all-period invariant/pumping
principle. The witness gives a precise obstruction to this proposed
finite descriptor, not a failure of the stack/parameterized route.

The scope is arbitrary finite seeds and arbitrary boundary sequences,
so the formula applies to the actual orbit at every onset without a
reachability relaxation. Its bridge to P1 still requires the missing
response-periodicity theorem. Nothing here establishes that theorem.

Verification on 2026-10-09 reused the independent truth-table and packed
updates in `right-response-target/check_targets.py`: 48 structured odd
seeds covered one-run lengths 1,2,3,8,31,127, the following bit 0/1, and
four untruncated tails; seven even seeds included a bit at position 128.
All matched the formulas. These examples are only checks; (R) is the
written universal proof, and its dependency radius is exactly the first
`n+1` initial cells for the first `n` output cells.
