P2 rigidity ablation: which hypotheses of nonstationary reverse-kernel rigidity carry the conclusion
Date: 2026-10-13. P1, P2 and P3 remain open.

Object. Catalog record r30-nonstationary-reverse-kernel-rigidity
(experiments/rule30/nonstationary-entropy-rigidity/RESULTS.md, sections 1-4
and 8). Notation as there: F is Rule 30, G(z)_j = z_j XOR (z_(j+1) OR z_(j+2))
on one-sided rows, chi(z) = (-1)^(z_0 OR z_1), g_i the reverse kernel
P(X_i=1 | X_(i+1),...), s_i = 1-2g_i, v_M the common signed variation.
Theorem: F-invariance + continuous kernel versions + (R) liminf
5^ceil(M/2) v_M = 0 + (H2) a full-support weak limit of left translates
X'_i = X_(i-n_j)  ==>  fair Bernoulli.

1. Hypotheses and what the singleton supplies

 H0  F-invariance.
 Hc  each g_i has a continuous version on {0,1}^N.
 Hm  common modulus: v_M -> 0 (equicontinuity of the family g_i).
 Hr  the rate: liminf 5^ceil(M/2) v_M = 0 (implies Hm).
 H2  some left-translate limit of mu has full support.
 (Measurability is automatic: kernels exist as regular conditional
 probabilities; only their continuous versions are an assumption.)

 Free facts for a weak-* limit mu_* of mu_T = T^-1 sum_(t<T) delta_(F^t x),
 x the singleton:
 - H0: proved (standard endpoint telescoping, TV(F_* mu_T, mu_T) <= 1/T).
 - Zero background: x_t(i) = 0 for t < |i|, so it affects the frequencies at
   site i only through a fraction <= |i|/T of times; it imposes no
   constraint on any fixed-window marginal of mu_* (proved). The left-edge
   regular wedge would likewise carry no limit weight at a fixed window
   provided its width stays below (1-c)t for some c > 0 (conditional: no
   catalog record proving that bound was found; the computed left-column
   biases in section 4 are fully accounted for by the zero background).
 - Spatial stationarity, full support, continuity of kernels: not free.
   Finite-T kernels are deterministic (source sections 9 and 12), and that
   determinism does not pass to weak limits. No further inherited property
   is known.
 So the singleton supplies H0 only; Hc, Hm and H2 must be supplied.

2. New result: the rate Hr is removable (proved)

 Lemma A. Let s_j, j in Z, be uniformly bounded, equicontinuous real
 functions on {0,1}^N with s_j(Gz) = chi(z) s_(j-1)(z) for every j and z.
 Then every s_j is identically zero.

 Proof. For k >= 1 and a continuous even phi: [-1,1]^k -> R (phi(-y) =
 phi(y)), put Theta(z) = sup_(j in Z) phi(s_j(z),...,s_(j+k-1)(z)).
 (a) Theta is continuous: phi is uniformly continuous on the cube and the
 family is equicontinuous, so for every eps there is M with
 |phi(window_j(z)) - phi(window_j(z'))| < eps for all j whenever z, z'
 share their first M bits; suprema of uniformly eps-close families differ
 by at most eps.
 (b) Theta is G-invariant: Theta(Gz) = sup_j phi(chi(z)(s_(j-1)(z),...,
 s_(j+k-2)(z))) = Theta(z), since phi is even and the index set is all of Z.
 By the p = 1 case of r30-continuous-characteristic-invariant-rigidity
 (every continuous G-invariant real function is constant), Theta is
 constant. G fixes 0^infinity and chi(0^infinity) = +1, so
 s_j(0^infinity) = s_(j-1)(0^infinity) for all j. Take k = 2 and
 phi(y1,y2) = (y1-y2)^2: Theta(0^infinity) = 0, hence Theta = 0 everywhere,
 i.e. s_j = s_(j+1) for all j. The family is one continuous s with
 s(Gz) = chi(z)s(z), which vanishes by the same cited theorem (eq. (2) with
 p = 1). QED.

 Corollary B (rate-free nonstationary rigidity). Let mu be F-invariant with
 continuous reverse kernels of common modulus (Hc + Hm) and H2. Then mu is
 fair Bernoulli.
 Proof. In source sections 4 and 8, (R) is used at exactly two points:
 to obtain v_M -> 0 (now assumed) for Arzela-Ascoli and the identification
 of the limiting kernels g*_j of the left limit mu_*, and in the final
 coercivity step (8). The limit family s*_j inherits the common modulus
 (uniform limits), and full support of mu_* plus continuity give the
 cocycle (3) everywhere. Lemma A replaces (8): every s*_j = 0, so e_- = 1,
 and the source's monotonicity argument gives fairness of mu. QED.

 Status: proved (written proof; depends on the retained p = 1 continuous
 invariant theorem). Catalog search (equicontinu*, common modulus,
 rate-free, without a rate, inhomogeneous cocycle, site-dependent,
 degree-zero) found the rate-free result only for spatially periodic laws
 (r30-continuous-characteristic-invariant-rigidity) and for finite-origin
 limits under uniform nonnullness (r30-finite-origin-continuous-kernel-
 rigidity); the source's section 5 lists "a common continuous modulus
 without (R)" as unclassified, and r30-reduced-section-lifts-degree-zero-
 diameter retains a rate beta^m in this domain.
 Controls. The failing controls for Corollary B are the invariant
 non-fair laws in the table (Hc and H2 rows). Audit of the already known
 finite-memory case only (check_cocycle.py, check_cocycle_output.txt):
 index-periodic families of memory m <= 6 and index period q <= 4 solving
 the truncated cocycle form a space of dimension 0 for the Rule 30 sign;
 with sign +1 the dimension is 1 (constants survive). Finite degree-zero
 diameter already forces this, so the audit cannot disconfirm the
 equicontinuous Z-indexed step of Lemma A, which rests on the written
 proof. Catalog grep of RESULTS-CONTINUOUS-INVARIANTS.md (all 412 lines)
 and the corridor report found no site-indexed rate-free extension. The
 Rule-30-specific input is the cited invariant theorem: for G = identity
 with sign +1 the same index-constancy step holds but every constant
 family s_j = s solves the cocycle. Rule 90 admits the same
 invariant-measure rigidity (source section 5), so it does not separate the
 lemma; its singleton fails the premises instead (section 4 below).
 Not claimed: Lemma A without equicontinuity; any statement about the
 actual singleton's limits.

3. Ablation table

 Relaxed hypothesis | relaxed statement | verdict | what it says for P2
 ------------------------------------------------------------------------
 H0 dropped | Hc+Hm+H2 without invariance | explicit counterexample: iid
   Bernoulli(p), p != 1/2 (constant kernel, v_M = 0, full support) |
   irrelevant: the singleton supplies H0.
 H0 -> F^p-invariance | nonstationary case | not decided | irrelevant
   (stationary F^p case proved rate-free in r30-continuous-characteristic-
   invariant-rigidity).
 Hc dropped (kernels measurable), H2 kept, even with uniform nonnullness |
   explicit counterexample: r30-biased-boundary-nonstationary-invariant-
   family mu_p (ergodic, non-fair, g_i in {p,1-p}, so every left limit has
   full support; g_0 has no continuous version). Second, stationary
   counterexample: theta*fair + (1-theta)*delta_(0^Z), full support,
   origin marginal theta/2 (source section 5) | continuity is load-bearing;
   the singleton must supply continuous limiting kernels.
 Hr relaxed to Hm (any common modulus) | Corollary B | PROVED here | the
   decay rate is not part of the P2 premise; only equicontinuity is.
 Is 5 sharp? | constant of the rate | not sharp: r30-reduced-section-lifts
   already gives beta^m with beta = 1.52138 (beta^3 = beta+2) versus
   sqrt(5) = 2.23607 per memory bit; Corollary B removes every rate. The
   linear lower bound (17) of the source constrains the finite-memory
   coercivity constant only and gives no non-fair measure.
 Hm relaxed to sitewise continuity (no common modulus) | open. The
   Arzela-Ascoli step and Lemma A both use equicontinuity; no non-fair
   invariant law with continuous but non-equicontinuous kernels and H2 is
   known.
 H2 dropped, Hc+Hm (even v_M = 0) kept | explicit counterexamples:
   delta_(0^Z) (kernel 0, memory 0); the two-point checkerboard law
   (delta_((01)^Z) + delta_((10)^Z))/2, F-fixed points (r30-pss-invariance-
   cannot-pin-density), spatially stationary, kernels of memory 1, origin
   marginal 1/2 yet not fair | H2 is load-bearing; the checkerboard shows
   origin marginal 1/2 (P2) is strictly weaker than fairness (P2 and P1).
 H2 -> full support of mu itself (nonstationary) | open (scope of the
   source record). With spatial stationarity added: proved, rate-free
   (r30-continuous-characteristic-invariant-rigidity).

4. Finite proxies on the actual singleton (computed)

 Exact bit-packed simulation (rows_windows.c) of the Rule 30 singleton,
 t < T = 2^20, 14-bit windows at sites a = 0, -64, -256, -1024, -4096,
 -16384. Independent numpy recomputation of all window counts at a = 0 and
 -64 for T = 2^16 matches exactly (check_rows.py). Proxies (proxies.py,
 proxies_output.txt) against a seeded fair-iid multinomial surrogate of the
 same N; Rule 90, 150, 210 singletons as positive controls at T = 2^18.
 - H2 proxy: no k-word is absent at any Rule 30 window for k <= 12, T >= 2^16;
   min_w freq(w) 2^k at T = 2^20, k = 12: 0.74-0.79 over the six windows,
   surrogate 0.80. Controls fire: Rule 90 and 210 miss 10 of 16 4-words and
   4077 of 4096 12-words at a = 0; Rule 150 misses 11 and 4078. Rule 210 is
   not an independent control: it differs from Rule 90 only on the
   neighbourhoods 011 and 111, and the Rule 90 singleton rows never hold two
   adjacent ones (x_t(i) = 0 unless t+i is even), so the orbits coincide
   and the counts match exactly.
 - H1 proxy: squared conditional bias Q_M of X_a given the next M sites
   and the variation proxy max|s(ctx_(M+2)) - s(ctx_M)|, M <= 12. At
   a = 0, -64, -256 Rule 30 is indistinguishable from the iid floor at every
   M <= 12 and every T in {2^16,...,2^20} (e.g. T = 2^20, M = 12:
   Q = 3.9e-3 against 3.8e-3; at M = 10 the variation proxy is 0.25
   against 0.19; at T = 2^17, 2^18, 2^19 it is 0.62/0.44/0.29 against
   surrogate 0.64/0.38/0.28, one surrogate draw per N, so no exceedance is
   resolved). Controls fire:
   Q_M = 1, variation 0 (deterministic kernels) for Rules 90, 150, 210 at
   a = 0.
 - Left columns: at a = -1024, -4096, -16384 the bias exceeds the floor, with
   Q_0 tracking (|a|/T)^2 (e.g. a = -16384, T = 2^20: Q_0 = 2.33e-4 against
   (|a|/T)^2 = 2.44e-4; a = -16384, T = 2^16: 6.20e-2 against 6.25e-2) and
   shrinking as |a|/T decreases. This is the zero background of the first
   |a| times, which carries no weight in any fixed-window limit.
 Reading: within M <= 12 << log2 T = 20 and T <= 2^20 neither proxy
 separates the singleton from fair iid. These proxies cannot support either
 H1 or H2 for a limit law: H2 is a double limit (T first, then n), and the
 kernel premise concerns infinite-tail conditioning, where the proved
 barrier of source section 12 (Q_(-L,2L)(mu_T) >= 1 - log2 T/(L+1) - 2L/T)
 holds for every law with at most T atoms, the iid surrogate included, so
 finite empirical kernels cannot certify continuity at any width beyond
 logarithmic. Computed answer to "which hypothesis is the orbit closest to
 violating": none is separated from fair iid at M <= 12, T <= 2^20; the only
 exceedance (left columns) is the zero-background fraction, which carries
 no limit weight.

5. Conclusion

 Weakest set in this domain (proved): F-invariance + continuous reverse
 kernels with a common modulus + one full-support left-translate limit
 ==> fair Bernoulli. Continuity (Hc) and H2 are each load-bearing by
 explicit invariant non-fair laws; the rate is removable; the common
 modulus versus sitewise continuity is open. Other incomparable sufficient
 sets remain: finite-origin continuity + uniform nonnullness + zero-tail
 modulus (r30-finite-origin-continuous-kernel-rigidity), spatial
 periodicity + full support + continuity (r30-continuous-characteristic-
 invariant-rigidity).
 For P2 the singleton supplies only F-invariance. It must supply, for
 every temporal accumulation law, equicontinuous continuous reverse
 kernels and a full-support left-translate limit. None is proved.

Files: PREREGISTRATION.txt, rows_windows.c, check_rows.py, proxies.py,
proxies_output.txt, check_cocycle.py, check_cocycle_output.txt.
Reproduce: cc -O2 -o rows_windows rows_windows.c;
./rows_windows 30 20 cnt/r30 0 -64 -256 -1024 -4096 -16384 (and rules 90,
150, 210 with 18); uv run python proxies.py cnt; uv run python check_rows.py
cnt; uv run python check_cocycle.py.
