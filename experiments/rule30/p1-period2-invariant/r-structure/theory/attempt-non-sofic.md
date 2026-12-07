# Attempt (b): non-soficity of the trace subshift X_R

Labels: U = proved here from the rule; C = finite computation cited (the language record or the brief); CONJ = conjecture.

## Claim

CONJ. X_R is not sofic, and R is recognised by no finite automaton. Neither is proved below. Proved: two sufficient criteria in the shape the rule makes natural, two forbidden factors derived from the rule, and the reason the criteria could not be discharged.

## Setting and notation

Write a_t = s(t,1), b_t = s(t,2), c_t = s(t,3), d_t = s(t,4), e_t = s(t,5), p_t = t mod 2, rho_k = a_{2k}. The rule at cells 1..4, with the pin as left neighbour of cell 1, reads for every t >= 0:

- (1_t) a_t OR b_t = a_{t+1} XOR p_t
- (2_t) b_t OR c_t = b_{t+1} XOR a_t
- (3_t) c_t OR d_t = c_{t+1} XOR b_t
- (4_t) d_t OR e_t = d_{t+1} XOR c_t

R_m is the set of words rho_0..rho_{m-1} over all right configurations; rho_k depends on cells 1..2k+1 only, so each R_m is a finite check (U). R is factorial (C). X_R = {x in {0,1}^Z : every factor of x lies in R}, with language L(X_R), the bi-extendable part of R. F(w) = {u : wu in R}. R is regular iff it has finitely many F(w) (Myhill and Nerode); X_R is sofic iff it has finitely many follower sets (Lind and Marcus Thm 3.2.10). F(vw) is contained in F(w) (U, trivial). V is the vacuum trace.

## Argument

1. (U) R is not the language of a subshift, so the two claims differ. 100101 is in R_6 (3,995 words of R_60 begin with it, C) while 0100101 and 11 are forbidden (C), so 100101 has no left extension. Hence L(X_R) is a proper subset of R. R regular implies X_R sofic (bi-extendable words of a regular factorial language form a regular language); the converse is open, so non-soficity of X_R is the stronger target.

2. (U) Cell-1 structure. From (1_t): a_t = 1 forces a_{t+1} = p_{t+1}; a_t = 0 forces b_t = a_{t+1} XOR p_t. So rho_k = 1 gives a_{2k+1} = 1 and rho_{k+1} = p_{2k+2} = 0: 11 is forbidden.

3. (U) 00000 is forbidden, and a run 0000 at k..k+3 forces a_{2k+1} = 1. Shift time by an even amount so the run starts at t = 0.
   Case a_1 = 0, given a_0 = a_2 = a_4 = a_6 = 0: (1_0) b_0 = 0; (1_1) b_1 = 1; (2_0) c_0 = 1; (2_1) b_2 = 1; (1_2) a_3 = 1; (2_2) b_3 = 1; (2_3) b_4 = 0; (1_4) a_5 = 0; (1_5) b_5 = 1; (2_4) c_4 = 1; (3_0) c_1 = 1; (3_1) c_2 = 0; (3_3) c_4 = 1 XOR (c_3 OR d_3) forces c_3 = d_3 = 0; (3_2) c_3 = 1 XOR d_2 forces d_2 = 1; (4_2) d_3 = 0 XOR (1 OR e_2) = 1. Contradiction, from four zeros.
   Case a_1 = 1, given a_0 = a_2 = a_4 = a_6 = a_8 = 0: (1_0) b_0 = 1; (2_0) b_1 = 1; (2_1) b_2 = 0; (1_2) a_3 = 0; (1_3) b_3 = 1; (2_2) c_2 = 1; (2_3) b_4 = 1; (1_4) a_5 = 1; (2_4) b_5 = 1; (2_5) b_6 = 0; (1_6) a_7 = 0; (1_7) b_7 = 1; (2_6) c_6 = 1; (3_1) c_2 = 1 XOR (c_1 OR d_1) forces c_1 = d_1 = 0; (3_2) c_3 = 1; (3_3) c_4 = 0; (3_4) c_5 = 1 XOR d_4; (3_5) c_6 = 1 XOR (c_5 OR d_5) forces c_5 = d_5 = 0, so d_4 = 1; (4_4) d_5 = 0 XOR (1 OR e_4) = 1. Contradiction, from five zeros.
   This matches the record (0000 allowed, 00000 minimal forbidden, C) and is the only place below where the rule is used beyond cell 1.

4. (U) Pumping criterion. For any word P the chain F(P^n) is decreasing, so if R is regular it is eventually constant. Contrapositive: if for one P there are infinitely many n with a tail z_n such that P^n z_n is in R and P^{n+1} z_n is not, R is not regular. Each such pair yields a minimal forbidden factor (suffix of P) P^n (prefix of z_n): a periodic prefix of length at least n|P| followed by a tail admissible after one fewer period. The same statement over L(X_R), with P^infinity in X_R, gives non-soficity of X_R.

5. (U) Compactness. P^infinity is the trace of some right configuration iff P^n is in R for every n, and P^infinity is in X_R under the same condition. Neither is known beyond the finite record.

6. (C) The record against step 4. Each periodic word of R_60 heads a minimal forbidden factor with a long periodic prefix: (1000010)^5 0000100100100001001001001001 (length 57); (01)^19 0001000010100001010001 (length 60); periodic prefixes of length 27 for 001 and 35 for 00001. With P = 1000010 and z the 22-symbol tail, P^4 z is a proper factor of a minimal forbidden word, hence in R, while P^5 z is not: the chain of step 4 drops at n = 4. None of the 34 minimal forbidden factors with prefix (1010000)^2 has prefix (1010000)^3 through length 60, so the drops depend on the rotation. All these prefix lengths sit against the record's ceiling of 60, which neither shows nor excludes an unbounded family.

7. (U for the first nine symbols, C beyond) The vacuum. Hand-running the rule from the empty seed gives rho_0..rho_8 = 0 1 0 0 0 1 0 1 0, so V = 01 (0001010)^j ...; the record's period-7 stretch is the rotation 0001010 for k = 2..154, then non-periodic to k = 65536 (C). Hence (1000010)^n is in R for n <= 152, far beyond the record's n <= 8. This is the only evidence that X_R has a periodic point at all; (1000010)^n in R for all n is CONJ.

8. (U) Transplant criterion. Let e_m be the seed with a single 1 at cell m. By the light cone its trace agrees with V on the first n(m) = floor((m-2)/2) + 1 symbols; write trace(e_m) = V_{n(m)} u^{(m)}. If R is regular with N states then among any N+1 values of m two, m and m', have V_{n(m)} and V_{n(m')} Nerode-equivalent, so V_{n(m)} u^{(m')} is in R. Contrapositive: an infinite set M with V_{n(m)} u^{(m')} not in R for all distinct m, m' in M proves R non-regular. Physically u^{(m)} records the collision, near time and cell m/2, of the single-seed Rule 30 pattern grown from e_m with the front emitted by the pin.

9. (CONJ) The family. Either (i) with P = 1000010, for infinitely many n there is z_n in F(P^n) \ F(P^{n+1}), the minimal forbidden factors being 000010 P^n z_n' with unbounded n; or (ii) the transplants of step 8 fail on an infinite set. Step 6 is consistent with (i) at n = 4 and says nothing further. Steps 2, 3, 7 constrain neither.

## Where it fails

The weakest step is 9, specifically the passage from the criterion of step 4 to a proof. Every use of the rule above (steps 2, 3) propagates constraints a bounded number of columns from one short trace window; that technique cannot see n. To show z_n in F(P^n) \ F(P^{n+1}) one must show that no right configuration produces P^{n+1} z_n, a universal statement over the fibre of P^{n+1} (the seeds whose trace begins P^{n+1}). Nothing here characterises that fibre; by step 5 it is not even known to be non-empty for all n. Step 8 has the same defect: the fibre of a vacuum prefix contains every seed supported beyond cell 2n(m)+1 plus an unknown set of others, and the collision words u^{(m)} are chaotic on the record's evidence. In both routes the missing object is a description of the seeds compatible with a long periodic or vacuum prefix, and left-permutivity gives the opposite: it reconstructs the left half-plane from the trace, never the right.

Secondary gaps: step 4 over X_R needs P^n z_n in L(X_R), which the record does not certify (step 1); and the literature I can recall (Cervelle, Formenti, Guillon 2008; Guillon and Richard 2010) shows CA traces are in general not sofic by construction, with no theorem deciding soficity for a given permutive CA with a fixed boundary.

## What is actually proved

- U: 11 forbidden (step 2); 00000 forbidden and 0000 forces a_{2k+1} = 1 (step 3). Both known (C), here derived from the rule.
- U: L(X_R) is a proper subset of R; R regular implies X_R sofic (step 1).
- U: the chain criterion (4), compactness (5) and the transplant criterion (8) are valid sufficient conditions for non-regularity of R.
- C: F(P^n), P = 1000010, drops at n = 4; (1000010)^n is in R for n <= 152.
- Nothing about soficity of X_R or regularity of R. The family of step 9 is a conjecture read off the record.
