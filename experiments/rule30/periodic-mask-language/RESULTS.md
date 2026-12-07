# Periodic boundaries and the finite-left mask language

Date: 2026-09-27. **P1, R1, and LE remain open.**

For an eventually periodic prescribed center, the raw mask codes of all
nondegenerate finite left seeds form a countable dense language containing no
eventually periodic word. Consequently this language has no nonempty
omega-regular sublanguage. This is a uniform consequence of retained
left reconstruction and the driven-left aperiodicity theorem, not a new
reduction of P1. The proof below includes both ingredients directly.

## 1. Claim card and domain

- **Candidate being tested:** encode a periodic center by a finite phase
  clock and recognize the exact finite-left inverse-mask language with
  finitely many states, then deduce bounded temporal complexity of masks.
- **Quantifiers and retained information:** every eventually periodic
  binary boundary \(C\), with arbitrary onset and period, and all finite
  initial negative halves except the zero seed under the identically zero
  boundary. The right half is not supplied.
- **Closest results:** the [triangular coding and two-sided gluing
  theorem](../local-manifold-coordinates/RESULTS-MASK-FIBERS.md) and the
  [direct driven-left aperiodicity proof, §§0–3](../p1-period2-invariant/uc/r1-r1zero-prove-driven-lhp-column-minus-one-aperiodic-direct/PROOF.md).
  The later literal pin assertion in that second report has a recorded
  correction and is not used here.
- **Difference and resolved uncertainty:** the coding and aperiodicity
  results together forbid an exact finite-state omega-language for the
  whole left image. Neither a degree bound nor a finite-prefix census
  supplies this conclusion. The Büchi argument itself is standard.
- **Smallest controls:** a zero wall and the seed at \(-1\) give code
  prefix \(110\), impossible on the right; the zero seed under that wall
  gives the exceptional periodic code \(0^\infty\).
- **Scaling gate:** the written proof covers all sizes, onsets, and
  periods. No larger census is needed for this representation obstruction.

Write Rule 30 as

\[
 f(a,b,d)=a\mathbin\oplus(b\lor d).
\]

Fix \(C=(C_t)_{t\ge0}\). For a binary initial left sequence

\[
 B=(B_k)_{k\ge1},\qquad x_{-k}(0)=B_k,
\]

evolve Rule 30 at every site \(i\le-1\), with prescribed boundary

\[
 x_0(t)=C_t.
\]

Let \(\ell_B^C(t)=x_{-1}(t)\), and define the raw left code

\[
 \alpha_C(B)_t=C_{t+1}\oplus C_t\oplus\ell_B^C(t).
 \tag{1}
\]

Let \(\mathrm{Fin}\) be the eventually zero left sequences, and put

\[
 D_C=\{B\in\mathrm{Fin}:B\ne0\ \text{or}\ C\ne0^\infty\},\qquad
 L_C^*=\alpha_C(D_C),\qquad
 L_C^+=\alpha_C(\mathrm{Fin}\setminus\{0\}).
 \tag{2}
\]

The adjective *raw* matters: a code in (2) need not obey the necessary
physical mask condition \(C_tZ_t=0\), and even that condition does not
establish right-side realizability.

## 2. Uniform language obstruction

**Theorem.** For every eventually periodic \(C\), each of the languages
\(L_C^*\) and \(L_C^+\)
is countable and dense in \(\{0,1\}^{\mathbb N_0}\), has no eventually
periodic element, and contains no nonempty omega-regular sublanguage.
In particular it is not omega-regular.

**Proof: coding and density.** All algebra in this paragraph is over
\(\mathbb F_2\), with pointwise multiplication. Allow arbitrary \(Z\),
without imposing \(CZ=0\), and set

\[
 A_0=C,\quad A_1=\sigma C+C+Z,\quad
 A_k=\sigma A_{k-1}+A_{k-1}+A_{k-2}+A_{k-1}A_{k-2}\quad(k\ge2),
 \tag{3}
\]

where \((\sigma U)_t=U_{t+1}\). Induction gives

\[
 A_k(t)=Z_{t+k-1}
 +P_k(C_t,\ldots,C_{t+k};Z_t,\ldots,Z_{t+k-2}).
 \tag{4}
\]

The final list is empty for \(k=1\). In the induction step only
\(A_{k-1}(t+1)\) contains the newest \(Z\) bit, with coefficient one.
Thus \(\Theta_C(Z)_k=A_k(0)\) is a bijection preserving finite prefixes:
the first \(n\) bits of \(Z\) correspond bijectively to the first \(n\)
bits of \(B\). The compatible finite inverses yield a homeomorphism of
the two sequence spaces.

Rearranging (3) gives exactly the driven Rule 30 update for the columns
at sites \(-k\). Forward uniqueness therefore identifies
\(\Theta_C^{-1}=\alpha_C\), including for infinite initial left rows.
Every finite left prefix extends to a nonzero finite left row: if
necessary append a single one after the prescribed prefix.
Consequently both \(D_C\) and \(\mathrm{Fin}\setminus\{0\}\) are countable
and dense, and so are their images under this homeomorphism.
This part does not require periodicity of \(C\).

**Proof: every onset and period.** Fix \(B\in D_C\). If \(B\ne0\), set
\(t_0=0\) and let \(a\le-1\) be its left support edge. If \(B=0\), the
first boundary one occurs at some finite time \(s\). At time \(t_0=s+1\)
the negative half has its sole one at \(a=-1\). In either case the
driven row has exact left edge

\[
 a-(t-t_0)\qquad(t\ge t_0).
 \tag{5}
\]

Indeed \(f(0,0,1)=1\) and \(f(0,0,0)=0\); prescribed values at site
zero cannot move this left edge faster or suppress its outermost one.

Suppose both \(C\) and \(\ell_B^C\) were eventually periodic. Choose a
common positive period \(P\) and common onset \(T\ge t_0\). Left permutivity
reconstructs each next column by

\[
 x_{i-1}(t)=x_i(t+1)\oplus\bigl(x_i(t)\lor x_{i+1}(t)\bigr).
 \tag{6}
\]

Starting with sites \(0,-1\), induction makes every negative column

\[
 x_i(t+P)=x_i(t)\qquad(t\ge T)
 \tag{7}
\]

with the **same** onset \(T\). Formula (6) looks forward in time, so
no additional onset is lost with depth. At site \(i_*=a-(T-t_0)-P\), (5)
instead gives \(x_{i_*}(T)=0\) and \(x_{i_*}(T+P)=1\), a contradiction.
Hence \(\ell_B^C\) is not eventually periodic. If (1) were eventually
periodic, then \(\ell_B^C=\alpha_C(B)\oplus\sigma C\oplus C\) would
be eventually periodic too. Thus \(L_C^*\), and its sublanguage \(L_C^+\),
have no such element.

**Proof: finite-state languages.** A nonempty omega-regular language has
an accepting run of a nondeterministic Büchi automaton. Some accepting
state occurs infinitely often along that run. Choose two occurrences
at distinct times. The initial path followed by indefinite repetition
of the intervening nonempty cycle is an accepting run. Its input is

\[
 uv^\infty,\qquad |v|>0.
\]

Thus every nonempty omega-regular language contains an eventually
periodic word. No such language can be a sublanguage of either language.
This proves the theorem. \(\square\)

## 3. Finite phase annotations and transducer scope

Adding letters from a finite auxiliary alphabet does not supply an
exact finite-state recognition of either language in (2). The projection of a Büchi
language on pairs of letters is again a Büchi language: on each input
mask letter the automaton nondeterministically guesses the auxiliary
letter. Thus an exact Büchi presentation with finite phase, carry, or
other finite annotations would contradict the theorem.

There is also no deterministic finite-state synchronous transducer
which reads \(B_1,B_2,\ldots\) and outputs the code (1) for every
input \(B\in D_C\) (or even for all nonzero finite \(B\)). This remains
true with an eventually periodic
phase clock for \(C\) available. After the last input one and the clock
preperiod, finite state and phase recur, so the output is eventually
periodic. The theorem gives the opposite conclusion for that input.

More generally, an exact Büchi-recognizable relation of input/output
pairs on this domain would have omega-regular output image: the domain
of inputs \(D_C\) is itself omega-regular, and the
input coordinate can be projected away. This is a restriction on an
exact spatial-input/temporal-output representation. It is not a work
lower bound, a restriction on binary-time automaticity, or a P3 result.

Indeed density gives the opposite conclusion for the language of
finite prefixes: every finite binary word extends to an element of
\(L_C^*\), so that prefix language is exactly \(\{0,1\}^*\), recognized
by a single accepting state. The infinite-acceptance obstruction does
not establish infinitely many distinguishable finite prefixes, a growing
state lower bound for finite-horizon tests, or a P3 work lower bound.

Regular overapproximations are not excluded. Nor are simultaneous
constraints involving the right half, growing state, unbounded work,
or nonlocal and history-dependent models.

## 4. Why the missing right half is decisive

Take \(C=0^\infty\) and the nonzero left seed supported at \(-1\). The
first three driven negative rows have supports

\[
 \{-1\},\qquad\{-2,-1\},\qquad\{-3,-2\}.
\]

Their left-neighbor code starts \(110\). This code satisfies \(CZ=0\)
and reconstructs a finite left row. But any driven positive half with
the same zero boundary, from any finite or infinite right row, obeys

\[
 r(t+1)=r(t)\lor x_2(t).
 \tag{8}
\]

Its first column is nondecreasing, so cannot have prefix \(110\).

In the notation of the retained two-sided gluing theorem,

\[
 \beta_C(P)_t=(1+C_t)r_P^C(t),\qquad
 M_C=\alpha_C(\mathrm{Fin})\cap\beta_C(\mathrm{Fin}),
 \tag{9}
\]

with the all-zero full row excluded when appropriate. The displayed
left code is not in the right image even when arbitrary infinite
right seeds are permitted. It is not a full Rule 30 counterexample.
The language theorem establishes neither nonemptiness nor regularity
of the intersection in (9), and supplies no new implication from
eventual center periodicity to an eventually periodic admissible mask.

The nondegeneracy condition is essential: \(B=0\), \(C=0^\infty\) gives
the periodic code \(0^\infty\). A nonzero negative half at time zero is
not necessary: a single boundary one suffices. In particular the
singleton's initial left seed \(B=0\), with \(C_0=1\), is in this domain.
The result concerns exactly the attempted finite-phase inverse-language
mechanism, not arbitrary eventual center words.

## 5. Verification

The theorem is a written all-parameter proof, not a finite certificate
or a Lean proof. The small independent checker uses the numbered Rule
30 truth table, checks left inversion and the edge gates, compares the
set and integer implementations of the \(110\) control, checks (8),
and retains both the zero-seed exception and injection by one boundary one.

```sh
uv run --no-project python experiments/rule30/periodic-mask-language/verify.py
```

The deterministic receipt fingerprints this report, the checker, and
the two retained source reports. No finite search is used to infer
aperiodicity or the omega-language conclusion.
