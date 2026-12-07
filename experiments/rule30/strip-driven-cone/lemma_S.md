# Lemma S: the light-cone strip of a finite right seed is periodic (deductive proof)

Setting. Rule 30: x_i(t+1) = x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t)). The driven right half-line has cells i >= 1,
cell 0 prescribed by a drive c_t (here 0001-periodic; the lemma holds for any drive). A right seed S is a row on
cells i >= 1; it is finite of width w if x_i(0) = 0 for all i > w and x_w(0) = 1.

Definitions. A(t) = x_(t+1)(t), B(t) = x_(t+2)(t) (the strip: the two cells just outside the wall's light cone).

**Lemma S.** For every right seed S (finite or infinite) and every drive:
(i) every cell x_i(t) with 1 <= i <= t is a function of the drive values c_0..c_(t-1) and of A(s), B(s) for s < t only.
For every finite seed of width w, in addition:
(ii) A is periodic from t = 0 with a period dividing 2^(w-1), and B with a period dividing 2^(w-2) (for w >= 2; for
     w = 1, A = 1 and B = 0 are constant).
(iii) Consequently the whole driven half-line of a finite seed is the output of one fixed deterministic system (the
     cone, with its drive) fed by a periodic input of period dividing 2^(w-1).

Proof of (i). Induction on t. At t = 0 there is no cell with 1 <= i <= 0. Suppose the claim holds at time t. For
1 <= i <= t+1, x_i(t+1) = x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t)) reads the cells i-1, i, i+1 at time t, all with
index at most t+2. Index 0 is the drive c_t; indices 1..t are inside and covered by the hypothesis; index t+1 is
A(t); index t+2 is B(t) (read only when i = t+1, as x_(t+1)(t+1) = x_t(t) XOR (A(t) OR B(t))). QED (i).

Proof of (ii). Cells with i >= t+1 lie outside the wall's light cone: cell i at time t depends on cells i-t..i+t at
time 0, and i - t >= 1, so cell 0 is never read. Hence for i >= t+1 the driven half-line agrees with the free
(bi-infinite, unwalled) Rule 30 evolution of S with zeros on all cells <= 0 and > w. In that free evolution write
d_k(t) = x_(w+t-k)(t), the k-th right diagonal (k = 0 is the right edge). Claims:
 (a) d_0(t) = 1 for all t: at t = 0, x_w(0) = 1 by definition of w; if x_(w+t)(t) = 1 and all cells to its right are 0,
     then x_(w+t+1)(t+1) = x_(w+t)(t) XOR (0 OR 0) = 1 and all cells further right stay 0 (f(0,0,0) = 0). Induction.
 (b) d_(-1)(t) = 0 for all t (cells right of the edge), by the same induction.
 (c) For k >= 1 and t >= 0: d_k(t+1) = x_(w+t+1-k)(t+1) = x_(w+t-k)(t) XOR (x_(w+t+1-k)(t) OR x_(w+t+2-k)(t))
     = d_k(t) XOR (d_(k-1)(t) OR d_(k-2)(t)).
 (d) Periodicity. Say a sequence u is P-periodic if u(t+P) = u(t) for all t >= 0. d_0 and d_(-1) are 1-periodic.
     If d_(k-1) is P'-periodic and d_(k-2) is P''-periodic, then s_k(t) = d_(k-1)(t) OR d_(k-2)(t) is L-periodic,
     L = lcm(P', P''). By (c), d_k(t) = d_k(0) XOR XOR_(u < t) s_k(u). Let sigma = XOR_(u < L) s_k(u). Then
     d_k(t + L) = d_k(t) XOR sigma for all t, so d_k is L-periodic if sigma = 0 and 2L-periodic if sigma = 1.
     By induction on k with P_0 = P_(-1) = 1: d_k is 2^k-periodic (as 2 lcm(2^(k-1), 2^(k-2)) = 2^k).
 (e) A(t) = x_(t+1)(t) = d_(w-1)(t) and B(t) = x_(t+2)(t) = d_(w-2)(t), since w + t - (t+1) = w-1 and
     w + t - (t+2) = w-2. So A is 2^(w-1)-periodic and B is 2^(w-2)-periodic. QED (ii).

(iii) is (i) and (ii) together.

Remarks. The periodicity is from t = 0, not merely eventual, because the right edge is exact from the start.
For an infinite seed no diagonal structure exists and (A, B) can be any pair of sequences realised by some row;
Lemma S is therefore exactly the content of finiteness for the driven half-line.

Shift invariance (used with the cone certificates). If c is P-periodic from time 0 and some statement about the
window of the first m cells at time T holds for every right row, then it holds at every time T + jP, j >= 0: the
row at time jP is a right row and the drive seen from time jP is c again. For a finite seed the row at time jP is
again finite (support grows by at most one cell per step), so the statement also holds for finite seeds alone.
This is the kernel-checked shift lemma (Rule30ShiftLemma.lean) applied to the cell window instead of cell 1.

Exact check of (ii) for all seeds of width <= 12 is in /tmp/verify.py (it is a check of the statement, not of the
proof; the proof above is self-contained).
