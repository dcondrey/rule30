# Periodic-drive invasion: constant-wall capture and the fixed-neighbor bridge

The constant-one driven right half-line has a uniform expanding fixed
checkerboard region, for every initial right row, including infinite rows.
The first two cells become `01` within nine updates; the first `2k` cells
are permanently `(01)^k` by time `9k`. A separate theorem shows that an
eventually periodic adjacent pair on any positive rational interior ray,
under an eventually periodic wall, already forces the fixed first neighbor
to become eventually periodic. Thus moving-pair existence supplies a
geometric route to the fixed-neighbor obligation, rather than a weaker
logical replacement for it. More directly, capture makes the gated right
mask a two-symbol function of every drive whose one-runs all have length
at least nine. A second reset argument handles a sufficiently long one-run
followed by an arbitrary bounded remainder. A finite certified basin-entry
argument also handles every word whose zero-runs have length at least
twenty-two, with arbitrary one-runs and no startup assumption. Consequently
entire families of eventual periodic words are excluded for nonzero left-finite Rule 30
orbits, uniformly over period and onset. Arbitrary periodic words remain unresolved; P1 is
not settled.

Evidence: written uniform proofs, independently audited; complete finite
local-gate and finite-graph controls. No trajectory or radius census is used.

## 1. Domain, claim card, and closest results

Write `x_0(t)=c_t` for a prescribed boundary and impose Rule 30 only at
positive sites:

```text
x_i(t+1)=x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t)),  i>=1.       (1)
```

No update equation is imposed at site zero. The initial right row can be
any element of `{0,1}^{N>=1}`. Finite initial support will be stated
separately where it is relevant to the proposed P1 application.

| Claim-card item | Exact content |
|---|---|
| Statement | Constant boundary one captures each successive pair in at most nine updates, uniformly over all exterior data. Long one-runs force an explicit gated-mask formula, excluding a uniform family of eventual periods in left-finite full orbits. Periodic positive-speed moving pairs under a periodic boundary force an eventually periodic fixed first neighbor. |
| Retained information | Every positive-site Rule 30 update is enforced. Right-tail bits are not refreshed independently between time steps. The wall has no Rule 30 update equation. |
| Closest results | The constant-one two-cell graph; the arbitrary-tail no-five-zero theorem under alternating drive; the rational moving-observer inverse identity; periodic right-prefix return cylinders. |
| Mathematical difference | The hypothetical noncapturing cycle in the two-cell graph violates the retained right-realization theorem. Iterating capture gives a growing determined region. The moving-pair bridge retains the physical wall domain and closes an actual finite strip between two periodic endpoints. |
| Uncertainty resolved | The apparent alternating alternative under a constant-one wall is impossible. A moving-pair proof would already establish fixed-neighbor settling. |
| Smallest decisive checks | Eight constant-one pair gates, sixteen two-step five-cell gates, the finite zero-phase path graph, and exact Rule 90 and wall-switch controls. |
| Scaling condition | No larger finite census is needed. The moving-region route requires entry and growth of a spacetime-periodic region. The weaker gated route requires only periodic mask values at zero phases, and the reset corollaries below meet that obligation for their stated word classes. |

The entire catalog was searched for constant drives, capture, locking,
checkerboards, ether invasion, periodic forcing, moving/fixed walls,
corridors, screw/helical relations, periodic endpoints, and finite strips.
The closest [constant-drive analysis](../boundary-prefix-control/RESULTS.md)
retains the pair graph used below, but concludes only that site one becomes
constant or alternating. The
[no-five-zero theorem](../p1-period2-invariant/RESULTS-RIGHT-FILTERED-MORTALITY.md)
and its [short symbolic proof](../../../docs/rule30/RESULTS-other/RESULTS-ladder-rung3-io-and-aperiodicity-audit.md)
apply to arbitrary right tails and arbitrary zero-phase onsets. The new
capture proof joins these two results.

The [periodic-cylinder theorem](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-cylinders.md)
provides returning 124/104-cell prefixes under the alternating drive, with
neighbor periods 10/14. It does not prove entry from every finite row or
growth of the determined region. The
[cylinder-cover obstruction](../../../docs/rule30/RESULTS-r1/RESULTS-r1-cylinder-cover-obstruction.md)
concerns two covering inverse branches and does not obstruct forward
capture. Existing moving-ether separator results concern defects preserving
specified separators, without asserting attraction. The
[moving-observer theorem](RESULTS-MOVING-OBSERVERS.md) supplies the inverse
method used in section 6; the present half-line bridge does not assume
left-finite ancestry. No matching uniform capture or moving-to-fixed
implication was located in the catalog.

The closest retained [run-of-ones wedge](../../../docs/rule30/RESULTS-other/RESULTS-eventual-period.md)
forces only a bounded leftward region of period agreement. The reset-mask
argument below instead determines right-neighbor values at the zero phases,
which the one-run pin alone does not cover. A follow-up catalog search for
long one-runs, run reach, phase resets, and dominant blocks located that
wedge and the corrected sufficient run-reach lemma, but no equivalent
all-period word-family exclusions.

There is qualitative visual precedent for the constant-wall phenomenon:
LuValle's [The Effects of Boundary Conditions on Cellular Automata](https://content.wolfram.com/sites/13/2019/04/28-1-5.pdf),
pages 113–114 and Figure 29, reports expanding permanent structures for
Rule 30 under constant boundary conditions. The present statements provide
explicit arbitrary-tail quantifiers and local capture bounds. The catalog
comparison is not a claim of priority over the literature.

## 2. Uniform capture by a constant-one wall

**Capture lemma.** Under `c_t=1` for all `t`, the first two right cells reach
`01` by time nine, for every initial infinite right row. Once reached, this
pair remains `01` forever. Starting from `00`, the bound is eight.

For either value of the exterior third cell, the complete pair transitions
are

```text
00 -> 10 or 11;   01 -> 01;   10 -> 00 or 01;   11 -> 00.    (2)
```

In particular `01` is absorbing. Suppose a trajectory starts from `00`
and avoids `01` at every time through eight. Equation (2) then forces

```text
x_1(t)=t mod 2,                  0<=t<=8,
x_2(0)=x_2(2)=...=x_2(8)=0.                              (3)
```

The subsystem at sites two and farther right has boundary `x_1`. Through
the eight updates in question that boundary is `0,1,0,1,...`. The retained
no-five-zero theorem contradicts (3). Its finite local proof, recalled
here to make the required horizon explicit, is sufficient.

At a boundary-zero phase, write the first five cells of that subsystem as
`(a,b,c,d,e)`. When `a=0`, two updates with boundary inputs `0,1` give

| Initial triple | Triple two steps later |
|---|---|
| `000` | First bit is one |
| `001` | `010` |
| `010` | `000` |
| `011` | `00(d OR e)` |

The longest path with first bit zero at every sampled phase is
`011 -> 001 -> 010 -> 000`. The next sampled first bit is one. Thus five
successive zero samples, over times zero through eight, are impossible.
No infinite continuation of the alternating boundary is assumed: this
finite argument uses only the already forced eight boundary inputs.

Therefore capture occurs by time eight from `00`. Any initial pair other
than `00` or `01` reaches `00` or `01` in one update, establishing the
uniform nine-update bound. This bound need not be sharp. The direct
absorbing-pair calculation proves persistence independently of the
right tail. QED.

**Expanding-region theorem.** For every `k>=0` and every `t>=9k`,

```text
(x_1(t),...,x_(2k)(t))=(01)^k.                            (4)
```

For `k=0` this is empty. If the first `2k` cells have frozen, then
`x_(2k)=1` is a constant boundary for the remaining half-line (for `k=0`
it is the prescribed wall). Apply the capture lemma at time `9k` to its
actual current, possibly infinite, right row. The next pair freezes within
nine further updates. This proves (4) by induction, with a capture-front
lower speed `2/9`. In particular every fixed right column eventually becomes
constant, with the specified checkerboard phase. No independence between
successive capture steps is required.

## 3. Constant-zero wall and a speed-one positive control

Under `c_t=0`, site one obeys

```text
x_1(t+1)=x_1(t) OR x_2(t).                                (5)
```

The all-zero right row stays zero. Otherwise let `d>=1` be its least
initial occupied site. Such a least site exists for every nonzero right
row, even one with infinite support. Before its left edge reaches site one,
the least occupied site decreases by exactly one each update: the new
left-edge cell sees `001`, while all sites farther left see `000`.
Consequently `x_1(d-1)=1`, and (5) keeps this value one forever. Applying
section 2 with site one as the constant-one boundary yields

```text
(x_1(t),...,x_(2k+1)(t))=1(01)^k,  t>=d-1+9k.             (6)
```

There is no uniform onset independent of `d`: before time `d-1`, site one
is zero. After this precisely identified delay, (6) gives the same uniform
capture speed.

For the finite seed consisting only of site one, a stronger exact formula
is available. If `S(t)={i>=1:x_i(t)=1}`, then for all `k>=0`,

```text
S(2k)   ={1,3,...,2k+1},
S(2k+1) ={1,3,...,2k+1,2k+2}.                             (7)
```

Both spatial checkerboard gates `101 -> 0` and `010 -> 1` preserve the
interior. At the right end, a terminal isolated one creates the next one
(`100 -> 1`) while retaining itself (`010 -> 1`); on the following update,
the adjacent terminal ones become zero and one at their old positions
(`011 -> 1` at the preceding odd cell, `110 -> 0` at the even cell), and a
new rightmost one is created by `100 -> 1`. All exterior `000` gates stay
zero. The left wall is compatible with the odd occupied positions. These
local cases prove (7) from `S(0)={1}` by induction. Thus this particular
finite seed grows a fixed checkerboard region at speed one.

## 4. Controls and why static capture does not settle periodic forcing

The OR gate is essential. Rule 90 has a fixed infinite right row
`101101101...` under the constant-one wall: extending it by `x_0=1` gives
the spatial period-three word `110`, and each cell equals the XOR of its
two neighbors. Its first pair is permanently `10`, so the universal
capture conclusion fails. More locally, Rule 90 does not keep pair `01`
fixed for both exterior bits. These are exact controls, not measurements.

Changing the Rule 30 wall from one to zero destroys a captured `01` pair
immediately: its next pair is `11`, independently of the exterior bit.
A complete realizable control starts with the zero right row and applies
the first two boundary inputs `1,1`. The first two cells are then `01`.
Boundary input zero sends them to `11` on the third update. Hence
constant-wall capture cannot be concatenated across arbitrary drive phases
while assuming its frozen region survives.

There is also a uniform structural obstruction to a permanently static
checkerboard pair under nonconstant forcing. If any adjacent pair is
permanently `01` or `10`, the left-input inverse

```text
x_(i-1)(t)=x_i(t+1) XOR (x_i(t) OR x_(i+1)(t))             (8)
```

forces the adjacent cell on its left to be the matching constant
checkerboard value. Repeating finitely many times reaches site zero and
forces the prescribed wall to be eventually constant. Thus a nonconstant
periodic wall requires a genuinely time-dependent captured block.

The retained alternating-drive shields show that time-dependent capture
is possible on nonempty cylinders, with periods 10 and 14. Their existence
does not prove that every finite row enters one, that those two are the only
basins, or that a captured region expands. The extension to all periodic words
and arbitrary infinite initial right rows is also unresolved here. Retained
sampled-right-language entropy results are upper bounds, not a proof of
positive entropy or an aperiodic response. No such counterexample is
inferred from finite nonlocking measurements.

## 5. Long one-runs force a periodic mask and exclude an all-period family

The full right-neighbor trace is stronger than needed for a P1
contradiction. Put

```text
C_t=c_t,  R_t=x_1(t),  Z_t=(1-C_t)R_t.                   (8a)
```

**Reset-mask lemma.** Suppose a boundary one-run ends at time `b`: its
last one is `c_(b-1)=1`, and `c_b=0`. If this run contains at least nine
successive one inputs, then throughout the following zero-run,

```text
R_b=0,   R_(b+j)=1 for 1<=j<the zero-run length.          (8b)
```

Indeed section 2 applies over the final nine one updates, independently
of the actual row at their start, so the first pair at time `b` is `01`.
The first zero update sends it to `11`. While the boundary stays zero,
equation (5) makes `R` monotone, and hence permanently one during that
zero-run. If the zero-run has length one, only `R_b=0` is asserted.

It follows that if every one-run preceding the zero phases under
consideration has length at least nine, then

```text
Z_t=(1-c_t)(1-c_(t-1)).                                  (8c)
```

At a one phase both sides are zero. At the first zero of a run both are
zero, and at every later zero both are one. The argument does not require
a periodic drive or a finite right row. An initial zero-run before the
first completed long one-run is excluded from this formula; after that
first reset, the stated run condition is sufficient for every later time.
The run hypothesis cannot be removed altogether: the zero right row driven by
`0101...` has `R_2=1` at its second zero phase, whereas the right side of
(8c) is zero there. This is a two-update countercontrol, not an assertion
about the eventual behavior of that driven orbit.

**Periodic-word exclusion.** Let a nonzero left-finite full Rule 30 row
have an eventually periodic trace at a fixed site, of arbitrary period
and arbitrary onset. That eventual periodic word cannot be nonconstant
with every maximal cyclic one-run of length at least nine. Equivalently,
every possible nonconstant eventual periodic word on this domain must
have at least one cyclic one-run of length at most eight.

For a purported word of the excluded kind, discard a finite prefix through
a full one-run after its periodic onset. Equation (8c) then makes the
actual gated mask periodic with the same period as `c`. In the full
diagram, left-input reconstruction at the observed column gives

```text
x_(-1)(t)=c_(t+1) XOR c_t XOR Z_t,                        (8d)
```

after translating the observed site to zero. Thus the left neighbor and
center are both eventually periodic. This contradicts the retained
adjacent-column obstruction for every nonzero left-finite row, the
speed-zero case of the [moving-observer theorem](RESULTS-MOVING-OBSERVERS.md).
The proof covers every zero-run length, every number of runs per period,
every period, and every onset. Constant words are already excluded by the
retained constant-tail results; no assertion about them is newly needed.
QED.

This is a sufficient condition on a purported periodic word, not an
all-period proof. It uses the exact right realization only through the
nine-update reset and retains the full-orbit left-finiteness only at the
final contradiction. No theorem that the entire right-neighbor trace
settles under these mixed drives is required. In particular, arbitrary
short zero-runs are permitted.

### A long reset run with an arbitrary remainder

**Dominant-run corollary.** Suppose a prescribed periodic word is written
cyclically as `1^L v`, where `v` has length `M>=1`, and

```text
N=2 floor(L/9)>=M.                                      (8e)
```

Then, for every initial infinite right row, its gated mask `Z` is periodic
with period `P=L+M` from the end of the first complete displayed one-run.
In particular, if `v` contains a zero, this nonconstant word cannot be an
eventual trace of a nonzero left-finite full Rule 30 orbit.

At each end of the displayed one-run, section 2 resets the first `N` cells
to the same checkerboard `(01)^(N/2)`, regardless of their prior state. The
first neighbor at the `q`th time in the following `v` block, for
`0<=q<M`, depends on at most the first `q+1<=M<=N` cells at the reset time
and the prescribed boundary inputs through that time. Thus these observed
values are identical from cycle to cycle. During the entire one block,
`Z=0` regardless of the unknown neighbor values. These two facts cover
all phases and prove the asserted periodic mask. Equation (8d) and the
adjacent-column obstruction give the full-orbit exclusion. QED.

Equivalently the sufficient length condition is `L>=9 ceil(M/2)`. The word
`v` is arbitrary and may contain short one-runs, so this class is not
contained in the preceding all-one-runs-at-least-nine class. For example,
`1^18 010` meets (8e) and contains an isolated one. Conversely, arbitrarily
long zero-runs are allowed by the first class without satisfying (8e).
Full neighbor periodicity during the long one block is unnecessary in this
argument. Radius-one causality controls only the observations which survive
the mask.

### A five-cell reset allowing shorter one-runs

There is another finite exact reset useful when some one-runs have lengths
five through eight. With a constant-one input, the prefix `10101` follows

```text
10101 -> 00101 -> 11101 -> 00001 -> 10011 -> 01110.        (8f)
```

Every displayed predecessor ends in one, so its last output bit is
independent of the exterior bit. All five cells in each arrow are therefore
forced for every actual infinite continuation. The first pair in the final displayed prefix is `01`, which then remains
captured during the rest of the one-run.

Suppose a periodic word has every one-run of length at least five, every
zero-run of length at least nineteen, and at least one one-run of length
at least nine. The long one-run supplies capture from an arbitrary initial
right row. At the following zero-run start, pair `01` becomes `11` in one
update, and site one stays one throughout the remaining zero-run. Eighteen
more zero updates suffice to capture the next four cells, by section 2
with that constant site one as boundary. Thus the first five cells are
`10101` by the start of the next one-run. Equation (8f) recaptures `01`
within its first five updates. This argument repeats around the period.
Consequently the same mask formula (8c) holds after startup, and this
family too is excluded as an eventual nonconstant trace of a nonzero
left-finite full orbit. The initial nine-step one-run is an explicit
startup hypothesis for this nineteen-zero-run argument. The following
stronger twenty-two-zero-run theorem removes startup entirely.

### Certified basin entry with arbitrary one-run lengths

The separate [long-zero basin-entry proof](../long-zero-basin-entry/RESULTS.md)
removes the startup assumption when every zero-run has length at least
twenty-two. Its complete finite cones certify, for each `1<=L<=8`,

```text
G_0^22 G_1^L G_0^22(X) subseteq [10101],                 (8g)
```

where maps are applied right to left, `X` is the entire infinite right-row
space, and `[10101]` fixes only the first five cells. Eight fixed RUP proof
traces end in checked empty clauses. A solver-independent verifier checks
all eight against regenerated cones. A second CNF implementation and a
second unit-propagation implementation independently check the endpoint
cases `L=1,8`, with wrong-target and Rule 90 SAT controls replayed on
explicit finite initial rows.

The finite certificates have a uniform reduction: any extra leading zero
updates are absorbed into the arbitrary initial row, extra trailing zero
updates preserve the prefix `10101`, and `L>=9` is handled by section 2
followed by nineteen zero updates. Therefore (8g) holds with either zero
exponent replaced by any integer at least twenty-two and with every
`L>=1`.

Under a periodic nonconstant wall whose cyclic zero-runs all have length
at least twenty-two, a complete zero/one/zero passage places every initial
right row in this prefix basin. At later one-run starts the prefix is again
`10101`. During a one-run, its neighbor values are `1,0,1,0,1` at
relative times zero through four (restricted to times belonging to that
run), and zero at every relative time at least five. This follows from
(8f), which captures `01` after five one updates.
During the following zero-run the first one reaches site one after a delay
of `2,0,4,0,1` for preceding one-run length `1,2,3,4,>=5`, respectively;
thereafter the OR latch keeps it one. Thus the entire first-neighbor trace,
and in particular `Z`, eventually has the wall period. Equation (8d) and
the adjacent-column obstruction exclude every such eventual periodic
trace from a nonzero left-finite full Rule 30 orbit. One-run lengths are
arbitrary, including isolated ones; no initial long-one startup is needed.

This is a uniform theorem obtained from a proved finite reduction, not an
extrapolation from a census. The certificate package documents its exact
cones, source hashes, replay controls, and reproduction commands.

## 6. A periodic moving pair forces a periodic fixed neighbor

**Half-line bridge.** Let the prescribed wall `c_t` be eventually periodic.
Fix integers `h,p,q` with `q>0` and `0<p<q`, and put

```text
a(t)=h+floor(pt/q).
```

If both moving traces `x_(a(t))(t)` and `x_(a(t)+1)(t)` are eventually
periodic, then the actual fixed-neighbor trace `x_1(t)` is eventually
periodic. The traces need be defined only once `a(t)>=0`. There is no
finite-support assumption.

Choose a common positive period `P` divisible by `q`, by a wall period,
and by periods of both moving traces. Choose a common onset `T` with
`a(T)>=0`. Let `d=pP/q>=1`, `delta(t)=a(t+1)-a(t)`, and
`z_j(t)=x_(a(t)+j)(t)` wherever the physical index is nonnegative. The
clock increment lies in `{0,1}`. Every `q` consecutive increments sum to
`p<q`, so the first `s>=t` with `delta(s)=0` satisfies `s-t<=q-1`.
Moreover `s(t+P)=s(t)+P`.

Downward induction on `j` proves

```text
z_j(t+P)=z_j(t) for t>=T with a(t)+j>=0,  every j<=1.      (9)
```

The first two cases are the hypotheses. To reconstruct column `j-1`, take
`t>=T` with `a(t)+j-1>=0`. The left-input inverse telescopes to

```text
z_(j-1)(t)=z_j(s+1) XOR
            XOR_(u=t)^s (z_j(u) OR z_(j+1)(u)).          (10)
```

Indeed each `delta=1` step carries the same unknown column to the next
time, and the first zero increment terminates at known column `j`.
Every reconstructed physical index `a(u)+j-1` is nonnegative, since
`a` is nondecreasing. Each inverse equation uses only the actual Rule 30
update at `a(u)+j>=1`. Thus (10) remains valid when reconstructing the wall
itself; it never imposes a Rule 30 update at site zero. All terms on the
right satisfy the induction hypothesis on their legitimate domains.
The stopping time shifts by `P`, so (10) gives exactly the same expression
at `t+P`. This proves (9) without changing its onset.

For `t>=T` and `0<=i<=a(t)+1`, substitute `j=i-a(t)` in (9). The result is

```text
x_i(t)=x_(i+d)(t+P).                                    (11)
```

In particular `x_d(t+P)=c_t`. Since the wall is `P`-periodic there,

```text
x_d(s)=c_s,  s>=T+P.                                    (12)
```

The actual sites `1,...,d-1` now form a finite deterministic system with
two prescribed `P`-periodic endpoints, sites zero and `d`. Sampling its
state every `P` updates, starting at `T+P`, gives a map on at most
`2^(d-1)` states. Its actual orbit eventually cycles. Consequently all
interior traces, including `x_1` when `d>=2`, have a common eventual period
`Q=P*k` for some `1<=k<=2^(d-1)`, with onset at most
`T+P*2^(d-1)`. When `d=1`, equation (12) already gives period `P` with onset
`T+P`. This concerns the given strip, not a separately selected periodic
realization. QED.

## 7. Exact remaining P1 obligation

One sufficient geometric target, stronger than the gated-mask condition, is:

> For every finite initial right row and every periodic wall, there exist
> a rational speed `0<v<1`, an integer offset, and two adjacent traces on
> that ray which are both eventually periodic.

Section 2 proves this for the constant-one wall: choose any rational
`0<v<2/9`, and the moving pair eventually lies in the fixed checkerboard
region. Section 3 handles the constant-zero wall, including its zero row.
The fixed checkerboard phase sampled on a rational staircase is periodic:
for speed `p/q`, a shift of `2q` changes the sampled index by the even
integer `2p`. The finite capture delay does not affect eventual periodicity.

Under a putative eventually periodic singleton center, restarting at its
onset gives a finite right row with a periodic boundary. A proof of the
quoted target would therefore supply a periodic moving pair; section 6
would give a periodic fixed neighbor, contradicting the retained adjacent
column obstruction for a nonzero left-finite Rule 30 row. The
[moving-observer theorem](RESULTS-MOVING-OBSERVERS.md) also gives a direct
contradiction. Only the actual singleton tail rows and their actual boundary
words would be needed for this application; the quoted all-finite-input
target is stronger.

The missing assertion is existence of that pair for general nonconstant
periodic walls, uniformly over the required initial rows and periods, with
an arbitrary eventual onset. For the weaker gated-mask route, section 5
excludes the stated long-one, reset-dominated, and long-zero families;
arbitrary words outside those classes remain unresolved. Section 6 shows that the moving-
pair existence target already implies fixed-neighbor settling, so it does
not bypass the right-response obstacle merely by moving the observation
point. A proof via an expanding spacetime-periodic region would need an
entry theorem and controlled growth after entry. The mask-reset corollaries show
that this stronger geometry can sometimes be bypassed. Neither a returning
shield nor a finite no-locking measurement supplies the missing general
mask-periodicity theorem. The all-infinite-input target has an additional
quantifier and is not assumed as a relaxation of the finite-input problem.

## 8. Reproduction and verification scope

From the repository root:

```sh
uv run --no-project python experiments/rule30/one-way-rise-wave/verify_periodic_drive_invasion.py
```

The checker uses the numbered Rule 30 truth table, independently of the
retained simulation engines. It exhausts the eight constant-one pair gates
and the sixteen two-step gates with first right bit zero. Its finite path
check excludes five consecutive zero-phase zeros. It also verifies the
checkerboard/front gates in (7), the fixed Rule 90 period-three control,
the realizable wall-switch control, all phase cases of the gated-mask
formula, and both exterior assignments at each arrow of (8f). The written inductions establish
the arbitrary-length conclusions. The moving-pair bridge is a written
proof audited separately; it uses the independently checked inverse and
clock identities from `verify_moving_observers.py` without rerunning its
completed controls. The receipt is `periodic_drive_invasion_verification.json`.
