# Three adjacent wave-source sites recover four ordinary cells

Date: 2026-09-24. **An exact observation theorem, not a solution to a
Rule 30 prize problem.**

Let `x_i^t` be any full Rule 30 diagram and let

    a_i^t = x_i^t (1-x_(i+1)^t)

be its run-end source in the Rule 90 wave decomposition. The 24 bits

    a_(i+j)^(t+k),   0<=j<=2, 0<=k<=7,                  (1)

uniquely determine the four bits

    x_i^(t+1), x_(i+1)^(t+1), x_(i+2)^(t+1),
    x_(i+3)^(t+1).                                      (2)

Three is the minimum consecutive spatial observation width for a
uniform finite-future-source decoder of the next row at the leftmost
observed site, even when restricted to finite initial rows. Eight is
a sufficient temporal depth; no optimality of that depth is claimed.
The existing [three-layer decoder](RESULTS-SOURCE-OBSERVABILITY.md)
uses a wider spatial window and remains valid.

Consequently, **every band of three adjacent source columns in a
nonzero finite-left Rule 30 diagram has a temporally nonperiodic
tail**. This includes the singleton diagram. A single ordinary
column need not inherit that nonperiodicity, so P1 remains open.

## 1. The four-cell observation graph

Write `z=(c,r,s,u)=(x_i,x_(i+1),x_(i+2),x_(i+3))`. Its observation is

    O(z) = (c(1-r), r(1-s), s(1-u)).

The next four-cell state is

    z_next = (d, c XOR (r OR s), r XOR (s OR u),
                 s XOR (u OR v)),                       (3)

where `d` and `v` are provisionally free. Every actual trajectory
satisfies (3). Compare two copies of this system and require their
observations to agree. There are 60 equal-observation state pairs
and 140 transitions between them.

Delete pairs with no successor, and repeat. The successive remaining
counts are `60,30,24,22`; the fourth set is stable. Call it `L`.
It consists exactly of the 16 diagonal pairs `(z,z)` and the
following three unordered off-diagonal pairs, in both orientations:

| Type | Two four-cell states |
|---|---|
| A | `0000`, `1111` |
| B | `0100`, `1100` |
| C | `0010`, `1110` |

The complete transition table in
[the certificate](source_band_verification.json) gives these facts:

- Within `L`, every B successor is C, every C successor is A,
  and every A successor is diagonal.
- Within `L`, every predecessor of A is C.

Three rounds of deletion have a finite interpretation: if the
observations of two controlled trajectories agree at times `j` through
`j+3`, their pair at time `j` is in `L`. In particular, agreement at
times `0,...,7` puts the pairs at times `0,...,4` in `L`.

## 2. The actual fifth-cell update eliminates C

The relaxation in (3) leaves out one equation that is decisive. In
an actual diagram the right exterior also obeys Rule 30:

    v_next = u XOR (v OR w).                             (4)

Suppose the ordered pair at a time is `(1110,0010)`, a C pair, and
the next two pairs also belong to `L`. The transition table forces
the next pair to be `(0000,1111)` and the following pair to be
diagonal. On the first trajectory, the step `1110 -> 0000` forces
`v=1`, because its last output is `1 XOR v=0`. Since its current
`u=0`, equation (4) forces `v_next=1`. The last bit one more step
later is therefore `0 XOR (0 OR 1)=1`.

On the other trajectory the state at that intermediate time is
`1111`, whose last bit at the following step is always zero.
The following pair cannot be diagonal, a contradiction. Interchanging
the two diagrams gives the other orientation. Thus

    C at time j and membership in L at j+1,j+2
        are impossible for actual diagrams.             (5)

The independently checked finite version of (5) includes all 512
assignments of the two orientations, four left-boundary bits, and
the two right exterior bits for each diagram. The verbal proof shows
why no information beyond the stated fifth-cell update is needed.

This constraint cannot be omitted. The controlled graph has the
four-step paired cycle

    (1000,1000) -> (0100,1100) -> (1110,0010)
                -> (0000,1111) -> (1000,1000).

Both copies observe `100,010,001,000` repeatedly. Their ordinary
columns differ. This is a counterexample only in the controlled
relaxation: equation (4) forbids the C segment of the cycle.

## 3. Proof of finite recovery

Compare two actual diagrams with identical observations (1), shifting
the initial time to zero. Their pair belongs to `L` at times `0..4`.
If the pair at time one were off-diagonal, it would have type A, B,
or C.

- Type A has a C predecessor at time zero, contradicting (5) using
  times zero, one, and two.
- Type B has a C successor at time two, contradicting (5) using
  times two, three, and four.
- Type C directly contradicts (5) using times one, two, and three.

The pair at time one is therefore diagonal, proving (2).
Equivalently, a lookup function on the 24 observed bits exists:
all actual diagrams realizing any one input word have the same
four-cell output. Values on unrealizable input words may be assigned
arbitrarily. Computing the source observations is not made faster by
this existence statement.

## 4. Three consecutive sources are necessary for this decoder

Use the already verified spatially period-12, temporally period-three
diagram from the [five-science report](../../../docs/rule30/RESULTS-p2/RESULTS-p2-five-science-explorations.md):

    100111110000
    111100001001
    000010011111

Indices start at zero. At sites one and two the run-end sources are
both zero at every time. Nevertheless the ordinary column at site
one is `010` repeated. The all-zero diagram has the same two source
traces and a different ordinary output at time one. Thus even both
entire source traces do not decode that output over all diagrams.

For a claimed finite observation horizon on finite rows, truncate
the displayed initial periodic row outside a region containing the
complete cones of every observation and of the target cell. Locality
preserves those values. This gives a finite-row counterexample at
every proposed horizon. This argument uses the previously verified
torus; its Rule 30 updates were not tested again.

Together with section 3, this proves the stated spatial-width
minimum. It does not assert a minimum temporal depth at width three,
nor nonuniqueness from infinite source histories within the class of
finite initial rows.

## 5. Consequence for a finite-left origin

Suppose the three source columns in (1) all have a common eventual
period `p`, from time `N`. Compare the actual diagram with its time
shift by `p`. For each `t>=N`, their eight-layer observations agree.
Section 3 gives

    x_(i+j)^(t+1+p) = x_(i+j)^(t+1),   0<=j<=3.

Thus four adjacent ordinary columns have period `p` from `N+1`.
Conversely, a period of those four columns is a period of their three
sources by definition. Therefore the two vector traces have exactly
the same eventual periods, including the same least eventual period
when one exists. The observation theorem preserves this information;
it does not replace it by a simpler periodicity problem.

Two of them suffice for the
[finite-left obstruction](RESULTS-QUIET-SOURCE.md#4-consequence-for-a-nonzero-finite-left-origin):
left-permutive inversion propagates their period leftward with the
same onset, contradicting the leftmost one moving one site left per
step. Therefore the three source columns cannot all be eventually
periodic. Different individual eventual periods are also excluded,
by taking their least common multiple and a common onset.

In particular, three adjacent sources cannot all eventually vanish.
This gives an all-time nonperiodicity statement about a band of wave
sources. It does not force a particular source column, or the single
ordinary center column, to be nonperiodic. It supplies no density
estimate needed for P2 and no sublinear source construction for P3.

## 6. Verification

[verify_source_band.py](verify_source_band.py) constructs the complete
finite graph using the numbered Rule 30 truth table. It verifies
the pruning sets, all listed transition implications, the 512
coupling cases, and all 1,770 length-five paths inside `L`. Of those
paths, 88 are off-diagonal at time one; every such path contains the
forbidden C segment. The saved
[certificate](source_band_verification.json) contains the graph,
pruning sets, checks, and checker hash.

[SourceBandDecoder.lean](SourceBandDecoder.lean) gives the finite
certificate implications and the time-indexed recovery argument.
Lean 4.33.1 kernel-checks the file without warnings or admissions.
The recovery theorem uses only `propext` and `Quot.sound`. The
[Lean receipt](source_band_lean_verification.json) records the exact
source hash, output, and scope. The translation from full diagrams
to its four-cell trace hypotheses, spatial-width minimum, and
finite-left corollary are written proofs, not additional Lean claims.

No prior trajectory scan, old source-decoder test, torus evolution,
or closure-window search was repeated.

The [single-source pin identity](RESULTS-SOURCE-PIN.md) subsequently
connects one specified source trace to the ordinary center and left
neighbor. It gives a conditional logarithmic source-mismatch bound
under a hypothetical center period, with the singleton origin and
the center-equation error kept explicit. The required upper bound
remains unproved.
