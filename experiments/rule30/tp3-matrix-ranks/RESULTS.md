# Automaton-computed ranks for the period-three zero-tail duals

Date: 2026-10-07. Pre-registration: `PREREG.md` (written before any computation here).

Status: **no rank found for either Rule 30 dual; termination of the 011 dual and lemma (M_F) for the forced
001 dual remain open.** Established here:

- an exact sufficient condition (Theorem A) under which a matrix rank over the max-plus, min-plus or natural
  semiring proves termination of a dual for words of every length;
- a short hand proof (Theorem B) that the Rule 210 011 dual has lifetime at most `|w|`. The rank engine finds
  this rank, as the positive control requires;
- exact all-length refutations for every window-count class searched (class a, and the additive part of
  class d);
- bounded solver negatives for small matrix classes (classes b, c and d).

No centre word is excluded for Rule 30 by this note.

Scripts (each has a usage line in its docstring):

| script | role | artifact |
|---|---|---|
| `duals.py` | transducer form, domain automata, product graphs; cross-check | `transducer.json` |
| `signature.py` | wall-map macro as a delayed bit transducer; cross-check | `signature-transducer.json` |
| `arctic_sat.py` | arctic and tropical rank search (order-encoded SAT, CaDiCaL) | `rule210-*-certificate.json` |
| `natural_search.py` | natural-matrix rank search (bit-vector SMT, z3) | |
| `factor_lp.py` | window-count ranks on dual words (class a), CEGIS, exact Farkas certificates | |
| `sig_window_lp.py` | window potentials on the binary signature (class d, additive) | |
| `controls.py` | immortal controls | `controls.json` |
| `collect.py` | gathers solver outputs | `search-results.json`, `factor-refutations.json` |
| `verify.py` | independent verifier with its own generator recursion and exact arithmetic | `verification.json` |

## 1. The duals as a prefix plus a sequential transducer

Write a three-bit block as an integer `q` in `0..7`, least significant bit first. Generator `s` acts on `q`
by the tree recursion of `../period3_011_zero_tail_dual.py`. Its section after three bits is the emitted
letter. This gives an eight-state letter-to-letter Mealy machine `T`, with an edge `q -s/e-> q'` for each
letter. The tables, written `q->q'/e`, are:

```text
Rule 30   s=0  0->0/0 1->7/2 2->6/2 3->5/2 4->4/2 5->3/1 6->2/1 7->1/0
          s=1  0->7/2 1->0/0 2->5/2 3->6/2 4->3/1 5->4/2 6->1/0 7->2/1
          s=2  0->7/2 1->6/2 2->5/2 3->0/0 4->3/1 5->2/1 6->1/0 7->4/2
Rule 210  s=0  0->0/0 1->5/2 2->2/1 3->3/1 4->4/2 5->1/0 6->6/2 7->7/2
          s=1  0->5/2 1->0/0 2->3/1 3->2/1 4->1/0 5->4/2 6->7/2 7->6/2
          s=2  0->2/1 1->5/2 2->0/0 3->3/1 4->6/2 5->1/0 6->4/2 7->7/2
```

In both rules the emitted letter depends only on the target state: `e = sigma(q')` with
`sigma = (0,0,1,1,2,2,2,2)`. This is the edge invariant of `../tp3-ordered-language/`. Each letter
permutes the eight states.

A dual is given by start blocks `B_d` and prefixes `P_d`. Branch `d` accepts a word `u` exactly when the run
of `T` from `B_d` on `u` ends in state 0. The successor is then

```text
D(u) = P_d  T_(B_d)(u),
```

where `T_(B_d)(u)` is the emitted word, of length `|u|`. At most one branch accepts. The four duals used are:

| dual | start blocks | prefixes |
|---|---|---|
| Rule 30 `011` | 0, 7 | 200, 202 |
| Rule 30 forced `001`, schedule `(0,*,1)` | 4, 6 | 222, 212 |
| Rule 210 `011` | 2, 3 | 111, 111 |
| Rule 30 four-branch `001` | 4, 6, 3, 5 | 222, 212, 221, 212 |

Composing `k` accepted steps is again a prefix plus a cascade of `k` copies of `T`. The prefix (`3k` letters)
depends only on the branch word. Each layer reads the emissions of the layer before it.

**Cross-checks (computed).** The transducer form agrees with three existing implementations on every word
through length 12 (531,441 words per length-12 slice, no mismatch; `transducer.json`):
- `period3_011_zero_tail_dual.zero_transition`;
- `tp3-001-forced-phase/dual_forced.step`;
- `tp3-termination/tp3_dual.Dual` (Rule 210 `011` and Rule 30 four-branch `001`).

`verify.py` repeats the comparison through length 10 against its own bit-list recursion. It also checks that
the dual lifetime equals the number of complete accepted wall-map macros from `S(J(u))`, for all three
two-branch duals through length 10. For Rule 210 this agreement had not been recorded before.

**Domain automata.** The image `Im = D({0,1,2}*)` is regular. Its minimal DFA, built by subset construction
from the transducer, has 9, 12 and 7 states for the three two-branch duals. `Im2 = D(Im)` has 43, 54 and 14.
The verifier checks closure independently by product reachability:
- `D` maps every word into `Im`;
- `D` maps `Im` into `Im2`;
- `D` maps every word into `L_P` for both Rule 30 duals. This is the absorption theorem of
  `../tp3-ordered-language/`, here reproduced by separate code.

Every lifetime satisfies `lifetime(w) <= j + lifetime(D^j(w))`, so mortality on `Im` or `Im2` is
equivalent to mortality on all words.

## 2. Theorem A: a sufficient all-words condition for matrix ranks

Let `S` be one of three ordered semirings:
- max-plus on `Z u {-inf}`, with `-inf` the bottom;
- min-plus on `Z u {+inf}`, with `+inf` the top;
- `(N, +, x)`.

In each, the semiring sum and product are monotone in both arguments for the numerical order. A rank is

```text
Phi(u) = alpha (x) M(u_1) (x) ... (x) M(u_n) (x) beta,
```

a weighted automaton of dimension `d` over `S`.

A **run graph** for a dual is a finite graph whose edges `p -s/e-> p'` read one input letter `s` and emit a
word `e` of length at most one. It has a set of starts `(P, p_0)` and a set of accepting states. It must be
complete for the domain: for every `u` in the domain with `D(u)` defined (and `D^k(u)` defined, in lookahead
mode `k`), some path from a start `(P, p_0)` reads `u`, emits `w`, ends in an accepting state, and satisfies
`D(u) = P w`.

The product of the `k`-layer cascade with the domain DFA, trimmed to co-accessible states, is such a graph:
- with layer 1's emissions and prefix `P_(d_1)`, it gives lookahead mode;
- with layer `k`'s emissions and the composite prefix, it gives `k`-step mode, comparing `D^k(u)` with `u`.

**Theorem A.** Suppose matrices `X_p` in `S^(d x d)`, one per graph state, satisfy the following conditions,
where `M` of the empty word is the identity:
- **(E)** `M(e) (x) X_(p') <= X_p (x) M(s)` entrywise, on every edge;
- **(F)** `beta <= X_p (x) beta` at every accepting `p`;
- **(S)** at every start `(P, p_0)`, writing `c = alpha (x) M(P) (x) X_(p_0)`:
  - max-plus: `c_j <= alpha_j - 1` for every `j`, with `c_j = -inf` when `alpha_j = -inf`;
  - min-plus: `c_j <= alpha_j - 1` for every finite `alpha_j`;
  - natural: `alpha - c` is nonnegative with first coordinate at least 1;
- **(L)** every entry is nonnegative or infinite, `M(s)[0][0]`, `alpha_0` and `beta_0` are finite, and in the
  natural case `M(s)[0][0] >= 1` and `beta_0 >= 1`.

Then `Phi` is finite and nonnegative, and every path as above gives `Phi(P w) <= Phi(u) - 1`. Hence:
- in lookahead mode, `Phi(D(u)) <= Phi(u) - 1` whenever `D^k(u)` is defined, and `lifetime(u) <= Phi(u) + k - 1`;
- in `k`-step mode, `Phi(D^k(u)) <= Phi(u) - 1`, and the dual terminates on the domain.

*Proof.* Let the path read `u = a_1 ... a_n`, emit `e_1 ... e_n` and visit `p_0, ..., p_n`. Put

```text
V_i = alpha M(P) M(e_1 ... e_i) X_(p_i) M(a_(i+1) ... a_n) beta.
```

Multiplying (E) on the left by `alpha M(P) M(e_1 ... e_(i-1))` and on the right by `M(a_(i+1) ... a_n) beta`
gives `V_i <= V_(i-1)` by monotonicity. By (F), `Phi(P w) = alpha M(P w) beta <= V_n`. Hence
`Phi(P w) <= V_0 = c (x) r`, where `r = M(u) beta`.

By (L), `r_0 >= beta_0 + sum_i M(a_i)[0][0]` is finite, so `Phi(u)` is finite.
- In max-plus, each term `c_j + r_j` is at most `alpha_j + r_j - 1` or is `-inf`, so `c (x) r <= Phi(u) - 1`.
- In min-plus, `c (x) r <= min over finite alpha_j of (alpha_j - 1 + r_j) = Phi(u) - 1`.
- In `N`, `Phi(u) - c.r = (alpha - c).r >= r_0 >= 1`.

Nonnegativity follows from (L). The lifetime bounds follow by applying the inequality along the orbit. QED.

On the binary signature (section 5) the inputs are zero-padded. The extra condition `M(0) (x) beta = beta`
makes `Phi` independent of the padding, so the same proof compares `Phi(macro(x))` with `Phi(x)`.

The proof uses no closure under context, unlike termination-prover interpretations of rewrite rules. A
step that adds three letters is therefore not penalised by monotonicity. Dimension 1, with `X_p` indexed by
the running action and the domain state, is contained in the additive running-action class refuted by
`r30-tp3-running-action-rank-infeasible`. New information can only come from dimension at least 2: a max
or sum over several automaton runs.

## 3. Theorem B: the Rule 210 control has a leading-ones rank

Write `l(u)` for the length of the leading run of 1s of `u`, and `nu(u) = |u| - l(u)`.

**Lemma.** For the Rule 210 action:
- letters 0 and 1 map `{2, 3}` into itself and emit 1;
- letter 2 maps 3 to 3, emitting 1, and maps 2 to 0, emitting 0.

This is read directly from the table in section 1.

**Theorem B.** For the Rule 210 `011` dual:
1. Every defined successor has the form `1^(3+j) 0 y`.
2. If `u = 1^l 0 y` and `D(u)` is defined, then `nu(D(u)) <= nu(u) - 1`.
3. Every finite word `w` has lifetime at most `|w|`.

*Proof.* (1) The start blocks are 2 and 3, and the prefix is 111. By the lemma, the run stays in `{2, 3}`
emitting 1 until it first leaves through `2 -2-> 0`, which emits 0. If it never leaves, the final state is
not 0 and nothing is accepted.

(2) The run reads `1^l` inside `{2, 3}`, emitting `1^l`. The following 0 keeps it in `{2, 3}` and emits 1.
So `l(D(u)) >= 3 + l + 1`. Since `|D(u)| = |u| + 3`, this gives `nu(D(u)) <= nu(u) - 1`.

(3) Let `L` be the lifetime. The words `D(w), ..., D^L(w)` all have the form of (1), so `nu >= 1` on each.
Also `nu(D(w)) <= |D(w)| - 3 = |w|`. By (2), `1 <= nu(D^L(w)) <= |w| - (L - 1)`, so `L <= |w|`. QED.

The SAT engine found, without guidance, the dimension-2 max-plus rank

```text
M(0) = [[3,3],[3,3]],  M(1) = [[0,-inf],[3,3]],  M(2) = [[0,3],[2,3]],  alpha = (3,-inf),  beta = (3,3),
```

with simulation matrices on the 38-state run graph over `Im` (`rule210-dual-arctic-certificate.json`). On
`Im` this rank equals `3 nu(u) + 6`. The maximal path stays in state 0 through the leading 1s, at cost 0, and
then pays 3 per letter. After the leading 1s of a word of `Im` the next letter is 0, by (1). A min-plus
certificate of dimension 2 was also found (`rule210-dual-tropical-certificate.json`).

On the binary signature a min-plus dimension-2 rank was found as well (`rule210-sig-tropical-certificate.json`):

```text
M(0) = [[3,0],[0,3]],  M(1) = [[3,+inf],[0,+inf]],  alpha = (3,0),  beta = (3,3).
```

Through Theorem A each certificate proves Rule 210 `011` mortality for every finite word. `verify.py` checks:
- the conditions in exact arithmetic, on run graphs it rebuilds itself;
- the domain closure;
- the decrease and `lifetime <= Phi`, by brute force on every domain word through length 16 (signature: every
  `x < 2^16`);
- Theorem B through length 11;
- rejection of a tampered certificate.

This is a second route to a known exclusion (`r30-tp3-rule210-pin-cascade-control`; Theorem 3 of
`../tp3-001-forced-phase/`). It is the local forcing of those proofs, written in dual coordinates. Pre-registered
H2 holds: the max-plus and min-plus classes at dimension 2 are strong enough to capture a forcing proof.

## 4. Rule 30: searches and verdicts

Every run is in `search-results.json` (parameters, verdict, time); the exact Farkas certificates of class (a) are
in `factor-refutations.json`. Verdicts: `unsat` means no rank exists in the searched class at the stated dimension
and entry bound (a bounded negative); `unknown` means the solver hit its time limit; "refuted" means an exact
all-length certificate.

| dual | class | searched | verdict |
|---|---|---|---|
| `rule30-011` (dual words) | (a) padded window counts, window `m = 3..6`, `k = 1, 2`, nonnegative and signed | 27 LPs | refuted, exact Farkas certificate, every run |
| `rule30-001-forced` (dual words) | (a) as above | 25 LPs | refuted, exact Farkas certificate, every run |
| `sig-rule30-011`, `sig-rule30-001-forced` (signature) | (a) and the additive part of (d), `m = 3..6` | 32 LPs | refuted, exact Farkas certificate, every run |
| `rule30-011` | (b) arctic, dimension 2 (domains `image`, `image2`) | 6 runs | `unsat` 3, `unknown` 3 |
| `rule30-011` | (b) tropical, dimension 2 | 4 runs | `unsat` 3, `unknown` 1 |
| `rule30-011` | (b) arctic dimension 3; (c) natural dimension 3 | 2 runs | `unknown` |
| `rule30-011` | (c) natural, dimension 2 | 1 run | `unsat` |
| `rule30-001-forced` | (b) arctic, dimension 2 | 4 runs | `unsat` 1, `unknown` 3 |
| `rule30-001-forced` | (b) tropical, dimension 2 | 2 runs | `unsat` 1, `unknown` 1 |
| `rule30-001-forced` | (b) arctic dimension 3; (c) natural dimension 3 | 2 runs | `unknown` |
| `rule30-001-forced` | (c) natural, dimension 2 | 1 run | `unsat` |
| `sig-rule30-011` | (b) arctic dimension 2; tropical dimensions 2 and 3 | 5 runs | `unsat`, every run |
| `sig-rule30-001-forced` | (b) arctic and tropical, dimension 2 | 3 runs | `unsat`, every run |
| every Rule 30 dual | larger LPs (`m = 6`, `k = 2`) and larger matrix runs | 24 runs | no output (stopped before completion) |

Positive control: the Rule 210 signature map has arctic (dimension 3) and tropical (dimensions 2 and 3) ranks, and
the Rule 210 `011` dual has arctic and tropical ranks of dimension 2 (`rule210-*-certificate.json`, each re-verified
symbolically and by brute force through length 16 in `verify.py`). The three immortal controls admit no rank at
dimension 2 in either semiring, as they must.

In `verification.json` `all_pass` is false only because of the tamper control on four Rule 210 signature
refutations with a single Farkas row (`m = 4`, `k = 1`): a one-row certificate stays valid when its multiplier is
rescaled, so the tamper used there does not invalidate it. The certificates themselves check exactly, and every
Rule 30 entry passes both the exactness and the tamper test.

## 5. Controls

**Positive control.** See section 3.

**Immortal controls** (`controls.py`, `controls.json`). There are three.

- **All pins dropped.** The `011` macro is rebuilt with every phase free, which gives eight branches whose
  start blocks are all of `0..7`. Since `h_u` permutes the blocks, every finite word accepts exactly one
  branch, so every word is immortal.
- **Two-branch cycles.** Over all ordered pairs of start blocks and all prefixes from the phase-zero macros of
  the sixteen (rule, period-three word) pairs:
  - 1,064 Rule 30 two-branch variants have a word, of length at most 4, with an exact normalised cycle;
  - with the `011` prefixes 200 and 202 and start blocks 3 and 0, the word `2` has `D(2) = 2000`, a
    normalised fixed point;
  - with start blocks 6 and 7 and prefixes 010 and 210, the word `01` has a normalised 2-cycle.

  No variant with a cycle of period above 2 was found among these, nor among perturbed generator tables with
  the `011` and forced-`001` start blocks and prefixes. Every immortal control found therefore pumps through
  trailing zeros. A control whose normalised orbit grows without a cycle was not found.
- **One pin dropped.** Both one-pin-dropped variants have a maximum lifetime of 9 through length 9 with
  cap 60, so they look mortal, like the four-branch `001` dual.

On the immortal controls, the engine returns UNSAT for max-plus and min-plus of dimension 2 (`search-results.json`),
as soundness requires. Both stored Rule 210 rank functions fail to decrease at the first step of every
control orbit (`verification.json`, `stored_certificates_fail_on_controls`).

## 6. What remains

Nothing new is excluded for Rule 30. Two lemmas are unchanged:
- TP3-011: termination of the two-branch `011` dual on every finite word. Equivalently, it suffices on `Im`
  or `L_P`.
- (M_F) of `../tp3-001-forced-phase/`: termination of the two-branch dual with blocks 4 and 6 and prefixes
  222 and 212.

If either lemma were proved, the corresponding exclusion would follow:
- `011`: through the macro theorem and `r30-controlled-signature-finite-image-entry`, excluded for every
  finite configuration;
- `001`: through (M_F) and Lemma 2 of `../tp3-001-forced-phase/` (one starting phase suffices), excluded for
  every finite configuration.

The negatives here narrow where a proof can live:
- No window-count potential of length at most 5 on dual words (6 on signature bits) works, with arbitrary
  prefix and suffix windows, lookahead up to two steps, and the domain restricted to two-step images. These
  refutations are exact for words of every length.
- No small max-plus, min-plus or natural matrix rank with simulation matrices exists at the bounds in
  section 4. The same classes do capture the Rule 210 forcing at dimension 2, so the Rule 30 negatives are
  informative.

This matches the measured fair-coin behaviour of the Rule 30 pins (`r30-tp3-signature-census-2-24`). For
Rule 210, Theorem B rests on a set of states (`{2, 3}`) that letters 0 and 1 keep invariant with a constant
emission, so the leading structure of the dual word grows at every step. The Rule 30 table has no such
pair: no nonempty proper state set is invariant under two letters with a constant emission. Rule 210 has
six, among them `{2, 3}` under letters 0 and 1. `verify.py` checks both statements.

Classes not examined:
- unbounded or larger matrix dimensions;
- ranks that are not weighted automata, for example ancestry or interval data;
- ranks restricted to the right-language-coupled domain of `../tp3-001-forced-phase/`, section 3.

## 7. Reproduction

```sh
cd experiments/rule30/tp3-matrix-ranks
export PYTHONDONTWRITEBYTECODE=1
uv run --offline --no-project -p 3.13 python -B duals.py 12
uv run --offline --no-project -p 3.13 python -B signature.py 12
uv run --offline --no-project -p 3.13 python -B controls.py 4 40
uv run --offline --no-project -p 3.13 --with python-sat python -B arctic_sat.py rule210-011 arctic 2 3 --out rule210-dual-arctic-certificate.json
uv run --offline --no-project -p 3.13 --with python-sat python -B arctic_sat.py rule30-011 arctic 2 3      # UNSAT
uv run --offline --no-project -p 3.13 --with z3-solver python -B natural_search.py rule30-011 2 3          # UNSAT
uv run --offline --no-project -p 3.13 --with numpy --with scipy python -B factor_lp.py rule30-011 5 --k 2 --domain image2
uv run --offline --no-project -p 3.13 --with numpy --with scipy python -B sig_window_lp.py rule30-011 6 --k 2
uv run --offline --no-project -p 3.13 python -B collect.py RUN_DIR ...   # writes search-results.json, factor-refutations.json
uv run --offline --no-project -p 3.13 python -B verify.py 16
```
