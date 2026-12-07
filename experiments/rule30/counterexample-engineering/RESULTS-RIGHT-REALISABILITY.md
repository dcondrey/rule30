# Right realisability at period two and its use on the finite-left side

Date 2026-10-12. Companion to `RESULTS.md` and `RESULTS-RELAXATIONS.md` (notation,
Lemmas A to H, Theorem B1, Lemma A0, compactness A3). Scripts and logs in
`right-realisability/`; each number below is printed by the script named beside
it (`uv run python <script>` from `13-rule30/`).

Conventions. `c_t = t mod 2` on `t >= 0`, `rho_t = x^t(1)`, `e_k = 1 - rho_{2k}`;
under an alternating centre `e_k = x^{2k}(-1)` by (L2). The period-two derivation
(`proof-sprint-20261009/track-a/PERIOD2_DECISION.md`, addenda 2 to 5) writes `h(s) =
x_1(2s) = 1 - e_s`, and its language file
`period2/logs/response_language_sat_n64.json` stores `h`-words; every word quoted
here is translated to `e`.

Outcome: C. The right half-line is eliminated from the finite-left problem: a
finite left row admits one infinite right environment sustaining the alternation
exactly when its own pinned column is accepted by every member of a decreasing
chain of finite automata (Theorem 7). The first member is a second pin at column
`-4` (Corollary 6). The remaining condition is stated in section 5.

## 1. The exact one-sided response language

`X+` is the set of infinite `e` realised by one right environment `Omega in
{0,1}^[1,inf)`; `P_n` is the set of length-`n` prefixes of responses of finite
right rows.

**Theorem 1 (exactness; recalled).** `e in X+` iff every prefix of `e` lies in
`P`. `P` is factorial and its factors are its prefixes. Proof: light cone and
compactness, `PERIOD2_DECISION.md` addendum 5 section 2 (corollary) and
`RESULTS-RELAXATIONS.md` A3; a factor at `2s` is the prefix of the response of
`F^{2s} Omega`. QED

**Depth-`d` strip.** Columns `1..d` evolve by the rule with `x^t(0) = c_t` and
`x^t(d+1) = b_t`, an arbitrary input bit at each step. `A_d` is the
nondeterministic automaton with state set `{0,1}^d`, every state initial,
transitions on `b`, and the observation `x^{2k}(1) = 1 - e_k` at even times.
`X^(d)` is the set of sequences (and words) it accepts (`strip_depth.py`).

**Theorem 2 (strip hierarchy).**
(a) `X+ subset X^(d+1) subset X^(d)`.
(b) `intersection_d X^(d) = X+`.
(c) Each `X^(d)` is sofic and factorial, and each accepted word extends to an
accepted infinite sequence.
(d) `X^(d) != X+` for every `d <= 17`.

Proof. (a) Columns `1..d` of any right half-plane form a run of `A_d` whose input
is column `d+1`; columns `1..d` of a run of `A_{d+1}` form a run of `A_d` whose
input is column `d+1` of that run. (b) Let `e in X^(2n-1)` and take an accepting
run on `e_0..e_{n-1}`. An input at time `s` reaches column 1 no earlier than
time `s + 2n - 1 > 2n - 2`, so column 1 through time `2n - 2` is a function of
the initial strip alone. The initial strip padded with zeros is a finite right
row with response prefix `e_0..e_{n-1}`. So every prefix lies in `P`, and
Theorem 1 gives `e in X+`. (c) Finite automaton; every state is initial, and
every state has a successor under either input. The observation at the next
even time is whatever column 1 holds, so every run continues. (d) The word `e =
1111011101110111010` (length 19) is accepted by `A_17` and rejected by `A_18`
(`depth_growth.py 26 18`, log `depth_growth_L26_D18.log`). By (c) it lies in an
infinite sequence of `X^(17)`, which is not in `X+`; by (a) the same holds for
every `d < 17`. QED

`X+` is the greatest set of column pairs closed under "column `i+1` exists"
(the forced values `x^t(i+1) = x^{t+1}(i) XOR x^t(i-1)` at the zeros of column
`i`, and free values at its ones). `X^(d)` is its `d`-th unfolding, a proved
overapproximation at every finite `d`. The hierarchy differs from the
inverse-cover operator of `r1-zero-set-attack/construction/SOFIC-RETURN-COVER.md`
(`r30-src-cover-operator-theorem`), a decreasing chain of initial-row sets that
supplies predecessors for a chosen observation word. `X^(d)` instead bounds the
response language from outside, by a finite automaton per depth.

`X^(1)` is exactly the set of `e` without `00`. Lemma C excludes `00`. Conversely,
in the depth-1 strip the column-1 update at even times is `rho_{2k+1} = rho_{2k} OR
b`, and at odd times `rho_{2k+2} = NOT (rho_{2k+1} OR b')`. From `rho_{2k} = 0` the
inputs `b = b' = 0` give `rho_{2k+2} = 1`, and `b' = 1` gives 0. From `rho_{2k} = 1`
only 0 is reachable. So every word without `00` is accepted.

Refutation depth (exhaustive automaton runs, no solver). The table gives the least
`d` with the word outside `X^(d)`, for the shortest minimal forbidden words of `P`
(`strip_depth_L14.log`):

| `e`-word | 00 | 11111 | 010110 | 1011010 | 101101110 | 1010101111 | 1010111010 | 1110111101110 |
|---|---|---|---|---|---|---|---|---|
| depth | 1 | 4 | 6 | 5 | 5 | 6 | 7 | 10 |

Across all minimal forbidden words of length at most 26 the largest refuting
depth per length is 1, 4, 6, 5, 5, 7, 7, 7, 10, 9, 10, 11, 13, 17, 18, 18, 18 at
lengths 2, 5, 6, 7, 9, 10, ..., 21. Of the 69 such words of lengths 22 to 26, 22 are
not refuted at depth 18. No finite depth is shown to suffice. The depths keep rising
with word length, which is evidence that `X+` equals no `X^(d)`, not a proof.
(The record `r30-rxg-language-not-of-finite-type` does not settle this either: a
sofic shift may have infinitely many minimal forbidden words.)

**Lemma 3 (no `11111` in `e`; depth 4).** Write `s, u, v, w` for columns 2 to 5.
Suppose `e_0 = ... = e_4 = 1`, so `rho_{2j} = 0` for `j <= 4`. Column 1 gives
`rho_{2j+1} = s_{2j}` and `s_{2j} OR s_{2j+1} = 1` for `j <= 3`. Column 2 at even
times gives `s_{2j+1} = s_{2j} OR u_{2j}`, so `s_{2j+1} = 1` and `s_{2j} OR u_{2j} =
1`. At odd times it gives `s_{2j+2} = s_{2j} XOR 1`, so `s_0, s_4, s_8` are equal
and `s_2, s_6` are their complement.

Case `s_0 = 1`. Then `s_2 = s_6 = 0`, so `u_2 = u_6 = 1`. Column 3 gives `u_2 = 1
XOR (u_1 OR v_1)`, so `u_1 = v_1 = 0`. It gives `u_3 = 0 XOR 1 = 1` and `u_4 = 1 XOR
1 = 0`. It gives `u_5 = 1 XOR v_4`, and `u_6 = 1 XOR (u_5 OR v_5)` forces `u_5 = v_5
= 0` and `v_4 = 1`. Column 4 at `t = 4` gives `v_5 = u_4 XOR (v_4 OR w_4) = 1`,
which is a contradiction.

Case `s_0 = 0`. Then `s_4 = 0`, so `u_0 = u_4 = 1`. From `u_4 = 1 XOR (u_3 OR
v_3)`, `u_3 = v_3 = 0`. Then `u_1 = 0 XOR 1 = 1`, `u_2 = 1 XOR 1 = 0` and `u_3 = 1
XOR v_2`, so `v_2 = 1`. Column 4 at `t = 2` gives `v_3 = 0 XOR (1 OR w_2) = 1`,
which is a contradiction. QED

The input `w` is never constrained, so this is a refutation by `A_4`, matching the
table. The five-zero exclusion of `h` is recorded as `r30-io3-rule90-five-zero-control`;
this proof locates it at strip depth 4.

The block alphabet below is already visible in
`p1-period2-invariant/RESULTS-R-STRUCTURE.md` (`r30-rst-mff-pumping-signal`). Its
period blocks `01`, `001`, `00001` and `1010000` of `h` are the gap words (1), (2),
(4) and (1, 4). The pair and triple exclusions, the time-0 exception and the
depth certificates are what is added here.

**Proposition 4 (block grammar, one-sided).** Every `e in X+` is `1^a 0 1^{g_1} 0
1^{g_2} 0 ...` with infinitely many zeros, where:
- `0 <= a <= 4` and `1 <= g_i <= 4`;
- `(g_i, g_{i+1}) != (1, 2)` for every `i`;
- `(g_i, g_{i+1})` is not `(2, 1)` or `(2, 3)` unless `i = 1` and `a = 0`;
- `(g_{i-1}, g_i, g_{i+1}) != (g, 4, 3)` for `g in {2, 3, 4}`, and `(g_1, g_2) !=
  (4, 3)` when `a >= 3`.

Proof. Each excluded configuration contains a word that `A_d` rejects: `00` (block
length 0, `d = 1`), `11111` (run 5, Lemma 3), `010110` (pair `(1,2)`, `d = 6`),
`1011010` and `101101110` (pairs `(2,1)` and `(2,3)` preceded by a one, `d = 5`),
`1110111101110` and `0110111101110` (the triples, `d = 10`). At time 0 with `a =
0` the first block has no one before it. The prefixes `011010` and `01101110` are
realised by finite right rows (models in the language file), so that exception is
genuine. QED

In `P_64` these are all the absent block pairs (`blocks.py`, log
`blocks_n64.log`); that completeness is a finite measurement.

## 2. Right constraints read on the left half-plane

**Lemma 5 (translation).** Let a configuration have `x^t(0) = c_t` for `0 <= t <=
2k + 4`, with arbitrary left and right sides. Then at times `2k` and `2k + 1`:

```
x^{2k+1}(-1) = 1                          x^{2k}(-1) = e_k
x^{2k}(-2)   = 1 - e_k                    x^{2k+1}(-2) = 1 - e_{k+1}
x^{2k}(-3)   = x^{2k+1}(-3) = e_{k+1}
x^{2k}(-4)   = (1 - e_k)(1 - e_{k+1})     x^{2k+1}(-4) = 1 - e_{k+2}
```

Proof. Apply Lambda, `a_{m+1}(t) = a_m(t+1) XOR (a_m(t) OR a_{m-1}(t))`, to `a_0 =
c` and `a_1 = (e_0, 1, e_1, 1, ...)`:
- `a_2(2k) = 1 XOR (e_k OR 0)` and `a_2(2k+1) = e_{k+1} XOR (1 OR 1)`.
- `a_3(2k) = (1 - e_{k+1}) XOR ((1 - e_k) OR e_k) = e_{k+1}` and `a_3(2k+1) = (1 -
  e_{k+1}) XOR 1`.
- `a_4(2k) = e_{k+1} XOR (e_{k+1} OR (1 - e_k)) = (1 - e_{k+1})(1 - e_k)`, using `x
  XOR (x OR y) = (NOT x) AND y`.
- `a_4(2k+1) = e_{k+2} XOR (e_{k+1} OR (1 - e_{k+1})) = 1 - e_{k+2}`.

The `a_4(2k)` line reads `a_3(2k+1)`, which reads `a_2(2k+2) = a_1(2k+3) XOR
(...)`. The identities at times `2k` and `2k+1` therefore use the pin at `2k+1` and
`2k+3`, which is alternation through time `2k + 4`. QED. Checked three ways by
`translation.py` (log `translation.log`): on 20,000 random `e`; in the forward
evolution of all 16,383 left rows of width at most 14, at times at least four
steps before their pin fails; and in the reduced forms below on `P_8`. At the
horizon the identity fails as stated: with `e_k = e_{k+1} = 0` the cell `x^{2k}(-4)`
equals the pin bit at `2k + 3` (section 3).

**Corollary 6 (the second pin).** In any configuration with an alternating centre
for all `t >= 0`, Lemma C holds iff `x^{2k}(-4) = 0` for every `k`. Lemma C holds for
every right half-plane, so every two-sided sustaining configuration, finite or
not, has column `-4` identically zero at even times. In the autonomous left
formulation (Lemma A0) the depth-1 right constraint is a second pin on the finite
left row: `x^{odd}(-1) = 1` and `x^{even}(-4) = 0`. Each deeper constraint is also
a statement about one left column: by Lemma 5, `e_{k+1}` is column `-3` at times
`2k` and `2k+1`, so `e in X^(d)` is acceptance of the even-time column `-1` (or
column `-3`) by `A_d`.

**Theorem 7 (left-only form of the intersection).** Let `L` be a finite row on
`[-N, -1]` with `y(-N) = 1`. The following are equivalent.
- (i) Some right environment `Omega` (finite or infinite) gives the orbit of `(L,
  0, Omega)` the centre `x^t(0) = c_t` for all `t >= 0`.
- (ii) The forward evolution of `L` under the boundary `c` has `x^{2k+1}(-1) = 1`
  for all `k`, and its sequence `(x^{2k}(-1))_k` lies in `X^(d)` for every `d`.

Under (ii), `x^{2k}(-4) = 0` for all `k`.

Proof. (i) to (ii): Lemma A0 makes the left half-plane the evolution of `L` and
gives the pin; its column `-1` at even times is `e(Omega)`, which lies in `X+`,
contained in every `X^(d)` (Theorem 2(a)). (ii) to (i): by Theorem 2(b) the
sequence lies in `X+`, so some `Omega` realises `rho_{2k} = 1 - x^{2k}(-1)`.
Assemble row `t` as (left evolution, `c_t`, right evolution). Every cell `i <= -1`
and `i >= 1` obeys the rule because both evolutions use `x^t(0) = c_t`. At cell
`0`, an even `t = 2k` gives `x^{2k}(-1) XOR (0 OR rho_{2k}) = e_k XOR (1 - e_k) =
1 = c_{2k+1}`. An odd `t` gives `1 XOR (1 OR rho_t) = 0 = c_{t+1}`. By induction
the assembled array is the orbit of its time-0 row. The last sentence is
Corollary 6. QED

This reduces the primary question to an equivalent one about `L` alone. The
response forced by a finite `L` is realised by one infinite environment for all
time iff `L` keeps its pin and its pinned column passes every strip automaton. Compared with (C) of `RESULTS.md`, the right
row `R` and its existential quantifier are gone. What remains is a property of
the forward orbit of one finite row, monitored on one column by a decreasing chain
of regular languages.

**Corollary 8 (reduced generate-and-check over the language).** For `e`
satisfying Lemma C, the time-0 polynomials of `anf.py` reduce to

```
y(-4) = 0,   y(-5) = 1 + e1 + e2,   y(-6) = 1 + e2,   y(-7) = 1 + e2 + e3.
```

Proof. Reduce modulo `(1 + e_k)(1 + e_{k+1}) = 0`. For `y(-4) = (1+e0)(1+e1)` this
gives 0. If `e1 = 0` then `e0 = 1`, so `e0(1 + e1) = 1 + e1`, and `y(-5) = e2 +
e0(1+e1)` becomes `1 + e1 + e2`. Likewise `e0 OR e1 = 1` turns `y(-6) = 1 + e2(e0
OR e1)` into `1 + e2`. Finally `y(-7) = e3 + e1 + e2(1 + e0(1+e1))` becomes `e3 +
e1(1 + e2)`, and `e1(1 + e2) = 1 + e2` under Lemma C. QED

So in condition (C) the even check `G_2` passes for every realisable `e`, and no
sustaining configuration of any right side has `y(-N) = 1` at `N = 4`. This is the
smallest instance of a right constraint deciding a left check. The finite
enumerations already excluded `N = 4`; here it follows from an identity.

**Proposition 9 (no localisation; finite check, pre-registered).** On the exact
language, for each depth `m` with `8 <= m <= 127` and `q = floor((m-1)/2) + 1`, no
suffix window of `e_0..e_{q-1}` shorter than `q - 2` determines `y(-m)`. The
minimal window is `q - 1` (all bits but `e_0`) except at `m = 30, 37, 51, 79, 86,
93, 107`, where it is `q - 2`. Below `m = 8` the windows are 1, 1, 1, 0, 2, 1, 2
(`window.py 127`, log `window_m127.log`). The reading fixed before the run was
that bounded windows to `m` near 100 would make the left generator a finite-state
recurrence over the language, closing period two through Lemma A. Windows grow
with `q` over the measured range, so that route is closed for suffix windows at
depths `8 <= m <= 127`. The measurement does not exclude a bounded-memory
representation of another kind: a recurrence carrying bounded hidden state (a finite
transducer reading `e`), a window that is not a suffix window, or a bounded window at
some depth `m > 127`. Excluding those needs an argument valid at every depth, and
none is given. For suffix windows up to depth 127 the completion over `X+` is as
non-local as over free sequences (addendum 3: influence 1/2 at every distance).
Corollary 8 is all the suffix-window simplification there is in that range. Because
`X+` is contained in every `X^(d)`, a window determining `y(-m)` over `X^(d)` would
determine it over `X+`, so the same holds over each `X^(d)`.

## 3. Fixed rows: the first empty level and its certificate

For fixed `L` the right prefixes compatible through time `H` form a nonempty set
iff the pin holds to `H` and `e(L)_0..e(L)_{floor(H/2)}` lies in `P`
(`RESULTS-RELAXATIONS.md`, A0 and A3). The first empty level is therefore
explained either by the pin of `L` or by the shortest suffix of `e(L)` outside
`P`. That suffix is a minimal forbidden factor, refuted exhaustively by `A_d`.
The rows below are the left halves of the record two-sided witnesses of
`prefix_overhang_n48_f0_W12_94.log`, with leading zeros removed (`fixed_rows.py
41`, log `fixed_rows_W12_41.log`).

| `N` | pin fails | `e(L)` leaves `P` | cause of the first empty level | certificate |
|---|---|---|---|---|
| 8 (`10000001`) | 17 | index 8, time 16 | right | `010110`, pair (1,2), depth 6 |
| 13 | 17 | index 8, time 16 | right | `00`, Lemma C, depth 1 (`x^{14}(-4) = 0`: pin fails at 17 = 2k+3) |
| 14, 15 | 19, 21 | never before the pin | pin | `x^t(-1) = 0` |
| 16 | 25 | never before the pin | pin | `x^{25}(-1) = 0` |
| 20 (`W = 20`, `K = 14`) | 37 | index 17, time 34 | right | `101101110`, pair (2,3), depth 5 |
| 29, 33, 34, 36, 37, 38 | 37 to 47 | never before the pin | pin | `x^t(-1) = 0` |
| 30 | 47 | index 19, time 38 | right | `00`: `x^{36}(-4) = 1`, second pin |
| 35 | 45 | index 21, time 42 | right | length-19 factor `1010111101010101011`, depth 13 |
| 39 | 49 | index 24, time 48 | right | `00`, Lemma C, depth 1 (`x^{46}(-4) = 0`: pin fails at 49 = 2k+3) |
| 41 | 53 | index 24, time 48 | right | `00`: `x^{46}(-4) = 1`, second pin |

Each death time equals the recorded two-sided `W + K` at its width, so for these
rows the language oracle and the fixed-row tree agree. Where the pin still holds at
`2k + 3` (`N = 30, 41`), a death by `00` at `(k, k+1)` is the single cell `x^{2k}(-4)
= 1` of the forward evolution of `L` (Corollary 6) and needs no right-hand
computation. Where it does not (`N = 13, 39`), the cell is 0 and the certificate is
Lemma C itself (`second_pin_rows.py`, log `second_pin_rows.log`, evaluates the
cell directly). Every explanation is specific to its row: a nonempty finite tree is
not an extension proof, and no extension mechanism was found.

## 4. Singleton origins

No property of singleton-derived left rows was proved, and none is used. The left
part of `x^T` evolves, while the centre alternates, as the actual singleton orbit.
Its left-edge diagonals are therefore the universal eventually periodic sequences
of `r30-ldf-left-diagonal-reset-law`, rather than those of an arbitrary `L`. The
forward cascade `D_d(t+1) = D_{d-2}(t) XOR (D_{d-1}(t) OR D_d(t))` carries the edge
diagonals toward columns `-1` to `-4`. Read sideways, the same half-plane is the
completion, which has influence 1/2 at every distance (addendum 3) and no bounded
suffix window over the language at depths 8 to 127 (Proposition 9). No transfer of the edge periodicity to
the monitors of Theorem 7 was found. Free-history reachability is not used anywhere above.

## 5. Remaining compatibility condition

```
(C+)  There exist N >= 114 and a row L on [-N, -1] with y(-N) = 1 whose forward
      evolution under x^t(0) = t mod 2 satisfies
        (P1) x^{2k+1}(-1) = 1 for every k, and
        (P2) (x^{2k}(-1))_k is accepted by A_d for every d,
             equivalently avoids every minimal forbidden word of P.
```

Proved about (C+):
- It is equivalent to a left-finite configuration with an alternating centre and
  an arbitrary right side (Theorem 7). It is (C) of `RESULTS.md` with the right
  row eliminated.
- A solution satisfies the second pin `x^{2k}(-4) = 0` (P2 at `d = 1`).
- Its `e` obeys the block grammar of Proposition 4 and is aperiodic (Lemma A).
- `N >= 114`. The corollary in section 2 of addendum 5 states, at phase `f = 0`
  (centre `t mod 2`, the phase of (C+)), that `S_j(W)` is empty for some `j` iff no
  left-finite configuration with left support in `[-W, -1]` and an arbitrary right
  half-line has the alternating centre for all `t >= 0`; that configuration is (i)
  of Theorem 7. Support in `[-W, -1]` covers every row with `y(-N) = 1` and `N <=
  W`. The phase-0 extinction is exact at every `W` from 12 to 81 from the language
  to `n = 48` (`prefix_overhang_n48_f0_W12_94.log`), which starts at `W = 12`; the
  widths below 12 follow from the exhaustive depth-4 census to `N = 24`
  (`fixed-strip/census_N24.log`), since `X+` is contained in `X^(4)`; and every `W`
  from 82 to 113 is exact from the language to `n = 64`
  (`prefix_overhang_n64_f0_W80_126.log`, each line an exact
  value, not a bound at the language cap; `W = 114` is the first truncated line).
  The phase-1 value 114 belongs to the other phase and is not used here. The bound
  is for (P2) at every `d`; it does not transfer to a single fixed `d`, whose
  language `X^(d)` is larger (`RESULTS-FIXED-STRIP.md`).

Not proved:
- No finite `d` is shown to make (P2) equivalent to its depth-`d` truncation: the
  hierarchy is strict to `d = 17`, and refuting depth grows with word length.
- No suffix-window reduction of the left generator over the language exists at
  depths 8 to 127 (Proposition 9); other bounded-memory forms are not excluded.

An exclusion proof must couple the left edge of the evolution of `L` to the
column-`-1` monitor at unbounded depth. Any single automaton `A_d` is a sofic
condition on one column. Whether some fixed `d` already forces (P1) to fail is the
sharpest open sub-question this reformulation isolates: no finite `L` keeps (P1)
with its column `-1` accepted by `A_d`. It is a left-only statement with a
finite-state monitor, weaker than the left-only mortality of
`r30-lean-alternating-trace-mortality-implies-pt2` and sufficient for period two
at every `d`.
