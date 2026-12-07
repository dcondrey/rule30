# Attempt (a): entropy of R from OR-masking

Labels: U = proved here, C = finite computation cited, CONJ = conjecture.

## Claim

Target was h(R) <= a with a < 0.6174 by a masking or channel argument that
does not use the forbidden-factor list. Outcome: the argument cannot reach
the target. The masking count, made rigorous as a sofic approximation using
columns 1..k with column k+1 unconstrained, equals exactly the golden-mean
shift for k = 1, 2, 3 (U), so it gives h(R) <= log2 phi = 0.6942 and nothing
better. The density-of-zeros formulation is strictly weaker than that (U).
Any improvement from masking is a finite light-cone computation at depth
k >= 4, which has the same evidential status as the forbidden-factor list.

## Setting and notation

Column j of the pinned right half-plane is s(t, j), t >= 0. Write
c_t = s(t,1), d_t = s(t,2), e_t = s(t,3), f_t = s(t,4). The trace is
rho_k = c_{2k}. R is the language of trace words over all right seeds;
R is factor-closed and h(R) = lim (1/m) log2 |R_m| = inf_m (1/m) log2 |R_m|
by subadditivity. Under the pin the update is c' = (t mod 2) XOR (c OR d),
d' = c XOR (d OR e), e' = d XOR (e OR f). For k >= 1 let S_k be the set of
trace sequences produced when columns 1..k follow the rule and column k+1
is an arbitrary 0/1 sequence in t. S_k is a sofic shift, S_1 ⊇ S_2 ⊇ ...,
and R ⊆ S_k for every k (a real column k+1 is one admissible input).

## Argument

1. (U) Masking at column 1. If c_t = 1 then c_{t+1} = (t mod 2) XOR 1
   regardless of d_t; if c_t = 0 then c_{t+1} = (t mod 2) XOR d_t. Column 1
   reads column 2 only at its own zeros. Rule cited from the spec.

2. (U) Two-step form. rho_k = 1 forces c_{2k+1} = 1 and rho_{k+1} = 0.
   rho_k = 0 gives c_{2k+1} = d_{2k} and rho_{k+1} = NOT(d_{2k} OR d_{2k+1}).
   So the trace is driven by the single read bit
   b_k = NOT(d_{2k} OR d_{2k+1}), consulted only when rho_k = 0, and
   rho_{k+1} = b_k in that case.

3. (U) Depth 1. With column 2 free, b_k is free whenever it is read, so S_1
   is exactly the set of sequences with no 11, the golden-mean shift, and
   h(S_1) = log2 phi = 0.6942. This is the "obvious channel count" and it
   is the 11-forbidden bound, no more.

4. (U) Depth 2. State (rho_k, d_{2k}) at even times, e free. From step 2
   and d' = c XOR (d OR e), computed over two steps:
   (0,0) -> (0,1) [e_{2k}=1] or (1,*) [e_{2k}=0];
   (0,1) -> (0,0) forced;
   (1,0) -> (0,0) or (0,1);
   (1,1) -> (0,0) or (0,1).
   Labelling each state by rho, the state (0,1) always emits 0 then returns
   to (0,0), and (0,0) can emit 0 or 1. The generated language is the free
   concatenation of the blocks 00, 10, 100 from (0,0), plus a bounded
   prefix. Growth rate x solves x^3 = 2x + 1, so x = phi and
   h(S_2) = log2 phi. Depth 2 gains nothing over depth 1.

5. (U) Depth 3. State (c,d,e) at even times, f free at times when e = 0.
   Two-step transitions (first step t even, second t odd):
   (0,0,0) -> (1,0,0), (1,0,1), (1,1,1);
   (0,0,1) -> (0,1,0);
   (0,1,0) -> (0,0,0), (0,0,1);
   (0,1,1) -> (0,0,0), (0,0,1);
   (1,0,0) -> (0,0,0), (0,0,1);
   (1,0,1) -> (0,0,1);
   (1,1,0) -> (0,0,1), (0,1,0), (0,1,1)  (no in-edges, transient);
   (1,1,1) -> (0,1,0), (0,1,1).
   Subset construction with labels = c: from P = {(0,0,0),(0,0,1),(0,1,*)}
   the label 0 leads back to P and the label 1 leads to
   Q = {(1,0,0),(1,0,1),(1,1,1)}; from Q the label 0 leads to P and 1 is
   impossible. Hence S_3 is again exactly the golden-mean shift and
   h(S_3) = log2 phi. Three columns of masking still cannot exclude any
   11-free word, not even 00000.

6. (U) Why depth <= 3 must fail. A trace word of length m depends only on
   seed cells 1..2m-1, so the length-m words of S_k coincide with R_m once
   k >= 2m-1; for smaller k, S_k contains every 11-free word of length
   <= (k+1)/2 and may or may not exclude longer ones. Steps 4 and 5 show it
   excludes none for k <= 3. The shortest forbidden factors after 11 are
   00000, 101001 and 0100101 (C, from r_exact_language_m60.json, lengths
   5, 6, 7); the first is certain to be excluded by k = 9 and may be
   excluded somewhere in 4 <= k <= 8. That is a finite computation, not
   a channel argument, and it is exactly what the forbidden-factor
   enumeration already performs on the light cone.

7. (U) The density formulation is weaker still. For any shift-invariant
   measure mu on R, step 2 gives
   h_mu <= mu(rho = 0) * H(b_k | rho_k = 0, past) <= 1 - mu(1).
   Under the Parry measure of the golden-mean shift mu(1) = 1/(1+phi^2)
   = 0.2764, so 1 - mu(1) = 0.7236 > log2 phi; and without a lower bound
   on mu(1), which no masking fact supplies (the all-zero measure is
   consistent with steps 1 to 5), the bound is the trivial h <= 1. To beat
   log2 phi one would need H(b_k | rho_k = 0, past) <= c < h/mu(0) = 0.959
   uniformly; steps 4 and 5 show the read bit is unconstrained at
   (0,0,*) states, which the maximal-entropy path visits at every read
   that matters, so no such c exists at depth <= 3.

8. (U, using C) Consequence for h(R) = 0. Every S_k is sofic; a sofic
   shift has zero entropy only if its language grows polynomially. R
   grows by a factor of at least 1.11 per symbol at m = 48 (C, from the
   counts), and R ⊆ S_k, so no S_k with k of moderate depth can have
   zero entropy, and the sequence h(S_k) decreases to h(R) without ever
   reaching zero at finite k if h(R) = 0. The masking approach converges
   to the truth (nested subshifts, h(∩ S_k) = lim h(S_k)) but cannot
   prove h(R) = 0 at any finite depth.

## Where it fails

Weakest step is the transition from step 5 to any improvement: the
masking argument has no content beyond "column j reads column j+1 only
at zeros of column j", and steps 3 to 5 show that this content, applied
exactly at depths 1, 2, 3, reproduces the golden-mean shift and nothing
tighter. The constraint that actually removes 00000 lives in the joint
dynamics of columns 1..9 on a 9-step light cone and has no clean
one-line statement; my hand enumeration stops at depth 3 (8 states, 2
free bits), and depths 4 to 9 are 16 to 512 states, which is a program,
not a proof sketch. Step 8 also leans on a measured count (C) rather than
a proof that R is not eventually periodic.

## What is actually proved

- (U) The obvious channel count and its refinements through three columns
  give h(R) <= log2 phi = 0.6942 exactly, so they cannot improve on the
  pair {11, 00000}, whose bound 0.6174 they do not even recover.
- (U) The density-of-zeros bound h_mu <= 1 - mu(1) is strictly weaker
  than the golden-mean count and reduces to h <= 1 without an external
  lower bound on the frequency of 1s.
- (U) Every finite-depth masking bound is the entropy of a sofic shift
  S_k containing R; the bounds decrease to h(R), so any masking proof of a
  value below 0.6174 is a finite computation at depth k >= 4, equivalent
  in kind to the forbidden-factor list.
- (CONJ, not attempted) Depth 4 or 5 already excludes 00000 and lowers the
  sofic bound below 0.6942; whether it reaches below 0.6174 before k = 9
  is open.
- Nothing is proved about h(R) = 0.
