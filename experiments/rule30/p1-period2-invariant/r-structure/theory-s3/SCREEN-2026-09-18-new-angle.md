# New-angle screen for S3/S3-hc, 2026-09-18: no candidate survived

Date: 2026-09-18. Read-only session following the four 2026-09-17
attempt/refute pairs in this directory. Purpose: find a proof angle for the
open half-plane target (S3: no finite seed on the zero-wall half-line has
`s(2k+1,-1)=1` for all `k`) that is not already covered by
`docs/rule30/REFERENCE/START-HERE.md`'s obstruction screen A-I, the position paper's
"what is dead" table (`docs/rule30/REFERENCE/POSITION-PT2-2026-09-16.md`
section 6), or the four pairs in this directory. None did. This is a negative
result, recorded so a later pass does not regenerate and re-kill the same
candidates.

## Candidates generated and where each collapses

| Candidate | Collapses into | Citation |
|---|---|---|
| Count defects against the near-period-5 trace structure as a finite charge, forcing only finitely many defects | Same mechanism class as token-charge counting, already killed at `n=4` | `experiments/rule30/p1-period2-invariant/RESULTS-CHARGE-INJECTION-TOKENS.md`; `RESULTS-DEPENDENCY-LAW.md` |
| Use the left-frame diagonal reset chain `D_d(t+1)=D_{d-2} XOR (D_{d-1} OR D_d)` directly, since it is autonomous of the boundary | Already tried 2026-09-16 same day as this capsule; settling `tau_d=1.30d` after crossing, regular region never reaches the centre | `RESULTS-DIAGONAL-TRANSIENTS.md`; position paper section 6 row "Pin on periodic blocks of left-frame diagonals" |
| An additive/Lyapunov potential over seed positions that provably decreases each step | Farkas-infeasible at every tested locality (1-4, radius 7) | `RESULTS-SUBINVARIANT-CERTIFICATE.md` |
| Compactness/König argument: an immortal finite seed gives an infinite branch in the backward-extension tree, contradiction via finite branching | The tree's branching is not finite in the needed sense — Lemma 2's merge automaton has spectral radius `1.695621 > 1` (unbounded branch count growth), and Lemma 3 proves existence of long survivors at every width, so no compactness contradiction is available without exactly the finite-state wall bound Lemma 3 rules out | `attempt-backward-tree.md` lines 98-115; `refute-backward-tree.md` |
| Push the entropy bound `h(R) <= 0.124` bits/symbol into a sofic/pumping argument on the trace subshift `X_R` itself | This is the project's own open question, posed to outside experts, not an unexplored angle found in this screen | position paper section 8 |

## One structural observation not yet stated in the catalog

The two 2026-09-17 impossibility results are not independent failures on
different axes; they are the same constraint read on two axes:

- `attempt-backward-tree.md` Lemma 3 (quoted in `refute-backward-tree.md`):
  no finite-valued wall state with a bound `B` *independent of width `w`*
  can certify death, because for any finite prefix `q` surviving `k`
  conditions, every larger width `w >= |q|+2` has some extension surviving
  `floor((w-1)/2)` conditions.
- `attempt-density-rigidity.md` / `refute-density-rigidity.md`: no
  bounded-window (fixed number of near-wall cells, independent of elapsed
  time `t`) algebraic identity survives past depth 25-45, because by that
  depth every 6-bit local pattern occurs at every position.

Read together: the first rules out state that is finite in `w`; the second
rules out state that is finite in `t`. **Any surviving mechanism for S3 must
carry state whose size grows in both `w` and `t` simultaneously** — a fixed
automaton indexed by one variable while quantifying over the other is not
available in either direction. This is a sharper joint screen than either
document states alone. It does not by itself suggest a construction; it only
narrows the search: a workable mechanism needs an unbounded-state argument
correlated across width and time, e.g. an inductive invariant restated at
every scale rather than a static automaton or a static window, or a genuine
ergodic/measure argument over the infinite limit object (`X_inf`, proved
conjugate to the full one-sided 2-shift, `attempt-backward-tree.md` step 4)
rather than any finite approximation to it.

## Disposition

No pilot computation was run; no candidate reached the point of being
testable. Do not re-attempt the five rows above without a stated reason the
citation does not apply, per `docs/rule30/REFERENCE/START-HERE.md` "Resumption
discipline" item 3.
