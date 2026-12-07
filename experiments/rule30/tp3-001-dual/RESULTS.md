# The zero-tail macro dual for the period-three centre word 001

Date: 2026-09-29

Status: **PORT SUCCEEDS; RESIDUAL LANGUAGE PROVED; TP3-001 MORTALITY
REMAINS OPEN.** The `001` schedule `(*,*,1)` has an exact four-branch
zero-tail dual. At most one branch emits a zero digit, and every successor
lies immediately in the same shift of finite type as the `011` residual
language. Only the admissible prefixes differ. No period-three exclusion is
claimed.

Scripts: `tp3_001_dual.py` (macro derivation, forward cross-check, the
sixteen-graph tight-edge closure; writes `dual-certificate.json`),
`residual_001.py` (absorption, lifetime census, branch histories; writes
`residual-certificate.json`), `verify.py` (independent
re-check; writes `verification.json`).

## Setting

In the finite carry signature of
`docs/rule30/RESULTS-other/RESULTS-period3-active-core.md` section 5, one
step is `S -> g_b(floor(S/2))`, where `b=2` for odd parity and `b` is the
centre bit otherwise. At a centre-one phase the parity is pinned to
`1 xor (next centre)`. For `001` from phase zero, phases 0 and 1 are free,
with parities `d0` and `d1`, and phase 2 is pinned to parity 1. The letters
`0,1,2` denote the inverse carry generators with root xor `(0,1,1)` and
sections `((0,2),(2,0),(2,1))`. These are the conventions of
`experiments/rule30/period3_011_zero_tail_dual.py`.

## Proved

**Four-branch 001 macro theorem.** Inverting one phase-zero `001` macro gives

```text
S_0 = B_(d0 d1) + 8 * P_(d0 d1)(S_3),
branch (d0,d1):  00    01    10    11
block B (bits low-first): 001   011   110   101   (values 4, 6, 3, 5)
prefix P (section word):  222   212   221   212
```

This is a finite composition. `S_2 = 1 + 2 g_2^{-1}(S_3)`,
`S_1 = d1 + 2 g_(2 d1)^{-1}(S_2)`, and `S_0 = d0 + 2 g_(2 d0)^{-1}(S_1)`.
Each inverse generator is pushed through the known low bits, and its final
state is recorded as the next prefix letter. The same derivation applied to
`011` reproduces the published constants `(000,200)` and `(111,202)`.
Every quotient core of length at most 8 gives one of 577 distinct
signatures. For each of the 284 that survive three driven steps, the
derivation is cross-checked against the forward signature map
(`period3_signature.signature_driven_step`). The check covers both the low
block and the full-length section action. After `k` macros,
`S_0 = (known low 3k bits) + 8^k u_k(S_(3k))`. The next base-eight digit is
therefore `h_u(B_d)`, and the successor word is
`D(u) = P_d (u|B_d)`, exactly as for `011`. A finite `S_0` has eventually
zero digits. So an immortal finite `001` core yields an infinite orbit of
this partial dual `D`.

**Single-zero-branch survival.** With two free phases the dual still
branches four ways, but the four blocks 4, 6, 3, 5 are distinct. Every
generator word acts on three-bit blocks as a permutation, so at most one
branch emits digit zero, and `D` is a deterministic partial map. The
`011` argument survives unchanged, and no obstruction word exists.
Branches `01` and `11` share the prefix `212`, so the successor word does
not determine the branch that produced it. The block does.

**Immediate 001 absorption.** Let `L` be the words over `{0,1,2}` avoiding
`01`, `11` and `220`. For every finite generator word `u` and every branch
`d`, `P_d (u|B_d)` lies in `L`. No zero-digit acceptance is needed. The
proof reuses the schedule-free edge invariant of
`experiments/rule30/tp3-ordered-language/RESULTS.md`, namely
`sigma(q) = (1,1,1,1,3,2,2,2)`. On all 24 generator-action edges,
`delta_L(sigma(q), e) = sigma(q')`, where `q` is the three-bit action state
and `e` the emitted section letter. That statement does not involve the
branches. It remains only to check that each prefix leaves the language
automaton in state `sigma(B_d)`:

```text
222 -> state 3 = sigma(4),   212 -> state 2 = sigma(6),
221 -> state 1 = sigma(3),   212 -> state 2 = sigma(5).
```

All four match. The exact regular search in `residual_001.py` over
`(action state, last two outputs)` confirms that no successor contains a
forbidden factor. This holds with the zero guard and without it, and for
the `011` constants as a control.

**Residual language for 001.** Put `L_P^001 = L ∩ {222,212,221}{0,1,2}*`.
Every defined `001` successor lies in `L_P^001`. So mortality of every
finite `001` dual word is equivalent to mortality on raw `L_P^001`, and an
immortal finite `001` core would give an infinite `D`-orbit inside
`L_P^001`. Compared with `011`'s `L_P = L ∩ {200,202}{0,1,2}*`, the
shift of finite type is identical, but the prefix sets are disjoint. The
`001` prefixes contain no letter 0, and they cover all three language
states rather than states 1 and 2 only.

**Eleven-factor lexicographic theorem for 001.** The tight-edge
longest-path closure was run on all sixteen consecutive-branch-pair graphs,
each with 580 states. It tracks both three-bit actions and the
input/output trigram contexts, and it counts the prefix's own trigram. The
greedy choice returned the same eleven factors as `011`, in the order

```text
001, 010, 011, 012, 211, 111, 220, 101, 201, 110, 112.
```

Each factor has maximum 0 on the preceding equality graphs and no positive
cycle, so the count vector is lexicographically nonincreasing over two
accepted transitions for words of every length. After full equality each
of the sixteen graphs keeps 452 useful states, the same number as each of
the four `011` graphs. Its useful edges consume exactly the sixteen
trigrams that contain none of `01`, `11`, `220`, so the equality language
is `L`. The result is a corollary of immediate absorption: successors have
zero count of every listed factor. No further factor ranks. Each of the
other sixteen trigrams increases by at least one on an explicit
equality-path word in `L`, with branch pair `(00,00)`. Examples are
`02121` for `120`, `200`, `221` and `222` (gain 2), and `002002` for
`121`, `210` and `212`. The full list is in `dual-certificate.json`. The
greedy order depends on a tie-break by pruned states and edges. The final
equality graphs do not.

## Refuted

**No further lexicographic coordinate for 001.** None of the sixteen
trigrams outside the eleven listed factors can serve as an additional
nonincreasing coordinate. Each has an explicit word `u` in `L` with both
accepted transitions on branch `00`, on which its count strictly increases
from `u` to `D(u)`. Examples are `02121`, for which `222` increases by 2,
and `002002`, for which `121`, `210` and `212` each increase by 1. The full
list is in `dual-certificate.json`, and `verify.py` rechecks every witness
directly.

## Computed (measurement, not a proof of mortality)

**Residual lifetime census for 001.** An exhaustive dual-lifetime census
was run on raw `L` words, counting accepted transitions with a cap of 200.
No word reached the cap. The largest lifetimes by length are:

```text
length:      9  10  11  12  13  14  15
001 max:     8  11  11  16  11  15  15
011 max:     4   6   6   6   6   6   7
```

(`001` maximum at length 12: `000000212022`, 16 transitions. At length
15: 265,775 words.) Under the `001` dual, lifetimes are markedly longer
than under `011`. This is consistent with the four-of-eight acceptance
blocks, against two-of-eight, and with the core census's longest lifetime
37 against 21. Among the branch words of length 1 to 4 realized from `L`
words of length at most 12, the counts are 4, 16, 64 and 201 out of 4, 16,
64 and 256. This is a bounded measurement, not a universality statement.
All figures are stored in `residual-certificate.json`. `verify.py`
independently recomputes the `001` histograms through length 12. Lengths
13 to 15, the `011` rows and the branch-history counts are single-source
computations from `residual_001.py`.

## Conjectured

None.

## Not established

- Termination of `D` on `L_P^001` remains open, so TP3-001 remains open.
- The `011` normalization theorem (deleting trailing generator-0 letters),
  the branch-universality theorem and the additive-rank obstructions were
  not ported. The `011` rank-synthesis results say nothing about `001`
  until they are rerun with the four `001` prefixes.
- TP3-001 is now reduced to the same kind of target as TP3-011: termination
  of a four-branch dual on the SFT `L` with prefixes `222`, `212`, `221`.
