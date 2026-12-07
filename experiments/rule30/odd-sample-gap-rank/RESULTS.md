# Either sampling phase detects eventual periodicity of the driven neighbour

Date: 2026-09-24. **Uniform trace theorem, using existing verified graph
certificates. No prize problem is solved.**

The subsequent [period-preservation theorem](RESULTS-PERIOD-PRESERVATION.md)
removes the period multiplier below: rho and q have exactly the same
eventual periods. Its separate rank certificate strengthens this result.

Consider the Rule 30 right half-line with the prescribed alternating
boundary `s(t,0) = t mod 2`. For every initial right row, finite or infinite,
write

```text
rho_k = s(2k,1),       q_k = s(2k+1,1).
```

**Theorem.** The following are equivalent:

1. `rho` is eventually periodic.
2. `q` is eventually periodic.
3. The full first column `s(t,1)` is eventually periodic.

The new implication is **2 implies 1**. The proof covers every eventual
period of `q`. It uses a finite-multiplicity property of the already
verified width-24 gap graph with certified forbidden-word avoidance.
The rule simulations and UNSAT certificates underlying that graph were
not rerun.

A separate, simpler certificate gives a quantitative special case:

> If `q_(k+1) = 1-q_k` for every `k >= K`, then
> `rho_k = q_k` for every `k >= K+16`.

These statements concern the driven right neighbour. They do not prove
that either observation is eventually periodic for an unresolved finite
right seed, or nonperiodic for the singleton center column.

## 1. The pulse code

The [exact reconstruction theorem](../sampled-trace-reconstruction/RESULTS.md)
gives

```text
rho_k = 1  ==> q_k = 1,
rho_k = 0  ==> q_(k+1) = 1-q_k.
```

The existing actual-right constraints exclude `11` and `00000` from
`rho`. Thus consecutive ones are separated by `g` zeros, where
`g in {1,2,3,4}`. The interval from one rho-one to just before the next
has these exact outputs:

| Gap `g` | Rho block | Odd-time block | Token word |
|---:|---|---|---|
| 1 | `10` | `10` | A |
| 2 | `100` | `110` | B |
| 3 | `1000` | `1010` | AA |
| 4 | `10000` | `11010` | BA |

Here `A=10` and `B=110`. The odd-time column, starting at a rho-one,
has a unique tokenization: each zero ends a token whose run of preceding
ones has length one or two. This follows from the table; it is not an
assumption of unique parsing of the gap words themselves.

The gap parsing is initially ambiguous: `AA` could represent one gap 3
or two gaps 1, and `BA` could represent one gap 4 or gaps 2 then 1.
The dynamical constraints in the existing graph limit that ambiguity.

## 2. The existing graph and the new finite certificate

The [gap-set report](../../../docs/rule30/RESULTS-other/RESULTS-gap-set-automaton.md)
constructs a sound finite graph containing every actual gap itinerary.
The original graph has 15,424 subset states. Its refinement by 177
previously certified forbidden words has 18,739 states. An edge labelled
`g` advances from one rho-one to the next, enforcing `0^g 1`.

The refined graph is an overapproximation: an admitted path need not
have an actual right-row realization. The proof below establishes a
property of **every** path in its recurrent components, so this direction
of approximation is sufficient.

The source graph is
[`refined-graph-w24.npz`](../gap-set-automaton/refined-graph-w24.npz), SHA-256

```text
3777a3949b889d20aa0b632c53db3e5cadae35f52b99e4dd0d98d8e24655cdc0
```

Its existing
[`refinement-verification-w24.json`](../gap-set-automaton/refinement-verification-w24.json)
records 74,956 independently checked product edges and full reachability.
The new checker matches the graph and report hashes against that record.
It does not treat the new certificate as an independent proof of the old
Rule 30 transition or forbidden-word encodings.

The construction assigns a level to each original state, nondecreasing
on every edge and strictly increasing between distinct components.
Every infinite path eventually has constant level. Inside a level,
expand gap edges into token edges: gaps 1 and 2 take one token edge;
gaps 3 and 4 take two, with an intermediate vertex. All recurrent
behaviour is retained.

There are 628 pairs of distinct outgoing edges with the same token at
one vertex. Call their two endpoint states a fork. A supplied set of
1,150 ordered pairs has three properties:

* It contains every fork.
* Whenever a pair can advance on the same token on both sides, the
  resulting pair also belongs to the set.
* No pair has equal coordinates.

[`check_output_certificate.py`](check_output_certificate.py) verifies
these assertions directly, without computing components or searching
the product graph. It also verifies the level ordering on all 33,035
nonempty source edges. There are 562 matching-token successor checks
inside the supplied pair set. The largest expanded component has
1,907 vertices.

## 3. Why this implies finite multiplicity, then periodicity

**No merging of distinct equal-output paths.** Two distinct finite paths
within one component cannot have the same starting vertex, ending vertex,
and token word. At their first different edge they create a fork.
Following their common token word would take a pair in the closed set
to a pair with equal coordinates at the common ending vertex, which the
certificate forbids.

Consequently, in a component with `M` expanded vertices, at most `M^2`
finite paths have any one specified token word: each ordered pair of
endpoints admits at most one. There are also at most `M^2` infinite
paths with any one specified infinite token output. Otherwise choose
`M^2+1` distinct infinite paths and a finite prefix length long enough
to distinguish all of them, contradicting the finite-path bound.

Now suppose `q` is eventually periodic, with period `p`. Discard the
finite prefix before the actual gap path stays in one component, and
start at a later rho-one, beyond the periodicity onset. Its odd-time
output starts at a token boundary. A sufficiently late period of `q`
contains a positive number `d` of zeros, so tokenization gives a
`d`-periodic token word; those `d` tokens have total binary length `p`.

Let `F` be the set of all infinite paths within this component with
that exact token output, allowing every starting vertex. The actual
expanded path belongs to `F`, and `|F| <= M^2`. Deleting `d` token
edges maps `F` into itself. Iterating a function on a finite set makes
every member eventually periodic. Thus the expanded path eventually
repeats after `m*d` token edges for some `1 <= m <= M^2`.

To translate back to rho, a token leaving an original vertex starts
with a rho-one; a token leaving an intermediate vertex starts with a
rho-zero. The rho strings emitted by individual token edges are

```text
A from an original vertex: 10
A from an intermediate vertex: 00
B from an original vertex: 100.
```

There are no B-edges from intermediate vertices. Hence the repeated
expanded path reconstructs an eventually periodic rho. One period is
`m*p` in rho-index units, with

```text
1 <= m <= 1907^2 = 3,636,649.                             (4)
```

This bound is deliberately coarse. It is a period bound after an
unspecified transient, not a bound on when an arbitrary right row enters
its final graph component. It also does not assert that `p` is the
minimal eventual period of rho.

The reconstruction formula from the earlier theorem proves 1 implies 3;
decimation proves 3 implies 2. This completes the three-way equivalence.

## 4. A stronger bound for alternating odd-time output

If `q` alternates forever from index `K`, none of its subsequent tokens
is B. After the first rho-one at some `a <= K+4`, every gap is therefore
1 or 3. This restriction can use the original width-24 graph, without
the forbidden-word refinement.

There is a nonnegative integer rank on all 15,424 original states such
that every gap-1 transition weakly decreases rank and every gap-3
transition strictly decreases it. The universe state has rank 7 and
no state has larger rank. The rank histogram is

| Rank | States |
|---:|---:|
| 0 | 12,529 |
| 1 | 2,843 |
| 2 | 28 |
| 3 | 14 |
| 4 | 3 |
| 5 | 3 |
| 6 | 3 |
| 7 | 1 |

This already proves that **every finite contiguous gap word over
`{1,3}` contains at most seven occurrences of 3**, at any onset in an
actual right trace. The positions of those occurrences need not follow
a common periodic spacing. Gaps 2 or 4 are outside this rank statement.

For an infinite `{1,3}` continuation there is a stronger certificate.
Positive extinction heights mark states with no infinite continuation
using those two labels; each outgoing nonempty edge strictly decreases
that height. Height zero marks 2,365 remaining states, each with a
height-zero successor. An actual infinite path cannot enter a state
with positive height.

Starting at the unrestricted universe, the viable state sets after
zero through three gaps are

```text
{0}
{5,7}
{13,14,20,22}
{32,35,37,53,58,60}.
```

A supplied 155-state set contains the last set, is closed under every
viable transition, and has **no viable gap-3 edge**. These are direct
certificate checks. Therefore every infinite gap word over `{1,3}`
satisfies `g_j = 1` for all `j >= 3`, indexing its first gap by zero.

Each of its first three gaps advances by at most four rho indices.
By index `a+12 <= K+16`, rho alternates from a one aligned with a
q-one. Hence `rho_k = q_k` for all `k >= K+16`, proving the quantitative
special case.

The rank certificate is
[`certificate.json`](certificate.json); the separate direct checker is
[`check_certificate.py`](check_certificate.py). It checks 5,383 rank
inequalities and all extinction-height and closed-set obligations.
The [source graph's existing verification](../gap-set-automaton/verification-w24.json)
supplies the previously checked 61,696 strip edges. The new work does
not regenerate those transitions.

## 5. Scope and the missing prize-level step

The new all-period theorem excludes an aperiodic sampled even-time
neighbour hidden behind an eventually periodic odd-time neighbour under
this particular alternating drive. It does not say that the whole
right half-plane is determined, or periodic, and it does not apply
without proof to a different center drive.

It is compatible with the graph's three branching recurrent components:
they can still support aperiodic token outputs. The proof controls
multiplicity over one fixed output, not which outputs occur. No surviving
graph path is promoted to a Rule 30 realization.

For a hypothetical finite full row maintaining an alternating center,
the [existing eventual-periodicity lemma](../p1-period2-invariant/RESULTS-RIGHT-SEED-MARGIN.md)
already requires rho to be non-eventually-periodic. The new theorem
requires **both temporal phases of the right neighbour** to be
non-eventually-periodic. It therefore permits either phase to be used
in a future periodicity contradiction. No such contradiction for every
finite right seed is established here.

The [official prize questions](https://rule30prize.org/) concern the
singleton center column. Neither the general period-two exclusion nor
any of P1, P2, or P3 follows from the present theorem alone.

## 6. Verification files

The scripts derive only new certificates from existing graph files:

```sh
uv run --no-project python -B experiments/rule30/odd-sample-gap-rank/build_certificate.py
uv run --no-project python -B experiments/rule30/odd-sample-gap-rank/check_certificate.py
uv run --no-project python -B experiments/rule30/odd-sample-gap-rank/build_output_certificate.py
uv run --no-project python -B experiments/rule30/odd-sample-gap-rank/check_output_certificate.py
```

The direct checkers import neither builder. They use no component-finding
or product-search algorithm. Results and hashes are saved in
[`verification.json`](verification.json) and
[`output_verification.json`](output_verification.json). Invalid rank and
closed-set controls are rejected; the output checker also rejects an
empty pair certificate and one containing a diagonal pair.

The mathematical implication from finite output multiplicity to eventual
periodicity is the finite-set argument in section 3. The files do not
claim that a finite graph check by itself proves an unrestricted
periodicity or prize theorem.
