# Literature sweep 2026-09-17: computational complexity of CA prediction

Scope: P-completeness of prediction, circuit depth for s(t,0), Problem 3 (sublinear
n-th bit), ANF/circuits for the n-th bit, decidability of periodicity/mortality with
boundaries, and reachability-closure certificates ("shield") as a named technique.
Verification tags: **read** = statement read in the source; **abstract** = abstract or
index page only; **memory** = not re-verified online on 2026-09-17.

Headline: no complexity classification of Rule 30 prediction exists in print (neither
P-completeness nor an NC predictor), no circuit-depth lower bound for any ECA column
exists, and the only named prior for the shield certificate is Kurka's *blocking word*.
Nothing found bounds what a finite certificate can prove about a Rule 30 column beyond
Kopra's repetition threshold.

## Leads (ranked)

### 1. Blocking words = the shield certificate, already named (direct)
Blanchard & Tisseur, "Some properties of cellular automata with equicontinuity points",
Ann. IHP Prob. Stat. 36(5):569-582 (2000), arXiv:math/0312137, Sec. 2.2 (**read**).
Definition verbatim: "A word B in A^{2k+1} is called a blocking word for (X,F) if there is
an infinite sequence of words v_n, |v_n| = 2i+1 >= r such that for any x in A^Z with
x(-k,k) = B one has F^n(x)(-i,i) = v_n for n in Z^*." Remark verbatim: "if B is a
blocking word and x(-k,k) = B, then F^n(x)(-inf,-i) does not depend on x(i,+inf) ... An
occurrence of a blocking word in a configuration completely disconnects coordinates to
its right and left for the action of the automaton". Origin: Kurka, "Languages,
equicontinuity and attractors in cellular automata", ETDS 17:417-433 (1997) (**memory**
for the citation; Blanchard-Tisseur attribute the notion to Kurka [8] and Gilman [6]).
Kurka's dichotomy (**memory**): a CA has a blocking word iff it is almost equicontinuous;
otherwise it is sensitive.
Mapping: a shield is exactly a one-sided blocking word for the system (X,F) = driven
half-line i >= 1 with wall, B = the near-wall periodic block, the v_n = its periodic
column contents; the "closed under every exterior input" clause is the "does not depend
on x(i,+inf)" clause. Rule 30 on Z has no blocking word (left-permutive, sensitive), but
the wall makes the half-line a subshift system where one-sided blocking is possible.
Next step: state the shield as a blocking word for (X,F) and prove the corollary that
every seed entering a shield has an eventually periodic wall trace rho, hence is settled
by the two-column theorem; then apply Kurka's dichotomy to the complement: the seeds
not entering any shield form the sensitive part, which is the set (PT2) must handle.
This turns "1,895 of 65,536" into a partition with a published name.

### 2. Neary-Woods: the only ECA prediction-complexity theorem (analogy)
Neary & Woods, "P-completeness of cellular automaton Rule 110", ICALP 2006, LNCS
4051:132-143, doi 10.1007/11786986_13 (**abstract**, MURAL record). Verbatim: "the
problem of predicting t steps of the 1D cellular automaton Rule 110 is P-complete. The
result is found by showing that Rule 110 simulates deterministic Turing machines in
polynomial time."
Mapping: prediction of s(t,1) (the wall trace rho) from a finite seed of the driven
half-line. No analogous statement exists for Rule 30; a P-completeness proof would
require gliders/wires, which Rule 30 lacks. Note what P-completeness would and would not
give: it would refute polylog-parallel prediction (Problem 3 side), it says nothing
about (PT2), because (PT2) is a Pi_1 statement about all seeds, not a per-instance
prediction.
Next step: none this week; record as the ceiling for what "classify the driven
half-line's prediction problem" can mean.

### 3. Moore's quasi-linear CA: the sublinear-prediction template (inspiration)
Moore, "Quasi-Linear Cellular Automata", arXiv:adap-org/9701001, Physica D 103:100-132
(1997, journal ref **memory**), and "Predicting Non-linear Cellular Automata Quickly by
Decomposing Them into Linear Ones", arXiv:patt-sol/9701008, Physica D 111:27-41 (1998,
**memory**); abstracts **read**. Verbatim: "Simulating a cellular automaton (CA) for t
time-steps into the future requires t^2 serial computation steps or t parallel ones ...
We find examples which can be predicted in serial time proportional to t, t log t, t
log^2 t, and t^a for a < 2, and parallel time log t"; "This class includes any CA whose
rule, when written as an algebra, is a solvable group."
Mapping: Problem 3 is the question whether Rule 30 is quasi-linear in Moore's sense.
Rule 30's algebra (p + q + r + qr) is not a quasigroup or group; the second-order
column automaton G(u,v)[t] = v[t+1] XOR (v[t] OR u[t]) is permutive in v (the v[t+1]
term) but not in u, so it is not in Moore's solvable-group class either.
Next step: a one-day check that the G-orbit map has no quasidirect-product
decomposition: compute the F_2-linear part L(u,v) = v shifted and the residual
v[t] OR u[t]; if the residual is not a homomorphic image of a linear CA on a quotient,
Moore's method is closed. Then cite Moore as the reason Problem 3 cannot be settled by
algebra.

### 4. Griffeath-Moore: "finite seed under a periodic background" is undecidable in
ladder CAs (inspiration)
Griffeath & Moore, "Life Without Death is P-complete", Complex Systems 10:437-447
(1996), abstract and Sec. 1 (**read**). Verbatim: "the problem of predicting the CA for
a finite amount of time becomes P-complete, the question of whether a finite
configuration grows to infinity is P-hard, and the long-term behavior of initial
conditions with a periodic background is undecidable." Also: "CA prediction is in the
class P ... by simulating the CA explicitly and filling in the light-cone above the site
in question", and "Nonlinear CAs with certain algebraic properties [11,12] can be
predicted in O(log t) or O(log^2 t), placing them in ... NC".
Mapping: (PT2) is literally "long-term behavior of a finite seed with a periodic
background" (the 0101... drive is the background on the right half-line). In any CA
that supports circuit wires this class of question is undecidable, so no uniform
finite certificate exists there. Rule 30 is not known to support wires, so the
undecidability does not transfer; the analogy fixes the shape of a certificate: it has
to be an inductive invariant (a shield), never a bounded simulation.
Next step: none to run; use as the framing sentence for why the shield route is the
only certificate shape available.

### 5. Kopra's repetition threshold: the only finite-to-infinite theorem for a Rule 30
column (direct)
Kopra, "Cellular automata with complicated dynamics" (arXiv:2202.13809; TCS 946 (2023)
113668, doi 10.1016/j.tcs.2022.12.018), Lemma 4.2 (**memory**, read verbatim in an
earlier pass, 2026-09-03): with K = |Sigma|^{tw}, if (h+d)K <= tN and frac_c(F^{it}x) =
frac_c(x) for 0 <= i <= N then x is eventually periodic; combined with Thm 4.1
(Morse-Hedlund). Rule 30 is left expansive with dimensions (0,1,2).
Mapping: the wall trace rho and the width-2 column (s(t,-1), s(t,1)) of the pinned
configuration. A repetition of the column word of length above the explicit linear
threshold forces eventual periodicity of the whole configuration, which the two-column
theorem then excludes for finite seeds.
Next step: instantiate the threshold N for w = 2, h = 0, d = 1 and scan the 65,536
width-16 wall traces for a column repetition exceeding it; any hit is a second settled
class disjoint from the shields.

### 6. Kari nilpotency and periodicity/immortality undecidability (inspiration)
Kari, "The Nilpotency Problem of One-Dimensional Cellular Automata", SIAM J. Comput.
21(3):571-586 (1992) (**abstract**, Crossref record; statement **memory**: nilpotency
of 1D CA is undecidable). Kari & Ollinger, "Periodicity and Immortality in Reversible
Computing", MFCS 2008, LNCS 5162:419-430, doi 10.1007/978-3-540-85238-4_34 (citation
**abstract** via Springer index; statement **memory**: periodicity of reversible TMs and
immortality of reversible counter machines undecidable). Blondel, Cassaigne, Nichitiu,
"On the presence of periodic configurations in Turing machines and in counter
machines", TCS 289:573-590 (2002) (**memory**).
Mapping: "eventual periodicity or mortality for one-sided CA with boundary" is
undecidable as a family problem; for the fixed instance (PT2) it means only that no
generic decision procedure exists and a proof must exploit Rule 30's left-permutivity.
Next step: none; record so the family-level route is not re-searched.

### 7. NKS Nand-formula note: the only printed statement on circuit size of the t-step
map (direct, weak)
Wolfram, NKS p.1097, note "Cellular automaton Nand formulas" (Ch. 10 Sec. 11),
wolframscience.com/nks/notes-10-11--cellular-automaton-nand-formulas/ (**read**).
Verbatim: "If explicit copy operations were allowed, then the number of Nand operations
after t steps could not increase faster than t^2 for any rule"; the note adds that
without fanout no corresponding result is clear, and it gives no Rule 30 figure.
Mapping: s(t,0) from the 2t+1 seed cells. Upper bound O(t^2) gates, depth t by
simulation; the only lower bounds are the trivial ones: every input in the light cone is
read (left-permutivity makes s(t,0) = x_{-t} + P(x_{-t+1..t}) over F_2, derivable, not
cited), so depth >= log2(2t+1). No published superlogarithmic depth bound for any
iterated ECA; the general obstacle is the open KRW composition conjecture (Karchmer,
Raz, Wigderson, Comput. Complexity 5:191-204, 1995, **memory**).
Next step: compute the exact ANF of s(t,0) and of the wall trace s(t,1) for t <= 16,
record monomial count and degree; a linear-in-t degree confirms the x_{-t} term and
gives the only certificate-shaped algebraic invariant available.

### 8. "Shield" is a taken name in verification (analogy, naming only)
Bloem, Konighofer, Konighofer, Wang, "Shield Synthesis: Runtime Enforcement for
Reactive Systems", TACAS 2015, LNCS 9035:533-548, doi 10.1007/978-3-662-46681-0_51
(**abstract**, Crossref record). There a shield is a synthesized monitor that corrects
system outputs, not a closed set. The model-checking name for our object (a set the
adversary's inputs cannot leave) is a *trap* in safety games or a *controlled invariant*
in supervisory control (**memory**).
Next step: in the docs, gloss "shield" once as "one-sided blocking word (Kurka), i.e. a
safety-game trap", so a verification reader does not misread it.

## Dead ends (checked, do not recheck)
- No P-completeness or NC result for Rule 30 or any ECA other than Rule 110
  (WebSearch x2, arXiv). Griffeath-Moore, Moore majority-vote (arXiv:cond-mat/9701118,
  d >= 3), Moore-Nordahl lattice gases (arXiv:comp-gas/9704001) are all d >= 2.
- Problem 3 upper-bound side only: Natal & Al-saadi arXiv:2409.07065, O(n^2/log n)
  for the whole evolution; no lower bound anywhere.
- Proof complexity: Kapytka arXiv:2604.01041 is inverse/injectivity, Cavagnetto 2011
  is Richardson/interpolation; no lower bound on deriving a cell value (prior sweep).
- Model checking of CA: Sutner JCA 4(3) 2009 and Finkel arXiv:0903.4615 decide FO
  properties of the phase space, not a designated orbit's column.
- SAT on Rule 30: Bagnoli-Dridi-Fates arXiv:2504.03691 (regional controllability,
  n <= 50) only.
- Sutner, "On the computational complexity of finite cellular automata", JCSS
  50(1):87-97 (1995): ScienceDirect CAPTCHA; citation only, statement unverified.
- arXiv API `au:Moore_C AND (ti:... OR ...)` returns 0 hits; the `ti:`-only query works.
- dblp is Anubis-blocked; Crossref `works/<doi>` is the fallback that worked.
