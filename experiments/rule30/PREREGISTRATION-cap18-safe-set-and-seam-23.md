# Pre-registration: the guard-independent SAFE set, and the lemmas under `body1 != body2`

Date: 2026-09-21. Written and committed before the analysis script exists.

## 0. The two questions, and why they are one run

**SAFE.** Label the four depth-`(n+1)` pairs `0,1,2,3` as `2a+b`. The balanced
guard lemma (`RESULTS-guarded-two-block-lift.md` section 3) says the accepted set
`A_n(q)` of any `q` in `G_n` is one of `{0,1}`, `{2,3}`, `{0,3}`, `{1,2}`, and a
column dies exactly when its reachable set `R_n(q)` misses `A_n(q)`, i.e. when
`R` lies inside the guard line disjoint from `A`. Those four accepted sets are
the lines of `AG(2,2)` in directions `(0,1)` and `(1,1)`; the two sets `{0,2}`
and `{1,3}`, the lines in direction `(1,0)`, are never among them. So define

```text
SAFE_n = #{ q in G_n : R_n(q) is contained in NO guard line }
       = #{ q in G_n : |R_n(q)| >= 3, or R_n(q) in {{0,2},{1,3}} }.
```

A SAFE column has a child whatever its accepted set turns out to be, so
`SAFE_n > 0` implies `G_(n+1)` nonempty, which is all the survivor-mass floor
needs. This is strictly weaker than the GOOD condition the route currently
tracks: a GOOD column sits on a `z` or four-cycle cycle, whose monodromy closes
every entry type to a set containing a `z`-pair (entry-supply lemma, corollary
3), and a `z`-pair is exactly `{0,2}` or `{1,3}`, so GOOD is contained in SAFE.
The point of measuring it is that it is a larger set with the same consequence,
and unlike "`q` has a child" it does not depend on `q`'s own accepted set, so it
is not a restatement of `G_(n+1)` being nonempty.

**Seam 23.** `3031(31)^a213(13)^b03` is the only one of the four open seams with
`body1 != body2` (`31` against `13`). The entry-supply lemma, the lift lemma and
the survivor-mass lemma all treat the first-star transport and the return
transport as powers of block maps, and nothing in the catalog has ever run this
construction on a family where those two words differ. A lift of seam 23 from its
exhaustive depth-12 base completed earlier today
(`capacity18-guarded-i23.json`, layers 13-19, `route_cache_state_cap`, 1724
survivors at depth 19) and has NOT been checked against any lemma.

Both questions are answered by one pass over the same saved sidecars, which is
why they share a registration.

## 1. What has already run, before this document

`capacity18-guarded-i23.json` exists on disk and is uncommitted. Its layer
counts are `|G_d|` = 116, 185, 261, 303, 507, 1014, 1724 for d = 13..19 and its
`stop_reason` is `route_cache_state_cap`. Nothing else about it has been
computed: no independent verification, no entry-supply check, no mass, no class
share, no SAFE count. `SAFE_n` has never been computed for any family.

## 2. Predictions, in order of how much they risk

**Q1 (seam 23, the lemmas under `body1 != body2`).** Every assertion the
existing programs carry passes on this family: the accepted set of every column
is one of the four guard lines; the layer type of every layer matches the
independently computed first-star schedule; the mass halves exactly at every
z-pair and fibre layer; each layer's kept mass equals the next layer's mass; the
survivor-mass lemma's per-class kept fractions hold on every old phase at every
column; the lift lemma has zero violations; and no survivor on a z or four-cycle
cycle dies.
*Kill:* any one of them fails. **That kill is the most valuable outcome
available here**: it would mean a lemma the whole p1-cap18 route rests on is
false outside `body1 == body2`, and it would be recorded as a refutation of the
lemma's stated generality, not as a failure of this run.

**Q2 (seam 23, `s_n`).** `s_n` lies in `[0.15, 0.55]` at every computed depth,
the band indices 15 and 8 occupy (0.1765 to 0.4274 and 0.2089 to 0.5000).
*Kill:* any `s_n` outside `[0.10, 0.60]`, or equal to 0. An `s_n` of 0 at a
computed depth of an open seam would be the first one ever seen and would put a
common-depth certificate for that seam back in play.

**Q3 (SAFE against the two known answers).** `SAFE_22 = 0` on index 5 and
`SAFE_15 = 0` on index 27. Both are forced: each family's last nonempty layer is
22 and 15, its successor is empty, and a SAFE column cannot die.
*Kill:* either is nonzero. Then the SAFE derivation above is wrong, this whole
line dies in one run, and the record is a refutation of the derivation.

**Q4 (SAFE on the open seams).** At every computed depth of indices 15, 8, 23
and 34: `SAFE_n > 0`, and `SAFE_n >= GOOD_n` where `GOOD_n` is the count of
columns on a z or four-cycle cycle.
*Kill:* `SAFE_n = 0` at any computed depth of an open seam, or `SAFE_n < GOOD_n`
anywhere. The second would mean the containment argument in section 0 is wrong.

**Q5 (how much SAFE buys, registered as a number before it is read).** The ratio
`SAFE_n / GOOD_n` averaged over the computed depths of index 15 is at least 1.5.
*Kill:* below 1.2. Then SAFE is barely larger than GOOD, a counting argument has
no more room in it than it had before, and lead 1 is not worth pursuing further
even if Q3 and Q4 hold.

## 3. Analysis, fixed now

- `R_n(q)` is the imported `cap18_entry_supply.load_layer`'s `reach` for the
  column, which that program already asserts equals the monodromy closure of the
  cycle's entries. No other definition of the reachable set is admitted.
- `GOOD_n` is the count of columns whose cycle `class` is `center` or
  `rotation`, the same two labels `cap18_survivor_mass.SELF_SUFFICIENT` names.
- Guard lines are `cap18_entry_supply.GUARD_LINES`, unchanged.
- Every layer the manifests carry is reported; none is dropped.
- The programs whose assertions Q1 rests on are imported unchanged, so no
  recorded `source_sha256` moves and no existing artifact is rewritten.

## 4. What this cannot do

`SAFE_n > 0` at finitely many layers is a finite observation and bounds nothing,
exactly as `s_n > 0` did not. The only thing Q3 and Q4 can establish is whether
SAFE is a correctly derived, strictly larger target than GOOD; a uniform lower
bound on it remains the open problem. Q1 is a validation, and a passing
validation advances nothing; only its kill would.
