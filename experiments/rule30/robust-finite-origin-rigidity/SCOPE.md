# Scope: robust (approximately invariant) finite-origin kernel rigidity

Date: 2026-09-29. Problem: P2 (measure branch). Attach target: synthesis node `p2`.

## Question

The finite-origin kernel rigidity theorem
(`experiments/rule30/finite-origin-kernel-rigidity/RESULTS.md`) proves that an
empirical accumulation measure of a left-finite row is fair if its reverse
kernels are continuous, uniformly nonnull and share a zero-tail modulus at
sites `i<=0`. Every catalogued rigidity theorem assumes exact F-invariance.
The motivating proposal: bit-flip noise `N_eps` applied to a law produces
`eps`-nonnull laws whose F-invariance defect on length-`L` cylinders is
`O(L eps)`. Does a bound

    |bias(nu)| <= f(delta, eps, L)

hold for laws `nu` with continuous kernels, `eps`-nonnullness and invariance
defect `delta` on length-`L` cylinders, with `f -> 0` along `delta=O(L eps)`,
`eps -> 0`, `L=L(eps)`? Where exactly does the exact proof use invariance,
and what error does each use accrue? Separately: is the noise-potential
reformulation `R_eps = psi + G_eps o F - G_eps`, `G_eps = sum_t P_eps^t psi`,
a restatement of P2?

## Pre-registered outcomes

- **Success (positive):** a written proof of a robust bound with an explicit
  or qualitative `f`, using the finite-origin left edge, valid along the
  noise path `delta=O(L eps)`.
- **Kill (negative), expected to be checkable cheaply first:** an explicit
  family of laws in the proposed class (nonnull, continuous kernels,
  common zero-tail modulus, defect `O(L eps)`, arising from a left-finite
  row) whose bias does not tend to zero; or a proof that a step of the exact
  argument cannot survive a defect.
- **Also a kill for the motivation:** an F-invariant law whose noisy image
  has no continuous kernel version (noise does not supply continuity).
- **Restatement check:** the reformulation counts as a restatement if
  the orbit averages of `psi` and `R_eps` differ by an exact telescoping
  term `O(||G_eps||/T)` for every row and every fixed `eps`.

## What outcomes imply and do not imply

- A counterexample along the noise path shows only that noise-manufactured
  nonnullness cannot replace the exact theorem's hypotheses; it does not
  refute the exact theorem, P2, or continuous-kernel rigidity for the
  actual singleton limits.
- A qualitative robust theorem obtained by compactness carries no rate and
  adds no hypothesis verified for the singleton.
- The restatement result classifies the reformulation; it proves nothing
  about P2.

## Computations (all exact or float with stated tolerance, at most 2 processes)

C1 diagonal-noise decay of `P_eps^t psi`; C2 telescoping identity along the
singleton orbit; C3 exact defect and bias of `Bernoulli(eps)`; C4 exact
cylinder ratios for the noisy mixture control; C5 left-edge geometry of
left-finite rows. These are controls on written proofs, not evidence for any
infinite statement.
