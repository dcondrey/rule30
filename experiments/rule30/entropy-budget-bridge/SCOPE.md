# Scope: entropy-budget bridge (pre-registered 2026-09-29)

Two independent questions. Nothing here asserts that any auxiliary Z-frontier
arises from the lone-seed orbit.

## Task A: does the repeat budget follow from a fibre count?

Target inequality (catalog conjecture (C), `eff8f28ba3d68065`):
`log2|C_r(alpha)| + D(alpha) <= 2r-1` for every accepted chronological tape
alpha of a legal Z-frontier of initial length r.

Already settled in the catalog and not re-derived: I+H=2r-1
(`be1bbe7b5a408a42`); synchronization at |alpha|>=r (`9a6eaa6eadbb212d`,
`da2572c4de6d3350`); (C) certified for r<=20 (`r30-rbc-c-exhaustive-r1-20`);
zero-cost repeat edges at every r in 3..20 (`r30-rbc-zero-cost-edges-sync-r1-20`);
bounded-tape (C) for |alpha|<=9 or 10 (`f7938e2dfc455228`, `ef8f2c726b05939c`).

Questions:

- A1. Is there an explicit, count-preserving dictionary from a Z class
  C_r(alpha) into a suffix fibre C(n,h,r') of `r30-finite-ancestry-suffix-fibers`,
  with D tied to h or to the prescribed column word? If not, identify the
  exact structural reason.
- A2. What does the suffix-fibre count say about any right-side column tape
  once the centre is prescribed? Pre-registered expectation to be tested,
  not assumed: the count is independent of that tape (repeat-blind).
- A3. New candidate tested by brute force before any proof: the per-guard
  pricing `E(alpha) = log2 G + |alpha| - (2r-1) <= c` (the Z analogue of the
  fibre identity `log2|class| + N = free`). Complete enumeration of every
  legal start, r = 1..11 (r<=12 if under 10 min), every accepted prefix.
  Kill: max E strictly increasing across r = 6..11 with no plateau
  => no uniform c on this range. Survival: max E bounded by a small constant
  on the range => conjecture only, nothing proved.
- A4. List every post-synchronization repeat edge in that census with I, H,
  D and the (C) margin; check I+H=2r-1. Controls that must reproduce:
  C_3(0)=C_3(00) (8 ancestors), C_6(101)=C_6(1011)=C_6(10111) (36).

Success (proof): a counting derivation of (C) or of any finite B(r).
Obstruction outcome: an exact statement, verified on the census, of why no
count of ancestor classes or fibre members can charge post-synchronization
repeats. A proof of (C) is not expected; an obstruction does not refute (C).

## Task F: paired-front refill versus P2 flux identities

Primary (pre-registered): lag p=2, pair (x^t, x^(t+2)) from the actual
singleton orbit x^t=F^t(delta_0). l_t, r_t = nearest left/right disagreement
distances (j>=1). Gating centre c_t := x^t_0 (first copy). g_t=(1-c_t)delta(t,1).
e_t := l_(t+1)-l_t+1, J(t)=sum_(s<t) g_s l_(s+1),
refill R(t)=J(t)-t-l_t, defect eps_t = R(t+1)-R(t) = g_t l_(t+1) - e_t.
Secondary diagnostics: lags 1 and 4.

Indexing check (must pass before anything else): eps_t = 0 whenever the two
centres agree at t and at t+1 (m_t = m_(t+1) = 0, m_s = x^s_0 XOR x^(s+2)_0).

Flux features per time s: c_s, P_(s+1)-P_s, K_s, J_L(s), R_L(s)-R_L(s-1)
(fixed L in {0,1,2,4,8,16,32}, and the moving-support version), for
s in {t,t+1,t+2,t+3} (both copies at both times), plus a constant.

- Exact identity test: eps = Phi*a over Q. Certificate of failure: exact
  rational rank([Phi|eps]) > rank(Phi) on a finite set of times, or two
  times with identical feature rows and different eps.
- Bounded-difference test (measured, not proved): least-squares fit of R on
  cumulative features over [0,T/2], sup|residual| over [T/2,T], at
  T = 2000, 8000, 32000. Report scaling of sup|residual|.
  Kill for "bounded difference": sup residual grows at least like the
  running maximum of l_t.

Outcome would imply: an exact identity would transfer any sublinear flux
estimate to the refill; a certified mismatch shows the refill carries
information (the nonlocal distance l) not expressible in these local
fluxes. Neither outcome bears on P1/P2 directly.

Resource limits: at most 2 processes, every run under `timeout`, total under 3 h.
