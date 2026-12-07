# Pre-registration: seam-entry supply on the index-15 guarded lift

Date: 2026-09-19, written before the analysis script exists and before the lift
from the depth-4 base has been run. Script (to be written): `cap18_entry_supply.py`.
Artifact: `cap18-entry-supply.json`. Lift: `two_block_guarded_lift.cpp` unmodified
(sha256 `6658c14e…`, as in `capacity18-guarded-15.json`), built `c++ -O3 -std=c++17`,
run from `capacity18-joint-15.data/depth-04` with `--base-depth 4 --max-depth 15`,
the committed run's family words and limits (2,000,000 route states, 50,000,000
block steps, 60 s), output prefix `capacity18-guarded-base4`. The committed
`capacity18-guarded-15.*` files are not touched.

## 1. Known, and seen before writing

- `RESULTS-guarded-two-block-lift.md` sections 1-7; |G_4| = 8, |G_8| = 62,
  |G_12| = 125 from the exhaustive joint closures; |G_13|, |G_14|, |G_15| = 216,
  351, 545, so the offspring means at layers 13-15 are 1.728, 1.625, 1.553.
- Seen in an earlier pass, per layer and with no parent-child link: on layers 13-15
  the two lifts of every old phase enter one vertex with pairs differing by
  (0,1) or (1,1), never (1,0); cycle counts by monodromy class and by entry
  multiplicity; each cycle's reachable pairs are the monodromy closure of its
  entries, which holds by construction of the cover.
- The first-star period P_d of the prefix column under (13), d = 1..24:
  1, 4, 8, 16, 32, 32, 32, 128, 128, 128, 128, 256, 512, 1024, 2048, 2048, 4096,
  8192, 16384, 32768, 65536, 131072, 131072, 262144. P_4, P_8, P_12, P_16 agree
  with the committed `capacity18-joint-15.data/depth-*.json`, a separate program.
- Not read: the cycle-level lift transitions stored in
  `cap18-four-sheet-propagation.json` for generations 12 to 13 and 13 to 14.
  They bear on H1 in-sample only.

## 2. Proved before the run

Pairs are (a,b) in F_2^2, z is (a,b) -> (a+1,b), a *z-pair* is {x, x+(1,0)}, and
a *guard line* is one of {0,1}, {2,3}, {0,3}, {1,2}, the four accepted sets of the
balanced guard lemma. A z-pair meets every guard line in exactly one pair.

**Entry-supply lemma.** At layer d (old depth n = d-1) let h_d be the action of
body1^(P_n) on the depth-d pair over the prefix column, y_0 that column's pair
and O_d the h_d-orbit of y_0, so P_d = |O_d| P_n. For every old phase alpha with
an entry vertex v in G_n, the |O_d| new phases over alpha all enter at v, with
pairs g(O_d) for one group element g. Proof: body1^(k P_n) fixes the depth-n
prefix column and moves its pair by h_d^k. Reading body1^alpha, the seam and the
old entry route then act on the pair by group elements that depend only on the
shared depth-n column, by the triangular extension lemma. Every group element
has linear part fixing (1,0), so it maps points, z-pairs, guard lines and the
fibre to the same kind.

So O_d fixes one entry *type* per layer: a point, a z-pair, a guard line or the
fibre. By the prefix orbit alone (d = 2..24): fibre at 2, 8; z-pair at 3, 12, 17,
18, 24; guard line at 4, 5, 13-15, 19-22; point at 6, 7, 9, 10, 11, 16, 23.

**Corollaries.**
(a) Every cycle of G_n holds the entry vertex of a live old phase: each cycle of
the cover (or of the base joint graph) contains a generator of its closure, and
that phase's next entry is the first survivor after it on the cycle.
(b) If O_d is a z-pair, every old survivor has at least one child. If O_d is the
fibre, every old survivor has exactly two.
(c) An old survivor dies iff its reachable set lies in the guard line disjoint
from its accepted line. The z-closure of a point, z-pair, guard line or fibre
contains a z-pair, and a rotation's closure is the fibre, so no survivor on a
cycle with monodromy z or a rotation ever dies. A fixing reflection closes a
guard line to three pairs and a moved point to a z-pair, so its survivors can die
only at point layers.

## 3. Validation, required before any outcome is read

These follow from proved statements or from construction. A failure stops the
analysis and is reported as a pipeline or proof error, not as an outcome.

1. The run completes layers 5-15 without a cap. Its G_8 and G_12 equal the
   exhaustive depth-8 and depth-12 survivor sets as sets, and its G_13, G_14,
   G_15 and covers equal the committed run's.
2. Every live old phase has exactly |O_d| lifts, entering one vertex with a pair
   set of O_d's type.
3. Each cycle's reachable pairs are the monodromy closure of its transported
   entries.
4. Layer 8: every G_7 survivor has exactly two children, so |G_7| = 31.
   Layer 12: every G_11 survivor has a child.
5. At every layer no survivor on a z or rotation cycle dies, and a survivor on a
   fixing-reflection cycle dies only at a point layer.

## 4. Hypotheses, fixed now

**H1, self-sufficient supply is inherited.** Call a cycle self-sufficient when
its monodromy is z or a rotation; by corollary (c) its survivors never die, at
any layer type. By the lift lemma of section 7 their children lie on cycles with
identity or z monodromy. H1: every survivor of G_n on a self-sufficient cycle has
a child in G_(n+1) on a self-sufficient cycle. If H1 held at every depth, the
survivor tree would be infinite. Generations n = 4..13, the child's cycle read
at layer n+2. Out of sample: n = 4..11. In-sample: n = 12, 13.

- (K1) Kill: some self-sufficient parent in any generation has no
  self-sufficient child. H1 is then false as stated.
- (Y1) No such parent in all ten generations: a screen, not a proof, and a
  reason to try to prove that z-orbits lift to z.
- Floor: at child layer n+1 let p be the share of G_(n+1) survivors on z cycles
  among those on identity or z cycles. If children were z independently at rate
  p, the expected failures are the sum over parents of (1-p)^(children).
- Expected: (K1). Whether a z-orbit or a four-cycle lifts to z or to the
  identity is decided by an ordered sum of the next layer's constants, and the
  two-layer algebra of section 7 realizes both.

**H2, point layers carry the slowdown.** At a point layer each live old phase
supplies one pair instead of a line, so fewer children are expected.
H2: each of the offspring means at the point layers 9, 10, 11 is below 1.553,
the smallest at the guard-line layers 13-15.

- (K2) Kill: any of mu_9, mu_10, mu_11 is at least 1.553.
- Power, stated now: mu_12 lies in [1, 2] by corollary (b) and the balanced
  guard lemma, and mu_9 mu_10 mu_11 mu_12 = 125/62 is known, so the product of
  the three point-layer means lies in [1.008, 2.016]. They cannot all be below
  1, and K2 can fire only if one point layer carries most of that growth. This
  locates the slowdown; it cannot change its size.
- Expected: (Y2).

## 5. Exploratory, reported whatever H1 and H2 give

Offspring means at every layer 5-15; deaths by monodromy class and layer type;
the parent-class by child-class transition matrix per generation; layers 5-7
(|G_4| = 8, so small N). Layers 6 and 7 are point layers after a guard-line
layer at 5.

## 6. What this cannot do

The layers end at depth 15 and a common-depth certificate for index 15 needs
depth at least 32. Nothing here decides uniform or individual mortality, the
other three open seams, the capacity-18 rung or P1. A (Y1) screen would not
be an all-depth argument.

## 7. Addendum, written after the layer 5-15 outcomes and before depth 16 runs

**Correction to section 4.** The lift lemma confines the children of a
four-cycle to identity or z cycles, but a z cycle's children only to
translation cycles (t = 0), and the two free reflections are the translations
by (0,1) and (1,1). The registered H1 floor, which draws every child from
identity-or-z cycles, is reported as registered. A corrected floor, drawing a z
parent's children from identity, z and free-reflection cycles, is reported
beside it. H1 and its kill are unchanged.

**Depth 16.** Layer 16 is a point layer (P_16 = P_15), the first after the
guard-line layers 13-15. Run the unmodified lift from the exhaustive depth-12
base exactly as the committed run, with `--max-depth 16` and the route cap
raised from 2,000,000 to 8,000,000 states, output prefix `capacity18-guarded-16`.
Validation as section 3, plus: layers 13-15 of this run are byte-identical to
the committed ones.

- H3: mu_16 < 1.553. (K3) Kill: mu_16 >= 1.553.
- Expected: (Y3), with mu_16 above 1, since the only shrinking layer so far,
  11, was the third consecutive point layer.
- Exploratory: |G_16|, deaths at layer 16 by monodromy class, and H1's
  generation G_14 to G_15, measurable only with layer 16.
