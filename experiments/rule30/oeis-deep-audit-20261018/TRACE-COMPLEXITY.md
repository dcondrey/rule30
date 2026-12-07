# Temporal complexity, returns, and cancellation: an OEIS audit

Date: 2026-10-18. Scope: the singleton Rule 30 center trace, with comparisons to primary sequence records and combinatorics-on-words results. **No Rule 30 prize problem is resolved.**

This report adds comparison controls and two precise conditional certificates. It does not claim to prove their missing Rule 30 hypotheses. The [source manifest](sources-trace.json) preserves retrieval times, versions, and SHA-256 hashes for 15 OEIS records and six author/publisher texts. The [previous 42-record audit](../oeis-research-audit-20261018/RESULTS.md), the existing alternating-run transport theorem, and the existing fast Champernowne query are prior repository results, not discoveries of this audit.

## 1. Three different languages

Write `s(t,i)` for the Rule 30 evolution of the single initial one, and `c_t=s(t,0)`. Define

\[
L_c(n)=\{c_t\cdots c_{t+n-1}:t\ge0\},\qquad p_c(n)=|L_c(n)|.
\]

A finite observed prefix gives only a lower bound on `p_c(n)`. The recurrent-tail language instead retains factors occurring arbitrarily late. A400892 counts a third object: traces over **all** free right-half-line initial rows under an imposed alternating boundary. Its factor closure and submultiplicativity do not give growth, branching, or recurrence of the one actual singleton trace. In particular, selecting a different realizing row for each word supplies no repeated occurrences in that trace.

If a one-sided word is eventually periodic with transient `T` and period `p`, then `p_c(n) <= T+p` for every `n`: there are at most `T` starts before the periodic tail and `p` phases afterward. Thus an unbounded family of distinct factors rules out eventual periodicity. This is the relevant direction of Morse–Hedlund; merely finding many factors of a fixed length is insufficient. See the introduction and word graphs in [Rote's original paper](https://page.mi.fu-berlin.de/rote/Papers/pdf/Sequences+with+subword+complexity+2n.pdf).

A327983 already records singleton temporal run lengths, and A327974 records adjacent-time XOR. With forward derivative `d_t=c_t XOR c_(t+1)`, its indexing is `d_t=A327974(t+1)`. A400323 already reduces density one-half to a sublinear signed walk, including the bounded-walk case. The preceding audit documents these definitions; recoding them is not a new asymptotic estimate.

## 2. Comparison entries and transfer limits

| Record | Actual object | What it does not supply for Rule 30 |
| --- | --- | --- |
| [A005942](https://oeis.org/A005942) | Factor complexity of the Thue–Morse word. | Linear complexity is compatible with automatic, fast-query sequences. |
| [A337120](https://oeis.org/A337120) | Complexity shared by paperfolding words; `p(n)=4n` for `n>=7`. | A moving Rule 30 diagonal is not a periodic skeleton for the fixed center. |
| [A285894](https://oeis.org/A285894) | Counts finite binary words obeying complexity bounds. | It is not the complexity function of one Rote sequence. |
| [A260881](https://oeis.org/A260881) | Counts finite trapezoidal words. | It does not identify an infinite Rule 30 trace as Sturmian. |
| [A003849](https://oeis.org/A003849), [A286749](https://oeis.org/A286749), [A286751](https://oeis.org/A286751) | Fibonacci word and associated derived/deletion constructions. | Return-word morphisms need proved occurrence correspondences, not a prefix fit. |
| [A189820](https://oeis.org/A189820) | An automatic Rote word with complexity `2n`, unbounded one-runs, and density one. | Complexity and long runs do not imply balance. |
| [A030190](https://oeis.org/A030190), [A056062](https://oeis.org/A056062) | Binary Champernowne digits and their runs. | Even maximal factor complexity and unbounded runs do not imply expensive digit queries. |
| [A399466](https://oeis.org/A399466) | Earliest starting offsets of distinct Thue–Morse factors. | First occurrence is not the maximum gap between successive occurrences. |
| [A342818](https://oeis.org/A342818), [A342827](https://oeis.org/A342827), [A339949](https://oeis.org/A339949), [A364648](https://oeis.org/A364648) | Monochromatic arithmetic-progression lengths and starts in Thue–Morse/Fibonacci words. | These are not consecutive temporal run lengths; even a periodic word has arbitrarily long monochromatic progressions at its period. |

The paperfolding formula is proved for all paperfolding sequences by [Allouche, *The number of factors in a paperfolding sequence*](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/E051B7126B0C5DC6127BAD6B6C59BEA9/S0004972700011655a.pdf/the-number-of-factors-in-a-paperfolding-sequence.pdf). Ordinary regular paperfolding provides a Toeplitz/automatic control; arbitrary Toeplitz sequences should not be identified with automatic sequences.

### An exact low-complexity, biased control

A189820 is the fixed point starting in `0` of

\[
0\mapsto001,\qquad1\mapsto111.
\]

Rote's Section 3.3 and Figure 5 give this example with `p(n)=2n` and unbounded gaps between occurrences of `00`. The distinction between general Rote words and the complementary-symmetric subclass is essential; see also the author's [errata](https://page.mi.fu-berlin.de/rote/Papers/abstract/Sequences%2Bwith%2Bsubword%2Bcomplexity%2B2n.html).

Here are direct consequences of its ternary definition, independent of any Rule 30 analogy. At zero-based index `m`, the bit is zero exactly when the ternary expansion of `m` uses only `0,1`. There are exactly `2^k` zeros in the first `3^k` positions. If `3^k <= N < 3^(k+1)`, the zero fraction is at most `2^(k+1)/3^k`, tending to zero. Its one-density is therefore one. Infinitely many zeros still occur. Indices whose ternary expansion starts with `2` give one-blocks of length `3^k`. Reading the ternary digits decides a bit in `O(log(N+2))` digit operations. This supplies an exact control against inferring P2 or P3 from linear unbounded complexity and unbounded runs alone.

### A maximal-complexity fast-query control already in the repository

The binary Champernowne word contains every finite binary word arbitrarily late: any specified word occurs inside infinitely many integer representations obtained by appending it to a leading `1` and arbitrary longer prefixes. Consequently every tail has `2^n` factors of length `n`; both constant-run lengths are unbounded. The repository already gives an exact `O(log^3(N+2))` bit-work query algorithm in [the September control](../../../docs/rule30/RESULTS-p3/RESULTS-p3-chaotic-query-control.md). A030190 includes the initial representation of zero; that repository control starts with the representation of one, a one-position shift. The OEIS cross-link is additional documentation, not a new query algorithm or a Rule 30 shortcut.

## 3. A Rule 30 seam certificate for P1

**Conditional lemma.** Suppose there are unbounded lengths `n` for which two actual singleton times `a,b` satisfy

\[
c_{a+j}=c_{b+j}\quad(0\le j<n),\qquad
c_{a+n-1}=1,
\]

but

\[
s(a+n-1,-1)\ne s(b+n-1,-1).
\]

Then the singleton center trace is not eventually periodic.

**Proof.** Rule 30 is

\[
s(t+1,0)=s(t,-1)\oplus(s(t,0)\lor s(t,1)).
\]

When `s(t,0)=1`, the OR equals one independently of the right neighbor. Thus the two equal center words have different next center bits. They form a right-special factor: both extensions occur. Every suffix of a right-special factor is right-special. The assumed unbounded lengths therefore give a right-special factor of every length. Every factor has at least one right extension, and a right-special factor has two, so `p_c(m+1)>=p_c(m)+1` for every `m`. With `p_c(0)=1`, this gives `p_c(m)>=m+1`, contradicting the bounded complexity of an eventually periodic word. □

This certificate uses saturation of the actual nonlinear term, not conservation of discrepancy waves. It neither asserts monotonicity under erasing initial bits nor treats a virtual exit as permanent extinction. Unbounded finite one-runs would supply these witnesses, but the lemma also permits matching words with internal zeros. It is a sufficient condition, not a necessary characterization of aperiodicity.

**The missing Rule 30 theorem is specific:** construct these two occurrences, for unbounded lengths, in the causal future of the *same singleton initial row*, with their left seam cells different. A parametric spacetime tiling or an inductively verified transducer could certify such a constructor without enumerating time horizons. No such constructor was found. Left permutivity on freely chosen rows, arbitrary-input ANF degree, and A400892's free-seed realizations do not meet the hypothesis. The existing [alternating-run transport results](../alternating-run-transport/RESULTS.md) already encode a temporal one-run by a spatial alternating suffix; proving unbounded such heights at the center remains open. This audit does not relabel that gap as solved.

## 4. Return functions require an extra recurrence hypothesis

For a uniformly recurrent word, `R(n)` is the least `N` such that every length-`N` factor contains every length-`n` factor. Equivalently,

\[
R(n)=n-1+\max\{|r|:r\text{ is a return word to a length-}n\text{ factor}\}.
\]

A return word runs from one occurrence start to the next, and may be shorter than the factor if occurrences overlap. These definitions and the equivalence appear in [Dvořáková–Medková–Pelantová, Definition 39 and Observation 40](https://arxiv.org/html/2003.06916); see also [Masáková–Pelantová](https://arxiv.org/html/0809.0603).

Uniform recurrence of the singleton trace has not been established. If it has unbounded one-runs and contains a zero, its `R(1)` is infinite. Thus applying a finite Sturmian/Rote recurrence formula would insert a substantial hypothesis, potentially excluding precisely the long-run mechanism under investigation. Complementary-symmetric Rote words are characterized by having a Sturmian adjacent-XOR derivative, but neither an initial derivative fit nor finite return statistics prove that class membership. General complexity `2n` is insufficient, as A189820 demonstrates. The direct source on structured occurrence correspondences is [Justin–Vuillon, *Return words in Sturmian and episturmian words*](https://www.numdam.org/item/ITA_2000__34_5_343_0.pdf).

## 5. A finite algebraic certificate for P2, conditional on actual coverage

The following criterion isolates an algebraic estimate from the missing dynamical realization. It is a sufficient condition, not a claim that Rule 30 has a substitution description.

Start with a finite alphabet of nonempty binary blocks. Let the row vectors `ell_0` and `q_0` record their lengths and signed charges `#1-#0`. At each level choose an incidence matrix `M_j` from a fixed finite family of nonnegative integer matrices: column `b` counts the lower-level blocks concatenated to form block `b` at the next level. Suppose

\[
\min_b\sum_a M_{ab}\ge\lambda>1,\qquad
q_0M=\mu_Mq_0,\qquad |\mu_M|\le\mu<\lambda
\]

for every matrix in the family. If `q_0=0`, the eigenvalue condition is unnecessary.

**Coverage hypothesis.** For each fixed level `j`, some tail of the actual singleton center trace is tiled entirely by the genuine level-`j` blocks, formed with the indicated matrices and actual concatenation orders. No uniform bound on the initial omitted prefix is required. The blocks must describe the one actual trace; realizability with varying initial rows is insufficient.

**Conclusion and proof.** Put `P_j=M_0...M_(j-1)`. Then

\[
\ell_j=\ell_0P_j,\quad q_j=q_0P_j,
\quad\min_b\ell_{j,b}\ge\min_b\ell_{0,b}\lambda^j,
\quad\max_b|q_{j,b}|\le\|q_0\|_\infty\mu^j.
\]

Every complete level-`j` block has relative charge at most `C(mu/lambda)^j`. At fixed `j` there are finitely many blocks, hence a finite maximum block length `H_j`. An arbitrary prefix differs from complete blocks by a fixed initial segment and at most one partial terminal block, of length at most `H_j`. Dividing its charge by prefix length and taking the limit superior removes these two errors. Letting `j` tend to infinity gives `S_N/N -> 0`, hence one-density one-half. □

Here is an exact finite checker for the **algebraic part only**. It does not certify coverage, concatenate proposed words, or infer a Rule 30 theorem.

```python
from fractions import Fraction

def check_charge_contraction(q, matrices):
    if not q or any(type(x) is not int for x in q) or not matrices:
        raise ValueError("nonempty integer charge vector and matrix family required")
    d = len(q)
    growth = None
    largest_charge = Fraction(0)
    pivot = next((i for i, x in enumerate(q) if x), None)
    for M in matrices:
        if (len(M) != d or any(len(row) != d for row in M)
                or any(type(x) is not int or x < 0 for row in M for x in row)):
            raise ValueError("square nonnegative integer incidence matrices required")
        g = min(sum(M[a][b] for a in range(d)) for b in range(d))
        growth = g if growth is None else min(growth, g)
        image = [sum(q[a] * M[a][b] for a in range(d)) for b in range(d)]
        if pivot is not None:
            eigenvalue = Fraction(image[pivot], q[pivot])
            if any(image[b] != eigenvalue * q[b] for b in range(d)):
                return False
            largest_charge = max(largest_charge, abs(eigenvalue))
    return growth > 1 and largest_charge < growth

assert check_charge_contraction([-1, 1], [[[1, 1], [1, 1]]])
assert not check_charge_contraction([-1, 1], [[[2, 0], [1, 3]]])
```

The accepted matrix is the balanced Thue–Morse incidence control. The rejected matrix is exactly the biased A189820 substitution above: length grows by three, while the zero-count row is an eigenvector of eigenvalue two. Decay of a rare-symbol count does not mean decay of signed charge.

**The unresolved transfer is coverage:** find actual Rule 30 spacetime blocks, prove their concatenation rules and arbitrary-level coverage from the singleton origin, and verify charge contraction. Incidence matrices alone do not encode ordering or prove any occurrence. No such finite family with proved singleton coverage was identified. Even if this conditional P2 strategy succeeded, P3 would additionally require accounting for the cost of finding the directive sequence and locating a queried index; arbitrary infinite symbolic advice is not a fast-query algorithm.

## 6. Audit outcome and reproducibility

The useful additions are the biased automatic Rote control, the OEIS identification of the already-known maximal-complexity fast-query control, and precise seam/coverage hypotheses that separate finite algebraic certificates from their unproved Rule 30 realization. These constrain proposed arguments; they do not establish unbounded singleton factor complexity, unbounded temporal runs, density one-half, or a computational lower bound. No finite SAT search, large enumeration, sequence edit, repository publication, or prize-status change was performed.

The snapshots contain complete source documents for inspection. The exact matrix checker above was run on balanced, biased, zero-charge, and malformed-input controls; source hashes and local Markdown targets were checked. Those checks certify the report's artifacts and elementary algebra only. Existing measurements cited from repository results were not rerun.
