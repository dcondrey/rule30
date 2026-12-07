# Lift the birth-rank representation to two inverse carries

The old rank reads only(q1,a). This restriction is not an original
requirement. For current stable right control s, d=s mod2 and
e=mu(s mod32) are lawfully known heads. Define

    R_s(u)=psi_s+sum_i W_s(q1_i,q2_i,a_i),

with q1 initially15d and q2=h_(P_d)(15e). On input a, let
(q1',b)=INV(a,q1), (q2',c)=INV(b,q2). Retain the entire word u and
the complete right orbit; this local head identity does not determine
the next seven-cell control. The next rank at p has g=mu(p mod32).
Its cost on the complete three-carry word graph is

    W_p(q2,q3,b)-W_s(q1,q2,a).

Include offsets, the full P_d output-prefix cost and mandatory P_f
input-prefix cost; at terminals subtract2*W_p(0,0,0). The existing
third-carry zero-normalization proof applies. Nonnegative weights
give lower bound min_s psi_s for every normalized accepted word.

First fit the identical156-word,138-cycle frozen finite master using
44*(1+16*16*3)=33836 variables. Preserve every full word and every
cycle; change only the rank features. Accept a candidate only if every
original rational row passes, then independently reconstruct all rows,
all three-carry pump paths and the uniform lower bound with negative
controls. This finite fit does not prove all-word descent. Complete
word validation, all-onset necessary entry and all four absolute clock
components remain required. Numerical failure is unresolved; none of
the one-carry Farkas sums refutes this larger representation. All
original success criteria and origin/tail requirements remain fixed.
