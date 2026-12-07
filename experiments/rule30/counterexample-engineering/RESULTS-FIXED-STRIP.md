# Fixed-strip exclusion at depth 4: exact monitor, finite verification, and the gap

Date 2026-10-12. Companion to `RESULTS-RIGHT-REALISABILITY.md` (Theorems 2 and 7,
Lemmas 3 and 5, Corollaries 6 and 8, Proposition 9, condition (C+)) and `RESULTS.md`
(Lemmas A, E, F, G). Scripts and logs in `fixed-strip/`. Each script runs as `uv run
python <script>` from that directory, and `census.c` builds with `cc -O2`.

Target. For a fixed `d`, the statement (FS_d) is that no nonzero finite row `L` on
`[-N, -1]` with `y(-N) = 1` has a forward evolution under `x^t(0) = t mod 2` that
satisfies both of the following:
- the pin `x^{2k+1}(-1) = 1` for every `k`;
- the sequence `e = (x^{2k}(-1))_k` is accepted by `A_d` forever.

`X+` is contained in `X^(d)` (Theorem 2(a)). (FS_d) therefore excludes (ii) of Theorem
7, which excludes period two. (FS_d) does not need the hierarchy beyond depth `d`.

Outcome: a failed argument, with the gap stated in section 5. What is proved:
- the exact language of `A_4` (Theorem 1);
- the left-only form of (FS_4) (Corollary 2);
- (FS_4) at every `N <= 24` (Proposition 4);
- that any counterexample has aperiodic `e` (Proposition 3);
- the survivor-set reduction (Proposition 5).

No monitor-surviving row was found, and no mortality proof was found.

## 1. The depth-4 monitor exactly

Conventions are those of `strip_depth.py`:
- the state set of `A_d` is `{0,1}^d`, columns 1 to `d`;
- every state is initial;
- column `d + 1` is a free input at every step;
- at even times `2k` the automaton observes column 1 and requires `x^{2k}(1) = 1 - e_k`.

`monitor.py` determinises this automaton on `e`-letters from the set of all states
and minimises the result. Each `e`-letter is one observation followed by two steps.

**Theorem 1 (the language of `A_4`).** `X^(4)` is exactly the set of words, and of
infinite sequences, that contain neither `00` nor `11111`. The start state of the
minimal automaton is the set of all strip states. There is no further condition at
time 0.

Proof. Inclusion follows from two results:
- `00` is refuted at depth 1 (Lemma C, `X^(1)` in Theorem 2), so it is refuted at
  depth 4 by Theorem 2(a);
- `11111` is refuted at depth 4 by Lemma 3.

Converse. The minimal deterministic automaton of `A_4` has 6 states. Its product with
the 6-state automaton of the two-word shift, both started at their start states,
reaches 6 state pairs. Acceptance agrees at every pair (`sft_equiv.py`, log
`sft_equiv.log`). This is a complete finite check from the start state, so it covers
onset words as well as interior words. QED

In block form, `e = 1^a 0 1^{g_1} 0 1^{g_2} 0 ...` with infinitely many zeros, where:
- the onset run satisfies `a in {0, ..., 4}`;
- every interior gap satisfies `g_i in {1, ..., 4}`.

At depth 4 the onset differs from the interior only in that `a = 0` is allowed. After
the first zero, the words of `X^(4)` are the free monoid on the four blocks `10`,
`110`, `1110` and `11110`.

The time-0 exceptions of Proposition 4 first appear at depth 5. The minimal forbidden
words of `X^(5)` to length 16 are `00`, `11111`, `1011010` and `101101110`; the last
two forbid the pairs `(2, 1)` and `(2, 3)`, and each needs a leading 1
(`monitor_d1_5_L16.log`). Depths 1 to 3 give `00` alone. Depth 4 is therefore the
first depth that adds a restriction to no-`00`.

**Corollary 2 (left-only form of (FS_4)).** (FS_4) is equivalent to the following
statement. No nonzero finite `L` has an evolution under the alternating boundary
whose column `-1` satisfies all of these:
- every odd-time cell is 1;
- every zero falls at an even time;
- the first zero falls at time 0, 2, 4, 6 or 8;
- consecutive zeros are 4, 6, 8 or 10 steps apart.

Proof. These are the pin and the block form above, read on column `-1`. A zero at
even time `2k` is `e_k = 0`, and a gap of `g` ones between zeros is a spacing of
`2(g + 1)`. QED

By Lemma 5 and Corollary 6, the condition "spacing at least 4" is the second pin
`x^{2k}(-4) = 0`. It carries the same horizon caveat: the cell equals
`(1 - e_k)(1 - e_{k+1})` only while the pin holds through time `2k + 3`.

## 2. The monitored left evolution is not finite-state

The state of the monitored evolution at time `t` has two parts:
- the row `x^t` on `[-N - t, -1]`, whose leftmost 1 is at `-N - t` (Lemma E);
- the state of the 6-state automaton.

The support grows by exactly one cell per step, so the product never repeats. The
next proposition shows that no eventually periodic structure can replace the row
either.

**Proposition 3 (no periodic certificate).** Suppose `L` keeps the pin and the
monitor forever. Then `e` is not eventually periodic, and no two adjacent columns of
its orbit are eventually periodic.

Proof. Suppose `e` were eventually periodic. Then column `-1` is eventually
periodic, and column 0 is periodic. Lemma A excludes this for a left-finite nonzero
row. The second clause is Lemma A itself. QED

A proof that some row survives must therefore certify an aperiodic orbit, for
example by a substitutive or self-similar structure. A cycle in any finite quotient
of the evolution cannot serve as a certificate.

## 3. Finite verification

`census.c` evolves every row with `y(-N) = 1`, records the first failure, and
classifies it as one of three kinds:
- the pin;
- `00`, which is the second pin;
- `11111`.

The run uses a cap of 2000 steps, and no row reaches the cap (log `census_N24.log`).
`crosscheck.py` is an independent implementation. It uses Python integers for the
evolution and string tests for the monitor. It reproduces the best death times for
`N <= 14`. For `N <= 10` it also checks that the sideways completion of each computed
`e` returns `L` itself (0 mismatches, log `crosscheck_N14.log`).

**Proposition 4 ((FS_4) to width 24).** Every nonzero row with `N <= 24` violates the
pin or the depth-4 monitor by time 36. QED (exhaustive)

| `N` | 8 | 12 | 16 | 17 | 20 | 22 | 23 | 24 |
|---|---|---|---|---|---|---|---|---|
| best death, pin only | 17 | 29 | 25 | 31 | 37 | 41 | 43 | 41 |
| best death, pin and no `00` | 17 | 13 | 25 | 24 | 36 | 34 | 29 | 33 |
| best death, pin and `A_4` | 17 | 13 | 25 | 22 | 36 | 34 | 29 | 32 |

At `N = 24` the first failure of the 8,388,608 rows is distributed as follows:

| first failure | rows | share |
|---|---|---|
| pin | 6,843,082 | 81.6% |
| `00` | 1,523,182 | 18.2% |
| `11111` | 22,344 | 0.27% |

Within this range the depth-4 restriction kills earlier than no-`00` alone only
rarely: the best time drops at `N = 17` and `N = 24`. These are finite measurements.

A death in this table proves nothing about larger `N`. The bound `N >= 114` of (C+)
does not transfer to (FS_4), because `X^(4)` strictly contains `X+`: a row that
survives the monitor could be narrower than 114. The only exclusion for (FS_4) is the
one above. In the converse direction, Proposition 4 excludes every exact period-two
configuration with left width at most 24.

## 4. Simplification over `X^(4)`

Write the completion as in `RESULTS.md`:
- `a_0(t) = t mod 2`;
- `a_1(2k) = e_k` and `a_1(2k+1) = 1`;
- `a_{m+1}(t) = a_m(t+1) XOR (a_m(t) OR a_{m-1}(t))`.

The time-0 row is `y(-m) = a_m(0)`. For `m > N`, the odd depths are permutive in the
newest bit (Lemma G); these determine the continuation. The even depths are the
checks.

- **Automatic checks.** On all 17,184 words of `X^(4)` of length 22, the only cell
  among `y(-m)`, `2 <= m <= 43`, that is constant is `y(-4) = 0` (`checks.py 22`,
  log `checks_n22.log`). This is Corollary 8's check, which no-`00` alone already
  makes automatic. In this range the exclusion of `11111` makes no further check
  automatic. This is a finite measurement and is not proved for deeper `m`.
- **No third pin of the Corollary 6 kind.** The search covered every cell `a_m(t)`
  with `1 <= m <= 43` and `t in {0, 1}`. A shift of time by 2 carries these to every
  cell. For each cell it took every offset `s` whose window `e_s..e_{s+4}` lies inside
  the cell's dependence set from Lemma D. On the 121,393 words of length 24 without
  `00`, none of the 630 comparisons equals the indicator of `11111` at `e_s..e_{s+4}`
  or its complement (`thirdpin.py 24 43`, log `thirdpin_n24_m43.log`). In this range
  the depth-4 condition is not a single-cell condition on the left evolution, unlike
  no-`00`. The search tested exact equality with one cell; conditions on several
  cells were not tested.
- **No suffix window.** A suffix window that determines `y(-m)` on `X^(4)` also
  determines it on `X+`, which is a subset. Proposition 9 therefore holds on
  `X^(4)`: for `8 <= m <= 127`, no suffix window shorter than `q - 2` determines
  `y(-m)`. The same scope applies: suffix windows only, at these depths only.

## 5. Mortality attempt and its gap

**Proposition 5 (survivor sets over `X^(4)`).** Define `S^4_j(W)` as `S_j(W)` in
section 2 of addendum 5 of `PERIOD2_DECISION.md`, with `P` replaced by the words of
`X^(4)`. Then `|S^4_{j+1}(W)| <= |S^4_j(W)|`. Moreover, (FS_4) holds at left support
`[-W, -1]` iff `S^4_j(W)` is empty for some `j`.

Proof. The non-increase uses only the permutivity of the newest bit (addendum 5,
section 1), which does not depend on the language.

For the equivalence, suppose every `S^4_j(W)` is nonempty. By König's lemma there is
an infinite path, and every prefix of that path lies in `X^(4)`. `X^(4)` is a shift
of finite type (Theorem 1), so the path lies in `X^(4)`. Its completion vanishes
beyond `W`. Lemma F then makes it the evolution of a finite row whose `e` is accepted
forever, and the pin holds because `a_1(odd) = 1` by construction.

Conversely, a surviving row gives a path. QED

The attempt used the structure that depth 4 adds over depth 1: blocks of length at
most five.

- **Block transfer forward.** During a block, column `-1` over at most 10 steps
  depends on the row at the block's start on `[-11, -1]` only. So each block is
  decided by an 11-cell window. However, the window at the next block depends on the
  window one cell further left at each step. The window evolution is a finite
  automaton driven by column `-12`. This is the left mirror of `A_d`, and it is
  permutive in its input (`x^{t+1}(-r) = x^t(-r-1) XOR ...`). The initial window
  fixes the first `r` outputs of column `-1`. After time `r`, every continuation of
  column `-1` comes from exactly one input column. The left strip therefore
  constrains nothing beyond its initial window. The whole condition moves into the input column,
  which is a deeper column of the same evolution.
- **Block transfer sideways.** The sideways completion acts on column pairs by
  `Phi(a_{m-1}, a_m) = (a_m, a_{m+1})`, a sliding block code in time. The image
  `Sigma_m` of `{(c, pinned e) : e in X^(4)}` is sofic for every `m`. Left-finiteness
  at width `W` requires a pair in `Sigma_m` whose prefix is `(0, 0)` of length about
  `m - W`. For fixed `W`, ruling this out is exactly the extinction of `S^4_j(W)`
  for some `j`, which is a finite statement per `W`. The block structure does not
  relate the presentations of `Sigma_m` and `Sigma_{m+2}` by an operator of bounded
  size. Proposition 9 on `X^(4)` (section 4) excludes the only such operator tried,
  a bounded suffix window.

**The gap.** Lemma A is the one known argument that carries information across the
completion. It uses the classes `D_{T,p}` of column pairs that are `p`-periodic from
time `T`. Each class has two properties:
- the inverse rule preserves it: `Phi(D_{T,p})` is contained in `D_{T,p}`;
- it bounds zero prefixes: a pair in `D_{T,p}` whose column begins `0^l 1` has
  `l < T + p`.

At depth `m`, a width-`N` row gives the edge prefix `0^{m - N} 1 1 0` (Lemma E).
Its length `m - N` grows with depth while the bound `T + p` does not, which is the
contradiction. The same argument proves (FS_4) with any family of classes
`D_theta` that has three properties:
- (i) every pair `(c, pinned e)` with `e in X^(4)` lies in some `D_theta`;
- (ii) `Phi(D_theta)` is contained in `D_theta`;
- (iii) every pair in `D_theta` has zero-prefix length at most `f(theta)`.

A depth-indexed form works equally well. It needs classes `D_m` with
`Phi(D_m)` contained in `D_{m+1}`, initial pairs in `D_1`, and a zero-prefix bound
`z(m)` such that `m - z(m)` is unbounded.

The periodic family satisfies (ii) and (iii) and fails (i), since `X^(4)` has
positive entropy and contains aperiodic sequences.

The minimal depth-indexed family is `D_m = Sigma_m`. Suppose a pair in `Sigma_m` is
zero on `t < l`. Then the time-0 cells at depths `m - 1` to `m + l - 1` vanish, so
`S^4_{l+1}(m-2)` is nonempty. Hence `z(m)` is at most the extinction index of the
survivor sets at width `m - 2`. The edge contradiction then needs two things:
- that index is finite at every width, which is (FS_4) at every width (Proposition
  5);
- `m` minus the index is unbounded.

That is (FS_4) together with a growth condition, so it is no easier than (FS_4).
The missing object lies between the two families: a parametrised family coarse
enough to contain every block sequence of `X^(4)`, carried forward by `Phi`, with a
zero-prefix bound that depth outgrows. None was found.

The survivor count does not supply the missing step. Non-increase together with a
finite start allows a single immortal path that keeps `|S^4_j(W)| = 1` forever. A
proof by strict decrease would need, for each `W`, a bound on the number of
consecutive checks that a single determined continuation can pass. That bound
restates mortality at width `W`.

The existence side meets the same gap from the other direction. Proposition 3
excludes every eventually periodic certificate, and no aperiodic candidate was found:
the longest monitored survival to `N = 24` is 36 steps, at `N = 20`.

Why `d = 4` is not sharper than `d = 1` for local methods, in the measured range:
- the only automatic check is the depth-1 one;
- `11111` equals no single left cell at depth up to 43;
- the completion has no short suffix window.

These are finite-range statements. They do not show that every fixed `d` is
insufficient, and increasing `d` was not attempted.

## 6. Status

Proved:
- Theorem 1 (`X^(4)` is the shift avoiding `00` and `11111`, from the start state);
- Corollary 2 (left-only form of (FS_4));
- Proposition 3 (aperiodicity of any counterexample);
- Proposition 4 ((FS_4) for `N <= 24`, exhaustive, two implementations);
- Proposition 5 (survivor-set equivalence over `X^(4)`).

Measured, finite range:
- only `y(-4)` is automatic to `m = 43`;
- no single cell `a_m(t)`, `m <= 43`, equals the `11111` indicator at any offset in
  its dependence window.

Open:
- (FS_4) for `N >= 25`;
- the existence of a family `D_theta` with properties (i), (ii) and (iii) of
  section 5, which the measurements of section 7 do not support.

## 7. Zero prefixes along completions (2026-12-05)

A family with properties (i) and (ii) puts the whole `Phi`-orbit of each pinned pair
in one class `D_theta`, and (iii) then bounds the time zero prefix of every pair on
that orbit by `f(theta)`. The orbit of a pair is the sequence of column pairs
`(a_{m-1}, a_m)`, `m = 1, 2, ...`, of its left completion. Bounded zero prefixes
along every completion are a necessary condition for the fixed-class form, and they
can be measured on completions of finite right rows, which are pinned pairs from `X+`.

`fixed-strip-zero-prefix/zero_prefix.py` evolves a finite right row under
`x^t(0) = (t + phase) mod 2`, completes the left half by
`x^t(i-1) = x^{t+1}(i) XOR (x^t(i) OR x^t(i+1))`, and records the running maximum over
depths `m' <= m` of the pair zero prefix, the largest `l` with
`a_{m'-1}(t) = a_{m'}(t) = 0` for every `t < l`. Forward evolution of each computed
time-0 row reproduces the alternating centre in 40 of 40 trials; flipping one
completion cell breaks it in 40 of 40. Results, in `zero_prefix.out`:
- 200 random right rows of widths 8, 16, 32 and 64 at both phases: the median running
  maximum is 0, 1, 1, 2, 3, 3, 4, 4, 5 at depths 8, 16, ..., 2048.
- 24 random rows of width 32 to depth 8192: medians 3, 3, 4, 4, 5, 5, 6 at depths
  128, 256, ..., 8192, and 22 of the 24 rows have a larger running maximum at 8192 than
  at 512. Independent fair column pairs, whose pair zero prefix is at least `l` with
  probability `4^-l`, give 3, 4, 4, 5, 5, 6, 6 over 400 sequences. The comparison is a
  heuristic null, not a model of the completion.
- The periodic completion of `1001011` at phase 0 stays at 1 to depth 2048, as Lemma A
  requires of a periodic pair.

On the measured range the zero prefixes of a generic completion keep growing at the
fair-pair record rate, about `log_4 m`, with no sign of a bound. This is evidence
against a family with properties (i) to (iii), not a proof: one completion with
provably unbounded zero prefixes would exclude the fixed-class form, and none is
proved. The test does not reach the depth-indexed form, whose minimal instance
`D_m = Sigma_m` section 5 shows to be no easier than (FS_4). A proof along the Lemma A
template needs depth-indexed classes coarser than `Sigma_m`, with a zero-prefix bound
that depth outgrows.
