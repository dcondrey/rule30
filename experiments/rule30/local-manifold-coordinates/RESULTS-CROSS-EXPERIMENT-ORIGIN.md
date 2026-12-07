# Cross-experiment constraints on the mask and orbit approaches

Date: 2026-09-26.

## 1. Registered ancestry audit of the retained reset family

The [paired-front report](../p1-period2-invariant/RESULTS-PAIRED-FRONT-RETURN.md)
has an all-length family `y_M`, `M=25+7k`, with arbitrarily large resets
under comparison with `F^4(y_M)`. Its initial left word is the truncation
of `10101000101(1110011)^infinity`, its center is zero, and its finite
right seed has ones at positions 3, 4, and 9. The stored certificate
contains five controls at M=25,32,39,95,137.

The separate [ancestry theorem](../finite-ancestry-tail/RESULTS.md)
shows why finite past information must be distinguished from singleton
origin. The new audit computes finite-predecessor depth only for the
five already stored initial rows, not their previously tested forward
traces, shield closure, reset distances, or any new seed census.

If these depths suggest a uniform statement, attempt a proof using the
four-state right-to-left inverse transducer applied to the fixed prefix
and repeated seven-bit block. A finite sample alone will not establish
an all-M ancestry bound. Stop without increasing the control list if a
uniform certificate is unavailable. This test addresses whether the
retained reset obstruction also constrains deeply ancestral seed rows;
it cannot prove an ancestry-sensitive rank or P1.

## 2. Exact ancestry depth of every reset-family member

**Theorem.** For the retained rows `y_M`, `M=25+7k`,

```text
d_fin(y_M) = 0 if k is even, and 2 if k is odd.                    (1)
```

Here `d_fin` is the number of successive finite predecessors. This is
an all-k statement established by a finite inverse-transducer cycle,
not an extrapolation of the five saved examples.

Read a finite row from its right edge to its left edge. Given an output
bit y and the two already reconstructed parent bits `(b,c)` to its right,
left permutivity gives

```text
a = y XOR (b OR c),             (b,c) -> (a,b).                     (2)
```

Start at `(0,0)` beyond the right edge. A finite predecessor exists
exactly when the state after the entire row is `(0,0)`: this makes the
entire remaining zero-output left tail reconstruct to zeros. Conversely,
the zero-input transition on states encoded by `2b+c` is

```text
0 -> 0,       1 -> 2,       2 -> 3,       3 -> 3.                  (3)
```

No nonzero state can reach zero. Thus any other ending requires an
infinite nonzero parent tail and cannot be a finite predecessor.

Cascade three copies of (2), feeding each newly reconstructed bit to
the next copy. The first h layers yield finite predecessors exactly
when their h final states are all zero. The known reset rows have the
following exact right-to-left word, including their center zero:

```text
y_M = U V^(k+2),
U = 100001100010101000101,       V = 1110011.                       (4)
```

The fixed right tail at sites 9 through 1 is `100001100`; the next
zero is the center, and the eleven remaining prefix bits are the
retained left transient. The three-layer state after U is `(1,2,2)`.
Feeding one complete block V gives the exact two-state cycle

```text
(1,2,2) --V--> (0,0,3) --V--> (1,2,2).                            (5)
```

There are k+2 blocks, with the same parity as k. At even k the first
inverse layer already fails the finite-tail condition. At odd k the
first two layers pass and the third fails. This proves (1).

The five existing controls have depths `0,2,0,0,0` at
`M=25,32,39,95,137`, respectively. They agree with (1), but the proof's
unbounded quantifier comes from (3)--(5).

`verify_reset_ancestry_lasso.py` imports no generator. It reconstructs
each inverse gate by solving the numbered Rule 30 truth table, checks
the two complete block transitions, the zero-tail transition, and the
word decomposition against the retained source certificate. It also
independently checks the predecessor chains of the five stored rows
and rejects a corrupted cycle. The receipt is
`reset_ancestry_verification.json`; no old forward trace, shield
closure, reset calculation, or census is rerun.

## 3. Why this obstruction does not settle the singleton-origin domain

For a nonzero finite row y let `w(y)=max supp(y)-min supp(y)+1`.
The existing unique-ancestral-core criterion gives

```text
J(y) = w(y)-1-2*d_fin(y) = width(ancestral core)-1 >= 0.            (6)
```

Both endpoints expand by one, and finite injectivity gives
`d_fin(F(y))=d_fin(y)+1`. Consequently `J(F(y))=J(y)`.
Moreover `J(y)=0` exactly when y lies on the orbit of a translated
singleton. Fixing the support midpoint at zero selects the orbit of
the singleton at zero. This invariant is the retained ancestry
criterion, not a new monotone rank.

For (4), `w(y_M)=M+10`, so the new exact values are

```text
J(y_M) = M+9 for even k, and M+5 for odd k.                         (7)
```

These deficits are unbounded and remain unchanged under every forward
iterate. At the large-reset time three, the first row has finite
ancestry depth three or five; its lag-four partner has depth seven or
nine. Simply advancing farther can increase their absolute ancestry,
but cannot remove (7).

The family remains a valid obstruction to local reset bounds over
arbitrary finite same-orbit pairs. It is uniformly outside the
singleton-origin class. It therefore does not rule out a reset
argument that genuinely uses `J=0`. No such argument is supplied:
the invariant by itself is constant, and hence gives no descent.
General LE includes finite rows with positive J, so restricting to
J=0 would address the singleton P1 target rather than prove all of LE.

The separate right-half rigidity theorem supplies another precise
origin condition. At nominal singleton age n, fixing endpoints
`[-n,n]`, the complete actual right half, and h finite predecessors
leaves exactly `2^max(0,n-2h-1)` possible rows. Uniqueness begins at
`h=floor(n/2)`. This explains why a fixed amount of past information
is insufficient as n grows. Its hypothesis includes the complete
actual right half, not just the Z-mask or a center prefix; it cannot
be inserted into the mask argument without proving that hypothesis.

## 4. The mask and wave-source experiments already share an exact interface

Let `C=x0`, `R=x1`, `S=x2`, and let `b_t=R_t(1-S_t)` be the run-end
wave source at site one. The retained
[single-source pin](../descent-wave-source/RESULTS-SOURCE-PIN.md) proves
`R_t=b_t OR b_(t+1)` whenever `C_t=0`. Therefore

```text
Z_t = (1+C_t) * (b_t OR b_(t+1)).                                  (8)
```

This is a direct link between the mask and wave coordinates, with no
new simulation. It also specifies the information loss: source changes
can be hidden by the OR or by a center-one phase. Source mismatch counts
cannot be identified with mask mismatch counts.

The [activation-delay theorem](../activation-delay-defects/RESULTS.md)
already retains a hypothetical center period, its lag multiple, and
the singleton's finite origin. It forces logarithmically many changes
in zero-run activation delays; each changed delay gives exactly two
lag defects in column minus two. The lower bound applies to every
positive period multiple. Its missing ingredient is a conflicting
upper bound in the same compatible domain. The finite activation
alphabet does not provide an autonomous finite-state update.

Thus the wave and activation experiments already provide a direct
conditional consequence for the actual P1 orbit. The mask-degree
sequence has not supplied the needed upper bound. Combining the
coordinates is useful for locating the same residual information,
but does not independently constrain its production.

## 5. What the other exact results prevent us from dropping

The [three-source decoder](../descent-wave-source/RESULTS-SOURCE-BAND.md)
recovers four ordinary cells from eight time layers of three adjacent
sources. Its relaxed observation graph admits a spurious cycle; one
additional exterior Rule 30 equation excludes that cycle. This is a
successful example of retaining exterior compatibility. The theorem
proves nonperiodicity of a source band, not of its individual members
or the center alone.

The [wave pole theorem](../one-way-rise-wave/RESULTS-POLAR-TRANSFER.md)
proves unbounded periods and noncancelling poles for actual boundary
transfers, but also an exact rational limit along a dyadic subsequence.
The omitted polynomial correction satisfies
`P_(2^k-1)=C+1/(1+T+T^2) mod T^k`: it carries increasingly many of
the unknown center bits. The boundary complexity therefore cannot
replace control of this correction. This is an exact archive example
of a growing complexity statistic failing to resolve the target trace.

For the period-two wedge route, the
[uniform shift theorem](../prove-the-repaired-binary-wedge-horizon/RESULTS-uniform-shift-inheritance.md)
closes maximal-drop inheritance, but yields only a lower bound on a
new maximum. Reversing it requires the full ordered-source seam, and
the retained counterexamples prevent an unconditional reverse step.
Its kernel-checked BWH+-to-RW bridge is conditional on BWH+ and the
separate small cases. The spatial mask-degree calculation has no
proved transfer to that seed-variable obstruction.

The new result in this comparison is (1), with its origin-deficit
consequence (7). The remaining connections reuse proved identities
and identify their hypotheses and missing implications. LE, R1,
BWH+/PSI, and all three prize problems remain open.
