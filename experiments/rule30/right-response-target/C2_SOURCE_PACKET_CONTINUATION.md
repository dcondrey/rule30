# C2 continuation: matching actual interaction sources

## Status and provenance

**Partial. No RP theorem, all-seed settling theorem, return termination theorem, or Rule 30 prize statement is proved.**

This continuation uses the C2 transport identities supplied in the user's checkpoint. The requested repository `/Volumes/A/researchpapers/13-rule30` is not mounted in this environment. The available copy of `RIGHT_RESPONSE_TARGET.md` ends at section 6. Its reported newer sections 7–10 and `cross_domain_checks.py/json` were not retrieved. Therefore this bundle neither modifies the canonical ledger nor claims to rerun its checker or compare every result below against those unavailable sections. No claim of literature priority is made.

The original Rule 30 relation is the one in Tigran Nersissian's supplied *Rule 30 Exact Binomial–Lucas Lifting*, section 2, equation (1). All continuation claims below have their own proofs. The existing first-down-step kernel identity is reused, not claimed as new.

The positive results are:

1. An unbounded-width family of **actual** source rays is matched to an actual initial-data term, for arbitrary boundary drives.
2. A dyadic packet identity supports explicit source/drive cancellation in two complete `0111` returns, with source occurrences and physical creator rows retained.
3. On the zero-seed orbit with boundary prefix `0111`, an infinite actual source family has total first-cell contribution equal to the single pulse at time 3. This has an explicit fixed-point-free path involution after adding one specified immediate boundary path.

A failed automatic-mate rule and an overlapping-packet witness identify the first unproved composition issue. Neither refutes all possible matchings.

## 1. Physical state and the supplied transport

All field additions are in F_2 unless explicitly described as integer path counts. Physical sites are j>=1; x_0(t)=w(t). The finite initial right row is encoded by y, with bit j-1 equal to x_j. All omitted right cells are zero. The integer encoding is never truncated.

One actual step is

    U_b(y) = ((y << 1) | b) XOR (y | (y >> 1)).

On half-line vectors set

    (P v)_1=0,    (P v)_j=v_(j-1) for j>=2,
    (L v)_j=v_(j+1),    A=P+L.

Use the checkpoint's fields

    Q_j=x_j(1+x_(j+1)),
    r_j=(x_(j-1)+x_j)(x_(j+1) OR x_(j+2))
          + [j=1] w(1+x_1),
    z=x+P Q=x OR P x.

They obey

    Q'=P Q+r,
    z'=A z+w e_1+P r,
    z_1=x_1.

The checker derives r independently from Q after a truth-table update and compares it with the displayed creator formula. In particular, a retained r occurrence is not automatically a birth: it can be the creation or deletion of a Q endpoint. The receipt records both the advected Q bit before and the Q bit after, as well as their signed integer difference.

We never evolve z autonomously. The control y=5 and y=7 has equal initial z=15 but different first-cell values at time 8 under `0111`. The physical rows at that time are 1303 and 1800, respectively.

## 2. A complete-return annotation with no history replacement

Let G be four updates with drive `0111`, and let h -> G^tau(h) be an actual complete return to H={y:y mod 32 in {8,16,24}}. Set N=4 tau.

The annotation retains x(0),...,x(N), each drive value, and every actual source occurrence

    (s,j; x(s), w(s), x_(j-1)(s),x_j(s),x_(j+1)(s),x_(j+2)(s)).

It also retains whether each source comes from the interaction term or the boundary correction, and the Q birth/death data. A source r_j(s) enters the z equation at site j+1, time s+1.

Repeated substitution gives the exact vector equation

    z(N)=A^N z(0)
         + sum_(0<=s<N) A^(N-1-s) [w(s)e_1+P r(s)].             (2.1)

For K_(1,j)(n), the integer number of nearest-neighbor walks from j to 1 in n steps that remain in {1,2,...}, this gives at every t<=N

    x_1(t) = sum_j K_(1,j)(t) z_j(0)
           + sum_(s<t) K_(1,1)(t-1-s) w(s)
           + sum_(s<t,j>=1) K_(1,j+1)(t-1-s) r_j(s)  mod 2.    (2.2)

At any fixed observation time only finitely many terms can contribute. These are identities for one actual common history, not a relaxation with independently assignable sources.

The receipt contains every single-update row and source occurrence for:

    8 -> 141 -> 2128,              tau=2, N=8;
    56 -> 953 -> 14542 -> 242872,   tau=3, N=12.

Their source counts within the complete returns are 22 and 42. Equation (2.1) is checked by vector propagation; (2.2) is independently checked with integer path counts.

## 3. Actual-source matching at unbounded initial width

### Theorem 3.1

Let the initial finite right row have rightmost occupied site M>=3 and satisfy

    x_(M-2)(0) XOR x_(M-1)(0)=1.

All lower sites are arbitrary, and the boundary drive is arbitrary. Then

    r_(M+s-1)(s)=1    for every s>=0.                            (3.1)

Moreover the contribution of this infinite actual source ray to the first-cell observation equals the contribution of the actual initial term z_(M+1)(0)=1. These two contributions cancel in F_2 for every observation time.

### Proof of actual source existence

At time s put n=M+s. The rightmost cell is x_n=1 and every cell farther right is zero. If

    a_s=x_(n-2)(s),    b_s=x_(n-1)(s),

then the two inner edge values at the next time are

    a_(s+1)=a_s+1,    b_(s+1)=b_s+1.

Both equations follow directly from an OR with the old rightmost one. Hence a_s+b_s=a_0+b_0=1. At site j=n-1 the creator formula has the inputs (a_s,b_s,1,0), so

    r_(n-1)(s)=(a_s+b_s)(1 OR 0)=1.

Since n>=3, no boundary-correction term enters this source. The proof does not use any future drive values.

The initial z has z_(M+1)(0)=x_(M+1)(0) OR x_M(0)=1.

### Actual-label first-down matching

An initial-term path starts at site M+1 at time 0 and reaches site 1 at time T. It has a first left step. If there are s initial right steps before that step, then the step ends at site M+s at time s+1. This is exactly the injection point of the actual source r_(M+s-1)(s).

Delete the initial s right steps and that first left step. The remaining path is a path from that actual source to the same observation. Conversely, prepend those steps to any path from that source. The correspondence is bijective and preserves the final time.

Thus, even as integer counts,

    K_(1,M+1)(T) = sum_(s<T) K_(1,M+s)(T-1-s).                  (3.2)

This is the checkpoint's first-down identity applied to the proved actual source family. In F_2 the two sides cancel. QED.

This is a matching of path contributions, not a claim that an initial bit can pay for only one firing. A single initial term has many different paths, and its first-left-step partition matches all ray occurrences without reusing a path.

It also is not permission to delete a cell or source from the nonlinear physical update. The physical x is unchanged; only terms in its exact linear-response expansion are canceled. All other initial terms and source events remain.

## 4. Dyadic source packets

Introduce a formal time variable v and the unique series R(v) in v F_2[[v]] satisfying

    R=v(1+R^2).

It begins v+v^3+v^7+v^15+... . The half-line kernel, reduced modulo two, is

    sum_(n>=0) K_(1,j)(n)v^n=R(v)^j/v.                         (4.1)

Indeed the first row satisfies k_1=1+v k_2 and every other row satisfies k_j=v(k_(j-1)+k_(j+1)). The proposed expression satisfies these equations, and induction on the power of v proves uniqueness.

Write

    J_(s,j)(v)=v^s R(v)^(j+1)

for the entire first-cell response to a source r_j(s)=1, and

    B_s(v)=v^s R(v)

for the response to a boundary occurrence w(s)=1. These are propagator contributions in the fixed actual-history expansion, not autonomous new Rule 30 evolutions.

### Lemma 4.2 — dyadic translated-pair identity

For d=2^a, a>=0, s>=0, and j>=max(1,d-1),

    J_(s,j)+J_(s+d,j+d)=v^(s+d) R^(j+1-d).                   (4.2)

If j=d, the right side is B_(s+d). If j=d-1, it is exactly the finite pulse v^(s+d).

### Proof

From the defining equation,

    1+vR=v/R.

The ratio v/R is a unit series. The Frobenius identity in characteristic two gives

    1+(vR)^d=(1+vR)^d=(v/R)^d.

Therefore

    v^s R^(j+1) [1+(vR)^d]=v^(s+d) R^(j+1-d).

This is an identity for every allowed d,s,j, not an extrapolation from finite tests. It is a parity identity; it is not asserted to be an equality of unsigned integer path counts. QED.

### Actual complete return 8 -> 2128

The following four sources are present in the same exact eight-update return:

| s | j | Physical row x(s) | Creator inputs | Signed Q change |
|---:|---:|---:|---|---:|
| 1 | 3 | 28 | 0111 | +1 |
| 2 | 4 | 39 | 1001 | -1 |
| 5 | 7 | 469 | 0111 | +1 |
| 6 | 8 | 596 | 1001 | -1 |

The periodic boundary really has w(6)=1. Lemma 4.2 gives

    J_(1,3)+J_(5,7)=v^5,
    J_(2,4)+J_(6,8)=B_6.

Consequently the four actual source terms and the actual drive occurrence at time 6 have combined transfer v^5. Its only output is at a one phase of `0111`, so its entire visible response is zero:

    (1+w(T)) [v^T](J_(1,3)+J_(5,7)+J_(2,4)+J_(6,8)+B_6)=0

for every T>=0. This is an all-future cancellation of a packet occurring inside a fully retained complete return. It does not cancel every other source in the return.

### Actual complete return 56 -> 242872

Another four-source packet is present:

    (s,j)=(0,4),(1,5),(4,8),(5,9),
    physical rows 56,76,953,1167.

Here

    J_(0,4)+J_(4,8)=B_4,
    J_(1,5)+J_(5,9)=v^5 R^2=B_4+v^5.

The four-source transfer is again v^5, hence is invisible under the `0111` mask. No actual boundary occurrence at time 4 is needed or removed.

All assertions about presence and creator inputs come from independent truth-table replay, not from the transfer identity.

## 5. An infinite actual source family with only one pulse of total response

### Theorem 5.1

Start from the zero right seed and use the boundary prefix 0111. The later drive can be arbitrary. Then the sources

    B: r_1(1)=1,
    E_s: r_(s-2)(s)=1, s>=4,

all actually occur. Their combined unmasked first-cell contribution is exactly v^3. Thus this infinite source family contributes nothing to visible samples: w(3)=1.

### Proof of presence

The first four updates yield

    0 -> 0 -> 1 -> 2 -> 6.

The creator formula at time 1 gives r_1(1)=1. At time 4 the row has rightmost position 3 and edge bits (x_1,x_2,x_3)=(0,1,1). Theorem 3.1 applied at that actual row gives r_(s-2)(s)=1 for every s>=4, independently of the later drive.

### Formal-series cancellation

The infinite sum is coefficientwise finite: the earliest arrival from E_s is time 2s-1. Thus

    sum_(s>=4) J_(s,s-2)
      = v^4 R^3/(1+vR)
      = v^3 R^4.

Since R^2=v^2(1+R^4),

    J_(1,1)+sum_(s>=4) J_(s,s-2)
      = vR^2+v^3 R^4
      = v^3.                                                 (5.1)

### Explicit source-labelled involution

For a fixed sink time T, consider all positive half-line paths from B, all paths from E_s that can reach T, and (only for T=3) the immediate, no-step path of the actual drive occurrence w(2)=1.

A B-path starts at site 2, time 2.

* If it is the one-step path 2->1 ending at time 3, pair it with that immediate boundary path. Other, later paths from w(2) are not removed.
* If its first two steps are left-right or right-left, exchange 2->1->2 with 2->3->2 and retain the entire remaining path.
* Otherwise it begins with at least two right steps. Let q>=2 be the number of initial right steps before its first left step. Delete that prefix and the first left step. The remainder starts at site q+1, time q+3: the actual source E_(q+2).
* For an E_s-path, prepend s-2 right steps from site 2 and one left step. This is the inverse of the preceding case.

All paths remain on positive sites. Every map preserves the observation time, changes the labeled term, and is its own inverse. The cases are disjoint and exhaustive. The finite path set therefore has even cardinality for every T. This proves (5.1) and the selected boundary-path cancellation without assuming the observed zero-seed response is already periodic. QED.

This does not remove the whole tail of boundary occurrence w(2), only its one immediate path if that explicit matching is used. Under visible sampling even that added path is unnecessary, since the residual pulse is already masked.

## 6. Where the matching attempt first fails to close

The dyadic identity does not prove that a proposed translated mate exists in the actual history.

Inside the complete return from 56, take the real source

    (s,j)=(2,4), physical row 247, boundary 1, local inputs 1011.

Its source value is one. For d=4 the identity would cancel it with J_(6,8) against the real boundary occurrence B_6. But the actual row at time 6 is 4048 and its inputs at positions 7,8,9,10 are 1111, giving

    r_8(6)=(1+1)(1 OR 1)=0.

The proposed mate is absent. It cannot be added to the history merely because the propagator identity would use it. This refutes automatic mate availability for this specific dyadic matching rule, not all source matching. The next actual firing on this same characteristic j-s=2 is (s,j)=(9,11), with no intervening firing on that characteristic. It is a Q birth, whereas the source at (2,4) is a Q death. The actual gap is 7, not the proposed dyadic gap 4; neither a missing mate at time 6 nor a quiet intervening segment justifies treating the source line as permanently exhausted.

There is also a concrete reuse hazard in this same complete return. The candidate source packets

    {(0,4),(1,5),(4,8),(5,9)}
    {(4,8),(5,9),(8,12),(9,13)}

share the actual occurrences (4,8) and (5,9). Deleting both packets as though they were disjoint consumes these two occurrences twice. XOR bookkeeping or an explicit disjoint source/path matching must account for that overlap.

The receipt identifies every physical row and creator in these examples. No replacement boundary, artificial tail, or independent source selection is used.

## 7. Precise C2 frontier after this continuation

Proved here: an actual-source identification and all-time matching for an unbounded-width edge family; a uniform dyadic kernel packet law; explicit all-future visible cancellation of actual packets in two complete returns; an infinite actual source family with finite-pulse total response; and scoped failures of automatic mate availability and disjoint packet use.

Not proved: that the remaining actual sources admit a source-initialized matching whose residual visible response is eventually periodic, for every finite seed and every periodic drive. No rank, bounded residual count, canonical complete matching, or induction through arbitrary concatenations of returns has been established. The number of locally removable packets is not a progress measure.

A further argument must either cover the residual creator configurations and overlaps in the actual common history, or control their aggregate observable contribution directly. The first unproved implication is therefore global composability/coverage of the actual-source cancellation, not another local propagator identity.

C2 remains the sole live frontier. These are continuation lemmas within C2, not new independent branches and not catalog entries asserted to have been integrated.

## 8. Verification

Run

    python3 check_c2_source_packets.py

The standard-library checker writes `c2_source_packet_checks.json`. It checks:

* 32 local truth-table transport cases and 512 whole-row cases;
* integer kernels by dynamic programming versus the reflection formula;
* the checkpoint first-down identity as integer counts;
* dyadic source identities at finitely many parameters as regression;
* complete physical-row and creator annotations for the two returns;
* the positive packets and the missing-mate/reuse witnesses;
* explicit involutivity on 9,724 path terms at sink times through 19;
* the edge induction's local cases and representative arbitrary-width encodings.

The all-time and all-width conclusions rely on the written inductions, formal-series identity, and path bijections above. The finite tests validate implementations and explicit witnesses; they are not asymptotic extrapolation. There was no external-agent or proof-assistant validation.
