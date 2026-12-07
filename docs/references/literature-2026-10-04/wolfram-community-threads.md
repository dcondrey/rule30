# Wolfram Community, Mathematica Stack Exchange and brunni.de: primary-source reading on Rule 30 leads

Dated 2026-10-05. This document reports what the original pages say and corrects `wolfram-community.md` (the 2026-10-04 summary of a secondhand note). Tags: **read** = text of the page was retrieved and read; **abstract** = only header, title, search snippet or a paraphrase was retrieved; **unverified** = not retrievable here. "Proved" and "conjectural" are the authors' own labels unless marked inferred. No claim below has been re-derived except where "hand check" is stated.

Retrieval limits. `community.wolfram.com/groups/-/m/t/3647733` and the other Part I/II/III posts return the title and header only (the page is cut off before the post body), so the body of the lead-1 post was not read. Mathematica Stack Exchange is blocked for direct fetch; its question, five answers and comments were read through the public Stack Exchange JSON API. Python could not be executed in this review, so the recurrence check below is a hand check for t = 0..7 only (see "Recurrence check").

## 1. Nersissian, community post t/3647733 (2026-03-02)

- Author: tigrannersissian (Tigran Nersissian). Posted 2026-03-02 11:53, category Staff Picks. Current page title (from search listing): "Seeking Help: an exact algebraic framework for Rule 30 & the quest for a closed-form (non-recursive)"; the earlier title quoted in the summary ("Rule 30 exact binomial-Lucas lifting ... Stirling & support sets") is the thread's other listed title. Related listing: 3 replies, 3098 views as of 2026-03-26. Tag: abstract (body unread).
- Post body: **unverified.** The mathematical content is instead available from the Stack Exchange question that links this post as "Wolfram community post where the notebook is evaluated" (section 2).
- Search-snippet description of the post (abstract): support sets follow `S_m = Inc((S_{m-1} * S_{m-2}) triangle S_{m-1} triangle S_{m-2})`. This matches the Stack Exchange text exactly.
- Companion posts by the same author, not readable here: Part I t/3643646 (404), Part II t/3671492 "Generating Polynomials, Continuous PDE Limits" (2026-03-30, header only), Part III "the universal framework" (about 2026-04-07, listing only). Search snippets assert an "O(log n) query" and a proof that "un-truncated 2D spatial rows ... escape to infinity" (a speed-of-light plus Fibonacci-ceiling argument); these are advertising text, tag abstract, not examined.
- Summary claim "independent implementation agrees with direct truth-table evolution on 16,384 diagonal coordinates": **unverified**; the number does not appear in any page read. Closest read evidence: the Stack Exchange question's script compares a reconstruction and the native automaton for 19 generations by plot only, and an answer's code (section 2, answer 5) checks identity with the automaton on a 128-wide table for m <= 10 (1,280 coordinates), reported as all `True`.

## 2. Mathematica Stack Exchange question 318912 and answers (read, via API)

URL: https://mathematica.stackexchange.com/questions/318912 . Question by TigranNersissian, created 2026-03-04, score 14, 755 views. Tags nonlinear, combinatorics, boolean-computation, cellular-automata. Comment timestamps returned by the retrieval route (Dec 2024, Jan 2026) contradict the question's creation date and are not reliable; their text is reported without dates.

### Question (read)

- Rule: `x_{t+1}(i) = x_{t}(i-1) XOR (x_t(i) OR x_t(i+1))`; centre `c(t) := x_t(0)`; rotation `b(m,n) := x_n(n-m+1)`; centre is `c(t) = b(t+1, t)`.
- Boolean recurrence (mod 2): `b(m,n+1) XOR b(m,n) = b(m-1,n) b(m-2,n) + b(m-1,n) + b(m-2,n)`.
- Lift to integers: `C_{1,0}=1`, `C_{2,1}=1`; for `m>=3, r>=1`, `C_{m,r} = C_{m-1,r-1} + C_{m-2,r-1} + sum_{j,k} C_{m-1,j} C_{m-2,k} * trinomial(r-1; j+k-r+1, r-1-k, r-1-j)` over `j,k<=r-1`, `j+k>=r-1`. Stated: lowest nonzero index is `floor(m/2)`, highest `F_{m+1}-1`. Listed rows m=3..5: `C_{3,1}=1, C_{3,2}=2`; `C_{4,2}=3, C_{4,3}=8, C_{4,4}=6`; `C_{5,2..7} = 1, 17, 125, 362, 430, 180`.
- Support sets: `S_m = {r : C_{m,r} odd}`. `A * B = {t : #{(r,s) in A x B : r OR s = t} odd}`; triangle = symmetric difference; `Inc(A) = {a+1}`. Recurrence exactly: `S_1={0}, S_2={1}, S_m = Inc((S_{m-1} * S_{m-2}) triangle S_{m-1} triangle S_{m-2})`. Lucas bridge: `b(m,n) = XOR_{r in S_m} binom(n,r) mod 2`.
- Listed sets: `S_3={1}, S_4={2}, S_5={2,3,4}, S_6={3,5,7}, S_7={3,5,8}, S_8={4,6,8,9,12,14,16}` (hand check of S_3, S_4, S_5 against the recurrence: agree). Dyadic-block compression `S_8 = B(4,10) triangle B(8,1) triangle B(16,0)` with `B(v,M) = {v OR x : x submask of M}`.
- The question's code includes `EvaluateCell[t,i]`: `m=t-i+1`, 0 if `m<=0`, else parity of `#{r in S_m : BitAnd[t,r]==r}`; and an ILP minimiser of dyadic block count (exact up to m = 10, stated as exponentially heavier beyond).
- Stated goal: closed form, generating function or fast doubling for `S_m`. Status: no proof claimed; the lifting is an exact definition and an exact bridge.

### Comments (read)

yarchik: question hard to read, asks for a minimal recurrence; later "Let us put this post in some context. In case someone wants to win some prizes from Wolfram." Nersissian: goal is closed form or shortcut "similar to Fibonacci doubling" for `S_m` or `C_{m,r}`.

### Answer 1: yarchik, 2026-03-13, score 13 (read)

- Generating polynomials: `P_m(x+1) - P_m(x) = P_{m-1}(x) + P_{m-2}(x) + P_{m-1}(x) P_{m-2}(x)`, `P_1=1`, `P_2=x`, `C_{m,r} = sum_{j<=r} (-1)^{r-j} binom(r,j) P_m(j)`. Verified by Mathematica code (the rows m=3..6 reproduce the question's `C` values for m=3..5 and give `C_{6,3..12} = 7, 356, 9933, 111392, 605995, 1802876, 3095036, 3061752, 1621800, 356400`).
- Proved by the author: with `Q_m = P_m + 1`, `Delta_x Q_m = Q_{m-1} Q_{m-2} - 1`; degrees obey `d_m = d_{m-1} + d_{m-2} + 1`, so `d_m = F_{m+1} - 1`. This proves the question's empirical maximum-index claim.
- Continuous-limit PDE `u_x + 3(u+1) u_m = u(u+2)`: stated as a formal limit, no rigorous derivation. States the poster had already given the degree result in the community post.

### Answer 2: TigranNersissian, 2026-03-26, score 7 (read)

Derives the same PDE by Taylor expansion in `m`, dropping the `v_m^2` term ("justified when `u` is large compared to its derivatives"; "at the tails ... the PDE is only approximate"). Characteristics: `u(x) = 2A e^{2x} / (1 - A e^{2x})`, invariants `I_1 = u/(u+2) e^{-2x}` and `I_2 = m - (3/2) ln|u/(u+2)| + 3 ln(2/|u+2|)`. Blow-up at `A e^{2x} = 1`. Formal approximation; no claim about `S_m`.

### Answer 3: TigranNersissian, 2026-03-26, score 5 (read)

Rule 135, ANF `g = 1 XOR a XOR bc`: `P_m(x+1) - P_m(x) = 1 + P_{m-1} P_{m-2}`, `d_m = F_{m+1} - 2`, and mod 2 `S_m = Inc((S_{m-1} * S_{m-2}) triangle {0})`, `S_1={0}`, `S_2={1}`. PDE `u_x + 3u u_m = u^2 + 1`, tangent-type characteristics. Not Rule 30.

### Answer 4: E. Chan-López, 2026-03-29, score 4 (read)

Rule 22 (ANF `a XOR b XOR c XOR abc`, symmetric): claimed `|S_m^{(22)}| = 2^{popcount(floor(m/2))} * 3^{m mod 2}` and a parabolic limit `partial_m u = u_xx + 2u + u^3`. Comparison with Rule 30 via `epsilon(m) = |S_m^{(30)}| - |S_m^{(22)}|`, fitted `epsilon(m) ~ m^b`, `b ~ 1.1`, stated as an empirical fit. Correction to the summary's reading: the posted code defines the Rule 30 quantity as `Count[ev30[[m+1]], 1]`, the number of black cells in generation m of the automaton, not the cardinality of the support set `S_m^{(30)}` (inferred from the code; the text calls it `|S_m^{(30)}|`). The comparison is therefore between a row population and a support size. The answer itself notes cardinality does not measure centre-column randomness. Addendum II sketches Rule 110 "conditional symmetry breaking", conjectural, no data.

### Answer 5: David Condrey, 2026-09-05, score 2 (read)

Name matches the author of this project; treated as in-tree work, not independent corroboration. Statement (stated as a partial negative result, with an identity check run in Mathematica): the Boolean subset-zeta transform `(Zf)(n) = XOR_{r submask of n} f(r)` satisfies (1) `Z(f * g) = (Zf)(Zg)` pointwise and (2) `Z(Inc f)(n) = XOR_{0<=y<n} (Zf)(y)` on a table of length `2^k` with supports inside the table; applying `Z` to the `S_m` recurrence returns the rotated Rule 30 recurrence. Hence the support basis is an exact conjugate of the Lucas basis: "the sequential dependence moves from one operator to the other, it does not disappear." Greedy dyadic-block decomposition of `S_m` grows from 1 block (m=1) to 2993 (m=30), "a diagnostic, not a lower bound". Concludes any doubling scheme "has to bound the cost of constructing `S_{n+1}`" uniformly in n. The code lists `S_1..S_8` as `{0},{1},{1},{2},{2,3,4},{3,5,7},{3,5,8},{4,6,8,9,12,14,16}` (agrees with the question) and reports all five tests `True` for `L=128`, `mMax=10`.

### Verdict on summary lead 1 claims

- (a) Recurrence: **confirmed verbatim** from the question: `S_1={0}`, `S_2={1}`, `S_m = Inc((S_{m-1}*S_{m-2}) triangle S_{m-1} triangle S_{m-2})`, `*` the mod-2 OR-convolution (pairs counted mod 2 by `r OR s = t`). Centre formula `c(t) = |{r in S_{t+1} : r submask of t}| mod 2` **confirmed**: the question's `b(m,n)` with `c(t)=b(t+1,t)` plus Lucas gives it, and the question's `EvaluateCell[t,0]` has `m=t+1`. Convention: S_m is indexed from 1, `S_1` supports row t=0.
- Additional correction: the summary omits that the recurrence is a restatement, mod 2 and in the binomial basis, of the rotated Rule 30 recurrence, and that answer 5 shows the two descriptions are conjugate under `Z` (so the lift adds no computational content by itself).

## 3. Todd Rowland's contest thread t/14814 (also t/1802242) (read, 16 posts)

Posts, as listed on the page:
1. Todd Rowland, 2019-10-05: announces the Rule 30 prizes, links writings.stephenwolfram.com/2019/10/announcing-the-rule-30-prizes and rule30prize.org; "three questions. The answer is a mathematical proof."
2. Michael Brunnbauer, 2019-12-11: links brunni.de/findings30; claims "each diagonal from the left can be expressed by the progression of polynomials for diagonals from the right"; asks whether it is new.
3, 5, 9. Graham Medland, 2019-12-11/12/16: claims an algebraic equation for Rule 30 (Octave, 4th-order Z-transform of occupancy, power spectra), LinkedIn link, asks for Mathematica help; no formula in thread. Unverifiable.
4, 6, 7, 10. Brunnbauer and Rowland: Rowland asks what is new; replies 2019-12-19 that Eric Rowland gave a talk on similar material and that the results are "pretty neat".
8. Brunnbauer, 2019-12-16: "The previous two diagonals are combined with OR and the resulting values are combined with XOR"; "It is this summation modulo 2 that causes the period doubling"; "I show that it will either double the basic period of the combination or leave it untouched"; "This is what may be new - I don't know."
11. honour42 (David Gallimore), 2024-10-23: asks about contest status after a year of work.
12. Tigran Nersissian, 2026-02-02: submitted a solution via the official form about 2026-01-17, no acknowledgement; asks about timeline. 13/14: Gallimore proposes collaboration, accepted 2026-02-04.
15. Nersissian, 2026-02-12: framework "lifts Rule 30's discrete Boolean logic into continuous integer calculus using the binomial basis", projected to F2 via Lucas, "exact subset OR-convolution over finite integer support sets", compressed to "masked dyadic blocks" that "formally decouple spatial evaluation from temporal generation", allowing "the state of any cell to be queried in strictly bounded O(log n) time". Then: **"My evaluation of S_m is still recursive"**; asks whether, if the "+1 carry-collisions permanently shatter these subsets", the framework could be a proof of computational irreducibility. Links t/3647733. Not a proof claim; the author frames the closed form as unfound.
16. Hubbard, 2026-09-14 (new lead, absent from the summary). Indexes cells by `n >= 1`, `t = floor(sqrt n)`, `q = n - t^2` (row t, position q); gives `F(n) = L_n XOR (C_n OR R_n)` (left, centre, right parents); centre states at `n = t(t+1)`, `c_t = F(t(t+1))`. States agreement checks on "the 65,536 cells of the first 256 complete rows" and "the first 4,096 center states", code at github.com/SJAH9/NestedCausality/blob/main/research_archive/tools/r30_agreement.py (read: header says "These are finite agreement checks"; compares a set-based evolution and an integer-bitset evolution; centre is bit t of row t). Questions asked: whether this helps prove non-periodicity, equal frequencies, linear complexity, or "have I simply expressed Rule 30 differently?" Assessment: the formula is the Rule 30 update under square-address indexing; the check is two implementations of the same rule agreeing on a finite domain. No theorem. Not examined further.

Verdict on (b): **confirmed.** The author's own sentence (post 15) is "My evaluation of S_m is still recursive." The O(log n) figure is a bound for querying a supplied `S_m`; construction is exactly what the recurrence in section 2 computes, and answer 5 reaches the same conclusion independently of the author.

## 4. Nersissian, "Classifying Cellular Automaton Rules by Diagonal Period Mod[p]", t/27338 (read; post body is an image)

Posted 2026-07-17 13:53 (WSRI26 tag), 9 likes. The main post is an image plus a 6.97 MB downloadable notebook; no text. Reply 1 (same author, 2026-07-17): modulo-2 case with neighbourhood size M is in another post. Reply 2: Staff Picks / Featured Contributor notice (editorial board, 2026-07-18). Reply 3 (author addendum, 2026-07-20) four themes: (i) NKS-style equivalence statements ("rule 18 contains rule 90") become linear algebra, scanned with "coefficient count, stability under window growth, residual rank"; (ii) basis choice defines an observer class, "rule 30 having dense spectrum in every additive basis" becomes a testable universality claim; (iii) emulation separated from universality by stability under window growth, "additive rules are closed-form predictable"; (iv) "backward projection onto algebraic bases" to isolate irreducible content as "whatever survives every basis". All are programme statements; no theorem, no formula in text, nothing claimed proved. The summary's criterion about an underdetermined linear system's freedom does not appear in the text read (unverified; the notebook was not opened).
## 5. Brunnbauer, "Diagonals in elementary cellular automaton 30", brunni.de/findings30 (read, dated 2019-12-09)

The linked article is the page itself.

- Right diagonal recursion as written: `R(m,n) = R(m,n-1) + R(m-1,n) + R(m-2,n) + R(m-1,n)*R(m-2,n)` for even `m > 1` (mod 2 implied). This is the same recurrence as the Stack Exchange question's rotated form (see section 2).
- Periods of right diagonals: 1, 2, 2, 4, 8, 8, 16, 32, ... (A094605), doubling at irregular intervals.
- Left diagonals: more complex, periods irregular and occasionally decrease, eventually periodic as a "closed system of fixed size" (inferred from a paraphrase).
- Left–right relation as written: `L(m,n) = R(2n, m/2)` for even `m`, `R(2n-1, (m+1)/2)` for odd `m`; "provable by induction".
- **Period-doubling mechanism (c): confirmed.** Page defines `f` periodic with basic period `p`, and `g(x) = sum_{i<=x} f(i)` with addition mod 2. Quoted condition: "the necessary and sufficient condition for period doubling of the whole sum is that the sum up to p is 1" (i.e. odd parity of one period); the new period is the old sequence followed by its inverse. This matches the summary's `g(n+p) XOR g(n) = XOR_{j<=p} f(j)` as a rephrasing, with the difference that the page states the claim in terms of the sum over one period and does not write that identity in the quoted text.
- Status: author says results are "established" and "proven by induction" but "I am a math amateur ... there is probably nothing genuinely new here."
- Open question stated by the author: "the period doubling cannot be predicted without calculating the values in the periods ... still an unsolved problem." The page provides Python code for both diagonal families.
- Gap noted in the summary (fixed-diagonal properties do not control the centre) stands; the page makes no claim about the centre column.

## 6. Search sweep (community.wolfram.com)

Queries run: `site:community.wolfram.com rule 30 center column`, `... Nersissian rule 30 support sets Lucas diagonal`, `... rule 30 prize periodic Hankel binomial`, and a title search for Part III. The queries "rule 30 Hankel" and "rule 30 binomial" returned no thread with Hankel content; the nearest were the Nersissian posts. The community's own search endpoint was not used.

Read: t/14814 and t/1802242 (contest thread), t/27338, brunni.de/findings30, t/3652699 (mathcode220, 2026-03-07: Monte Carlo pi with Rule 30 bits, a comment by Kieran Simkin 2026-08-15 correctly objects that a single trajectory near pi shows nothing about serial structure; irrelevant to the three problems).

Header-only or unreadable: t/3647733 (body), t/3643646 (404), t/3671492 (header), Part III (listing only), t/3581470 "A Scale-Invariant Divergence Constant in Rule 30's Center Column" (404; title suggests a numerical-constant claim), t/3502411 "[WSRP25] Finding cellular automata rules given the center column and initial state" (not opened; inverse problem), t/14449 "[WSC19] Pattern Periodicity in Diagonals of the Rule 45 Cellular Automaton" (not opened; related to diagonal periods).

Dead ends: Hubbard's agreement check proves nothing beyond a re-indexing; Medland's equation is unpublished; the Rowland thread contains no accepted solution and no staff reply to Nersissian's submission.

## Recurrence check

Python execution was not available in this review, so the check is partial.

- Hand check, t = 0..7, using `S_1..S_8` from the question and `c(t) = |{r in S_{t+1}: r submask of t}| mod 2` against the Rule 30 centre column 1,1,0,1,1,1,0,0: t=0 `{0}` gives 1; t=1 `{1}` gives 1; t=2 `{1}` not a submask of 10, gives 0; t=3 `{2}` gives 1; t=4 `{2,3,4}`, only 4 is a submask of 100, gives 1; t=5 `{3,5,7}`, only 5 is a submask of 101, gives 1; t=6 `{3,5,8}` none, gives 0; t=7 `{4,6,8,9,12,14,16}`, submasks of 111 are 4 and 6, count 2, gives 0. All eight agree. S_3, S_4 and S_5 were additionally rebuilt from the recurrence by hand and agree with the listed sets. The centre-column values used are standard (OEIS A051023) but were written from the known prefix, not recomputed.
- Source-reported larger check (not mine): answer 5 reports `b(m,n) == x_n(n-m+1)` and `Zeta[S_m]` equal for `L=128`, `m<=10`, all `True`; the question's code reconstructs 19 generations by plot.
- Not done: c(t) for t < 200, and `|S_m|` for m <= 64. Exact method for the caller (inferred, not run): elements `>= L` cannot produce elements `< L` (OR does not decrease; Inc adds one), so truncating every `S_m` to `r < 256` is closed under the recurrence, and since `r` must be a submask of `t < 200 < 256` this truncated computation is exact for all t < 200. The convention to expect is `S_m` indexed from `m=1`, `c(t)` taken from `S_{t+1}`. Construction cost cannot be read from the truncated run: untruncated, the maximum element of `S_64` can be as large as `F_65 - 1 = 17,167,680,177,564` (bound proved by yarchik, answer 1), so dense tables are impossible and `|S_m|` growth is measured only by the sources: sizes 1, 1, 1, 1, 3, 3, 3, 7 for m = 1..8 (read), greedy block count 2993 at m = 30 (answer 5; a block count, not `|S_m|`). `|S_m|` for m up to 64 is unmeasured.

## Corrections to `wolfram-community.md`

1. Lead 1's recurrence, centre formula and Lucas bridge are accurate. The "16,384 coordinates" agreement figure is not found in any page read.
2. Lead 1 omits the Stack Exchange answers: yarchik's proved `d_m = F_{m+1} - 1` and DPDE, Nersissian's formal PDE, and the in-tree answer 5 showing `Z` conjugacy between the two descriptions.
3. Lead 2's Rule 30 comparison quantity in the Stack Exchange answer is the black-cell count of generation m, not `|S_m|` (inferred from the posted code).
4. Lead 3 is accurate on the mechanism; the page states the doubling criterion as the parity of the sum over one period, the author calls himself an amateur, and the page makes no claim about the centre.
5. Lead 4: the thread body is an image and notebook; the text read is an addendum of programme claims; the "underdetermined linear system" criterion was not found.
6. New: Hubbard's 2026-09-14 post in the contest thread (re-indexing plus a 4,096-state finite check); Nersissian's prize submission (about 2026-01-17, unacknowledged as of 2026-02-12); Parts II and III by the same author not readable.
