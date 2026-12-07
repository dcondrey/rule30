# Approximate invariance and the finite-origin kernel rigidity theorem

Date: 2026-09-29. **P2 remains open.** Outcome class: refuted (the proposed
noise-path robust bound), with one proved qualitative replacement and one
proved restatement.

## 0. Summary and status table

The [finite-origin rigidity theorem](../finite-origin-kernel-rigidity/RESULTS.md#2-main-theorem-nonstationary-limits-and-continuity-at-the-zero-tail)
makes an empirical accumulation measure of a left-finite row fair if its
reverse kernels are continuous, `eps`-nonnull and share a zero-tail
modulus at sites `i<=0`. The question examined here is whether exact
F-invariance can be weakened to an invariance defect `delta` on length-`L`
cylinders, with bias bounded by some `f(delta,eps,L)` tending to zero along
the bit-flip-noise path `delta=O(L eps)`, `eps->0`.

| Claim | Status |
|---|---|
| Section 1: noise-manufactured nonnullness admits no such `f`, including for finite-origin laws with constant kernels | proved (counterexample) |
| Section 2: bit-flip noise does not supply continuous kernels, even for an F-invariant input | proved (counterexample) |
| Section 3: accounting of each use of exact invariance in the exact proof | proved step bounds; the negative conclusion is about the proof route only |
| Section 4: qualitative robust theorem by compactness (fixed nonnullness and moduli, closeness to finite empirical measures), no rate | proved |
| Section 5: the noise-potential reformulation `R_eps` is a restatement of P2 for every fixed `eps` | proved |
| Continuous kernels of `N_eps mu_p` for the biased boundary family | not examined; open |

Catalog search on 2026-09-29 (`data/research-metadata/rule30_research_db.jsonl`,
2210 records, all problems) found no record for "approximate invariance",
"almost invariance", "invariance defect", "noisy", "Marcovici" or "Poisson
equation"; the thirteen "noise" hits concern statistical tests or boundary
driving. The closest record, `r30-p2-orbit-closure-coboundary-scope`, is
used in Section 5.

Notation follows the finite-origin note: `(Fx)_i=x_(i-1) XOR (x_i OR x_(i+1))`,
`g_i(z)=P(X_i=1 | X_[i+1,inf)=z)`, `psi(x)=x_0-1/2`,
`mu_T=(1/T) sum_(t<T) delta_(F^t a)`. `N_eps` flips each coordinate
independently with probability `eps`. The defect of a law `nu` on length-`L`
cylinders is `delta_L(nu)=sup |F_*nu(C)-nu(C)|` over cylinders `C` fixing at
most `L` consecutive coordinates. The bias is `nu(X_0=1)-1/2`.

## 1. The noise path cannot be absorbed

**Noise-path counterexample theorem.** For every `0<eps<1/2` and every
`L>=1`, the product law `nu_eps=Bernoulli(eps)^Z=N_eps(delta_(0^Z))` has
constant reverse kernels `g_i=eps` (so every kernel is continuous and the
common zero-tail modulus is identically zero), is exactly `eps`-nonnull, is
the noise image of the unique empirical accumulation measure `delta_(0^Z)`
of the left-finite row `0^Z`, has bias `eps-1/2`, and has defect

    delta_L(nu_eps) <= TV_L(F_*nu_eps, nu_eps) <= (2L+2) eps,
    delta_1(nu_eps) = (2eps-eps^2)(1-2eps).

Consequently, for every `L>=1` and `0<eps<1/2`, the class of laws with
continuous `eps`-nonnull kernels, zero-tail modulus zero and defect
`delta_L<=(2L+2)eps` contains `nu_eps`, so the supremum of `|bias|` over that
class is at least `1/2-eps`. No bound on this class tends to zero along
`delta=(2L+2)eps`, `eps->0`, for any choice `L=L(eps)`.

*Proof.* Kernels and bias are immediate for a product law. The row `0^Z` is
F-fixed, so its empirical measures all equal `delta_(0^Z)`. On a window of
`L+2` sites, `TV(nu_eps, delta_0) = 1-(1-eps)^(L+2) <= (L+2) eps`; applying
the local map `F` does not increase total variation, and `F_*delta_0=delta_0`.
The triangle inequality through `delta_0` on the length-`L` output window
gives `(L+2)eps + L eps`. For one site, `P(F x_0=1) = eps(1-q)+(1-eps)q` with
`q=P(x_0 OR x_1)=2eps-eps^2`, so the difference from `eps` is
`q(1-2eps)`. `square`

Computed and verified (C3, exact rationals): for `eps in {1/10,1/20,1/100,1/1000}`
and `L in {1,2,4,6,8}` the cylinder defect `delta_L` equals the one-site value
`(2eps-eps^2)(1-2eps)` (for example `19/125` at `eps=1/10`), so on these
cases `delta_L<=2eps` independently of `L`; the window total variation grows
roughly like `L eps` and stays below `(2L+2)eps`.

**Noisy singleton family.** For the singleton row and `nu_(T,eps)=N_eps mu_T`,
the reverse kernel at site `i` is a function of `Y_(i+1),...,Y_(T-1)` only:
all atoms `F^t a`, `t<T`, vanish at sites `>=T`, so those likelihood factors
cancel in the posterior over atoms; for `i<=-T` every atom has `X_i=0` and
`g_i=eps`. Hence all kernels are locally constant, `eps`-nonnull, with
zero-tail modulus `omega_M=0` for `M>=2T-1`; the defect is at most
`2/T+(2L+2)eps`; and the bias equals `(1-2eps)(d_T-1/2)`, `d_T` the
fraction of ones among the first `T` centre bits. A robust bound restricted
to this family is P2 with a rate. Every hypothesis the proposed class can
test is shared by `nu_eps` above, so a class-level `f` cannot distinguish the
two. In the exact theorem the zero row is excluded precisely by
nonnullness of its limit `delta_(0^Z)`; noise supplies nonnullness to both
rows alike, so the hypothesis that separated them is lost.

Scope: this refutes the proposed robust bound along the noise path and
every variant whose nonnullness constant may tend to zero with the defect.
It does not refute the exact theorem, continuous-kernel rigidity for the
actual singleton limits, or P2.

## 2. Noise does not supply continuity

**Noisy mixture discontinuity theorem.** Let `lambda` be the fair
Bernoulli law and `mu=(1/2)delta_(0^Z)+(1/2)lambda`, which is F-invariant.
For every `0<eps<1/2`, `nu=N_eps mu=(1/2)Bernoulli(eps)^Z+(1/2)lambda` has
full support and reverse kernels in `[eps,1/2]` almost surely, but its
kernel `g_0` has no continuous version.

*Proof.* `delta_(0^Z)` is F-fixed; `lambda` is F-invariant because Rule 30
is surjective (Hedlund). On the right tail, the two component laws are
mutually singular by the strong law of large numbers (tail frequencies
`eps` and `1/2`). Therefore the posterior probability of the first
component given `Y_(>0)` is the indicator of that component almost surely,
and `g_0=eps` on a `nu`-full subset of the first component and `g_0=1/2` on
a `nu`-full subset of the second. Each of these two sets meets every
cylinder in positive `nu`-measure. A continuous version would agree with
`g_0` almost everywhere, hence equal `eps` on a dense set and `1/2` on a
dense set. `square`

Computed and verified (C4, exact rationals): for every tested prefix `u`
and `eps in {1/10,1/4}`, the cylinder ratio `q_0` is within `10^-6` of `eps`
on `[u 0^400]` and of `1/2` on `[u (01)^200]`, so its oscillation on `[u]`
does not decrease with `|u|`.

Scope: the example is spatially stationary but not ergodic. It shows
that "noise yields continuous kernels" requires a proof for each input law;
for the actual singleton limits, and for `N_eps mu_p` from the biased
boundary family, it is neither proved nor refuted here.

## 3. Where exact invariance enters the finite-origin proof

**Invariance accounting.** The exact proof (finite-origin note, sections
2.1 to 2.3) uses F-invariance in exactly the following places. Let `nu` be
`eps`-nonnull with continuous kernels of site modulus `rho_i` and defect
`delta` on length-`L` cylinders.

1. *Inverse resets.* The reset word `0010` must occur arbitrarily far right
   in `Y=F(X)`. This needs no invariance: a six-letter input pattern
   producing `0010` has conditional probability at least `eps^6` given the
   right future of `X`, so resets recur almost surely under `nu`.
2. *Transport.* With resets, the argument of finite-origin (5)-(6) proves,
   for every such law and without invariance, the exact identity
   `k_i^(F_*nu)(Fx)=k_(i-1)^nu(x)` `nu`-almost surely. Invariance is used
   only to replace the kernel of `F_*nu` by that of `nu`. For a future word
   `w` with `|w|+1<=L`, `|q_i^(F_*nu)(w)-q_i^nu(w)| <= 2delta/nu[w] <=
   2delta eps^(-|w|)`. The factor `1/nu[w]` is attained in general: moving
   mass `delta` from `[0w]` to `[1w]` changes the ratio by exactly
   `delta/nu[w]`. Converting to kernels at depth `M<=L-1` costs
   `2delta eps^(-M)+rho_i^nu(M)+rho_i^(F_*nu)(M)`, and the modulus of
   `F_*nu` is not controlled by that of `nu`. Along `delta=C L eps` the
   cylinder term is `2CL eps^(1-M)>=2CL` for every `M>=1`: the bound is
   vacuous.
3. *Pointwise extension.* Exactly, a continuous function vanishing almost
   surely under a full-support law vanishes everywhere. Approximately, if
   `|h|` has modulus `rho` and `int |h| dnu<=eta`, then
   `|h(x)|<=rho(M)+eta eps^(-M)` on any cylinder fixing `M` coordinates: a
   second exponential loss.
4. *Iteration along the actual orbit.* Left-vacuum depth: for a
   nonzero row whose leftmost one is at `A_0`, the leftmost one of `F^r a`
   is exactly at `A_0-r`, since `(Fx)_(A_0-1)=0 XOR (0 OR 1)=1` and every
   site further left sees three zeros. Hence the row `F^(t-s)a` has zeros
   at the `M` sites right of `i-s` inside its left vacuum if and only if
   `s>=ceil((i+M+t-A_0+1)/2)`. Reaching the zero tail from time `t` through
   the vacuum therefore needs `Theta(t)` transport steps, each carrying the
   error of item 2 or 3, while the average in finite-origin (10) runs over
   all `t<T` with `T->infinity`. A fixed per-step error `eta>0` contributes
   order `T eta` to that average, so this route gives no bound unless the
   per-step error is `o(1/T)`. Computed and verified (C5): the left-edge
   speed on 30 random left-finite rows for 199 steps, and the vacuum depth
   bound against the actual singleton rows for 37200 triples
   `(t,i,M)`, `t<60`, `-30<=i<=0`, `1<=M<=20`. In 4114 of these triples an
   internal zero run of the actual row gives a shallower depth; at such
   landings the landing bit is not forced to zero by the vacuum, and the
   exact proof has no use for them.
5. *Integration.* Finite-origin (10) integrates along the subsequence that
   defines the law. For `nu=N_eps mu` the orbit of `a` samples `mu`, not
   `nu`, so this step needs `nu` itself to be the accumulation law.

These bounds concern the exact proof route. They show that route yields
no bound under a fixed defect; the failure of the proposed bound itself is
Section 1.

**The noise-path law defeats every listed rigidity theorem at once.** The
law `nu_eps=Bernoulli(eps)^Z` of Section 1 meets the non-invariance
hypotheses of each exact theorem below, is nonfair, and has defect
`delta_L<=(2L+2)eps`; so the noise-path robust version of each fails, and the
failure lies in the one step where exact invariance enters.

- `r30-exponential-gibbs-rigidity`: `nu_eps` is Gibbs for the one-site
  potential `x_0 log(eps/(1-eps))`, with `v_M=0` for `M>=1`, so the `25^M`
  tail criterion holds trivially. Invariance enters through Kari–Taati
  conservation of the Hamiltonian under F.
- `r30-markov-gibbs-all-order-rigidity`: `nu_eps` is full-support stationary
  Markov of order `0`. Invariance enters by setting `nu=(F^t)_*mu` equal to
  `mu` in `m(mu)=m(nu)+2t`.
- `r30-continuous-characteristic-invariant-rigidity` (`p=q=1`): `nu_eps` is
  spatially stationary with full support and a continuous (constant)
  kernel. Invariance enters through the reverse-entropy equality and the
  exact pointwise kernel transport it yields, which the classification
  reduces to the exact equations `H o G^p=H` and its signed cocycle form.
- Finite-origin stationary corollary: `nu_eps` is stationary, full-support,
  with a continuous kernel, and is the noise image of the accumulation
  measure of `0^Z`. Invariance enters through the entropy identity
  finite-origin (11).

## 4. The robust statement that survives

**Qualitative robust finite-origin theorem.** Fix a left-finite row `a`,
`0<eps_0<=1/2`, site moduli `rho_i(m)->0` and a zero-tail modulus
`omega(m)->0`. Call `nu` `N`-regular if, for every site `i` in `[-N,N]` and
all future words inside `[-N,N]`: `eps_0<=q_i^nu(w)<=1-eps_0`;
`|q_i^nu(w)-q_i^nu(w')|<=rho_i(m)` whenever `w,w'` extend a common word of
length `m`; and, for `i<=0`, the same with `omega(m)` when the common word is
`0^m`. For every `eta>0` there is `N` such that every `N`-regular `nu`
satisfying `|nu(C)-mu_T(C)|<=1/N` for all cylinders `C` inside `[-N,N]`, for
some `T>=N`, has `|nu(X_0=1)-1/2|<=eta`. In particular
`|mu_T(X_0=1)-1/2|<=eta+1/N`.

*Proof.* Otherwise there are `N_n->infinity`, `T_n>=N_n` and `N_n`-regular
`nu_n`, each `1/N_n`-close to `mu_(T_n)` on `[-N_n,N_n]`, with bias at least
`eta` in absolute value. Pass to a subsequence with `mu_(T_n)->mu`; then
`mu` is an empirical accumulation measure of `a` and `nu_n->mu` weakly.
Reverse conditioning gives `nu_n[w]>=eps_0^|w|`, so `mu[w]>=eps_0^|w|>0`
and each fixed cylinder ratio converges; every one of the finitely-indexed
inequalities above holds for `mu`. The ratios `q_i^mu(z_0...z_(n-1))` are
then uniformly Cauchy with modulus `rho_i`, their limit is a continuous
version of `g_i` (martingale convergence identifies it), it lies in
`[eps_0,1-eps_0]`, and the zero-tail oscillation is at most `omega(m)`, which
gives finite-origin (3) by finite-origin (13). The exact theorem makes `mu`
fair, so `nu_n(X_0=1)->1/2`, a contradiction. `square`

Scope: no rate is obtained and none follows from the proof. The defect
bound is not a hypothesis; it is implied by closeness to `mu_T`, which is
the form in which finite origin enters. The nonnullness constant must not
decay with `N`: the zero row with `nu=Bernoulli(eps_N)`, `eps_N<=1/(3N^2)`,
meets every other hypothesis and has bias near `-1/2`. The theorem is a
finite-scale rewording of the exact theorem and supplies no new input about
the singleton; noise images `N_eps mu_T` satisfy its regularity only with
`eps_0=eps` and closeness only of order `N eps`, which are coupled.

## 5. The noise potential is a restatement of P2

**Noise-potential restatement theorem.** Let `P_eps h(x)=E[h(N_eps F x)]`
be the transfer operator of the noisy automaton. For every `0<eps<1/2`:

1. `|P_eps^t psi(x)|<=(1-2eps)^t/2` for every row `x` and `t>=0`, and
   `P_eps^t psi` changes sign exactly when `x_(-t)` is flipped;
2. `G_eps=sum_(t>=0) P_eps^t psi` converges uniformly, is continuous, has
   `||G_eps||_inf<=1/(4eps)`, and solves `G_eps-P_eps G_eps=psi`;
3. `R_eps=psi+G_eps o F-G_eps=((I-N_eps)G_eps) o F`, and for every row `a`
   and `T>=1`,
   `(1/T)sum_(t<T) psi(F^t a)-(1/T)sum_(t<T) R_eps(F^t a)=(G_eps(a)-G_eps(F^T a))/T`,
   of absolute value at most `1/(2eps T)`.

Hence, for each fixed `eps`, P2 holds if and only if the singleton orbit
averages of `R_eps` tend to zero, and `int R_eps dmu=int psi dmu` for every
F-invariant `mu`. The reformulation moves the P2 content into `R_eps`
without reducing it. Under the other reading `P_eps=N_eps` (noise without
the automaton), `P_eps psi=(1-2eps)psi`, `G_eps=psi/(2eps)` and
`R_eps=psi+(psi o F-psi)/(2eps)`; the same telescoping identity, with
`||G_eps||_inf=1/(4eps)`, makes it a restatement as well.

*Proof.* Put diagonal sites `d_r=-(t-r)`. In the noisy automaton,
`x^(r)_(d_r)=x^(r-1)_(d_(r-1)) XOR (x^(r-1)_(d_r) OR x^(r-1)_(d_r+1)) XOR n^(r)_(d_r)`.
A coordinate `x^(r-1)_j`, `j>=d_r`, depends only on noise `n^(q)_k` with
`k>=j-(r-1-q)>=d_q+1` and on initial coordinates `x_k`, `k>=-t+1`.
Unrolling gives `x^(t)_0 = x_(-t) XOR (XOR_(r=1..t) n^(r)_(d_r)) XOR W`,
where `W` is independent of the diagonal noise and of `x_(-t)`. Taking
`E(-1)^(.)` gives item 1, with the exact sign flip. Item 2 follows by
summing the geometric bound (`1/2 * 1/(2eps)`) and telescoping. For item 3,
`P_eps G=(N_eps G) o F`, so `R_eps=G o F-P_eps G=((I-N_eps)G) o F`; the orbit
identity is telescoping, valid for any bounded `G`. `square`

The decay in item 1 is the permutive case of Marcovici, Sablik and Taati,
"Ergodicity of some classes of cellular automata subject to noise",
Electron. J. Probab. 24 (2019), no. 41 (arXiv:1712.05500), whose abstract
lists permutive and surjective CA among the families shown ergodic under
positive noise; the diagonal proof above is reproduced for this rule and
is validation, not a new result. The bound `1/(4eps)` on `G_eps` diverges as
`eps->0`; any use of the reformulation for P2 needs control of `R_eps`
along the actual orbit, which is P2 itself. `R_eps(0^Z)=-1/2` for every
`eps`, so, conditionally on `0^Z` lying in the singleton orbit closure (not
known), `sup |R_eps|>=1/2` there, matching
`r30-p2-orbit-closure-coboundary-scope`.

Computed and verified (C1, C2): item 1 on every window for `t<=3` and on
random windows for `4<=t<=9`, `eps in {1/10,1/4}` (688 windows), with
maximum ratio `|P^t psi|/bound` equal to `1` at `t=1` (where `W=x_0 OR x_1`
is deterministic), `0.98` and `0.875` at `t=2` for `eps=1/10,1/4`, and
decreasing with `t` thereafter (`0.049` and `0.0074` at `t=9`), so the bound
is attained only at `t=1` among the tested cases, and antisymmetry error
below `3e-15`; the orbit identity along the first 120 singleton rows with
`G` truncated at seven terms holds to floating-point zero, and
`R(0^Z)=-1/2`.

## 6. Verification and remaining questions

    uv run --no-project python experiments/rule30/robust-finite-origin-rigidity/compute.py
    uv run --no-project python experiments/rule30/robust-finite-origin-rigidity/verify.py

`verify.py` recomputes C1 for `t<=4` by explicit enumeration of all
light-cone noise bits, C3 through the closed form and an independent
window enumeration, C4 from mixture cylinder masses, C5 (left-edge speed
and the vacuum-depth comparison over all 37200 triples) by fresh simulation, and the telescoping identity for an arbitrary random local `G`.
Its corrupted-input controls (a tightened decay bound, a perturbed saved
value, and a product law in place of the mixture in C4) must fail.
Finite computations certify the finite identities only; every infinite
statement above rests on its written proof.

Open: whether `N_eps mu_p` or any noise image of a singleton accumulation
law has continuous kernels; whether a quantitative robust bound exists
under a hypothesis that distinguishes the singleton from the zero row (the
exact theorem uses full-support nonnullness of the limit for this).
