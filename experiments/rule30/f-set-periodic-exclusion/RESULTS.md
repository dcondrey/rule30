# Purely periodic points of the interface language and Berzai's set F: the width-W row automaton does not decide it

Date: 2026-10-08. Script `periodic_fset.py` (usage in its docstring); one JSON per width,
`periodic-fset-W<W>.json`, W = 10, 12, ..., 24.

**Status: inconclusive at every width through 24.** The sound row-level test finds, at each width,
closed walks carrying the gap pattern of every word of F, so the finite-state over-approximation of the
right half-line cannot show that no purely periodic point of R contains a word of F. It neither confirms
nor refutes the statement. Berzai's per-period SAT refutations (periods 2 to 46, three full periods each)
remain the only evidence for it. One uniform exclusion falls out as a side result: the cyclic gap word
(1,2), the periodic trace (101001)^infinity, closes at no width, so it is not a point of R at any onset.

## 1. The question

R is the trace language of the right half-line under the centre driven to 0101..., rho_k = x_1(2k)
(`../p1-period2-invariant/RESULTS-R-EXACT-GROWTH.md`). Berzai (correspondence, 2026-10-07) proposes a
route to a non-eventually-periodic point of R: a finite set F of words such that (A) no purely periodic
point of R contains a word of F and (B) some point of R contains infinitely many. With
F = {0001010001, 0001010100, 0010100010, 0010101000} he reports (A) for every period from 2 to 46 by SAT.
The question here is whether (A) holds for all periods at once.

## 2. The test

Points of R have no factor 11 or 00000 (exact minimal forbidden factors of R), so the zeros between
consecutive ones number 1 to 4. In gap form a word of F occurs exactly when the gap sequence contains
(a,1,3) with a >= 2, or (a,1,1,b) with a >= 3 and b >= 2, or (a,1,1,b) with a >= 2 and b >= 3, where
a is the gap ending at the word's first one and b the gap starting at its last one.

The row graph at width W has as nodes the contents of columns 1..W at an even time whose column-1
cell is 1, and an edge labelled g from r to r' when r' can follow r after 2(g+1) steps with the centre
alternating, column 1 zero at the g intermediate even times and one at the end, and the cell in column
W+1 free at every step. The real half-line projects onto a walk in this graph, so a realizable purely
periodic trace, having finitely many (node, phase) pairs, is the label of a closed walk. If no closed
walk carried a pattern, (A) would hold for every period. A pattern path r0 -a-> r1 -1-> r2 -3-> r3 lies
on a closed walk exactly when r0 and r3 share a strongly connected component, so the test is one SCC
computation plus sparse products of the intra-component edge matrices. The converse fails: the graph
over-approximates, and a surviving pattern path proves nothing.

## 3. Result

| W | nodes | nodes on cycles | largest SCC | closing pairs (a,1,3) | closing pairs (a,1,1,b) | seconds |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 512 | 86 | 86 | 87 | 84 | 0.0 |
| 12 | 2,048 | 220 | 208 | 89 | 126 | 0.0 |
| 14 | 8,192 | 546 | 544 | 72 | 371 | 0.1 |
| 16 | 32,768 | 949 | 766 | 35 | 432 | 0.4 |
| 18 | 131,072 | 2,216 | 1,753 | 116 | 680 | 9.9 |
| 20 | 524,288 | 4,840 | 3,629 | 263 | 967 | 35 |
| 22 | 2,097,152 | 7,908 | 2,949 | 87 | 265 | 244 |
| 24 | 8,388,608 | 17,300 | 7,621 | 111 | 158 | 937 |

The two (a,1,1,b) families close on the same pairs at every width. The counts do not trend to zero;
the fraction of cycle nodes involved falls with width, but the surviving paths at W = 24 share a start
node with those at W = 22 (node 233411 in both numberings, a row with its low bits fixed and zeros on
the right), which is the signature of a spurious cycle sustained by the free right edge rather than of
a realizable periodic trace. A width that removes it is not in reach of this method: cost grows about
four-fold per two columns.

Positive controls close at every width: the cyclic gap words (1), (2), (4) and (4,1), whose periodic
traces are realizable, and (1,1) and (1,3). The control (1,2) closes at no width: **the periodic trace
(101001)^infinity, at any onset, is not a point of R.** This is an exclusion of one purely periodic
rho for all onsets, of the kind record `1c73ab7bdc06183b` (`docs/rule30/RESULTS-other/RESULTS-gap-set-automaton.md`) gives for (4,2^m) and (3,1^m).

## 4. What follows

- (A) for all periods is not provable by any width-W row automaton of this family through W = 24. A
  proof needs a different mechanism; Berzai's own K-window automaton has the same over-approximation
  and will meet the same spurious cycles.
- (A) at each fixed period stays an exact SAT question, which is how it has been checked to 46.
- Nothing here bears on the centre column of the single seed. (A) and (B) together would give a
  non-eventually-periodic point of R, which shows only that the exclusion method based on forcing the
  interface cannot reach the period word 01.
