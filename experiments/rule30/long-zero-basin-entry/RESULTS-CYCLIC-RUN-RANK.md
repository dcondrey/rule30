# Cyclic run count can increase while both symbol counts stay fixed

A periodic boundary with one cyclic one-run can transmit a periodic
first-neighbor word with three cyclic one-runs, without changing its
one-count, zero-count, or least period. The example starts from the zero
right row and uses the prescribed wall throughout. It refutes a proposed
run-count induction and every correction depending only on the two symbol
counts. It is not a counterexample to eventual periodic response: that
response is exactly determined here.

Evidence: a written all-parameter corollary of the retained response
formulas, with an independent finite control. No new settling theorem,
period census, or P1 closure is claimed.

## 1. Claim card and provenance

| Item | Exact scope |
|---|---|
| Candidate induction | The cyclic one-run count of an eventually periodic first-neighbor response should not exceed that of its prescribed wall; permit an additional arbitrary function of the one-count and zero-count. |
| Domain | Rule 30 on sites `i>=1`, prescribed site-zero wall, zero initial right row, and the same phase and period for the compared words. |
| Retained information | Every actual right-side update and its evolving finite tail; no controller is inserted into the wall, and no exterior cells are refreshed. |
| Closest results | Sections 2–3 of [the long-zero response proof](RESULTS.md), particularly equations (2) and (4)–(7); the [constant-one capture theorem](../one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md#2-uniform-capture-by-a-constant-one-wall); and the [reset-return composition scope](../reset-return-composition/RESULTS.md#5-coverage-and-nonextensions). |
| Distinction | This is a rank on transmitted temporal words. Spatial row energies, finite prefix resets, and cylinder-entry claims are different objects. |
| Decisive test | The first permitted parameter `J=22`, checked from zero through two periods by independent packed and numbered-rule updates. |
| Controls | The all-zero wall; the five-step captured-prefix chain for both exterior bits; the zero-run sampling convention. |
| Scaling rule | The retained formulas prove all `J>=22`; the finite control is not extrapolated. No larger word or horizon census is needed. |

The full catalog was searched across all prize routes for periodic walls,
run induction/reduction/composition, cyclic and temporal run counts,
transmitted run ranks, and run budgets. The cited response formulas supply
the construction. No matching count-preserving transmission-rank
counterfamily was located. This is a consequence of those formulas, not a
claim that their underlying response was newly discovered.

For a finite binary word `w`, let `|w|_1` and `|w|_0` be its symbol
counts. Let

    N(w) = #{i modulo |w| : w_(i-1)=0 and w_i=1}

be its number of cyclic one-runs. Thus the cut used to print a word does
not create an extra run. All words below are nonconstant.

## 2. The count-preserving family

**Theorem.** For every integer `J>=22`, put `L=J+2` and `P=2J+2`.
Drive the zero-initial Rule 30 right half-line by the repeated wall word

    c = 1^(J+2) 0^J.

Starting at time `P`, its first-neighbor trace repeats the word

    r = 10101 0^(J-2) 1^(J-1).                              (1)

Both `c` and `r` have least period `P`, have `J+2` ones and `J` zeros,
but

    N(c)=1,                    N(r)=3.                     (2)

**Proof of onset and response.** Impose Rule 30 at positive sites:

    x_i(t+1)=x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t)),
    x_0(t)=c_(t mod P),          x_i(0)=0 for i>=1.

During the first `L>=24` boundary-one updates, the retained capture
theorem puts the first pair in `01` by time nine and keeps it there.
The first following zero update makes site one equal to one, after
which it stays one while the wall stays zero. With that site as a
constant-one boundary, two successive nine-step captures fix the next
four cells as `0101`. Therefore after nineteen zero updates the first
five cells are `10101`; the remaining zero updates preserve them.
Since `J>=22`, this holds at time `P`. This argument already works for
every initial right row, and in particular for the required zero row.

From prefix `10101`, the first five boundary-one updates have the
all-exterior prefix sequence

    10101 -> 00101 -> 11101 -> 00001 -> 10011 -> 01110.

The last state has pair `01`, which stays fixed through any remaining
one updates. Thus the neighbor samples at the one-run offsets
`0,...,L-1` are one exactly at offsets `0,2,4`.
At the following zero-run offset zero, the pair is still `01`, so
the neighbor sample is zero. After that first zero update it is one
for every remaining zero-run sample. Samples are taken before the
corresponding update. The complete period word is consequently

    10101 0^(L-5) 0 1^(J-1)
      = 10101 0^(J-2) 1^(J-1),

as in (1). The same nineteen-step capture returns the first five cells
to `10101` before this zero run ends. Induction over whole periods
proves the stated infinite trace, with onset `P`, retaining the actual
right tail throughout.

**Proof of counts and least periods.** In `r` the final `J-1` ones
join its initial one across the cyclic cut. Its cyclic one-run lengths
are therefore `J,1,1`, and its intervening zero-run lengths are
`1,1,J-2`. Hence its total counts are `J+2` ones and `J` zeros, exactly
those of `c`, while (2) holds. The wall has only one cyclic one-run,
so it is not a proper power. The response has a unique longest one-run,
of length `J>1`, so it too is not a proper power. Both words therefore
have least period equal to their length `P`. QED.

## 3. The proposed scalar rank cannot be repaired by total counts

**Rank obstruction.** Fix `alpha>0` and any real-valued function `Phi`
of the two symbol counts. The score

    E(w)=alpha*N(w)+Phi(|w|_1,|w|_0)                       (3)

cannot be nonincreasing for all eventually periodic transmissions of
prescribed Rule 30 walls from finite right rows.

The theorem supplies finite zero initial data and an exact eventual
response with

    E(r)-E(c)=2*alpha>0.

No regularity, boundedness, or linearity of `Phi` was used. The same
argument allows a positive coefficient `alpha` depending only on the
symbol counts or total period, and permits normalizing the score by
that common period. In particular, fixed linear duration corrections
`beta*|w|_1+gamma*|w|_0` cannot repair the proposed rank.

This does not exclude a quantity retaining the ordered run lengths,
the full wall word, several columns, or an appropriate history. It does
not refute a proof using a different direction of comparison or a
different induction object. It also does not refute arbitrary-wall
settling: the examples settle with precisely the wall's least period.
No full left-finite Rule 30 orbit realizing this wall is claimed; the
retained long-run theorem already excludes these words as actual
eventual center traces. The obstruction concerns a proposed universal
boundary-response induction used on a route to P1, not P1 itself.

## 4. Independent control and reproduction

The [checker](verify_cyclic_run_rank.py) compares the numbered Rule 30
truth table against the Boolean formula and evolves the case `J=22`
from zero for `92` updates. One implementation stores a finite set of
occupied positive sites and applies the numbered local rule. The other
uses a packed integer with the wall injection explicit. Neither imposes
an artificial right boundary. They agree at every step, verify entry
and return to `10101`, and recover the 46 samples in (1). Independent
cyclic counting confirms symbol counts `(24,22)`, least period `46`,
and run counts `1` and `3`.

The all-zero wall control, the five-step prefix sequence with both
exterior bits, and the initial zero-run sample distinguish the update
domain and phase convention. These finite checks audit the derivation;
the all-`J` assertion is the written proof in Section 2.

```sh
uv run --no-project python experiments/rule30/long-zero-basin-entry/verify_cyclic_run_rank.py
```

By default the command writes a receipt under `/tmp`. The saved
[receipt](cyclic-run-rank-verification.json) requires
`--write-receipt --report-sha SHA256` with this report's final hash.
