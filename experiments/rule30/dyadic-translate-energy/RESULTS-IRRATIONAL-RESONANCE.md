# A balanced aperiodic rotation can have maximal dyadic translate energy

The [subquadratic dyadic translate-energy criterion](../../../docs/rule30/RESULTS-p2/RESULTS-p2-sparse-difference-correlations.md#7-subquadratic-translate-energy-a-strictly-weaker-sufficient-target)
is sufficient for density one-half and non-eventual-periodicity. The
following exact artificial sequence has both properties but fails that
criterion maximally. Its temporal spectral measure has no atoms at
rational frequencies. No assertion about the Rule 30 singleton follows.

## 1. Claim card and comparison

**Proposed shortcut.** Balanced aperiodicity, or the exclusion of rational
spectral atoms, might supply the remaining dyadic energy premise. The
test must retain the ordinary translations \(a_j=2^j-1\); replacing them
by consecutive shifts or XOR-index shifts changes the question.

**Mechanism and uncertainty.** Sparse binary digits of an irrational
rotation angle make most powers of two nearly return to the same phase.
This can align the translated observables even though ordinary-time
averages are balanced and the observable has no rational spectral atom.
The decisive result is an all-length density estimate on these phases,
followed by an exact \(L^2\) argument, not a correlation measurement.

**Duplicate audit.** The catalog was searched across all prize routes
for spectral, Herglotz, Rajchman, Wiener, Frostman, Liouville, rotation,
Kronecker, nonatomic and weak-mixing terms joined to dyadic energy,
correlations and P2. The closest controls distinguish shared spectrum
from cross-mean and an ordered-block spectral gap from arbitrary input
vectors. The sparse-difference report already uses a Sturmian word as a
finite correlation calibration and a periodic word against powers-of-two
lags alone. The construction here instead gives an exact balanced,
aperiodic sequence with \(\Lambda_m\to1\) for the full dyadic-difference
energy. It does not assert a new general theorem about irrational rotations.

**Scope and controls.** No finite-origin Rule 30 realization is claimed. The result
refutes the proposed shortcuts, not the sufficient criterion itself.
Minimal rational checks verify the circle-translation norm and the
ordinary-shift energy normalization; irrationality, the limiting density
and the spectral statement have written proofs below. No simulation
horizon is increased.

## 2. The sequence is balanced and has no eventual period

Define

\[
\theta=\sum_{n=1}^{\infty}2^{-n^2},\qquad
f(u)=\begin{cases}1,&0\le u<1/2,\\-1,&1/2\le u<1,\end{cases}
\quad
z_t=f(\{t\theta\}).
\tag{1}
\]

The binary digits of \(\theta\) are one exactly at the square positions.
They contain infinitely many ones and unbounded gaps of zeros, so they
are not eventually periodic. A rational number has an eventually periodic
binary expansion, by the finite remainder states in long division.
The alternative expansion at a dyadic rational is eventually all ones,
which also does not describe these digits. Thus \(\theta\) is irrational.

For each nonzero integer \(k\), the finite geometric-series formula gives

\[
\frac1N\sum_{t=0}^{N-1}e^{2\pi i k t\theta}\longrightarrow0.
\]

Trigonometric approximation therefore gives uniform distribution of
\(\{t\theta\}\) on the circle. The same conclusion applies to bounded
functions with finitely many discontinuities: continuous upper and lower
approximations can confine those discontinuities to intervals of
arbitrarily small total length. Applied to \(f\), it gives
\(N^{-1}\sum_{t<N}z_t\to\int_0^1 f=0\). The associated bits
\((1-z_t)/2\) have density one-half.

If \(z\) had eventual period \(p\ge1\), then
\(f(\{t\theta+p\theta\})=f(\{t\theta\})\) for all sufficiently large
\(t\). Since \(p\theta\) is not an integer, the two half-circle indicators
disagree on a nonempty open interval away from their endpoints. The
uniformly distributed rotation visits that interval infinitely often,
a contradiction. Thus every eventual period and every onset are excluded.

## 3. Most dyadic phases return near zero

Put \(\delta_j=\{2^j\theta\}\). For positive integers \(m,K\), let

\[
B_{m,K}=\{0\le j<m:\text{some square lies in }[j+1,j+K]\}.
\]

Each square at most \(m+K\) can belong to at most \(K\) such intervals,
so

\[
|B_{m,K}|\le K\lfloor\sqrt{m+K}\rfloor.
\tag{2}
\]

Outside this set the first \(K\) binary digits of \(\delta_j\) vanish,
and consequently \(0\le\delta_j\le2^{-K}\). Holding \(K\) fixed and
letting \(m\to\infty\) proves that \(\delta_j\to0\) in natural density
of the index \(j\). This is not asserted to be pointwise convergence.
It follows that

\[
\{a_j\theta\}=\{2^j\theta-\theta\}
 \longrightarrow\{-\theta\}\quad\hbox{in density},\qquad a_j=2^j-1.
\tag{3}
\]

## 4. The normalized dyadic energy tends to one

For a fixed \(m\), let

\[
M_m(u)=\frac1m\sum_{j=0}^{m-1}f(u+a_j\theta),
\]

with circle arguments understood modulo one. Ordinary-time uniform
distribution applies to the square of this finite sum, which has only
finitely many discontinuities. The finite boundary comparison in the
retained energy identity thus gives

\[
\Lambda_m
 =\lim_{N\to\infty}\frac{\mathcal E_{m,N}}{m^2N}
 =\int_0^1|M_m(u)|^2\,du.
\tag{4}
\]

Here \(\mathcal E_{m,N}\) is the zero-extended finite-word translate
energy, equivalently
\(mN+2\sum_{i<j<m}C_N(2^j-2^i)\). At fixed \(m\) its difference from
the sum of untruncated squared translates is at most \(2H_m m^2\),
where \(H_m=2^{m-1}-1\), independent of \(N\). In particular the limit
in (4) exists, not merely
its limit superior.

For a circle displacement \(v\), let \(d(v,\mathbb Z)\le1/2\) be its
distance to an integer. The two half-circle sign functions disagree on
measure \(2d(v,\mathbb Z)\), hence

\[
\|f(\cdot+v)-f\|_2^2=8d(v,\mathbb Z).
\tag{5}
\]

Apply the convexity of the squared \(L^2\) norm, then (2) and (5):

\[
\begin{aligned}
\|M_m-f(\cdot-\theta)\|_2^2
&\le \frac1m\sum_{j<m}
 \|f(\cdot-\theta+\delta_j)-f(\cdot-\theta)\|_2^2\\
&\le 8\,2^{-K}+
 \frac{4K\lfloor\sqrt{m+K}\rfloor}{m}.
\end{aligned}
\tag{6}
\]

First let \(m\to\infty\) with \(K\) fixed, then let \(K\to\infty\).
Thus \(M_m\to f(\cdot-\theta)\) in \(L^2\). That limit has norm one,
so

\[
\boxed{\lim_{m\to\infty}\Lambda_m=1.}
\tag{7}
\]

Equivalently the limiting correlation aggregate
\(A_m=\sum_{i<j<m}R(2^j-2^i)\) satisfies
\(A_m/m^2\to1/2\), since \(m+2A_m=m^2\Lambda_m\).
This is maximal asymptotic dyadic coherence despite balance and
non-eventual-periodicity.

## 5. No rational spectral atoms

The coding of Lebesgue circle measure under rotation by \(\theta\)
is a stationary binary process. The actual deterministic sequence in
(1) has the same finite-word frequencies, by uniform distribution.
Its limiting temporal autocorrelations are

\[
R(h)=\int_0^1 f(u)f(u+h\theta)\,du.
\]

The Fourier coefficient of \(f\) is zero at \(k=0\), and for \(k\ne0\)
it is

\[
\widehat f(k)=\frac{1-(-1)^k}{\pi i k}.
\]

The \(L^2\) Fourier expansion and Parseval therefore give the spectral
probability measure

\[
\sigma=\sum_{\substack{k\in\mathbb Z\\k\ {\rm odd}}}
       \frac{4}{\pi^2 k^2}\,\delta_{\{k\theta\}},
\qquad
R(h)=\int e^{2\pi i h u}\,d\sigma(u).
\tag{8}
\]

Every atom is at an irrational frequency, because \(k\theta\) cannot
be rational for a nonzero integer \(k\). In particular there is no
zero-frequency atom and no atom at any rational frequency. This is
an atomic measure supported on irrational frequencies; it is not claimed
nonatomic, mixing, or absolutely continuous. Rational points can be
limit points of its atoms, so absence of rational atoms must not be
rephrased as absence of rational points from its closed support.

The counterexample shows that ordinary-time balance, aperiodicity and
rational-atom exclusion do not establish the specific dyadic energy
condition. It leaves the valid sufficient criterion and every
singleton-specific cancellation question unchanged.

## 6. Exact finite checks and proof status

The optional [checker](verify_irrational_resonance.py) and
[receipt](irrational-resonance-verification.json) check (5) by exact
rational interval integration and check the ordinary-shift energy
normalization on a finite square-digit approximant. They also reject
replacing \(a_j\theta\) by \(2^j\theta\) in (3). They do not use that
approximant as evidence for an irrational or asymptotic assertion:
all such assertions are proved above.

    uv run --no-project python experiments/rule30/dyadic-translate-energy/verify_irrational_resonance.py

The default invocation is read-only. The --write-receipt option saves
the deterministic result after source review.
